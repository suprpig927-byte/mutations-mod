package com.mutationsmod.mutations.world;

import com.mutationsmod.mutations.MutationsMod;
import com.mutationsmod.mutations.block.SpecimenChamberBlock;
import com.mutationsmod.mutations.entity.HavenMutant;
import com.mutationsmod.mutations.entity.PrisonBoss;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.registry.ModContent;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.GZIPInputStream;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/**
 * A hand-built structure stored as blocks plus markers (loot, people, bosses...). Files live in
 * data/mutations/blueprint/*.mbp and are made by tools/models/bp_*.py. Every write goes through {@link Clip},
 * so a blueprint can be placed one chunk at a time during world gen.
 * Blocks starting with @ are decided when it's placed: a lab's theme, or the ground that was already there.
 */
public final class Blueprint {
    public record Marker(int x, int y, int z, String kind, String arg) {}

    private static final Map<String, Blueprint> CACHE = new ConcurrentHashMap<>();

    public final int minX, minY, minZ, sizeX, sizeY, sizeZ;
    public final List<String> palette;
    public final List<Marker> markers;
    private final short[] cells;            // 0 = leave alone, else palette index + 1; ordered y, z, x
    private final BlockState[] states;      // null for @ entries

    private Blueprint(DataInputStream in) throws IOException {
        if (in.readInt() != 0x4D425031) throw new IOException("not a blueprint");
        minX = in.readInt(); minY = in.readInt(); minZ = in.readInt();
        sizeX = in.readInt(); sizeY = in.readInt(); sizeZ = in.readInt();
        int n = in.readInt();
        palette = new ArrayList<>(n);
        for (int i = 0; i < n; i++) palette.add(in.readUTF());
        cells = new short[sizeX * sizeY * sizeZ];
        for (int i = 0; i < cells.length; ) {
            short v = in.readShort();
            int run = in.readInt();
            java.util.Arrays.fill(cells, i, i + run, v);
            i += run;
        }
        int m = in.readInt();
        markers = new ArrayList<>(m);
        for (int i = 0; i < m; i++) {
            int x = in.readInt(), y = in.readInt(), z = in.readInt();
            String[] k = in.readUTF().split("\\|", 2);
            markers.add(new Marker(x, y, z, k[0], k.length > 1 ? k[1] : ""));
        }
        states = new BlockState[n];
        for (int i = 0; i < n; i++) {
            String s = palette.get(i);
            if (s.startsWith("@")) continue;
            try {
                states[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, s, false).blockState();
            } catch (Exception e) {
                throw new IOException("bad block in blueprint: " + s, e);
            }
        }
    }

    public static Blueprint get(String name) {
        return CACHE.computeIfAbsent(name, k -> {
            try (InputStream raw = Blueprint.class.getResourceAsStream("/data/mutations/blueprint/" + k + ".mbp")) {
                if (raw == null) throw new IOException("missing blueprint " + k);
                return new Blueprint(new DataInputStream(new java.io.BufferedInputStream(new GZIPInputStream(raw))));
            } catch (IOException e) {
                throw new IllegalStateException("Couldn't load blueprint " + k, e);
            }
        });
    }

    private int cell(int x, int y, int z) {
        int i = x - minX, j = y - minY, k = z - minZ;
        if (i < 0 || j < 0 || k < 0 || i >= sizeX || j >= sizeY || k >= sizeZ) return 0;
        return cells[(j * sizeZ + k) * sizeX + i];
    }

    // Rotations are 0-3 quarter turns clockwise about the origin.
    public static int rotX(int x, int z, int rot) { return switch (rot & 3) { case 1 -> -z; case 2 -> -x; case 3 -> z; default -> x; }; }
    public static int rotZ(int x, int z, int rot) { return switch (rot & 3) { case 1 -> x; case 2 -> -z; case 3 -> -x; default -> z; }; }

    public BoundingBox box(BlockPos o, int rot) { return box(o, rot, minY, minY + sizeY - 1); }

    /** The world box of this blueprint, cut to the given heights. */
    public BoundingBox box(BlockPos o, int rot, int y0, int y1) {
        int ax = rotX(minX, minZ, rot), az = rotZ(minX, minZ, rot);
        int bx = rotX(minX + sizeX - 1, minZ + sizeZ - 1, rot), bz = rotZ(minX + sizeX - 1, minZ + sizeZ - 1, rot);
        return new BoundingBox(o.getX() + Math.min(ax, bx), o.getY() + y0, o.getZ() + Math.min(az, bz),
                o.getX() + Math.max(ax, bx), o.getY() + y1, o.getZ() + Math.max(az, bz));
    }

