package com.mutationsmod.mutations.world;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.neoforged.neoforge.event.level.ChunkEvent;

/**
 * A wall with corner towers and four gates around every new village. Villages are pieced together at random, so the wall
 * is worked out from where the village ended up. It's added once, when a chunk is first made, and never to land you've already explored.
 */
public final class VillageWalls {
    private VillageWalls() {}

    private record Todo(ServerLevel level, ChunkPos chunk) {}

    private record Style(Block wall, Block mix, Block cap, Block frame, Block planks) {
        static Style of(String village) {
            return switch (village) {
                case "village_desert" -> new Style(Blocks.SANDSTONE, Blocks.CUT_SANDSTONE, Blocks.SANDSTONE_WALL, Blocks.CHISELED_SANDSTONE, Blocks.SMOOTH_SANDSTONE);
                case "village_savanna" -> new Style(Blocks.DYED_TERRACOTTA.orange(), Blocks.TERRACOTTA, Blocks.ACACIA_FENCE, Blocks.ACACIA_LOG, Blocks.ACACIA_PLANKS);
                case "village_taiga" -> new Style(Blocks.MOSSY_COBBLESTONE, Blocks.COBBLESTONE, Blocks.MOSSY_COBBLESTONE_WALL, Blocks.SPRUCE_LOG, Blocks.SPRUCE_PLANKS);
                case "village_snowy" -> new Style(Blocks.STONE_BRICKS, Blocks.COBBLESTONE, Blocks.STONE_BRICK_WALL, Blocks.STRIPPED_SPRUCE_LOG, Blocks.SPRUCE_PLANKS);
                default -> new Style(Blocks.COBBLESTONE, Blocks.STONE_BRICKS, Blocks.COBBLESTONE_WALL, Blocks.OAK_LOG, Blocks.OAK_PLANKS);
            };
        }
    }

    private static final ConcurrentLinkedQueue<Todo> QUEUE = new ConcurrentLinkedQueue<>();

    public static void onChunkLoad(ChunkEvent.Load e) {
        if (e.isNewChunk() && e.getLevel() instanceof ServerLevel level && level.dimension() == net.minecraft.world.level.Level.OVERWORLD) QUEUE.add(new Todo(level, e.getChunk().getPos()));
    }

    public static void clear() { QUEUE.clear(); }

    public static void tick(ServerLevel level) {
        List<Todo> again = new ArrayList<>();
        for (int i = 0; i < 24; i++) {
            Todo t = QUEUE.poll();
            if (t == null) break;
            if (t.level != level) { again.add(t); continue; }
            LevelChunk c = level.getChunkSource().getChunkNow(t.chunk.x(), t.chunk.z());
            if (c != null) build(level, c);
        }
        QUEUE.addAll(again);
    }

    private static void build(ServerLevel level, LevelChunk chunk) {
        if (chunk.getAllReferences().isEmpty()) return;
        var registry = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        ChunkPos cp = chunk.getPos();
        for (StructureStart start : level.structureManager().startsForStructure(cp.x(), cp.z(), s -> { var k = registry.getKey(s); return k != null && k.getNamespace().equals("minecraft") && k.getPath().startsWith("village_"); })) {
            BoundingBox box = null;
            for (var piece : start.getPieces()) {
                if (box == null) box = new BoundingBox(piece.getBoundingBox().minX(), 0, piece.getBoundingBox().minZ(), piece.getBoundingBox().maxX(), 0, piece.getBoundingBox().maxZ());
                else box.encapsulate(new BoundingBox(piece.getBoundingBox().minX(), 0, piece.getBoundingBox().minZ(), piece.getBoundingBox().maxX(), 0, piece.getBoundingBox().maxZ()));
            }
            if (box != null) ring(level, chunk, start, Style.of(registry.getKey(start.getStructure()).getPath()), box.minX() - 5, box.minZ() - 5, box.maxX() + 5, box.maxZ() + 5);
        }
    }

