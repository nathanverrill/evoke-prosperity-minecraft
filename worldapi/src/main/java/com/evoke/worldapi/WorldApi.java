package com.evoke.worldapi;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.block.state.BlockState;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;

/**
 * A small signed HTTP API on the server, so tools (and an MCP server) can
 * read and change the world without RCON.
 *
 * Inert unless WORLDAPI_KEY is set. Listens on WORLDAPI_BIND:WORLDAPI_PORT
 * (default 127.0.0.1:8765). Every request is signed: headers
 * X-Worldapi-Time (unix seconds), X-Worldapi-Nonce (16-64 random hex chars)
 * and X-Worldapi-Signature, the hex HMAC-SHA256 with the key of
 * "time\nnonce\nMETHOD\npath\nbody". Requests more than 60 s off, or a nonce
 * already seen, are refused, so a captured request cannot be replayed and
 * the key never crosses the wire.
 *
 * Every world operation runs on the server thread (server.submit), so it is
 * safe while players are on and still works while the server is paused for
 * being empty. Chunks a request touches are loaded for it; nothing needs to
 * be force-loaded first.
 *
 * Endpoints (JSON in, JSON out):
 *   GET  /v1/status                players, dimensions, tick, version
 *   POST /v1/blocks                read a box: {dim, from:[x,y,z], to:[x,y,z]}
 *   POST /v1/set                   write: {dim, cells:[[x,y,z,"state"],...],
 *                                  fills:[{from,to,state}], label, updates}
 *   POST /v1/undo                  {journal}: put back what a /v1/set replaced
 *   GET  /v1/journals              recent journals, newest first
 *   POST /v1/place                 {id, pos:[x,y,z], rotation, mirror}: journaled
 *   POST /v1/run                   {command, load:{from,to}}: allow-listed commands;
 *                                  load names the chunks it needs
 *
 * Writes never replace a block entity (chest, sign, barrel ...) unless the
 * request says allow_block_entities, because its contents are not journaled.
 */
public class WorldApi implements ModInitializer {
    public static final Logger LOG = LoggerFactory.getLogger("evoke-worldapi");

    private static final int MAX_READ = 262_144;      // cells per read (64^3)
    private static final int MAX_WRITE = 1_000_000;   // cells per write
    private static final long SKEW_S = 60;
    private static final List<String> DEFAULT_ALLOW = List.of(
            "function ", "place template ", "list", "save-all", "tp ", "data get ",
            "forceload query", "time query", "gamerule ", "execute if ", "yawp ");

    private final Gson gson = new Gson();
    private final Map<String, Long> seen = new ConcurrentHashMap<>();
    private volatile MinecraftServer server;
    private HttpServer http;
    private byte[] key;
    private List<String> allow;
    private Path journalDir;