    /** The part of this blueprint that sits on the ground (its columns with something at ground level). */
    public BoundingBox groundBox(BlockPos o, int rot) {
        int x0 = 9999, x1 = -9999, z0 = 9999, z1 = -9999;
        for (int x = minX; x < minX + sizeX; x++) for (int z = minZ; z < minZ + sizeZ; z++) {
            if (cell(x, 0, z) == 0) continue;
            int a = rotX(x, z, rot), b = rotZ(x, z, rot);
            x0 = Math.min(x0, a); x1 = Math.max(x1, a); z0 = Math.min(z0, b); z1 = Math.max(z1, b);
        }
        return new BoundingBox(o.getX() + x0, o.getY(), o.getZ() + z0, o.getX() + x1, o.getY() + minY + sizeY - 1, o.getZ() + z1);
    }

    // ------------------------------------------------------------------ placing

    /** Builds it with its ground level at {@code o}. {@code theme} is the mutation a lab (or keeper) belongs to. */
    public void place(WorldGenLevel level, BlockPos o, int rot, Mutation theme, long seed) {
        Rotation turn = Rotation.values()[rot & 3];
        LabTheme t = LabTheme.of(theme);
        BlockState[] turned = new BlockState[states.length];
        boolean[] ground = new boolean[states.length], soil = new boolean[states.length];
        for (int i = 0; i < states.length; i++) {
            String s = palette.get(i);
            BlockState b = states[i];
            if (b == null) {
                switch (s) {
                    case "@ground" -> ground[i] = true;
                    case "@soil" -> soil[i] = true;
                    case "@accent" -> b = t.accent().defaultBlockState();
                    case "@floor" -> b = t.floor().defaultBlockState();
                    case "@fill" -> b = t.tankFill().defaultBlockState();
                    case "@clutter" -> b = t.clutter().defaultBlockState();
                    case "@glass" -> b = t.glass().defaultBlockState();
                    case "@light" -> b = t.lightState();
                    case "@glow" -> b = t.lightState().isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO)
                            ? t.lightState() : ModContent.WHITE_GLOW_PANEL.get().defaultBlockState();
                    default -> throw new IllegalStateException("unknown blueprint block " + s);
                }
            }
            if (b != null) {
                b = b.rotate(turn);
                if (b.hasProperty(SpecimenChamberBlock.VARIANT)) b = b.setValue(SpecimenChamberBlock.VARIANT, theme.ordinal() + 1);
            }
            turned[i] = b;
        }
        BoundingBox all = box(o, rot);
        int inv = (4 - rot) & 3;
        for (int wx = all.minX(); wx <= all.maxX(); wx++) for (int wz = all.minZ(); wz <= all.maxZ(); wz++) {
            if (!Clip.insideXZ(wx, wz)) continue;
            int x = rotX(wx - o.getX(), wz - o.getZ(), inv), z = rotZ(wx - o.getX(), wz - o.getZ(), inv);
            BlockState top = cell(x, 0, z) == 0 ? null : groundAt(level, wx, o.getY(), wz);
            for (int y = minY; y < minY + sizeY; y++) {
                int c = cell(x, y, z);
                if (c == 0) continue;
                BlockPos p = new BlockPos(wx, o.getY() + y, wz);
                if (ground[c - 1]) set(level, p, top == null ? Blocks.GRASS_BLOCK.defaultBlockState() : top);
                else if (soil[c - 1]) { if (!firm(level.getBlockState(p))) set(level, p, Blocks.DIRT.defaultBlockState()); }
                else set(level, p, turned[c - 1]);
            }
            if (top != null) {                                 // stand on something: fill the gap under the building
                int y = 0;
                while (cell(x, y - 1, z) != 0) y--;
                for (int k = 1; k <= 16 && cell(x, y - k, z) == 0; k++) {
                    BlockPos p = new BlockPos(wx, o.getY() + y - k, wz);
                    if (level.isOutsideBuildHeight(p) || firm(level.getBlockState(p))) break;
                    set(level, p, (k < 4 ? Blocks.DIRT : Blocks.STONE).defaultBlockState());
                }
            }
        }
        for (Marker m : markers) {
            BlockPos p = o.offset(rotX(m.x, m.z, rot), m.y, rotZ(m.x, m.z, rot));
            if (Clip.inside(p)) mark(level, p, m, theme, seed);
        }
    }

    private static boolean firm(BlockState s) {
        return s.isSolid() && !s.is(BlockTags.LEAVES) && !s.is(BlockTags.LOGS);
    }

    /** What the ground is made of here, so a yard matches the land it's built on. */
    private static BlockState groundAt(WorldGenLevel level, int x, int y0, int z) {
        for (int y = y0 + 24; y > y0 - 24; y--) {
            BlockPos p = new BlockPos(x, y, z);
            BlockState s = level.getBlockState(p);
            if (!firm(s)) continue;
            if (s.is(BlockTags.SAND)) return s;
            if (s.is(BlockTags.DIRT) || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.PODZOL) || s.is(Blocks.MYCELIUM)) {
                return s.is(Blocks.DIRT) ? Blocks.GRASS_BLOCK.defaultBlockState() : s;
            }
            break;
        }
        return Blocks.GRASS_BLOCK.defaultBlockState();
    }

    /** Known shapes: blueprints already say how fences and panes join, so neighbours aren't asked to update. */
    private static void set(WorldGenLevel level, BlockPos p, BlockState s) {
        if (!Clip.inside(p) || level.isOutsideBuildHeight(p)) return;
        if (level.getBlockState(p).is(Blocks.BEDROCK)) return;
        level.setBlock(p, s, 2 | 16);
    }

    // ------------------------------------------------------------------ markers

    private static void mark(WorldGenLevel level, BlockPos p, Marker m, Mutation theme, long seed) {
        RandomSource rnd = Clip.at(seed, p.getX(), p.getY(), p.getZ());
        switch (m.kind) {
            case "loot" -> RandomizableContainer.setBlockEntityLootTable(level, rnd, p, ResourceKey.create(Registries.LOOT_TABLE,
                    Identifier.fromNamespaceAndPath(MutationsMod.MODID, "chests/" + m.arg)));
            case "spawner" -> {
                if (level.getBlockEntity(p) instanceof SpawnerBlockEntity sp) sp.setEntityId(ModContent.FAILED_EXPERIMENT.get(), rnd);
            }
            case "lectern" -> {
                if (level.getBlockEntity(p) instanceof LecternBlockEntity l) {
                    l.setBook(switch (m.arg) {
                        case "lab" -> ResearchNotes.labNote(theme);
                        case "elder" -> ResearchNotes.elderBook();
                        default -> ResearchNotes.randomGeneral(rnd);
                    });
                }
            }
            case "vault" -> {
                if (level.getBlockEntity(p) instanceof Container box) {
                    box.setItem(13, new ItemStack(Catalysts.BY_MUTATION.get(theme).get()));
                    box.setItem(11, new ItemStack(ModContent.MASTERY_TOME.get()));
                    box.setItem(15, new ItemStack(ModContent.MUTAGEN_CRYSTAL.get(), 3));
                    if (rnd.nextBoolean()) box.setItem(4, new ItemStack(ModContent.CONTAINMENT_ROD.get()));
                    box.setItem(22, ResearchNotes.labNote(theme));
                }
            }
            case "npc" -> {
                HavenMutant h = spawn(level, ModContent.HAVEN_MUTANT.get(), p);
                if (h == null) return;
                HavenMutant.Role role = HavenMutant.Role.valueOf(m.arg);
                h.setup(role, role == HavenMutant.Role.KEEPER ? theme : Mutation.values()[rnd.nextInt(Mutation.values().length)], p);
                level.addFreshEntityWithPassengers(h);
            }
            case "boss" -> {
                PrisonBoss b = switch (m.arg) {
                    case "zero" -> spawn(level, ModContent.SUBJECT_ZERO.get(), p);
                    case "captain" -> spawn(level, ModContent.HUNTER_CAPTAIN.get(), p);
                    case "leviathan" -> spawn(level, ModContent.LEVIATHAN.get(), p);
                    default -> spawn(level, ModContent.WARDEN_DIRECTOR.get(), p);
                };
                if (b == null) return;
                b.setHomeTo(p, m.arg.equals("leviathan") ? 26 : m.arg.equals("zero") ? 10 : 9);
                level.addFreshEntityWithPassengers(b);
            }
            case "mob" -> {
                var type = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(m.arg));
                if (type.isEmpty() || !(spawn(level, type.get(), p) instanceof Mob mob)) return;
                mob.finalizeSpawn(level, level.getCurrentDifficultyAt(p), EntitySpawnReason.STRUCTURE, null);
                mob.setPersistenceRequired();
                level.addFreshEntityWithPassengers(mob);
            }
            default -> throw new IllegalStateException("unknown blueprint marker " + m.kind);
        }
    }

    private static <T extends net.minecraft.world.entity.Entity> T spawn(WorldGenLevel level, EntityType<T> type, BlockPos p) {
        T e = type.create(level.getLevel(), EntitySpawnReason.STRUCTURE);
        if (e != null) e.snapTo(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, 0, 0);
        return e;
    }
}