    private static int ground(ServerLevel level, int x, int z) {
        return level.getChunkSource().getGenerator().getBaseHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG, level, level.getChunkSource().randomState());
    }

    /** Is this spot under water? Gates and towers don't stand in lakes. */
    private static boolean wet(ServerLevel level, int x, int z) {
        return level.getChunkSource().getGenerator().getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, level.getChunkSource().randomState()) < ground(level, x, z);
    }

    private static void ring(ServerLevel level, LevelChunk chunk, StructureStart start, Style s, int x0, int z0, int x1, int z1) {
        ChunkPos cp = chunk.getPos();
        if (cp.getMaxBlockX() < x0 - 3 || cp.getMinBlockX() > x1 + 3 || cp.getMaxBlockZ() < z0 - 3 || cp.getMinBlockZ() > z1 + 3) return;
        int gx = (x0 + x1) / 2, gz = (z0 + z1) / 2;
        for (int x = cp.getMinBlockX(); x <= cp.getMaxBlockX(); x++) for (int z = cp.getMinBlockZ(); z <= cp.getMaxBlockZ(); z++) {
            boolean ew = x == x0 || x == x1, ns = z == z0 || z == z1;
            int cx = Math.abs(x - x0) <= 2 ? x0 : Math.abs(x - x1) <= 2 ? x1 : Integer.MIN_VALUE, cz = Math.abs(z - z0) <= 2 ? z0 : Math.abs(z - z1) <= 2 ? z1 : Integer.MIN_VALUE;
            if (cx != Integer.MIN_VALUE && cz != Integer.MIN_VALUE && !wet(level, cx, cz)) { tower(level, s, x, z, cx, cz, (x0 + x1) / 2, (z0 + z1) / 2); continue; }
            boolean onX = ew && z > z0 && z < z1, onZ = ns && x > x0 && x < x1;
            // gate houses are three blocks deep
            boolean gateX = (Math.abs(x - x0) <= 1 || Math.abs(x - x1) <= 1) && Math.abs(z - gz) <= 4, gateZ = (Math.abs(z - z0) <= 1 || Math.abs(z - z1) <= 1) && Math.abs(x - gx) <= 4;
            if (gateX && wet(level, Math.abs(x - x0) <= 1 ? x0 : x1, gz)) gateX = false;
            if (gateZ && wet(level, gx, Math.abs(z - z0) <= 1 ? z0 : z1)) gateZ = false;
            if (gateX) { gate(level, s, x, z, Math.abs(x - x0) <= 1 ? x0 : x1, gz, z - gz, Math.min(Math.abs(x - x0), Math.abs(x - x1))); continue; }
            if (gateZ) { gate(level, s, x, z, gx, Math.abs(z - z0) <= 1 ? z0 : z1, x - gx, Math.min(Math.abs(z - z0), Math.abs(z - z1))); continue; }
            if (!onX && !onZ) continue;
            int y = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z);
            y = Math.min(y, ground(level, x, z));
            if (!level.getFluidState(new BlockPos(x, y, z)).isEmpty() || path(level, x, y - 1, z)) continue;
            int along = onX ? z - z0 : x - x0;
            boolean post = along % 8 == 0;
            for (int k = -1; k < 4; k++) put(level, x, y + k, z, post ? s.frame : pick(s, x, y + k, z));
            if (post) { put(level, x, y + 4, z, s.frame); put(level, x, y + 5, z, Blocks.LANTERN); }
            else if (along % 2 == 0) put(level, x, y + 4, z, s.cap);
        }
    }

    private static Block pick(Style s, int x, int y, int z) { return Clip.at(7, x, y, z).nextInt(5) < 3 ? s.wall : s.mix; }

    private static boolean path(ServerLevel level, int x, int y, int z) {
        for (int k = -1; k <= 1; k++) if (level.getBlockState(new BlockPos(x, y + k, z)).is(Blocks.DIRT_PATH)) return true;
        return false;
    }

    private static void put(ServerLevel level, int x, int y, int z, Block b) { put(level, x, y, z, b.defaultBlockState()); }

    /** Never writes over a village building. */
    private static void put(ServerLevel level, int x, int y, int z, BlockState b) {
        BlockPos p = new BlockPos(x, y, z);
        if (level.isOutsideBuildHeight(p)) return;
        level.setBlock(p, b, 2 | 16);
    }

    /** One column of a 5x5 corner tower. */
    private static void tower(ServerLevel level, Style s, int x, int z, int cx, int cz, int mx, int mz) {
        int y = ground(level, cx, cz), dx = x - cx, dz = z - cz, r = Math.max(Math.abs(dx), Math.abs(dz)), here = Math.min(ground(level, x, z), y);
        for (int k = here - 2; k < y; k++) put(level, x, k, z, s.wall);
        boolean corner = Math.abs(dx) == 2 && Math.abs(dz) == 2, wall = r == 2;
        int ix = mx > cx ? 1 : -1;                                                        // the side that faces the village
        for (int k = 0; k <= 13; k++) {
            Block b = Blocks.AIR;
            if (k < 8) b = corner ? s.frame : wall ? pick(s, x, y + k, z) : Blocks.AIR;
            else if (k == 8) b = s.planks;
            else if (k == 9) b = corner ? s.frame : wall ? s.cap : Blocks.AIR;
            else if (k <= 11) b = corner ? s.frame : Blocks.AIR;
            else if (k == 12) b = s.planks;
            else if (r <= 1) b = s.planks;
            if (dx == ix * 2 && dz == 0 && k < 2) b = Blocks.AIR;                          // doorway
            put(level, x, y + k, z, b);
        }
        if (dx == -ix && dz == 0) for (int k = 0; k <= 8; k++) put(level, x, y + k, z, Blocks.LADDER.defaultBlockState()
                .setValue(net.minecraft.world.level.block.LadderBlock.FACING, ix > 0 ? net.minecraft.core.Direction.EAST : net.minecraft.core.Direction.WEST));
        if (dx == 0 && dz == 0) put(level, x, y + 11, z, Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true));
    }

    /** One column of a gate: an open arch five wide between two stout posts. {@code a} runs across the opening. */
    private static void gate(ServerLevel level, Style s, int x, int z, int cx, int cz, int a, int depth) {
        int y = ground(level, cx, cz), here = ground(level, x, z), side = Math.abs(a);
        if (!level.getFluidState(new BlockPos(x, here - 1, z)).isEmpty()) { put(level, x, here - 1, z, s.planks); }
        for (int k = here - 2; k < y; k++) put(level, x, k, z, side >= 3 ? s.wall : Blocks.DIRT_PATH);
        if (side <= 2) put(level, x, y - 1, z, Blocks.DIRT_PATH);
        for (int k = 0; k <= 8; k++) {
            Block b = Blocks.AIR;
            if (side >= 3 && k < 6) b = side == 3 ? s.frame : pick(s, x, y + k, z);
            else if (k == 5) b = s.planks;
            else if (k == 6 && depth == 1) b = s.cap;
            else if (k == 6 && side == 4) b = s.cap;
            put(level, x, y + k, z, b);
        }
        for (int k = 9; k < 9 + Math.max(0, here - y); k++) put(level, x, y + k, z, Blocks.AIR);
        if (side == 1 && depth == 1) put(level, x, y + 4, z, Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true));
    }
}
