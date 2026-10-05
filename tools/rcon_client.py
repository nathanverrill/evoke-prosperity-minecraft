"""Async Source-RCON client for the Minecraft bridge.

STATUS (2026-07-29): verified working against the live Apex server, but NOT yet
wired into bridge.py -- the bridge still uses its own synchronous client, which
is the one that actually delivers rewards today. Swapping them is a deliberate
piece of work, not a drop-in: bridge.py's five loops are built around the sync
client's blocking calls.

History worth knowing, because it explains why this file is tested rather than
merely present. It previously lived at evoke/minecraft/rcon_client.py, imported
only by evoke/minecraft_routes.py -- which was itself a template imported by
nothing. So a working async RCON client sat unreachable in the repo for months
while the live bridge shipped a raw-text client that never spoke RCON at all
(GAPS.md: no reward was ever delivered in-game, and every "verified" claim about
it was wrong). Being present in the repo is not the same as being usable, which
is why deleting-and-restoring it came with two real bug fixes and a test suite.

Two bugs found and fixed on restore, both by testing against a live server
rather than by reading:

1. `_authenticate` treated ANY response as success. Source RCON signals a
   rejected password by echoing request id -1, and the old `_receive_response`
   parsed that id and then threw it away. So connect() returned True on a wrong
   password and every command afterwards silently returned ''. Verified fixed:
   wrong password now returns False with a logged reason.
2. `recv(packet_length)` assumed one call returns all requested bytes. TCP does
   not promise that, so any response spanning more than one segment was
   silently truncated. Now loops via `_recv_exactly`.

KNOWN LIMITATION, deliberately not fixed here: responses larger than RCON's
~4096-byte single-packet cap are split by the server into multiple packets, and
this client reads one. A `help` command returns exactly 4096 bytes, which is the
cap, so assume anything that large is incomplete. Fine for the bridge's actual
traffic (tellraw/title/setblock/list/scoreboard reads are all small); not fine
if you point it at something chatty. Fix by reading until a sentinel packet if
that day comes.

Tested by tests/test_rcon_client.py -- protocol-level unit tests with a fake
socket (no network, no credentials, always run) plus an opt-in live test.
"""