    @Override
    public void onInitialize() {
        String k = System.getenv("WORLDAPI_KEY");
        if (k == null || k.isBlank()) {
            LOG.info("evoke-worldapi: WORLDAPI_KEY unset, staying off");
            return;
        }
        if (k.length() < 32) {
            LOG.error("evoke-worldapi: WORLDAPI_KEY shorter than 32 characters, staying off");
            return;
        }
        key = k.getBytes(StandardCharsets.UTF_8);
        String a = System.getenv("WORLDAPI_COMMANDS");
        allow = (a == null || a.isBlank()) ? DEFAULT_ALLOW
                : Arrays.stream(a.split(",")).map(s -> s.replace("\\s", " ")).filter(s -> !s.isEmpty()).toList();
        ServerLifecycleEvents.SERVER_STARTED.register(this::start);
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> {
            if (http != null) http.stop(0);
        });
    }

    private void start(MinecraftServer s) {
        server = s;
        String bind = env("WORLDAPI_BIND", "127.0.0.1");
        int port = Integer.parseInt(env("WORLDAPI_PORT", "8765"));
        journalDir = s.getServerDirectory().resolve("worldapi-journal");
        try {
            Files.createDirectories(journalDir);
            http = HttpServer.create(new InetSocketAddress(bind, port), 16);
        } catch (IOException e) {
            LOG.error("evoke-worldapi: cannot listen on {}:{}", bind, port, e);
            return;
        }
        http.setExecutor(Executors.newFixedThreadPool(2, r -> {
            Thread t = new Thread(r, "evoke-worldapi");
            t.setDaemon(true);
            return t;
        }));
        http.createContext("/v1/", this::handle);
        http.start();
        LOG.info("evoke-worldapi: listening on {}:{}, {} command prefixes allowed", bind, port, allow.size());
    }

    // ---- request plumbing -------------------------------------------------

    private void handle(HttpExchange ex) throws IOException {
        int code = 200;
        JsonObject out;
        try {
            byte[] body = readAll(ex.getRequestBody());
            String path = ex.getRequestURI().getPath();
            String method = ex.getRequestMethod();
            if (!authorised(ex, method, path, body)) {
                code = 401;
                out = error("bad or missing signature");
            } else {
                JsonObject in = body.length == 0 ? new JsonObject()
                        : JsonParser.parseString(new String(body, StandardCharsets.UTF_8)).getAsJsonObject();
                out = switch (method + " " + path) {
                    case "GET /v1/status" -> onServer(this::status);
                    case "POST /v1/blocks" -> onServer(() -> blocks(in));
                    case "POST /v1/set" -> onServer(() -> set(in));
                    case "POST /v1/undo" -> onServer(() -> undo(in));
                    case "GET /v1/journals" -> journals();
                    case "POST /v1/place" -> onServer(() -> place(in));
                    case "POST /v1/run" -> onServer(() -> run(in));
                    default -> null;
                };
                if (out == null) {
                    code = 404;
                    out = error("no such endpoint: " + method + " " + path);
                }
            }
        } catch (ApiError e) {
            code = 400;
            out = error(e.getMessage());
        } catch (Exception e) {
            LOG.warn("evoke-worldapi: request failed", e);
            code = 500;
            Throwable c = e.getCause() != null ? e.getCause() : e;
            out = error(c.getClass().getSimpleName() + ": " + c.getMessage());
        }
        byte[] resp = gson.toJson(out).getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(code, resp.length);
        try (OutputStream os = ex.getResponseBody()) {
            os.write(resp);
        }
    }

    private boolean authorised(HttpExchange ex, String method, String path, byte[] body) throws Exception {
        String t = ex.getRequestHeaders().getFirst("X-Worldapi-Time");
        String nonce = ex.getRequestHeaders().getFirst("X-Worldapi-Nonce");
        String sig = ex.getRequestHeaders().getFirst("X-Worldapi-Signature");
        if (t == null || sig == null || nonce == null || !nonce.matches("[0-9a-f]{16,64}")) return false;
        long now = System.currentTimeMillis() / 1000, ts;
        try {
            ts = Long.parseLong(t);
        } catch (NumberFormatException e) {
            return false;
        }
        if (Math.abs(now - ts) > SKEW_S) return false;
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(key, "HmacSHA256"));
        mac.update((t + "\n" + nonce + "\n" + method + "\n" + path + "\n").getBytes(StandardCharsets.UTF_8));
        byte[] want = mac.doFinal(body);
        byte[] got = hex(sig);
        if (got == null || !MessageDigest.isEqual(want, got)) return false;
        seen.entrySet().removeIf(e -> e.getValue() < now - 2 * SKEW_S);
        return seen.putIfAbsent(nonce, ts) == null;  // a replayed nonce is refused
    }

    private JsonObject onServer(java.util.function.Supplier<JsonObject> job) throws Exception {
        CompletableFuture<JsonObject> f = server.submit(job::get);
        return f.get(120, TimeUnit.SECONDS);
    }

    // ---- endpoints --------------------------------------------------------

    private JsonObject status() {
        JsonObject o = new JsonObject();
        o.addProperty("version", server.getServerVersion());
        o.addProperty("tick", server.getTickCount());
        o.addProperty("player_count", server.getPlayerCount());
        JsonArray ps = new JsonArray();
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            JsonObject j = new JsonObject();
            j.addProperty("name", p.getName().getString());
            j.addProperty("dim", dimId(p.level()));
            j.add("pos", arr(p.getX(), p.getY(), p.getZ()));
            j.addProperty("gamemode", p.gameMode().getName());
            ps.add(j);
        }
        o.add("players", ps);
        JsonArray ds = new JsonArray();
        for (ServerLevel l : server.getAllLevels()) ds.add(dimId(l));
        o.add("dims", ds);
        return o;
    }

    private JsonObject blocks(JsonObject in) {
        ServerLevel level = level(in);
        int[] a = vec(in, "from"), b = vec(in, "to");
        int x0 = Math.min(a[0], b[0]), y0 = Math.min(a[1], b[1]), z0 = Math.min(a[2], b[2]);
        int x1 = Math.max(a[0], b[0]), y1 = Math.max(a[1], b[1]), z1 = Math.max(a[2], b[2]);
        long n = (long) (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1);
        if (n > MAX_READ) throw new ApiError("box has " + n + " cells, more than " + MAX_READ);
        Map<String, Integer> palette = new LinkedHashMap<>();
        JsonArray idx = new JsonArray();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        // order: y, then z, then x (x fastest)
        for (int y = y0; y <= y1; y++)
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++) {
                    String s = BlockStateParser.serialize(level.getBlockState(p.set(x, y, z)));
                    idx.add(palette.computeIfAbsent(s, k -> palette.size()));
                }
        JsonObject o = new JsonObject();
        o.add("from", arr(x0, y0, z0));
        o.add("to", arr(x1, y1, z1));
        o.addProperty("order", "y,z,x (x fastest)");
        JsonArray pal = new JsonArray();
        palette.keySet().forEach(pal::add);
        o.add("palette", pal);
        o.add("cells", idx);
        return o;
    }

    private JsonObject set(JsonObject in) {
        ServerLevel level = level(in);
        HolderLookup<Block> blocks = server.registryAccess().lookupOrThrow(Registries.BLOCK);
        boolean allowBe = in.has("allow_block_entities") && in.get("allow_block_entities").getAsBoolean();
        boolean updates = in.has("updates") && in.get("updates").getAsBoolean();
        boolean dry = in.has("dry_run") && in.get("dry_run").getAsBoolean();
        int flags = updates ? Block.UPDATE_ALL : (Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS);

        // collect the writes in order (later writes to a cell win), parsing each state once
        Map<String, BlockState> parsed = new LinkedHashMap<>();
        Map<Long, BlockState> want = new LinkedHashMap<>();
        if (in.has("fills")) for (JsonElement e : in.getAsJsonArray("fills")) {
            JsonObject f = e.getAsJsonObject();
            int[] a = vec(f, "from"), b = vec(f, "to");
            BlockState st = parse(blocks, parsed, f.get("state").getAsString());
            for (int y = Math.min(a[1], b[1]); y <= Math.max(a[1], b[1]); y++)
                for (int z = Math.min(a[2], b[2]); z <= Math.max(a[2], b[2]); z++)
                    for (int x = Math.min(a[0], b[0]); x <= Math.max(a[0], b[0]); x++) {
                        want.put(BlockPos.asLong(x, y, z), st);
                        if (want.size() > MAX_WRITE) throw new ApiError("more than " + MAX_WRITE + " cells");
                    }
        }
        if (in.has("cells")) for (JsonElement e : in.getAsJsonArray("cells")) {
            JsonArray c = e.getAsJsonArray();
            want.put(BlockPos.asLong(c.get(0).getAsInt(), c.get(1).getAsInt(), c.get(2).getAsInt()),
                    parse(blocks, parsed, c.get(3).getAsString()));
            if (want.size() > MAX_WRITE) throw new ApiError("more than " + MAX_WRITE + " cells");
        }

        // check before writing anything: build height, block entities
        List<String> refused = new ArrayList<>();
        for (long l : want.keySet()) {
            BlockPos p = BlockPos.of(l);
            if (level.isOutsideBuildHeight(p)) refused.add(xyz(p) + " outside build height");
            else if (!allowBe && level.getBlockEntity(p) != null)
                refused.add(xyz(p) + " holds a block entity (" + BlockStateParser.serialize(level.getBlockState(p)) + ")");
            if (refused.size() >= 20) break;
        }
        if (!refused.isEmpty()) {
            JsonObject o = error("refused, nothing written");
            JsonArray r = new JsonArray();
            refused.forEach(r::add);
            o.add("refused", r);
            return o;
        }

        // write, journaling what each changed cell held before
        List<long[]> changedPos = new ArrayList<>();
        List<String> before = new ArrayList<>();
        int unchanged = 0;
        for (Map.Entry<Long, BlockState> w : want.entrySet()) {
            BlockPos p = BlockPos.of(w.getKey());
            BlockState old = level.getBlockState(p);
            if (old == w.getValue()) {
                unchanged++;
                continue;
            }
            changedPos.add(new long[]{w.getKey()});
            before.add(BlockStateParser.serialize(old));
            if (!dry) level.setBlock(p, w.getValue(), flags);
        }
        JsonObject o = new JsonObject();
        o.addProperty("changed", changedPos.size());
        o.addProperty("unchanged", unchanged);
        o.addProperty("dry_run", dry);
        if (!dry && !changedPos.isEmpty()) {
            String id = writeJournal(in, level, changedPos, before);
            o.addProperty("journal", id);
        }
        return o;
    }

    private JsonObject undo(JsonObject in) {
        String id = in.get("journal").getAsString();
        if (!id.matches("[0-9a-zA-Z-]+")) throw new ApiError("bad journal id");
        Path f = journalDir.resolve(id + ".json.gz");
        if (!Files.exists(f)) throw new ApiError("no journal " + id);
        JsonObject j;
        try (InputStream is = new GZIPInputStream(Files.newInputStream(f))) {
            j = JsonParser.parseString(new String(is.readAllBytes(), StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new ApiError("cannot read journal " + id + ": " + e.getMessage());
        }
        if (j.has("undone")) throw new ApiError("journal " + id + " was already undone");
        JsonObject req = new JsonObject();
        req.addProperty("dim", j.get("dim").getAsString());
        req.addProperty("label", "undo " + id);
        req.add("cells", j.get("cells"));
        if (j.has("allow_block_entities")) req.add("allow_block_entities", j.get("allow_block_entities"));
        JsonObject o = set(req);
        if (!o.has("error")) {
            j.addProperty("undone", System.currentTimeMillis() / 1000);
            gzipWrite(f, gson.toJson(j));
        }
        o.addProperty("undid", id);
        return o;
    }

    private JsonObject journals() {
        JsonObject o = new JsonObject();
        JsonArray a = new JsonArray();
        try (var s = Files.list(journalDir)) {
            s.filter(p -> p.toString().endsWith(".json.gz"))
                    .sorted((p, q) -> q.getFileName().toString().compareTo(p.getFileName().toString()))
                    .limit(50)
                    .forEach(p -> {
                        try (InputStream is = new GZIPInputStream(Files.newInputStream(p))) {
                            JsonObject j = JsonParser.parseString(new String(is.readAllBytes(), StandardCharsets.UTF_8)).getAsJsonObject();
                            JsonObject r = new JsonObject();
                            for (String k : List.of("id", "time", "label", "dim", "count", "undone"))
                                if (j.has(k)) r.add(k, j.get(k));
                            a.add(r);
                        } catch (IOException ignored) {
                        }
                    });
        } catch (IOException e) {
            throw new ApiError("cannot list journals: " + e.getMessage());
        }
        o.add("journals", a);
        return o;
    }

    private JsonObject place(JsonObject in) {
        String id = in.get("id").getAsString();
        if (!id.matches("[a-z0-9_.-]+:[a-z0-9_./-]+")) throw new ApiError("bad structure id");
        int[] p = vec(in, "pos");
        String rot = in.has("rotation") ? in.get("rotation").getAsString() : "none";
        String mir = in.has("mirror") ? in.get("mirror").getAsString() : "none";
        if (!Set.of("none", "clockwise_90", "counterclockwise_90", "180").contains(rot)) throw new ApiError("bad rotation");
        if (!Set.of("none", "left_right", "front_back").contains(mir)) throw new ApiError("bad mirror");
        boolean allowBe = in.has("allow_block_entities") && in.get("allow_block_entities").getAsBoolean();
        ServerLevel level = level(in);
        StructureTemplate t = server.getStructureManager().get(Identifier.parse(id))
                .orElseThrow(() -> new ApiError("no structure " + id));
        StructurePlaceSettings settings = new StructurePlaceSettings()
                .setRotation(switch (rot) {
                    case "clockwise_90" -> Rotation.CLOCKWISE_90;
                    case "counterclockwise_90" -> Rotation.COUNTERCLOCKWISE_90;
                    case "180" -> Rotation.CLOCKWISE_180;
                    default -> Rotation.NONE;
                })
                .setMirror(switch (mir) {
                    case "left_right" -> Mirror.LEFT_RIGHT;
                    case "front_back" -> Mirror.FRONT_BACK;
                    default -> Mirror.NONE;
                });
        BlockPos at = new BlockPos(p[0], p[1], p[2]);
        BoundingBox box = t.getBoundingBox(settings, at);
        loadChunks(level, box.minX(), box.minZ(), box.maxX(), box.maxZ());

        // what the footprint holds now: refuse over block entities, journal it for undo
        List<long[]> cells = new ArrayList<>();
        List<String> before = new ArrayList<>();
        List<BlockState> beforeState = new ArrayList<>();
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int y = box.minY(); y <= box.maxY(); y++)
            for (int z = box.minZ(); z <= box.maxZ(); z++)
                for (int x = box.minX(); x <= box.maxX(); x++) {
                    q.set(x, y, z);
                    if (!allowBe && level.getBlockEntity(q) != null)
                        throw new ApiError("refused, nothing placed: " + xyz(q) + " holds a block entity");
                    cells.add(new long[]{q.asLong()});
                    BlockState st = level.getBlockState(q);
                    beforeState.add(st);
                    before.add(BlockStateParser.serialize(st));
                }
        boolean placed = t.placeInWorld(level, at, at, settings, level.getRandom(), Block.UPDATE_CLIENTS);
        if (!placed) throw new ApiError("the structure could not be placed");

        List<long[]> changed = new ArrayList<>();
        List<String> was = new ArrayList<>();
        for (int i = 0; i < cells.size(); i++)
            if (level.getBlockState(BlockPos.of(cells.get(i)[0])) != beforeState.get(i)) {
                changed.add(cells.get(i));
                was.add(before.get(i));
            }
        JsonObject o = new JsonObject();
        o.addProperty("structure", id);
        o.add("from", arr(box.minX(), box.minY(), box.minZ()));
        o.add("to", arr(box.maxX(), box.maxY(), box.maxZ()));
        o.addProperty("changed", changed.size());
        if (!changed.isEmpty()) {
            JsonObject j = new JsonObject();
            j.addProperty("label", in.has("label") ? in.get("label").getAsString() : "place " + id);
            j.addProperty("allow_block_entities", true);   // undo must clear what the template placed
            o.addProperty("journal", writeJournal(j, level, changed, was));
        }
        return o;
    }

    private JsonObject run(JsonObject in) {
        String c = in.get("command").getAsString().strip();
        if (c.startsWith("/")) c = c.substring(1);
        final String cmd = c;
        if (allow.stream().noneMatch(cmd::startsWith))
            throw new ApiError("command not allowed; allowed prefixes: " + allow);
        if (in.has("load")) {        // {"load": {"from": [x,y,z], "to": [x,y,z]}}: chunks the command needs
            JsonObject b = in.getAsJsonObject("load");
            int[] a = vec(b, "from"), z = vec(b, "to");
            loadChunks(level(in), a[0], a[2], z[0], z[2]);
        }
        return command(cmd);
    }

    /** Load (synchronously, for this task) every chunk under an x/z box, at most 4,096 chunks. */
    private static void loadChunks(ServerLevel level, int x0, int z0, int x1, int z1) {
        int cx0 = Math.min(x0, x1) >> 4, cx1 = Math.max(x0, x1) >> 4;
        int cz0 = Math.min(z0, z1) >> 4, cz1 = Math.max(z0, z1) >> 4;
        if ((long) (cx1 - cx0 + 1) * (cz1 - cz0 + 1) > 4096) throw new ApiError("more than 4,096 chunks to load");
        for (int cx = cx0; cx <= cx1; cx++)
            for (int cz = cz0; cz <= cz1; cz++)
                level.getChunk(cx, cz);
    }

    private JsonObject command(String cmd) {
        List<String> lines = new ArrayList<>();
        var source = new net.minecraft.commands.CommandSource() {
            public void sendSystemMessage(net.minecraft.network.chat.Component c) { lines.add(c.getString()); }
            public boolean acceptsSuccess() { return true; }
            public boolean acceptsFailure() { return true; }
            public boolean shouldInformAdmins() { return false; }
        };
        var stack = server.createCommandSourceStack().withSource(source);
        server.getCommands().performPrefixedCommand(stack, cmd);
        JsonObject o = new JsonObject();
        o.addProperty("command", cmd);
        JsonArray a = new JsonArray();
        lines.forEach(a::add);
        o.add("output", a);
        return o;
    }

    // ---- helpers ----------------------------------------------------------

    private String writeJournal(JsonObject in, ServerLevel level, List<long[]> pos, List<String> before) {
        long t = System.currentTimeMillis() / 1000;
        String id = t + "-" + UUID.randomUUID().toString().substring(0, 8);
        JsonObject j = new JsonObject();
        j.addProperty("id", id);
        j.addProperty("time", t);
        j.addProperty("label", in.has("label") ? in.get("label").getAsString() : "");
        j.addProperty("dim", dimId(level));
        j.addProperty("count", pos.size());
        if (in.has("allow_block_entities")) j.add("allow_block_entities", in.get("allow_block_entities"));
        JsonArray cells = new JsonArray();
        for (int i = 0; i < pos.size(); i++) {
            BlockPos p = BlockPos.of(pos.get(i)[0]);
            JsonArray c = arr(p.getX(), p.getY(), p.getZ());
            c.add(before.get(i));
            cells.add(c);
        }
        j.add("cells", cells);
        gzipWrite(journalDir.resolve(id + ".json.gz"), gson.toJson(j));
        return id;
    }

    private void gzipWrite(Path f, String s) {
        try (OutputStream os = new GZIPOutputStream(Files.newOutputStream(f))) {
            os.write(s.getBytes(StandardCharsets.UTF_8));
        } catch (IOException e) {
            throw new ApiError("cannot write journal: " + e.getMessage());
        }
    }

    private BlockState parse(HolderLookup<Block> blocks, Map<String, BlockState> cache, String s) {
        BlockState st = cache.get(s);
        if (st != null) return st;
        try {
            st = BlockStateParser.parseForBlock(blocks, s, false).blockState();
        } catch (Exception e) {
            throw new ApiError("bad block state '" + s + "': " + e.getMessage());
        }
        cache.put(s, st);
        return st;
    }

    private ServerLevel level(JsonObject in) {
        String want = in.has("dim") ? in.get("dim").getAsString() : "minecraft:overworld";
        for (ServerLevel l : server.getAllLevels()) if (dimId(l).equals(want)) return l;
        throw new ApiError("no dimension " + want);
    }

    private static String dimId(net.minecraft.world.level.Level l) {
        String s = l.dimension().toString();          // ResourceKey[minecraft:dimension / minecraft:overworld]
        int i = s.lastIndexOf(" / ");
        return i < 0 ? s : s.substring(i + 3, s.length() - 1);
    }

    private static int[] vec(JsonObject o, String k) {
        if (!o.has(k)) throw new ApiError("missing " + k);
        JsonArray a = o.getAsJsonArray(k);
        if (a.size() != 3) throw new ApiError(k + " must be [x,y,z]");
        return new int[]{a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
    }

    private static JsonArray arr(double... v) {
        JsonArray a = new JsonArray();
        for (double d : v) a.add(d);
        return a;
    }

    private static JsonArray arr(int... v) {
        JsonArray a = new JsonArray();
        for (int d : v) a.add(d);
        return a;
    }

    private static String xyz(BlockPos p) {
        return p.getX() + " " + p.getY() + " " + p.getZ();
    }

    private static JsonObject error(String m) {
        JsonObject o = new JsonObject();
        o.addProperty("error", m);
        return o;
    }

    private static String env(String k, String d) {
        String v = System.getenv(k);
        return v == null || v.isBlank() ? d : v;
    }

    private static byte[] readAll(InputStream is) throws IOException {
        byte[] b = is.readNBytes(64 * 1024 * 1024 + 1);
        if (b.length > 64 * 1024 * 1024) throw new ApiError("body over 64 MB");
        return b;
    }

    private static byte[] hex(String s) {
        if (s.length() % 2 != 0) return null;
        byte[] b = new byte[s.length() / 2];
        try {
            for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(s.substring(2 * i, 2 * i + 2), 16);
        } catch (NumberFormatException e) {
            return null;
        }
        return b;
    }

    static class ApiError extends RuntimeException {
        ApiError(String m) {
            super(m);
        }
    }
}
