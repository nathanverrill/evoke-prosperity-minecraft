# Bedrock front door for the Basin server: Geyser Standalone plus the
# MCXboxBroadcast extension, as its own container beside the Fabric server
# (server/), not a mod inside it.
#
# Why separate: Bedrock 26.60 (2026-10-27) only connects over NetherNet and
# needs Geyser 2.12.1+, and Geyser 2.12 speaks Java 26.3. The server stays on
# 26.2 (yawp has no 26.3 build) and accepts 26.3 through ViaFabric. Bedrock
# identities still reach the server through Floodgate, which runs there; this
# container holds the same key.pem.
#
# Ports (host network on the server host): TCP 19132 for NetherNet signaling, UDP 19132
# for the game. Upgrading is a deliberate diff: bump both pins together and
# check the extension's "for Bedrock x.y" line in the log.
FROM eclipse-temurin:25-jre

ARG GEYSER_URL=https://download.geysermc.org/v2/projects/geyser/versions/2.12.1/builds/1284/downloads/standalone
ARG GEYSER_SHA256=4cfa8be3eb08d0e5c1991c93e5a950dcb8c90a369709ec77e3289104bf4ff25b
ARG MCXBOX_BROADCAST_URL=https://github.com/MCXboxBroadcast/Broadcaster/releases/download/162/MCXboxBroadcastExtension.jar

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /geyser/extensions \
    && curl -fsSL -o /geyser/Geyser-Standalone.jar "${GEYSER_URL}" \
    && echo "${GEYSER_SHA256}  /geyser/Geyser-Standalone.jar" | sha256sum -c - \
    && curl -fsSL -o /geyser/extensions/MCXboxBroadcastExtension.jar "${MCXBOX_BROADCAST_URL}" \
    && test -s /geyser/extensions/MCXboxBroadcastExtension.jar \
    && groupadd -r geyser && useradd -r -g geyser -m geyser \
    && mkdir -p /geyser-data && chown -R geyser:geyser /geyser /geyser-data

COPY entrypoint.sh /geyser/entrypoint.sh
RUN chmod +x /geyser/entrypoint.sh

# config.yml, key.pem, nethernet/identity.pem (players' trust in this server)
# and the extension's Xbox sign-in (extensions/mcxboxbroadcast/cache.json)
# all live here and must survive image rebuilds.
VOLUME ["/geyser-data"]
EXPOSE 19132/tcp 19132/udp
USER geyser
ENTRYPOINT ["/geyser/entrypoint.sh"]