import socket
import struct
import asyncio
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class RconClient:
    """RCON client for Minecraft server communication"""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 25575,
        password: str = "minecraft",
        timeout: float = 5.0,
    ):
        """
        Initialize RCON client

        Args:
            host: Minecraft server hostname/IP
            port: RCON port (default 25575)
            password: RCON password
            timeout: Connection timeout in seconds
        """
        self.host = host
        self.port = port
        self.password = password
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.request_id = 0
        self.authenticated = False

    async def connect(self) -> bool:
        """
        Connect to Minecraft server

        Returns:
            True if connection successful, False otherwise
        """
        try:
            loop = asyncio.get_event_loop()

            # Create socket connection
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)

            # Connect in thread pool to avoid blocking
            await loop.run_in_executor(
                None,
                self.socket.connect,
                (self.host, self.port)
            )

            logger.info(f"Connected to Minecraft server at {self.host}:{self.port}")

            # Authenticate
            return await self._authenticate()

        except Exception as e:
            logger.error(f"Failed to connect to Minecraft server: {e}")
            return False

    async def _authenticate(self) -> bool:
        """
        Authenticate with RCON server

        Returns:
            True if authentication successful
        """
        try:
            # Send login command, remembering the id we used: Source RCON
            # signals a REJECTED password by echoing request id -1, and signals
            # success by echoing the id we sent.
            await self._send_command(self.password, command_type=3)
            sent_id = self.request_id

            packet = await self._receive_packet()
            if packet is None:
                logger.error("RCON authentication failed: no response from server")
                return False

            rid, _rtype, _body = packet
            if rid == -1:
                # This is the whole point of the check. Before 2026-07-29 this
                # method treated ANY response as success, so connect() returned
                # True on a wrong password and every subsequent command silently
                # returned '' -- the same class of silent failure that made the
                # live bridge deliver zero rewards for months (see GAPS.md).
                logger.error("RCON authentication failed: server rejected the password")
                return False
            if rid != sent_id:
                logger.error(f"RCON authentication failed: id mismatch (sent {sent_id}, got {rid})")
                return False

            self.authenticated = True
            logger.info("RCON authentication successful")
            return True

        except Exception as e:
            logger.error(f"RCON authentication error: {e}")
            return False

    async def execute_command(self, command: str) -> Optional[str]:
        """
        Execute command on Minecraft server

        Args:
            command: Command to execute (e.g., "give @p diamond")

        Returns:
            Command response, or None if failed
        """
        if not self.authenticated:
            logger.error("Not authenticated with RCON server")
            return None

        try:
            await self._send_command(command, command_type=2)
            response = await self._receive_response()
            return response

        except Exception as e:
            logger.error(f"Failed to execute command: {e}")
            return None

    async def give_player_item(
        self,
        player_name: str,
        item: str,
        amount: int = 1,
    ) -> bool:
        """
        Give player an item

        Args:
            player_name: Player name or @p, @s, etc.
            item: Item ID (e.g., "diamond", "diamond_sword")
            amount: Number of items to give

        Returns:
            True if successful
        """
        command = f"give {player_name} {item} {amount}"
        response = await self.execute_command(command)
        return response is not None

    async def apply_effect(
        self,
        player_name: str,
        effect: str,
        duration: int = 30,
        amplifier: int = 0,
    ) -> bool:
        """
        Apply potion effect to player

        Args:
            player_name: Player name
            effect: Effect name (e.g., "speed", "strength")
            duration: Effect duration in seconds
            amplifier: Effect amplifier (0-255)

        Returns:
            True if successful
        """
        # Convert seconds to ticks (20 ticks = 1 second)
        ticks = duration * 20

        command = f"effect give {player_name} {effect} {ticks} {amplifier}"
        response = await self.execute_command(command)
        return response is not None

    async def broadcast_message(self, message: str) -> bool:
        """
        Broadcast message to all players

        Args:
            message: Message to broadcast

        Returns:
            True if successful
        """
        command = f"say {message}"
        response = await self.execute_command(command)
        return response is not None

    async def get_player_position(self, player_name: str) -> Optional[tuple]:
        """
        Get player position (requires datapacks)

        Args:
            player_name: Player name

        Returns:
            (x, y, z) coordinates or None if failed
        """
        command = f"data get entity {player_name} Pos"
        response = await self.execute_command(command)

        if response and "[" in response:
            try:
                # Parse coordinates from response
                # Response format: "X: 100.0, Y: 64.0, Z: 200.0"
                parts = response.split("[")[1].split("]")[0].split(",")
                coords = tuple(float(p.strip()) for p in parts)
                return coords
            except (ValueError, IndexError):
                return None

        return None

    async def teleport_player(
        self,
        player_name: str,
        x: float,
        y: float,
        z: float,
    ) -> bool:
        """
        Teleport player to coordinates

        Args:
            player_name: Player name
            x, y, z: Destination coordinates

        Returns:
            True if successful
        """
        command = f"tp {player_name} {x} {y} {z}"
        response = await self.execute_command(command)
        return response is not None

    async def _send_command(
        self,
        command: str,
        command_type: int = 2,
    ) -> bool:
        """
        Send RCON command packet

        Args:
            command: Command string
            command_type: 2=command, 3=login, 0=response

        Returns:
            True if sent successfully
        """
        if not self.socket:
            return False

        try:
            self.request_id += 1

            # Build RCON packet
            # Format: [Length (4 bytes)][RequestID (4 bytes)][Type (4 bytes)][Payload (variable)][Padding (2 bytes)]
            payload = command.encode("utf-8")
            packet_data = struct.pack("<i", self.request_id)
            packet_data += struct.pack("<i", command_type)
            packet_data += payload
            packet_data += b"\x00\x00"

            # Add length prefix
            packet_length = struct.pack("<i", len(packet_data))
            full_packet = packet_length + packet_data

            # Send packet
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.socket.sendall, full_packet)

            return True

        except Exception as e:
            logger.error(f"Failed to send RCON command: {e}")
            return False

    async def _recv_exactly(self, n: int) -> Optional[bytes]:
        """Read exactly n bytes, looping over short reads.

        A single socket.recv(n) may legally return fewer than n bytes; the
        original code assumed it would not, which silently truncated any
        response larger than one TCP segment (e.g. `list` on a busy server, or
        `data get`). Truncation is worse than an error here because the caller
        cannot tell a partial answer from a complete one.
        """
        loop = asyncio.get_event_loop()
        buf = b""
        while len(buf) < n:
            chunk = await loop.run_in_executor(None, self.socket.recv, n - len(buf))
            if not chunk:
                return None
            buf += chunk
        return buf

    async def _receive_packet(self) -> Optional[tuple]:
        """Receive one RCON packet as (request_id, type, body).

        Exposes the request id, which the caller needs: it is the only way to
        distinguish a rejected password (-1) from a successful auth.
        """
        if not self.socket:
            return None
        try:
            length_data = await self._recv_exactly(4)
            if not length_data:
                return None
            packet_length = struct.unpack("<i", length_data)[0]
            if packet_length < 10:
                logger.error(f"RCON packet too short to be valid: {packet_length} bytes")
                return None
            packet_data = await self._recv_exactly(packet_length)
            if packet_data is None:
                return None
            request_id = struct.unpack("<i", packet_data[0:4])[0]
            response_type = struct.unpack("<i", packet_data[4:8])[0]
            body = packet_data[8:-2].decode("utf-8", errors="ignore")
            return request_id, response_type, body
        except Exception as e:
            logger.error(f"Failed to receive RCON response: {e}")
            return None

    async def _receive_response(self) -> Optional[str]:
        """Body of the next packet, or None. Kept for the command call sites."""
        packet = await self._receive_packet()
        return None if packet is None else packet[2]

    async def disconnect(self) -> None:
        """Close RCON connection"""
        if self.socket:
            try:
                self.socket.close()
                logger.info("Disconnected from Minecraft server")
            except Exception as e:
                logger.error(f"Error closing RCON connection: {e}")
            finally:
                self.socket = None
                self.authenticated = False

    async def __aenter__(self):
        """Context manager entry"""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        await self.disconnect()
