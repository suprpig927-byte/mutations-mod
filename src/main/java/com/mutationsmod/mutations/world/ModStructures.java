package com.mutationsmod.mutations.world;

import com.mojang.serialization.MapCodec;
import com.mutationsmod.mutations.MutationsMod;
import com.mutationsmod.mutations.mutation.Mutation;
import java.util.Optional;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.TerrainAdjustment;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.world.PieceBeardifierModifier;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Our structures (so /locate and explorer maps work). Each one is a single {@link Blueprint}, turned a random way,
 * on land that the game levels for it.
 */
public final class ModStructures {
    private ModStructures() {}

    public static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, MutationsMod.MODID);
    public static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, MutationsMod.MODID);

    /** Places to try, as offsets from the chunk's middle: big builds need a decent patch of land. */
    private static final int[][] TRIES = {{0, 0}, {28, 0}, {-28, 0}, {0, 28}, {0, -28}, {28, 28}, {-28, -28}, {28, -28}, {-28, 28}};

    // ------------------------------------------------------------------ the structure

    private abstract static class Built extends Structure {
        private final String blueprint;
        private final int maxSlope;
        private final boolean level;         // smooth the land under the whole footprint

        Built(StructureSettings s, String blueprint, int maxSlope, boolean level) {
            super(s);
            this.blueprint = blueprint;
            this.maxSlope = maxSlope;
            this.level = level;
        }

        @Override
        protected Optional<GenerationStub> findGenerationPoint(GenerationContext ctx) {
            ChunkPos cp = ctx.chunkPos();
            RandomSource rnd = ctx.random();
            int rot = rnd.nextInt(4), theme = rnd.nextInt(Mutation.values().length);
            long seed = rnd.nextLong();
            Blueprint bp = Blueprint.get(blueprint);
            for (int[] t : TRIES) {
                BlockPos at = new BlockPos(cp.getMiddleBlockX() + t[0], 0, cp.getMiddleBlockZ() + t[1]);
                int y = land(ctx, bp.groundBox(at, rot));
                if (y == Integer.MIN_VALUE) continue;
                BlockPos o = at.atY(y);
                return Optional.of(new GenerationStub(o, b -> b.addPiece(new Piece(pieceType(), blueprint, o, rot, theme, seed, level))));
            }
            return Optional.empty();
        }

        /** The height of the ground here, or MIN_VALUE if it's under water or too steep. */
        protected int land(GenerationContext ctx, BoundingBox b) {
            var gen = ctx.chunkGenerator();
            int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE, sum = 0;
            for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
                int x = b.minX() + (b.maxX() - b.minX()) * i / 2, z = b.minZ() + (b.maxZ() - b.minZ()) * j / 2;
                int top = gen.getFirstOccupiedHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG, ctx.heightAccessor(), ctx.randomState());
                int floor = gen.getFirstOccupiedHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, ctx.heightAccessor(), ctx.randomState());
                if (floor < top || top <= gen.getSeaLevel()) return Integer.MIN_VALUE;
                lo = Math.min(lo, top); hi = Math.max(hi, top); sum += top;
                if (hi - lo > maxSlope) return Integer.MIN_VALUE;
            }
            return Math.round(sum / 9f) - 1;
        }

        abstract StructurePieceType pieceType();
    }

    public static class GeneLab extends Built {
        public static final MapCodec<GeneLab> CODEC = simpleCodec(GeneLab::new);
        public GeneLab(StructureSettings s) { super(s, "gene_lab", 14, true); }
        @Override StructurePieceType pieceType() { return GENE_LAB_PIECE.get(); }
        @Override public StructureType<?> type() { return GENE_LAB.get(); }
    }

    public static class MeteorCrater extends Built {
        public static final MapCodec<MeteorCrater> CODEC = simpleCodec(MeteorCrater::new);
        public MeteorCrater(StructureSettings s) { super(s, "crater", 16, true); }
        @Override StructurePieceType pieceType() { return CRATER_PIECE.get(); }
        @Override public StructureType<?> type() { return METEOR_CRATER.get(); }
    }

    public static class Haven extends Built {
        public static final MapCodec<Haven> CODEC = simpleCodec(Haven::new);
        public Haven(StructureSettings s) { super(s, "haven", 6, false); }
        @Override StructurePieceType pieceType() { return HAVEN_PIECE.get(); }
        @Override public StructureType<?> type() { return HAVEN.get(); }
    }

    public static class Prison extends Built {
        public static final MapCodec<Prison> CODEC = simpleCodec(Prison::new);
        public Prison(StructureSettings s) { super(s, "prison", 14, true); }
        @Override StructurePieceType pieceType() { return PRISON_PIECE.get(); }
        @Override public StructureType<?> type() { return PRISON.get(); }
    }

    /** Every structure since v0.24: its settings are in its JSON file (which blueprint, how flat, and where it stands). */
    public static class Placed extends Built {
        public enum Where implements net.minecraft.util.StringRepresentable {
            GROUND, OCEAN, SKY;
            static final com.mojang.serialization.Codec<Where> CODEC = net.minecraft.util.StringRepresentable.fromEnum(Where::values);
            @Override public String getSerializedName() { return name().toLowerCase(); }
        }
        public static final MapCodec<Placed> CODEC = com.mojang.serialization.codecs.RecordCodecBuilder.mapCodec(i -> i.group(
                settingsCodec(i),
                com.mojang.serialization.Codec.STRING.fieldOf("blueprint").forGetter(s -> s.name),
                com.mojang.serialization.Codec.INT.fieldOf("max_slope").forGetter(s -> s.slope),
                com.mojang.serialization.Codec.BOOL.fieldOf("level").forGetter(s -> s.smooth),
                Where.CODEC.optionalFieldOf("where", Where.GROUND).forGetter(s -> s.where)).apply(i, Placed::new));
        private final String name;
        private final int slope;
        private final boolean smooth;
        private final Where where;

        public Placed(StructureSettings s, String blueprint, int maxSlope, boolean level, Where where) {
            super(s, blueprint, maxSlope, level);
            this.name = blueprint;
            this.slope = maxSlope;
            this.smooth = level;
            this.where = where;
        }

        @Override
        protected int land(GenerationContext ctx, BoundingBox b) {
            if (where == Where.GROUND) return super.land(ctx, b);
            var gen = ctx.chunkGenerator();
            if (where == Where.SKY) return SKY_Y;
            int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE, sum = 0;
            for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
                int x = b.minX() + (b.maxX() - b.minX()) * i / 2, z = b.minZ() + (b.maxZ() - b.minZ()) * j / 2;
                int floor = gen.getFirstOccupiedHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, ctx.heightAccessor(), ctx.randomState());
                if (floor > gen.getSeaLevel() - 20) return Integer.MIN_VALUE;                 // needs deep water
                lo = Math.min(lo, floor); hi = Math.max(hi, floor); sum += floor;
                if (hi - lo > slope) return Integer.MIN_VALUE;
            }
            return Math.round(sum / 9f) - 1;
        }

        @Override StructurePieceType pieceType() { return PLACED_PIECE.get(); }
        @Override public StructureType<?> type() { return PLACED.get(); }
    }

    /** Height of the Sky Station's deck. */
    public static final int SKY_Y = 212;

    /** The other end of the Sky Station's lift: a small lit pad on the ground, straight below the one on the deck. */
    public static void skyPad(WorldGenLevel world, BlockPos origin, int rot) {
        int cx = origin.getX() + Blueprint.rotX(0, -10, rot), cz = origin.getZ() + Blueprint.rotZ(0, -10, rot);
        if (Clip.outsideNear(cx, cz, 2)) return;
        int y = world.getHeight(Heightmap.Types.WORLD_SURFACE_WG, cx, cz);
        for (int dx = -2; dx <= 2; dx++) for (int dz = -2; dz <= 2; dz++) {
            int r = Math.max(Math.abs(dx), Math.abs(dz));
            BlockPos p = new BlockPos(cx + dx, y, cz + dz);
            Clip.set(world, p, r == 0 ? com.mutationsmod.mutations.registry.ModContent.LIFT.get().defaultBlockState()
                    : r == 1 ? com.mutationsmod.mutations.registry.ModContent.TEAL_GLOW_PANEL.get().defaultBlockState()
                    : net.minecraft.world.level.block.Blocks.QUARTZ_BLOCK.defaultBlockState());
            for (int k = 1; k <= 4; k++) Clip.set(world, p.above(k), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
            for (int k = 1; k <= 3; k++) if (!world.getBlockState(p.below(k)).isSolid()) Clip.set(world, p.below(k), net.minecraft.world.level.block.Blocks.SMOOTH_QUARTZ.defaultBlockState());
            if (Math.abs(dx) == 2 && Math.abs(dz) == 2) {
                for (int k = 1; k <= 3; k++) Clip.set(world, p.above(k), net.minecraft.world.level.block.Blocks.QUARTZ_PILLAR.defaultBlockState());
                Clip.set(world, p.above(4), net.minecraft.world.level.block.Blocks.SEA_LANTERN.defaultBlockState());
            }
        }
    }

    // ------------------------------------------------------------------ the piece

    public static class Piece extends StructurePiece implements PieceBeardifierModifier {
        private final String blueprint;
        private final BlockPos origin;
        private final int rot, theme;
        private final long seed;
        private final boolean level;

        Piece(StructurePieceType type, String blueprint, BlockPos origin, int rot, int theme, long seed, boolean level) {
            super(type, 0, Blueprint.get(blueprint).box(origin, rot));
            this.blueprint = blueprint;
            this.origin = origin;
            this.rot = rot;
            this.theme = theme;
            this.seed = seed;
            this.level = level;
        }

        Piece(StructurePieceType type, CompoundTag tag) {
            super(type, tag);
            this.blueprint = tag.getStringOr("Blueprint", "");       // empty: started by a version before 0.22, leave it be
            this.origin = new BlockPos(tag.getIntOr("OX", 0), tag.getIntOr("OY", 0), tag.getIntOr("OZ", 0));
            this.rot = tag.getIntOr("Turn", 0);
            this.theme = tag.getIntOr("Theme", 0);
            this.seed = tag.getLongOr("Seed", 0L);
            this.level = tag.getIntOr("Level", 0) == 1;
        }

        /** For /mutation origin. */
        public String describe() {
            return "ORIGIN " + blueprint + " " + origin.getX() + " " + origin.getY() + " " + origin.getZ() + " " + rot + " " + Mutation.values()[theme].name();
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
            tag.putString("Blueprint", blueprint);
            tag.putInt("OX", origin.getX());
            tag.putInt("OY", origin.getY());
            tag.putInt("OZ", origin.getZ());
            tag.putInt("Turn", rot);
            tag.putInt("Theme", theme);
            tag.putLong("Seed", seed);
            tag.putInt("Level", level ? 1 : 0);
        }

        @Override
        public void postProcess(WorldGenLevel world, StructureManager structures, ChunkGenerator generator, RandomSource random,
                                BoundingBox chunkBB, ChunkPos chunkPos, BlockPos referencePos) {
            if (blueprint.isEmpty()) return;
            Clip.begin(chunkBB);
            try {
                Blueprint.get(blueprint).place(world, origin, rot, Mutation.values()[Math.floorMod(theme, Mutation.values().length)], seed);
                if (blueprint.equals("sky_station")) skyPad(world, origin, rot);
            } finally {
                Clip.end();
            }
        }

        @Override
        public BoundingBox getBeardifierBox() {
            return level && !blueprint.isEmpty() ? Blueprint.get(blueprint).groundBox(origin, rot) : getBoundingBox();
        }

        @Override
        public TerrainAdjustment getTerrainAdjustment() {
            return level && !blueprint.isEmpty() ? TerrainAdjustment.BEARD_THIN : TerrainAdjustment.NONE;
        }

        @Override
        public int getGroundLevelDelta() { return 1; }
    }

    // ------------------------------------------------------------------ registration

    private static <S extends Structure> DeferredHolder<StructureType<?>, StructureType<S>> type(String name, MapCodec<S> codec) {
        return TYPES.register(name, () -> () -> codec);
    }

    private static DeferredHolder<StructurePieceType, StructurePieceType> piece(String name) {
        return PIECES.register(name, () -> new StructurePieceType.ContextlessType() {
            @Override
            public StructurePiece load(CompoundTag tag) { return new Piece(this, tag); }
        });
    }

    public static final DeferredHolder<StructureType<?>, StructureType<GeneLab>> GENE_LAB = type("gene_lab", GeneLab.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<MeteorCrater>> METEOR_CRATER = type("meteor_crater", MeteorCrater.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<Haven>> HAVEN = type("mutant_haven", Haven.CODEC);
    public static final DeferredHolder<StructureType<?>, StructureType<Prison>> PRISON = type("containment_prison", Prison.CODEC);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> PRISON_PIECE = piece("containment_prison");
    public static final DeferredHolder<StructurePieceType, StructurePieceType> HAVEN_PIECE = piece("mutant_haven");
    public static final DeferredHolder<StructurePieceType, StructurePieceType> GENE_LAB_PIECE = piece("gene_lab");
    public static final DeferredHolder<StructurePieceType, StructurePieceType> CRATER_PIECE = piece("meteor_crater");

    public static final DeferredHolder<StructureType<?>, StructureType<Placed>> PLACED = type("placed", Placed.CODEC);
    public static final DeferredHolder<StructurePieceType, StructurePieceType> PLACED_PIECE = piece("placed");

    public static void register(IEventBus bus) {
        TYPES.register(bus);
        PIECES.register(bus);
    }
}
