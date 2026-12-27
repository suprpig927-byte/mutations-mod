package com.mutationsmod.mutations.world;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.block.TrialAltarBlock;
import com.mutationsmod.mutations.block.TrialAltarBlock.Element;
import com.mutationsmod.mutations.entity.TempleSentinel;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.registry.ModContent;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Prediction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Wave fights: the Mutant Arena, the Black Market's fighting pit, and the Temple's four trials. */
public final class Challenges {
    private Challenges() {}

    public enum Kind {
        ARENA("Mutant Arena", 10, 26), PIT("The Pit", 5, 16), TRIAL("Trial", 3, 20);
        public final String title;
        public final int waves;
        final double radius;
        Kind(String title, int waves, double radius) { this.title = title; this.waves = waves; this.radius = radius; }
    }

    private static final class Fight {
        final ServerLevel level;
        final BlockPos at;
        final Kind kind;
        final Element element;
        final ServerBossEvent bar;
        final List<Mob> mobs = new ArrayList<>();
        int cleared, size, empty, rest = 40;
        boolean on;

        Fight(ServerLevel level, BlockPos at, Kind kind, @Nullable Element element) {
            this.level = level; this.at = at; this.kind = kind; this.element = element;
            this.bar = new ServerBossEvent(java.util.UUID.randomUUID(), Component.literal(name()), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.PROGRESS);
        }
        String name() { return element == null ? kind.title : "Trial of " + element.title; }
        List<ServerPlayer> players() { return level.getPlayers(p -> p.isAlive() && !p.isSpectator() && p.distanceToSqr(Vec3.atCenterOf(at)) < kind.radius * kind.radius); }
    }

    private static final Map<GlobalPos, Fight> FIGHTS = new HashMap<>();
    private static final Map<GlobalPos, Long> QUIET = new HashMap<>();

    public static void clear() {
        for (Fight f : FIGHTS.values()) close(f);
        FIGHTS.clear();
        QUIET.clear();
    }

    private static void close(Fight f) {
        for (Mob m : f.mobs) if (m.isAlive()) { f.level.sendParticles(ParticleTypes.POOF, m.getX(), m.getY() + 1, m.getZ(), 12, 0.3, 0.6, 0.3, 0.02); m.discard(); }
        f.bar.removeAllPlayers();
    }

    /** Rung by a player: starts the waves, or if they're running, pays out and ends them. */
    public static void ring(ServerPlayer p, BlockPos pos, Kind kind, @Nullable Element element) {
        ServerLevel level = (ServerLevel) p.level();
        GlobalPos key = GlobalPos.of(level.dimension(), pos.immutable());
        level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 2f, kind == Kind.ARENA ? 0.5f : 0.8f);
        Fight f = FIGHTS.get(key);
        if (f != null) {
            if (kind == Kind.TRIAL) { p.sendOverlayMessage(Component.literal("The trial has already begun.")); return; }
            FIGHTS.remove(key);
            close(f);
            if (f.cleared == 0) { say(f, "You walk away before the first wave falls. No winnings.", ChatFormatting.GRAY); return; }
            say(f, "You walk away with your winnings after wave " + f.cleared + ".", ChatFormatting.GOLD);
            QUIET.put(key, level.getGameTime() + 2400);
            for (ServerPlayer q : f.players()) pay(q, kind, f.cleared);
            return;
        }
        long wait = QUIET.getOrDefault(key, 0L) - level.getGameTime();
        if (wait > 0 && !p.isCreative()) { p.sendOverlayMessage(Component.literal("The fighters need rest. Come back in " + (wait / 20 + 1) + " seconds.")); return; }
        if (level.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) { p.sendOverlayMessage(Component.literal("Nobody fights on Peaceful.")); return; }
        f = new Fight(level, pos.immutable(), kind, element);
        FIGHTS.put(key, f);
        say(f, f.name() + (kind == Kind.TRIAL ? ": defeat three waves of Sentinels." : ": " + kind.waves + " waves. Ring again at any time to leave with your winnings. Die, and you get nothing."), ChatFormatting.GOLD);
    }

    public static void tick(ServerLevel level) {
        if (FIGHTS.isEmpty() || level.getGameTime() % 5 != 0) return;
        for (Iterator<Map.Entry<GlobalPos, Fight>> it = FIGHTS.entrySet().iterator(); it.hasNext(); ) {
            var entry = it.next();
            Fight f = entry.getValue();
            if (f.level != level) continue;
            if (step(f)) {
                it.remove();
                close(f);
                if (f.cleared >= f.kind.waves && f.kind != Kind.TRIAL) QUIET.put(entry.getKey(), level.getGameTime() + 6000);
            }
        }
    }

    /** Returns true when the fight is over. */
    private static boolean step(Fight f) {
        List<ServerPlayer> players = f.players();
        for (ServerPlayer p : List.copyOf(f.bar.getPlayers())) if (!players.contains(p)) f.bar.removePlayer(p);
        for (ServerPlayer p : players) f.bar.addPlayer(p);
        if (players.isEmpty()) return (f.empty += 5) > 200;             // everyone fell or left
        f.empty = 0;
        if (!f.on) {
            f.bar.setProgress(0);
            f.bar.setName(Component.literal(f.name() + ": wave " + (f.cleared + 1) + " of " + f.kind.waves + " in " + (f.rest / 20 + 1)));
            if ((f.rest -= 5) > 0) return false;
            f.on = true;
            f.mobs.clear();
            for (EntityType<? extends Mob> t : wave(f.kind, f.cleared + 1)) spawn(f, t, players);
            f.size = f.mobs.size();
            f.level.playSound(null, f.at, SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 3f, 1f);
        }
        f.mobs.removeIf(m -> !m.isAlive());
        for (Mob m : f.mobs) {
            if (m.getTarget() == null) m.setTarget(players.get(f.level.getRandom().nextInt(players.size())));
            if (m.distanceToSqr(Vec3.atCenterOf(f.at)) > (f.kind.radius + 4) * (f.kind.radius + 4)) place(f, m, players);
        }
        f.bar.setProgress(f.size == 0 ? 0 : f.mobs.size() / (float) f.size);
        f.bar.setName(Component.literal(f.name() + ": wave " + (f.cleared + 1) + " of " + f.kind.waves + ", " + f.mobs.size() + " left"));
        if (!f.mobs.isEmpty()) return false;
        f.cleared++;
        f.on = false;
        f.rest = f.kind == Kind.TRIAL ? 60 : 200;
        if (f.cleared < f.kind.waves) {
            say(f, "Wave " + f.cleared + " cleared!" + (f.kind == Kind.TRIAL ? "" : " Ring now to leave with your winnings, or get ready."), ChatFormatting.YELLOW);
            f.level.playSound(null, f.at, SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1f, 1.4f);
            return false;
        }
        f.level.playSound(null, f.at, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1.5f, 1f);
        if (f.kind == Kind.TRIAL) {
            BlockState s = f.level.getBlockState(f.at);
            if (s.is(ModContent.TRIAL_ALTAR.get())) f.level.setBlock(f.at, s.setValue(TrialAltarBlock.LIT, true), 3);
            say(f, "You passed the " + f.name() + ". Its altar burns.", ChatFormatting.LIGHT_PURPLE);
        } else {
            say(f, f.kind == Kind.ARENA ? "The Champion falls! The crowd goes wild!" : "Five for five! The pit is yours.", ChatFormatting.GOLD);
            for (ServerPlayer p : players) pay(p, f.kind, f.cleared);
        }
        return true;
    }

    private static List<EntityType<? extends Mob>> wave(Kind kind, int n) {
        List<EntityType<? extends Mob>> l = new ArrayList<>();
        var exp = ModContent.FAILED_EXPERIMENT.get();
        var hunter = ModContent.MUTANT_HUNTER.get();
        switch (kind) {
            case TRIAL -> add(l, ModContent.TEMPLE_SENTINEL.get(), n);
            case PIT -> {
                switch (n) {
                    case 1 -> add(l, EntityTypes.HUSK, 2);
                    case 2 -> add(l, exp, 2);
                    case 3 -> add(l, EntityTypes.CAVE_SPIDER, 3);
                    case 4 -> { add(l, EntityTypes.VINDICATOR, 1); add(l, exp, 1); }
                    default -> { add(l, hunter, 2); add(l, exp, 2); }
                }
            }
            case ARENA -> {
                switch (n) {
                    case 1 -> add(l, EntityTypes.HUSK, 4);
                    case 2 -> add(l, EntityTypes.PILLAGER, 3);
                    case 3 -> add(l, exp, 4);
                    case 4 -> add(l, EntityTypes.CAVE_SPIDER, 5);
                    case 5 -> { add(l, EntityTypes.RAVAGER, 1); add(l, EntityTypes.HUSK, 2); }
                    case 6 -> add(l, hunter, 4);
                    case 7 -> { add(l, EntityTypes.BLAZE, 2); add(l, EntityTypes.WITHER_SKELETON, 3); }
                    case 8 -> { add(l, exp, 5); add(l, EntityTypes.WITCH, 1); }
                    case 9 -> { add(l, EntityTypes.RAVAGER, 1); add(l, hunter, 3); }
                    default -> add(l, ModContent.ARENA_CHAMPION.get(), 1);
                }
            }
        }
        return l;
    }

    private static void add(List<EntityType<? extends Mob>> l, EntityType<? extends Mob> t, int n) { for (int i = 0; i < n; i++) l.add(t); }

    private static void spawn(Fight f, EntityType<? extends Mob> type, List<ServerPlayer> players) {
        Mob m = type.create(f.level, EntitySpawnReason.EVENT);
        if (m == null) return;
        place(f, m, players);
        m.finalizeSpawn(f.level, f.level.getCurrentDifficultyAt(m.blockPosition()), EntitySpawnReason.EVENT, null);
        if (m instanceof TempleSentinel s && f.element != null) s.setElement(f.element);
        m.setPersistenceRequired();
        for (var slot : net.minecraft.world.entity.EquipmentSlot.values()) m.setDropChance(slot, 0f);
        f.level.addFreshEntity(m);
        m.setTarget(players.get(f.level.getRandom().nextInt(players.size())));
        f.level.sendParticles(ParticleTypes.POOF, m.getX(), m.getY() + 1, m.getZ(), 16, 0.4, 0.7, 0.4, 0.03);
        f.mobs.add(m);
    }

    /** Somewhere on the fighting floor (sand in the arena and the pit), not too close to anyone. */
    private static void place(Fight f, Mob m, List<ServerPlayer> players) {
        RandomSource r = f.level.getRandom();
        double reach = f.kind == Kind.ARENA ? 16 : 9;
        for (int i = 0; i < 120; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 2 + r.nextDouble() * reach;
            BlockPos b = BlockPos.containing(f.at.getX() + 0.5 + Math.cos(a) * d, f.at.getY(), f.at.getZ() + 0.5 + Math.sin(a) * d);
            BlockState under = f.level.getBlockState(b.below());
            boolean floor = f.kind == Kind.TRIAL ? under.isSolid() : under.is(BlockTags.SAND) || under.is(Blocks.COARSE_DIRT);
            if (!floor || !f.level.getBlockState(b).getCollisionShape(f.level, b).isEmpty() || !f.level.getBlockState(b.above()).getCollisionShape(f.level, b.above()).isEmpty()) continue;
            Vec3 at = Vec3.atBottomCenterOf(b);
            if (i < 80 && players.stream().anyMatch(p -> p.distanceToSqr(at) < 25)) continue;
            m.snapTo(at.x, at.y, at.z, r.nextFloat() * 360, 0);
            if (f.level.noCollision(m)) return;
        }
        ServerPlayer p = players.get(0);
        m.snapTo(p.getX(), p.getY(), p.getZ(), 0, 0);
    }

    private static void pay(ServerPlayer p, Kind kind, int cleared) {
        List<ItemStack> out = new ArrayList<>();
        if (kind == Kind.ARENA) {
            stack(out, new ItemStack(Items.EMERALD), cleared * (cleared + 1) / 2 + cleared);
            stack(out, new ItemStack(ModContent.MUTAGEN_CRYSTAL.get()), cleared);
            if (cleared >= 5) out.add(new ItemStack(ModContent.MASTERY_TOME.get()));
            if (cleared >= 7) out.add(new ItemStack(Items.GOLDEN_APPLE, 2));
            if (cleared >= 10) {
                out.add(new ItemStack(ModContent.MASTERY_TOME.get(), 2));
                out.add(new ItemStack(Items.NETHERITE_SCRAP, 2));
                Mutation mine = ModAttachments.get(p).base();
                if (mine != null && !p.getInventory().hasAnyMatching(s -> s.is(Catalysts.BY_MUTATION.get(mine).get()))) out.add(new ItemStack(Catalysts.BY_MUTATION.get(mine).get()));
            }
        } else {
            stack(out, new ItemStack(Items.EMERALD), cleared * 3);
            if (cleared >= 5) out.add(new ItemStack(ModContent.DIRECTORS_KEYCARD.get()));
        }
        for (ItemStack s : out) p.getInventory().placeItemBackInInventory(s, Prediction.SERVER_ONLY);
    }

    private static void stack(List<ItemStack> out, ItemStack one, int n) { for (; n > 0; n -= 64) out.add(one.copyWithCount(Math.min(64, n))); }

    private static void say(Fight f, String text, ChatFormatting color) {
        for (ServerPlayer p : f.players()) p.sendSystemMessage(Component.literal(text).withStyle(color));
    }

    // for the self-test
    public static int running() { return FIGHTS.size(); }
    public static List<Mob> mobs() { List<Mob> l = new ArrayList<>(); for (Fight f : FIGHTS.values()) l.addAll(f.mobs); return l; }
    public static int cleared() { return FIGHTS.values().stream().mapToInt(f -> f.cleared).max().orElse(-1); }
    public static void hurry() { for (Fight f : FIGHTS.values()) f.rest = 0; }
}
