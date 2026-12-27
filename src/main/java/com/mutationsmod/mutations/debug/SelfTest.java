package com.mutationsmod.mutations.debug;

import com.mojang.authlib.GameProfile;
import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.MutationsMod;
import com.mutationsmod.mutations.ability.AbilityHandler;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.ability.Suppression;
import com.mutationsmod.mutations.ability.extra.Marks;
import com.mutationsmod.mutations.ability.extra.SpellEvents;
import com.mutationsmod.mutations.ability.extra.LoreKeeperPower;
import com.mutationsmod.mutations.ability.extra.ExtraPowers;
import com.mutationsmod.mutations.ability.extra.Kit;
import com.mutationsmod.mutations.ability.extra.MicroPower;
import com.mutationsmod.mutations.ability.extra.Minions;
import com.mutationsmod.mutations.ability.power.Bullet;
import com.mutationsmod.mutations.ability.power.Wings;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.mutation.Secondary;
import com.mutationsmod.mutations.registry.ModWeapons;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Ops-only self-test. Logs in two real (connectionless) server players on a platform in the sky and checks that the
 * mutations do what they say, one check at a time. Every check logs "SELFTEST PASS/FAIL name".
 * Use it on a test world: it builds a platform and clears the mobs on it.
 */
public final class SelfTest {
    private SelfTest() {}

    private interface Act { void run() throws Exception; }
    private interface Check { String run() throws Exception; }        // null = pass, else what went wrong
    private record Case(String name, Mutation m, Act act, int ticks, Check check) {}

    private static final List<Case> CASES = new ArrayList<>();
    private static ServerLevel level;
    private static BlockPos o;
    private static ServerPlayer p, q;
    private static EmbeddedChannel pc, qc;
    private static Mob z;             // the mob the current case uses
    private static double before;
    private static int index, passed, failed;
    private static long next;
    private static boolean acted;

    // ------------------------------------------------------------------ set-up

    /** A subclass on purpose: NeoForge insists that plain ServerPlayers went through the real login steps. */
    private static final class TestPlayer extends ServerPlayer {
        TestPlayer(CommonListenerCookie cookie) {
            super(level.getServer(), level, cookie.gameProfile(), cookie.clientInformation());
        }
    }

    private static ServerPlayer login(String name, boolean first) {
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.nameUUIDFromBytes(name.getBytes()), name), false);
        ServerPlayer sp = new TestPlayer(cookie);
        Connection c = new Connection(PacketFlow.SERVERBOUND);
        EmbeddedChannel ch = new EmbeddedChannel(c);
        net.neoforged.neoforge.network.registration.NetworkRegistry.configureMockConnection(c);
        level.getServer().getPlayerList().placeNewPlayer(c, sp, cookie);
        sp.connection.handleAcceptPlayerLoad(new ServerboundPlayerLoadedPacket());
        if (first) pc = ch; else qc = ch;
        return sp;
    }

    public static void start(ServerLevel sl, BlockPos at) {
        if (p != null) return;
        level = sl;
        o = new BlockPos(at.getX(), 220, at.getZ());
        for (BlockPos b : BlockPos.betweenClosed(o.offset(-20, -1, -20), o.offset(20, -1, 20))) sl.setBlock(b, Blocks.STONE.defaultBlockState(), 2);
        p = login("SelfTestA", true);
        q = login("SelfTestB", false);
        CASES.clear();
        cases();
        index = 0; passed = 0; failed = 0; acted = false;
        next = sl.getGameTime() + 80;
        MutationsMod.LOGGER.info("SELFTEST started: {} checks", CASES.size());
    }

    private static void reset(Mutation m) {
        fightOn = 0;
        Powers.restoreAll();
        SpellEvents.clear();
        com.mutationsmod.mutations.ability.extra.Zones.clear();
        com.mutationsmod.mutations.world.Challenges.clear();
        Marks.clearAll();
        for (Entity e : level.getEntitiesOfClass(Entity.class, new AABB(o).inflate(60), e -> !(e instanceof ServerPlayer))) e.discard();
        for (ServerPlayer sp : new ServerPlayer[]{p, q}) {
            AbilityHandler.resetState(sp);
            ModAttachments.set(sp, MutationData.EMPTY.withRolled(true));
            sp.setGameMode(GameType.SURVIVAL);
            sp.removeAllEffects();
            sp.getInventory().clearContent();
            sp.setShiftKeyDown(false);
            sp.setInvulnerableTime(0);
            sp.damageCooldownTime = 0;
            sp.clearFire();
            sp.resetFallDistance();
            sp.setYRot(0); sp.setXRot(0); sp.setYHeadRot(0);
        }
        p.snapTo(o.getX() + 0.5, o.getY(), o.getZ() + 0.5, 0, 0);
        q.snapTo(o.getX() + 0.5, o.getY(), o.getZ() - 14.5, 0, 0);
        if (m != null) give(p, m);
        p.setHealth(p.getMaxHealth());
        q.setHealth(q.getMaxHealth());
        z = null;
    }

    private static void give(ServerPlayer sp, Mutation m, Secondary... secs) {
        List<String> ids = new ArrayList<>();
        for (Secondary s : secs) ids.add(s.id());
        ModAttachments.set(sp, MutationData.EMPTY.withMutations(List.of(m.id())).withRolled(true).withMastery(80, 0, 0).withSecondaries(ids)
                .withTimer("m_radiance", 100).withTimer("m_souls", 10).withTimer("m_revenue", 100).withTimer("m_ink", 100).withTimer("m_sp_flame", m == Mutation.LORE_KEEPER ? 1 : 0).withTimer("m_sp_protection", m == Mutation.LORE_KEEPER ? 1 : 0).withTimer("m_sp_efficiency", m == Mutation.LORE_KEEPER ? 1 : 0).withTimer("last_wet", level.getGameTime()));
    }

    private static <T extends Mob> T mob(EntityType<T> type, double dx, double dz, boolean ai) {
        T m = type.create(level, EntitySpawnReason.COMMAND);
        m.snapTo(o.getX() + 0.5 + dx, o.getY(), o.getZ() + 0.5 + dz, 180, 0);
        m.setNoAi(!ai);
        m.setPersistenceRequired();
        level.addFreshEntity(m);
        return m;
    }

    private static void aim(Entity t) {
        p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, t.getBoundingBox().getCenter());
    }

    private static boolean use(ActiveAbility a) { return ExtraPowers.use(p, ModAttachments.get(p), a); }
    private static DamageSource hitBy(LivingEntity e) { return e instanceof ServerPlayer sp ? level.damageSources().playerAttack(sp) : level.damageSources().mobAttack(e); }
    private static void hurt(LivingEntity e, DamageSource s, float n) { e.damageCooldownTime = 0; e.hurtServer(level, s, n); }
    private static float lost(LivingEntity e) { return e.getMaxHealth() - e.getHealth(); }
    private static int meter(String n) { return Kit.meter(ModAttachments.get(p), n); }
    private static void timer(String n, long v) { ModAttachments.set(p, ModAttachments.get(p).withTimer(n, v)); }
    private static String want(boolean ok, String msg) { return ok ? null : msg; }

    private static void add(String name, Mutation m, Act act, int ticks, Check check) { CASES.add(new Case(name, m, act, ticks, check)); }

    // ------------------------------------------------------------------ the checks

    private static void cases() {
        loreCases();
        havenCases();
        conjurerCases();
        transformerCases();
        placeCases();
        // --- surviving
        add("Loophole pays off death", Mutation.TAX_MAN, () -> { give(p, Mutation.TAX_MAN, Secondary.LOOPHOLE); hurt(p, level.damageSources().generic(), 500); }, 1,
                () -> want(p.isAlive() && p.getHealth() == 4f && meter("revenue") == 50, "alive=" + p.isAlive() + " hp=" + p.getHealth() + " revenue=" + meter("revenue")));
        add("Borrowed Time rewinds a killing blow", Mutation.CHRONO, () -> { give(p, Mutation.CHRONO, Secondary.BORROWED_TIME); }, 40,
                () -> { for (int i = 0; i < 20 && ModAttachments.get(p).timer("borrowed_time") == 0; i++) hurt(p, level.damageSources().generic(), 500);
                    return want(p.isAlive() && p.getHealth() > 10, "alive=" + p.isAlive() + " hp=" + p.getHealth()); });
        add("Larval Rebirth", Mutation.SWARM, () -> { give(p, Mutation.SWARM, Secondary.LARVAL_REBIRTH); hurt(p, level.damageSources().generic(), 500); }, 1,
                () -> want(p.isAlive() && p.getHealth() == 6f, "alive=" + p.isAlive() + " hp=" + p.getHealth()));
        add("Two Thornmail players don't loop", Mutation.VERDANT, () -> { give(p, Mutation.VERDANT, Secondary.THORNMAIL); give(q, Mutation.VERDANT, Secondary.THORNMAIL); hurt(q, hitBy(p), 4); }, 1,
                () -> want(lost(q) > 0 && lost(p) <= 2.01f, "attacker lost " + lost(p) + ", victim lost " + lost(q)));
        add("Two Crystallines don't loop", Mutation.CRYSTALLINE, () -> { give(q, Mutation.CRYSTALLINE); hurt(q, hitBy(p), 4); }, 1,
                () -> want(lost(p) < 2, "attacker lost " + lost(p)));

        // --- defenses
        add("Soul Shield blocks exactly 3 hits", Mutation.SOULBINDER, () -> { use(ActiveAbility.SOUL_SHIELD); for (int i = 0; i < 3; i++) hurt(p, level.damageSources().generic(), 4); before = lost(p); hurt(p, level.damageSources().generic(), 4); }, 1,
                () -> want(before == 0 && lost(p) > 0, "after 3: " + before + ", after 4: " + lost(p)));
        add("Metal Shell blocks melee", Mutation.MAGNETAR, () -> { z = mob(EntityTypes.ZOMBIE, 0, 2, false); use2(ActiveAbility.METAL_SHELL, Secondary.METAL_SHELL); hurt(p, hitBy(z), 6); }, 1, () -> want(lost(p) == 0, "lost " + lost(p)));
        add("Facet Shield blocks everything", Mutation.CRYSTALLINE, () -> { use(ActiveAbility.FACET_SHIELD); hurt(p, level.damageSources().generic(), 9); }, 1, () -> want(lost(p) == 0, "lost " + lost(p)));
        add("Crystal skin reflects melee", Mutation.CRYSTALLINE, () -> { z = mob(EntityTypes.ZOMBIE, 0, 2, false); hurt(p, hitBy(z), 10); }, 1, () -> want(lost(z) > 1, "zombie lost " + lost(z)));
        for (Mutation m : new Mutation[]{Mutation.ELASTIC, Mutation.GRAVITON})
            add(m.displayName() + " takes no fall damage", m, () -> hurt(p, level.damageSources().fall(), 12), 1, () -> want(lost(p) == 0, "lost " + lost(p)));
        add("Golden Parachute pays for falls", Mutation.TAX_MAN, () -> { give(p, Mutation.TAX_MAN, Secondary.GOLDEN_PARACHUTE); hurt(p, level.damageSources().fall(), 10); }, 1,
                () -> want(lost(p) == 0 && meter("revenue") == 95, "lost " + lost(p) + " revenue " + meter("revenue")));
        add("Radiation is immune to wither", Mutation.RADIATION, () -> Powers.effect(p, MobEffects.WITHER, 200, 1), 1, () -> want(!p.hasEffect(MobEffects.WITHER), "withered"));
        add("Earthshaper is weaker off the ground", Mutation.EARTHSHAPER, () -> { p.setOnGround(false); hurt(p, level.damageSources().generic(), 4); }, 0, () -> want(lost(p) == 5f, "lost " + lost(p)));

        // --- friendly fire
        add("Abilities spare your own pet", Mutation.CRYSTALLINE, () -> {
            var wolf = mob(EntityTypes.WOLF, 1.5, 0, false); wolf.tame(p); z = wolf;
            var other = mob(EntityTypes.ZOMBIE, -1.5, 0, false); before = other.getId(); use2(ActiveAbility.SHATTER_NOVA, Secondary.SHATTER_NOVA); }, 1,
                () -> { LivingEntity other = (LivingEntity) level.getEntity((int) before); return want(lost(z) == 0 && (other == null || lost(other) > 5), "pet lost " + lost(z) + ", zombie lost " + (other == null ? "all" : lost(other))); });

        // --- volleys
        add("Shard Volley: several shards count", Mutation.CRYSTALLINE, () -> { z = mob(EntityTypes.IRON_GOLEM, 0, 2.5, false); aim(z); use(ActiveAbility.SHARD_VOLLEY); }, 10, () -> want(lost(z) >= 6, "golem lost " + lost(z)));
        add("Feather Volley: several feathers count", Mutation.FIERCE_WINGS, () -> { z = mob(EntityTypes.IRON_GOLEM, 0, 2.5, false); aim(z); Wings.featherVolley(p, ModAttachments.get(p)); }, 10, () -> want(lost(z) >= 8, "golem lost " + lost(z)));
        add("Scattershot: several pellets count", Mutation.BULLET, () -> { p.getInventory().add(new ItemStack(Items.IRON_NUGGET, 32)); z = mob(EntityTypes.IRON_GOLEM, 0, 2.5, false); aim(z); Bullet.scattershot(p, ModAttachments.get(p)); }, 10, () -> want(lost(z) >= 6, "golem lost " + lost(z)));

        // --- light and dark
        add("Shadow Slip hides you, and dying ends it", Mutation.SHADOW, () -> { z = mob(EntityTypes.ZOMBIE, 0, 7, true); z.setTarget(p); use(ActiveAbility.SHADOW_SLIP); }, 30,
                () -> { boolean merged = ModAttachments.get(p).timer("merged") > 0, lostYou = z.getTarget() != p; ExtraPowers.onDeath(p, ModAttachments.get(p));
                    return want(merged && lostYou && ModAttachments.get(p).timer("merged") == 0, "merged=" + merged + " lostYou=" + lostYou); });
        add("Luminary doesn't charge itself in the dark", Mutation.LUMINARY, () -> timer("m_radiance", 50), 120, () -> want(meter("radiance") < 50, "radiance " + meter("radiance")));
        add("Luminary charges next to a torch", Mutation.LUMINARY, () -> { timer("m_radiance", 50); level.setBlock(o.offset(1, 0, 1), Blocks.TORCH.defaultBlockState(), 3); }, 60,
                () -> { int r = meter("radiance"); level.removeBlock(o.offset(1, 0, 1), false); return want(r > 50, "radiance " + r); });
        add("Flash makes mobs lose you", Mutation.LUMINARY, () -> { z = mob(EntityTypes.ZOMBIE, 0, 7, true); z.setTarget(p); use(ActiveAbility.FLASH); }, 30, () -> want(z.getTarget() != p, "still hunting"));

        // --- time
        add("Stasis banks damage and thaws", Mutation.CHRONO, () -> { z = mob(EntityTypes.HUSK, 0, 4, true); aim(z); use(ActiveAbility.STASIS); hurt(z, hitBy(p), 6); hurt(z, hitBy(p), 6); before = lost(z); }, 90,
                () -> want(before == 0 && lost(z) >= 6 && !z.isNoAi(), "during " + before + ", after " + lost(z) + ", noAi=" + z.isNoAi()));
        add("Fast Forward grows crops", Mutation.CHRONO, () -> { give(p, Mutation.CHRONO, Secondary.FAST_FORWARD);
            for (BlockPos b : BlockPos.betweenClosed(o.offset(-8, 0, 1), o.offset(8, 0, 8))) { level.setBlock(b.below(), Blocks.FARMLAND.defaultBlockState(), 2); level.setBlock(b, Blocks.WHEAT.defaultBlockState(), 2); } 
            for (int i = -6; i <= 6; i += 6) level.setBlock(o.offset(i, 1, 4), Blocks.GLOWSTONE.defaultBlockState(), 3); }, 300,
                () -> { int sum = 0; for (BlockPos b : BlockPos.betweenClosed(o.offset(-8, 0, 1), o.offset(8, 0, 8))) { var s = level.getBlockState(b); if (s.getBlock() instanceof CropBlock c) sum += c.getAge(s); level.setBlock(b, Blocks.AIR.defaultBlockState(), 2); level.setBlock(b.below(), Blocks.STONE.defaultBlockState(), 2); }
                    for (int i = -6; i <= 6; i += 6) level.setBlock(o.offset(i, 1, 4), Blocks.AIR.defaultBlockState(), 3);
                    return want(sum > 0, "no growth"); });

        // --- souls
        add("Raise never copies bosses or creepers", Mutation.SOULBINDER, () -> { hurt(mob(EntityTypes.CREEPER, 5, 5, false), hitBy(p), 9999); hurt(mob(EntityTypes.WARDEN, 5, 5, false), hitBy(p), 99999); use(ActiveAbility.RAISE); }, 20,
                () -> { var mine = Minions.of(p); return want(mine.size() == 1 && mine.get(0).getType() == EntityTypes.ZOMBIE, "raised " + mine); });
        add("Raised allies fight", Mutation.SOULBINDER, () -> { use(ActiveAbility.RAISE); use(ActiveAbility.RAISE); z = mob(EntityTypes.HUSK, 0, 5, false); }, 160, () -> want(lost(z) > 0, "husk untouched"));
        add("Raised allies drop nothing", Mutation.SOULBINDER, () -> { use(ActiveAbility.RAISE); for (Mob m : Minions.of(p)) hurt(m, level.damageSources().generic(), 999); }, 10,
                () -> { var items = level.getEntitiesOfClass(ItemEntity.class, new AABB(o).inflate(20)); return want(items.isEmpty(), "dropped " + items); });
        add("Spirit Walk returns you to your body", Mutation.SOULBINDER, () -> { use2(ActiveAbility.SPIRIT_WALK, Secondary.SPIRIT_WALK); before = p.isSpectator() ? 1 : 0; p.teleportTo(p.getX() + 9, p.getY() + 5, p.getZ()); }, 210,
                () -> want(before == 1 && !p.isSpectator() && Math.abs(p.getX() - o.getX() - 0.5) < 0.1, "ghost=" + before + " spectator=" + p.isSpectator() + " x=" + p.getX()));

        // --- summons
        add("Spirit wolves fight", Mutation.BEASTCALLER, () -> { use(ActiveAbility.CALL_THE_PACK); z = mob(EntityTypes.HUSK, 0, 5, false); }, 120, () -> want(lost(z) > 0 && Minions.count(p, null) == 3, "husk lost " + lost(z) + ", wolves " + Minions.count(p, null)));
        add("Hired golems stay for their shift", Mutation.LANDLORD, () -> use2(ActiveAbility.HIRE_HELP, Secondary.HIRE_HELP), 40, () -> want(Minions.count(p, EntityTypes.IRON_GOLEM) == 2, "golems " + Minions.count(p, null)));

        // --- size
        add("Micro: tiny, then big", Mutation.MICRO, () -> { use(ActiveAbility.SIZE_SHIFT); }, 25,
                () -> { double tiny = p.getAttributeValue(Attributes.SCALE); hurt(p, level.damageSources().fall(), 12); return want(tiny < 0.3 && lost(p) == 0, "scale " + tiny + " lost " + lost(p)); });
        add("Micro: low ceiling skips big", Mutation.MICRO, () -> { timer("size", 1); level.setBlock(o.above(2), Blocks.STONE.defaultBlockState(), 2); use(ActiveAbility.SIZE_SHIFT); level.setBlock(o.above(2), Blocks.AIR.defaultBlockState(), 2); }, 25,
                () -> want(MicroPower.size(ModAttachments.get(p)) == 0, "size " + MicroPower.size(ModAttachments.get(p))));
        add("Giant's Grip picks up and throws", Mutation.MICRO, () -> { give(p, Mutation.MICRO, Secondary.GIANTS_GRIP); timer("size", 2); z = mob(EntityTypes.PIG, 0, 2, false);
            MicroPower.onInteract(new PlayerInteractEvent.EntityInteract(p, InteractionHand.MAIN_HAND, z, z.position())); p.snapTo(p.getX() + 6, p.getY(), p.getZ(), 0, 0); }, 5,
                () -> { double d = z.distanceTo(p); p.setShiftKeyDown(true); return want(d < 4, "left behind, " + d + " away"); });
        add("Pocket Rider follows the carrier", Mutation.MICRO, () -> { give(p, Mutation.MICRO, Secondary.POCKET_RIDER); timer("size", 1); p.setShiftKeyDown(true);
            MicroPower.onInteract(new PlayerInteractEvent.EntityInteract(p, InteractionHand.MAIN_HAND, q, q.position())); p.setShiftKeyDown(false); }, 6,
                () -> want(p.getVehicle() != null && p.distanceTo(q) < 3, "riding=" + p.getVehicle() + " dist=" + p.distanceTo(q)));
        add("Suppression switches size off", Mutation.MICRO, () -> { timer("size", 2); Suppression.apply(p, 60, false); }, 5, () -> want(p.getAttributeValue(Attributes.SCALE) == 1, "scale " + p.getAttributeValue(Attributes.SCALE)));

        // --- land
        add("Landlord collects rent", Mutation.LANDLORD, () -> { use(ActiveAbility.STAKE_CLAIM); mob(EntityTypes.VILLAGER, 1, 1, false); timer("rent_next", level.getGameTime() + 1); }, 45,
                () -> want(p.getInventory().countItem(Items.EMERALD) >= 1, "no emeralds"));
        add("Home Field softens hits", Mutation.LANDLORD, () -> { give(p, Mutation.LANDLORD, Secondary.HOME_FIELD); use(ActiveAbility.STAKE_CLAIM); hurt(p, level.damageSources().generic(), 8); }, 0, () -> want(lost(p) > 0 && lost(p) <= 6.01, "lost " + lost(p)));
        add("Gated Community stops spawns", Mutation.LANDLORD, () -> { give(p, Mutation.LANDLORD, Secondary.GATED_COMMUNITY); use(ActiveAbility.STAKE_CLAIM); EntityTypes.HUSK.spawn(level, o.offset(0, 0, 1), EntitySpawnReason.NATURAL); }, 2,
                () -> want(level.getEntitiesOfClass(Mob.class, new AABB(o).inflate(10)).isEmpty(), "a husk spawned"));

        // --- the world
        add("Snuffed torches come back on shutdown", Mutation.SHADOW, () -> { level.setBlock(o.offset(3, 0, 3), Blocks.TORCH.defaultBlockState(), 3); use(ActiveAbility.SNUFF); before = level.getBlockState(o.offset(3, 0, 3)).isAir() ? 1 : 0; }, 1,
                () -> { Powers.restoreAll(); boolean back = level.getBlockState(o.offset(3, 0, 3)).is(Blocks.TORCH); level.removeBlock(o.offset(3, 0, 3), false); return want(before == 1 && back, "snuffed=" + before + " back=" + back); });

        // --- every ultimate that should hurt, then every ability and weapon
        for (Mutation m : new Mutation[]{Mutation.RADIATION, Mutation.MAGNETAR, Mutation.VENOM, Mutation.EARTHSHAPER, Mutation.BEASTCALLER, Mutation.SWARM, Mutation.GRAVITON,
                Mutation.TIDECALLER, Mutation.TAX_MAN})
            add("Ultimate hurts: " + m.displayName(), m, () -> { z = mob(EntityTypes.HUSK, 0, 5, true); aim(z); ExtraPowers.ultimate(p, ModAttachments.get(p), m); }, 90, () -> want(lost(z) > 0, "husk untouched"));
        for (Mutation m : Mutation.values()) {
            if (ExtraPowers.of(m) == null) continue;
            List<ActiveAbility> all = new ArrayList<>(m.actives());
            for (Secondary s : Secondary.forBase(m)) if (s.active() != null) all.add(s.active());
            for (ActiveAbility a : all) add("Runs: " + m.displayName() + " / " + a.displayName(), m, () -> {
                give(p, m, Secondary.forBase(m).toArray(new Secondary[0]));
                p.getInventory().add(new ItemStack(Items.IRON_NUGGET, 16));
                z = mob(EntityTypes.HUSK, 0, 4, true);
                z.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.IRON_SWORD));
                aim(z);
                if (a == ActiveAbility.SOUL_SWAP) use(ActiveAbility.RAISE);
                if (a == ActiveAbility.ENLARGE_ALLY) { z.discard(); q.snapTo(p.getX(), p.getY(), p.getZ() + 4, 0, 0); aim(q); }
                if (a == ActiveAbility.GRAVITY_SLAM) p.setOnGround(false);
                if (a == ActiveAbility.ACID_POOL || a == ActiveAbility.VINE_SWING || a == ActiveAbility.GRAVITY_LASH) p.setXRot(50);
                if (a == ActiveAbility.GRAVITY_LASH || a == ActiveAbility.VINE_SWING) p.setXRot(50);
                if (m == Mutation.LANDLORD && a != ActiveAbility.STAKE_CLAIM) use(ActiveAbility.STAKE_CLAIM);
                if (a == ActiveAbility.REWIND) for (int i = 0; i < 5; i++) ExtraPowers.of(m).tick(p, ModAttachments.get(p), level.getGameTime() / 5 * 5);
                if (m == Mutation.LORE_KEEPER) {
                    p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.BOOK, 2));
                    p.experienceLevel = 30;
                    if (a == ActiveAbility.COMBINE_PAGES) { spell("power", com.mutationsmod.mutations.ability.extra.Spells.Aim.OTHER, z, null); spell("flame", com.mutationsmod.mutations.ability.extra.Spells.Aim.OTHER, z, null); timer("m_sp_power", 1); timer("m_ink", 100); }
                }
                if (m == Mutation.CONJURER && a != ActiveAbility.CONJURE) { level(80); com.mutationsmod.mutations.ability.extra.ConjurerPower.choose(p, 1); use(ActiveAbility.CONJURE); }
                if (m == Mutation.TRANSFORMER) {
                    genes();
                    Kit.setMeter(p, "dna_spider", 3);
                    if (a == ActiveAbility.HYBRID || a == ActiveAbility.QUICK_CHANGE) { use(ActiveAbility.TRANSFORM); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, 1); }
                    if (a == ActiveAbility.QUICK_CHANGE) com.mutationsmod.mutations.ability.extra.TransformerPower.become(p, com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN);
                }
                before = use(a) ? 1 : 0;
            }, 12, () -> want(before == 1, "refused to fire"));
            add("Weapon hits: " + m.displayName(), m, () -> {
                ItemStack w = new ItemStack(ModWeapons.BY_MUTATION.get(m).get());
                p.setItemInHand(InteractionHand.MAIN_HAND, w);
                z = mob(EntityTypes.IRON_GOLEM, 0, 2, false);
            }, 25, () -> { p.attack(z); return want(lost(z) > 1, "golem lost " + lost(z)); });
        }
    }

    // ------------------------------------------------------------------ Lore Keeper

    private static boolean spell(String id, com.mutationsmod.mutations.ability.extra.Spells.Aim aim, LivingEntity t, BlockPos at) {
        return LoreKeeperPower.castAt(p, ModAttachments.get(p), List.of(java.util.Map.entry(id, 3)), aim, t, at, at == null ? null : net.minecraft.core.Direction.UP);
    }

    private static ItemStack book(String id, int lvl) {
        var key = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.ENCHANTMENT, net.minecraft.resources.Identifier.withDefaultNamespace(id));
        return net.minecraft.world.item.enchantment.EnchantmentHelper.createBook(new net.minecraft.world.item.enchantment.EnchantmentInstance(
                level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT).getOrThrow(key), lvl));
    }

    private static com.mutationsmod.mutations.entity.HavenMutant resident(com.mutationsmod.mutations.entity.HavenMutant.Role role, double x, double z) {
        var h = com.mutationsmod.mutations.registry.ModContent.HAVEN_MUTANT.get().create(level, EntitySpawnReason.COMMAND);
        h.snapTo(o.getX() + 0.5 + x, o.getY(), o.getZ() + 0.5 + z, 180, 0);
        h.setup(role, Mutation.CRYO, o);
        level.addFreshEntity(h);
        return h;
    }

    /** The Haven's people, their jobs, and the blueprints the structures are built from. */
    private static void havenCases() {
        var H = ModAttachments.HAVEN;
        var ROLE = com.mutationsmod.mutations.entity.HavenMutant.Role.values();
        Mutation M = Mutation.CRYO;
        for (String n : List.of("haven", "prison", "crater", "gene_lab")) {
            add("Blueprint " + n + " loads", M, () -> { }, 1, () -> { var b = com.mutationsmod.mutations.world.Blueprint.get(n); return want(b.palette.size() > 20 && !b.markers.isEmpty(), "palette " + b.palette.size()); });
        }
        add("Specimen tanks have a color for every mutation", M, () -> { }, 1, () -> want(com.mutationsmod.mutations.block.SpecimenChamberBlock.VARIANT.getPossibleValues().contains(Mutation.values().length), "too few"));
        add("Elder hands out a job and takes it in", M, () -> { p.setData(H, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.ELDER, 0, 2); }, 2, () -> {
            var in = InteractionHand.MAIN_HAND;
            ((Mob) z).interact(p, in, net.minecraft.world.phys.Vec3.ZERO);
            boolean given = p.getData(H).quest() == 0;
            p.getInventory().add(new ItemStack(com.mutationsmod.mutations.registry.ModContent.MUTAGEN_CRYSTAL.get(), 12));
            ((Mob) z).interact(p, in, net.minecraft.world.phys.Vec3.ZERO);
            int left = p.getInventory().countItem(com.mutationsmod.mutations.registry.ModContent.MUTAGEN_CRYSTAL.get()), em = p.getInventory().countItem(Items.EMERALD);
            z.discard();
            return want(given && left == 0 && em == 14 && p.getData(H).done() == 1, "given " + given + " left " + left + " emeralds " + em + " " + p.getData(H)); });
        add("Kills count towards the Elder's job", M, () -> { p.setData(H, new com.mutationsmod.mutations.data.HavenData(1, 0, 1, java.util.Map.of())); z = mob(com.mutationsmod.mutations.registry.ModContent.FAILED_EXPERIMENT.get(), 0, 3, false); }, 2,
                () -> { z.hurtServer(level, hitBy(p), 1000f); return want(p.getData(H).progress() == 1, "" + p.getData(H)); });
        add("Every job in the list can be finished and paid", M, () -> { }, 1, () -> { int paid = 0;
            for (int i = 0; i < com.mutationsmod.mutations.entity.HavenQuests.ALL.size(); i++) {
                p.getInventory().clearContent();
                p.setData(H, new com.mutationsmod.mutations.data.HavenData(i, 99, i, java.util.Map.of()));
                for (ItemStack s : List.of(new ItemStack(com.mutationsmod.mutations.registry.ModContent.MUTAGEN_CRYSTAL.get(), 12), new ItemStack(Items.BREAD, 16), new ItemStack(com.mutationsmod.mutations.registry.ModContent.NULLITE_SHARD.get(), 3), new ItemStack(Items.WRITTEN_BOOK))) p.getInventory().add(s);
                com.mutationsmod.mutations.entity.HavenQuests.talk(p);
                if (p.getData(H).done() == i + 1) paid++;
            }
            p.getInventory().clearContent(); return want(paid == 7, "paid " + paid); });
        add("Healer mends you, once a minute", M, () -> { p.setData(H, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.HEALER, 0, 2); }, 2, () -> { p.setHealth(4);
            ((Mob) z).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); float hp = p.getHealth(); boolean used = !p.getData(H).ready("heal", level.getGameTime(), 1200); z.discard(); return want(hp == p.getMaxHealth() && used, "hp " + hp); });
        add("Trainer sells one lesson a day", M, () -> { p.setData(H, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.TRAINER, 0, 2); }, 2, () -> { p.getInventory().add(new ItemStack(Items.EMERALD, 30)); int lv = ModAttachments.get(p).level();
            for (int i = 0; i < 2; i++) ((Mob) z).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); int em = p.getInventory().countItem(Items.EMERALD); z.discard(); return want(em == 18 && ModAttachments.get(p).level() == lv + 1, "emeralds " + em + " level " + lv + "->" + ModAttachments.get(p).level()); });
        add("Kids share candy", M, () -> { p.setData(H, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.MUTANT_KIDS, 0, 2); }, 2, () -> { for (int i = 0; i < 2; i++) ((Mob) z).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO);
            int n = p.getInventory().countItem(com.mutationsmod.mutations.registry.ModContent.CRYSTAL_CANDY.get()); boolean small = z.getBbHeight() < 1.4; z.discard(); return want(n == 2 && small, "candy " + n + " height ok " + small); });
        add("Haven Guard fights monsters", M, () -> { z = mob(EntityTypes.HUSK, 3, 4, true); before = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.HAVEN_GUARD, -2, 4).getId(); }, 100, () -> { var g = level.getEntity((int) before); if (g != null) g.discard(); return want(lost(z) > 4 || !z.isAlive(), "lost " + lost(z)); });
        for (var r : List.of(ROLE)) {
            if (r == com.mutationsmod.mutations.entity.HavenMutant.Role.ELDER || r.ordinal() >= com.mutationsmod.mutations.entity.HavenMutant.Role.HAVEN_GUARD.ordinal() || r == com.mutationsmod.mutations.entity.HavenMutant.Role.CARTOGRAPHER) continue;
            add(r.title() + " has things to sell", M, () -> { z = resident(r, 0, 3); }, 2, () -> { int n = ((com.mutationsmod.mutations.entity.HavenMutant) z).getOffers().size(); z.discard(); return want(n >= 2, "offers " + n); });
        }
    }

    private static void level(int n) { ModAttachments.set(p, new MutationData(ModAttachments.get(p).mutations(), true, n, 0, 0, ModAttachments.get(p).cooldowns(), 0, ModAttachments.get(p).secondaries(), java.util.Map.of(), List.of(), 0f)); }
    private static com.mutationsmod.mutations.entity.SpiritBeast spirit(int i) { com.mutationsmod.mutations.ability.extra.ConjurerPower.choose(p, i); use(ActiveAbility.CONJURE); var l = com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p); return l.isEmpty() ? null : l.get(l.size() - 1); }

    private static void box(int r, int h, net.minecraft.world.level.block.state.BlockState edge, net.minecraft.world.level.block.state.BlockState inside) {
        for (BlockPos b : BlockPos.betweenClosed(o.offset(-r, 0, -r), o.offset(r, h, r))) {
            boolean e = Math.abs(b.getX() - o.getX()) == r || Math.abs(b.getZ() - o.getZ()) == r;
            level.setBlock(b, e ? edge : inside, 2 | 16);
        }
    }
    private static void unbox(int r, int h) { box(r, h, Blocks.AIR.defaultBlockState(), Blocks.AIR.defaultBlockState()); }
    private static void sand(boolean on) { for (BlockPos b : BlockPos.betweenClosed(o.offset(-12, -1, -12), o.offset(12, -1, 12))) level.setBlock(b, (on ? Blocks.COARSE_DIRT : Blocks.STONE).defaultBlockState(), 2 | 16); }
    private static void kill(List<? extends Mob> l) { for (Mob m : new ArrayList<>(l)) m.hurtServer(level, level.damageSources().genericKill(), 99999f); }
    private static void touch(BlockPos at) { level.getBlockState(at).useWithoutItem(level, p, new net.minecraft.world.phys.BlockHitResult(net.minecraft.world.phys.Vec3.atCenterOf(at), net.minecraft.core.Direction.UP, at, false)); }

    /** The places, enemies and bosses added in v0.24. */
    private static void placeCases() {
        Mutation M = Mutation.CRYO;
        var CH = com.mutationsmod.mutations.world.Challenges.Kind.values();
        for (String n : List.of("crashed_transport", "hunter_outpost", "quarantined_town", "black_market", "mutant_arena", "sunken_lab", "sky_station", "mutant_temple"))
            add("Blueprint " + n + " and all its loot load", M, () -> { }, 1, () -> {
                var b = com.mutationsmod.mutations.world.Blueprint.get(n);
                for (var m : b.markers) if (m.kind().equals("loot")) {
                    var key = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.LOOT_TABLE, net.minecraft.resources.Identifier.fromNamespaceAndPath("mutations", "chests/" + m.arg()));
                    if (level.getServer().reloadableRegistries().getLootTable(key) == net.minecraft.world.level.storage.loot.LootTable.EMPTY) return "no loot table " + m.arg();
                }
                return want(b.palette.size() > 20 && !b.markers.isEmpty() || n.equals("mutant_arena"), "palette " + b.palette.size()); });
        for (String v : List.of("plains", "desert", "savanna", "taiga", "snowy")) add("Village buildings load: " + v, M, () -> { }, 1, () -> {
            for (String n : List.of("house_a", "house_b", "town_hall", "windmill", "clinic", "market_square", "watchtower")) {
                var t = level.getStructureTemplateManager().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("mutations", "village/" + v + "/" + n));
                if (t.isEmpty() || t.get().getSize().getX() < 9) return "missing " + n;
            }
            return null; });
        add("Hunter bolts switch your powers off", M, () -> { z = mob(com.mutationsmod.mutations.registry.ModContent.MUTANT_HUNTER.get(), 0, 7, false); ((com.mutationsmod.mutations.entity.MutantHunter) z).performRangedAttack(p, 1f); }, 14, () -> want(Suppression.active(ModAttachments.get(p), level) && lost(p) > 0, "lost " + lost(p)));
        add("Hunter Captain calls for help at half health", M, () -> { z = mob(com.mutationsmod.mutations.registry.ModContent.HUNTER_CAPTAIN.get(), 0, 6, true); z.setHealth(60); }, 10, () -> { int n = level.getEntitiesOfClass(com.mutationsmod.mutations.entity.MutantHunter.class, new AABB(o).inflate(30)).size(); return want(n == 2, "hunters " + n); });
        add("Hunter Captain's net pins you", M, () -> { z = mob(com.mutationsmod.mutations.registry.ModContent.HUNTER_CAPTAIN.get(), 0, 9, true); ((Mob) z).setTarget(p); }, 175, () -> want(p.hasEffect(MobEffects.SLOWNESS) || lost(p) > 0, "nothing happened"));
        add("Arena Champion's leap lands and hurts", M, () -> { z = mob(com.mutationsmod.mutations.registry.ModContent.ARENA_CHAMPION.get(), 0, 10, true); z.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED).setBaseValue(0); ((Mob) z).setTarget(p); }, 145, () -> want(lost(p) > 2 || !p.isAlive(), "lost " + lost(p)));
        for (var e : com.mutationsmod.mutations.block.TrialAltarBlock.Element.values()) add(e.title + " Sentinel's fists", M, () -> { z = mob(com.mutationsmod.mutations.registry.ModContent.TEMPLE_SENTINEL.get(), 0, 2, false); ((com.mutationsmod.mutations.entity.TempleSentinel) z).setElement(e); p.setHealth(20); ((Mob) z).doHurtTarget(level, p); }, 2,
                () -> want(lost(p) > 1 && switch (e) { case FIRE -> p.isOnFire(); case FROST -> p.hasEffect(MobEffects.SLOWNESS); case EARTH -> p.getY() > o.getY() + 0.3; case STORM -> p.hasEffect(MobEffects.WEAKNESS); }, "lost " + lost(p) + " y " + (p.getY() - o.getY())));
        add("Leviathan hunts swimmers and stays wet", M, () -> { box(13, 7, Blocks.GLASS.defaultBlockState(), Blocks.WATER.defaultBlockState()); p.teleportTo(o.getX() + 0.5, o.getY() + 3, o.getZ() - 5.5); z = mob(com.mutationsmod.mutations.registry.ModContent.LEVIATHAN.get(), 0, 5, true); z.teleportTo(z.getX(), o.getY() + 3, z.getZ()); ((Mob) z).setTarget(p); }, 190,
                () -> { boolean wet = z.isInWater(); float l = lost(p); unbox(13, 7); return want(wet && l > 3, "wet " + wet + " lost " + l + " at " + z.position().subtract(net.minecraft.world.phys.Vec3.atLowerCornerOf(o))); });
        add("Arena: clear a wave, ring to cash out", M, () -> { sand(true); com.mutationsmod.mutations.world.Challenges.ring(p, o, CH[0], null); com.mutationsmod.mutations.world.Challenges.hurry(); }, 12, () -> {
            int n = com.mutationsmod.mutations.world.Challenges.mobs().size(); before = n; kill(com.mutationsmod.mutations.world.Challenges.mobs()); return want(n == 4, "mobs " + n); });
        add("Arena: ten waves, a Champion and the winnings", M, () -> { sand(true); p.getAbilities().invulnerable = true; level.setBlock(o.above(30), Blocks.AIR.defaultBlockState(), 2); com.mutationsmod.mutations.world.Challenges.ring(p, o, CH[0], null); fightOn = 60; }, 640, () -> {
            sand(false); p.getAbilities().invulnerable = false; int em = p.getInventory().countItem(Items.EMERALD); return want(com.mutationsmod.mutations.world.Challenges.running() == 0 && em >= 65 && p.getInventory().countItem(com.mutationsmod.mutations.registry.ModContent.MASTERY_TOME.get()) == 3, "running " + com.mutationsmod.mutations.world.Challenges.running() + " cleared " + com.mutationsmod.mutations.world.Challenges.cleared() + " emeralds " + em); });
        add("Pit: ring early and you keep what you won", M, () -> { sand(true); p.getAbilities().invulnerable = true; com.mutationsmod.mutations.world.Challenges.ring(p, o, CH[1], null); fightOn = 2; }, 60, () -> {
            int c = com.mutationsmod.mutations.world.Challenges.cleared(); fightOn = 0; com.mutationsmod.mutations.world.Challenges.ring(p, o, CH[1], null); sand(false); p.getAbilities().invulnerable = false; int em = p.getInventory().countItem(Items.EMERALD); return want(c > 0 && em == c * 3 && com.mutationsmod.mutations.world.Challenges.running() == 0, "cleared " + c + " emeralds " + em); });
        add("Trial lights its altar", M, () -> { p.getAbilities().invulnerable = true; level.setBlock(o.offset(3, 0, 0), com.mutationsmod.mutations.registry.ModContent.TRIAL_ALTAR.get().defaultBlockState(), 2); touch(o.offset(3, 0, 0)); fightOn = 60; }, 120, () -> {
            p.getAbilities().invulnerable = false; var st = level.getBlockState(o.offset(3, 0, 0)); level.setBlock(o.offset(3, 0, 0), Blocks.AIR.defaultBlockState(), 2); return want(st.is(com.mutationsmod.mutations.registry.ModContent.TRIAL_ALTAR.get()) && st.getValue(com.mutationsmod.mutations.block.TrialAltarBlock.LIT), "" + st); });
        add("The shrine wants all four trials", M, () -> { level.setBlock(o.offset(0, 16, 2), com.mutationsmod.mutations.registry.ModContent.RELIC_ALTAR.get().defaultBlockState(), 2); }, 1, () -> {
            touch(o.offset(0, 16, 2)); boolean early = p.getInventory().countItem(com.mutationsmod.mutations.registry.ModContent.FIRST_RELIC.get()) > 0;
            for (int i = 0; i < 4; i++) level.setBlock(o.offset(-12 + i * 8, 0, 9), com.mutationsmod.mutations.registry.ModContent.TRIAL_ALTAR.get().defaultBlockState().setValue(com.mutationsmod.mutations.block.TrialAltarBlock.LIT, true), 2);
            touch(o.offset(0, 16, 2)); touch(o.offset(0, 16, 2)); int n = p.getInventory().countItem(com.mutationsmod.mutations.registry.ModContent.FIRST_RELIC.get());
            for (int i = 0; i < 4; i++) level.setBlock(o.offset(-12 + i * 8, 0, 9), Blocks.AIR.defaultBlockState(), 2);
            level.setBlock(o.offset(0, 16, 2), Blocks.AIR.defaultBlockState(), 2); return want(!early && n == 1, "early " + early + " relics " + n); });
        add("The relic shortens your ultimate's cooldown", M, () -> { level(80); p.getInventory().add(new ItemStack(com.mutationsmod.mutations.registry.ModContent.FIRST_RELIC.get())); }, 1, () -> {
            com.mutationsmod.mutations.ability.Omega.use(p); long left = ModAttachments.get(p).omegaReady() - level.getGameTime(), full = com.mutationsmod.mutations.ability.Omega.cooldown(ModAttachments.get(p)); return want(Math.abs(left - full * 0.7) < 5, "left " + left + " of " + full); });
        add("Lifts go up and come back down", M, () -> { level.setBlock(o.offset(0, -1, 0), com.mutationsmod.mutations.registry.ModContent.LIFT.get().defaultBlockState(), 2); level.setBlock(o.offset(0, 40, 0), com.mutationsmod.mutations.registry.ModContent.LIFT.get().defaultBlockState(), 2); }, 1, () -> {
            touch(o.offset(0, -1, 0)); double up = p.getY(); touch(o.offset(0, 40, 0)); double down = p.getY(); level.setBlock(o.offset(0, -1, 0), Blocks.STONE.defaultBlockState(), 2); level.setBlock(o.offset(0, 40, 0), Blocks.AIR.defaultBlockState(), 2);
            return want(up == o.getY() + 41 && down == o.getY(), "up " + (up - o.getY()) + " down " + (down - o.getY())); });
        add("Survivors wait until it's safe, then thank you", M, () -> { p.setData(ModAttachments.HAVEN, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.SURVIVOR, 0, 2); }, 2, () -> {
            var bad = mob(com.mutationsmod.mutations.registry.ModContent.FAILED_EXPERIMENT.get(), 0, 9, false); ((Mob) z).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); boolean waited = z.isAlive(); bad.discard();
            ((Mob) z).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); return want(waited && z.isRemoved() && com.mutationsmod.mutations.entity.HavenMutant.rescued(p) == 1 && p.getInventory().countItem(Items.EMERALD) == 4, "waited " + waited + " rescued " + com.mutationsmod.mutations.entity.HavenMutant.rescued(p)); });
        add("Rescuing four people opens better trades", M, () -> { p.setData(ModAttachments.HAVEN, com.mutationsmod.mutations.data.HavenData.EMPTY); z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.QUARTERMASTER, 0, 2); }, 2, () -> {
            var hm = (com.mutationsmod.mutations.entity.HavenMutant) z; hm.interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); int was = hm.getOffers().size(); p.closeContainer(); hm.setTradingPlayer(null);
            for (int i = 0; i < 4; i++) resident(com.mutationsmod.mutations.entity.HavenMutant.Role.CAPTIVE, 1, 2).interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO);
            hm.interact(p, InteractionHand.MAIN_HAND, net.minecraft.world.phys.Vec3.ZERO); int now = hm.getOffers().size(); p.closeContainer(); hm.discard(); p.setData(ModAttachments.HAVEN, com.mutationsmod.mutations.data.HavenData.EMPTY); return want(was == 5 && now == 8, "was " + was + " now " + now); });
        add("Black Market dealers have something to sell", M, () -> { z = resident(com.mutationsmod.mutations.entity.HavenMutant.Role.BLACK_MARKET_DEALER, 0, 2); }, 2, () -> { int n = ((com.mutationsmod.mutations.entity.HavenMutant) z).getOffers().size(); z.discard(); return want(n >= 3, "offers " + n); });
    }
    private static int fightOn;

    private static void conjurerCases() {
        Mutation C = Mutation.CONJURER;
        var CP = com.mutationsmod.mutations.ability.extra.ConjurerPower.SPIRITS;
        for (int i = 0; i < CP.size(); i++) {
            int n = i;
            var k = CP.get(i);
            add("Conjure calls the " + k.title, C, () -> { level(80); }, 2, () -> { var s2 = spirit(n); return want(s2 != null && s2.kind() == k && s2.getBbHeight() > 0.9, "got " + (s2 == null ? null : s2.kind())); });
            if (k == com.mutationsmod.mutations.entity.SpiritBeast.Kind.LANTERN_STAG) continue;
            add(k.title + " fights on its own", C, () -> { level(80); spirit(n); z = mob(EntityTypes.HUSK, 0, 5, true); z.setHealth(z.getMaxHealth()); }, 160, () -> want(!z.isAlive() || lost(z) > 3, "lost " + lost(z)));
            add(k.title + "'s big move lands", C, () -> { level(80); spirit(n); z = mob(EntityTypes.IRON_GOLEM, 0, 5, false); }, 3, () -> { var s2 = com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).get(0); s2.bigMove(level, p, z); return want(lost(z) > 2 || k == com.mutationsmod.mutations.entity.SpiritBeast.Kind.THORNBACK_BEAR, "lost " + lost(z)); });
        }
        add("Lantern Stag heals its Conjurer", C, () -> { level(80); spirit(4); p.setHealth(6); }, 90, () -> want(p.getHealth() > 7, "hp " + p.getHealth()));
        add("Two spirits at most, and a third replaces the oldest", C, () -> { level(80); spirit(0); }, 3, () -> { spirit(1); spirit(5); var l = com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p); return want(l.size() == 2 && l.stream().noneMatch(x -> x.kind() == CP.get(0)), "out " + l.stream().map(x -> x.kind().title).toList()); });
        add("Third Bond allows three", C, () -> { give(p, C, Secondary.THIRD_BOND); level(80); spirit(0); }, 3, () -> { spirit(1); spirit(5); return want(com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).size() == 3, "out " + com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).size()); });
        add("Spirits stay locked until their level", C, () -> level(9), 2, () -> { com.mutationsmod.mutations.ability.extra.ConjurerPower.choose(p, 5); boolean locked = com.mutationsmod.mutations.ability.extra.ConjurerPower.chosen(ModAttachments.get(p)) != CP.get(5); com.mutationsmod.mutations.ability.extra.ConjurerPower.choose(p, 2); return want(locked && com.mutationsmod.mutations.ability.extra.ConjurerPower.chosen(ModAttachments.get(p)) == CP.get(2), "locked " + locked); });
        add("Conjure again sends a spirit home", C, () -> { level(5); spirit(0); }, 3, () -> { use(ActiveAbility.CONJURE); return want(com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).isEmpty(), "still out"); });
        add("A fallen spirit costs 2 hearts and must recover", C, () -> { level(5); spirit(0); p.setHealth(20); }, 3, () -> { com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).get(0).hurtServer(level, level.damageSources().genericKill(), 9999f); float hp = p.getHealth(); boolean again = use(ActiveAbility.CONJURE); return want(hp == 16 && !again, "hp " + hp + " again " + again); });
        add("A fallen spirit can't kill you", C, () -> { level(5); spirit(0); p.setHealth(2); }, 3, () -> { com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).get(0).hurtServer(level, level.damageSources().genericKill(), 9999f); return want(p.isAlive() && p.getHealth() == 1, "hp " + p.getHealth()); });
        add("Conjurer's own hits are weaker", C, () -> z = mob(EntityTypes.IRON_GOLEM, 0, 2, false), 25, () -> { p.attack(z); return want(lost(z) > 0.4f && lost(z) < 0.75f, "lost " + lost(z)); });
        add("Spirits never hurt players", C, () -> { level(80); spirit(5); q.teleportTo(o.getX() + 0.5, o.getY(), o.getZ() + 3.5); }, 5, () -> { var s2 = com.mutationsmod.mutations.ability.extra.ConjurerPower.out(p).get(0); s2.setTarget(q); q.damageCooldownTime = 0; s2.doHurtTarget(level, q); return want(lost(q) == 0 && s2.getTarget() != q, "lost " + lost(q)); });
        add("Spirit Ride carries you, then ends", C, () -> { give(p, C, Secondary.SPIRIT_RIDE); level(80); spirit(1); }, 3, () -> { boolean a = use(ActiveAbility.SPIRIT_RIDE); boolean on = p.getVehicle() != null; Powers.clearTimer(p, "spirit_ride"); ExtraPowers.tick(p, ModAttachments.get(p)); return want(a && on && p.getVehicle() == null, "used " + a + " riding " + on); });
        add("Trade Places swaps you", C, () -> { give(p, C, Secondary.TRADE_PLACES); level(80); spirit(5).teleportTo(o.getX() + 0.5, o.getY(), o.getZ() + 8.5); }, 1, () -> { use(ActiveAbility.TRADE_PLACES); return want(p.getZ() > o.getZ() + 5, "z " + (p.getZ() - o.getZ())); });
        add("Command aims past a spirit in the way", C, () -> { level(80); spirit(1).teleportTo(o.getX() + 0.5, o.getY(), o.getZ() + 2.5); z = mob(EntityTypes.IRON_GOLEM, 0, 8, false); p.setYRot(0); p.setXRot(0); }, 1, () -> want(use(ActiveAbility.SPIRIT_COMMAND), "refused"));
        add("The Great Wyrm burns enemies", C, () -> { level(80); z = mob(EntityTypes.HUSK, 3, 6, false); ExtraPowers.ultimate(p, ModAttachments.get(p), C); }, 100, () -> want(!z.isAlive() || lost(z) > 5, "lost " + lost(z)));
    }

    private static com.mutationsmod.mutations.ability.extra.TransformerPower.Form form() { return com.mutationsmod.mutations.ability.extra.TransformerPower.form(ModAttachments.get(p)); }

    /** Runs the first tick, which is when a new Transformer gets the Wolf and full Stability. */
    private static void genes() { ExtraPowers.of(Mutation.TRANSFORMER).tick(p, ModAttachments.get(p), 1); }

    private static void transformerCases() {
        Mutation T = Mutation.TRANSFORMER;
        var FORMS = com.mutationsmod.mutations.ability.extra.TransformerPower.LEARNABLE;
        var WOLF = FORMS.get(0);
        add("Transformer starts with the Wolf", T, () -> { genes(); use(ActiveAbility.TRANSFORM); }, 8, () -> { return want( form() == WOLF && p.getBbHeight() < 1.3, "form " + form() + " height " + p.getBbHeight()); });
        add("Transform again returns you to human", T, () -> genes(), 3, () -> { use(ActiveAbility.TRANSFORM); boolean wolf = form() == WOLF; use(ActiveAbility.TRANSFORM); return want(wolf && form() == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN && p.getBbHeight() > 1.7, "form " + form() + " height " + p.getBbHeight()); });
        add("Three creepers teach the Creeper form", T, () -> genes(), 3, () -> { boolean early = false; for (int i = 0; i < 3; i++) { early |= com.mutationsmod.mutations.ability.extra.TransformerPower.knows(ModAttachments.get(p), FORMS.get(2)); mob(EntityTypes.CREEPER, 0, 3, false).hurtServer(level, hitBy(p), 999f); }
            return want(!early && com.mutationsmod.mutations.ability.extra.TransformerPower.knows(ModAttachments.get(p), FORMS.get(2)), "early " + early + " dna " + com.mutationsmod.mutations.ability.extra.TransformerPower.dna(ModAttachments.get(p), FORMS.get(2))); });
        for (int i = 0; i < FORMS.size(); i++) {
            int n = i;
            var f = FORMS.get(i);
            add(f.title + " form: body and power", T, () -> { genes(); Kit.setMeter(p, "dna_" + f.id(), 3); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, n); }, 3, () -> {
                boolean a = use(ActiveAbility.TRANSFORM);
                z = mob(EntityTypes.IRON_GOLEM, 0, 3, false);
                p.setYRot(0); p.setXRot(0); p.setYHeadRot(0);
                boolean b = use(ActiveAbility.FORM_POWER);
                return want(a && b && form() == f, "changed " + a + " power " + b + " form " + form()); });
        }
        add("Creeper blast hurts mobs, not you or blocks", T, () -> { genes(); Kit.setMeter(p, "dna_creeper", 3); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, 2); level.setBlock(o.offset(2, 0, 0), Blocks.STONE.defaultBlockState(), 2); z = mob(EntityTypes.IRON_GOLEM, 0, 3, false); use(ActiveAbility.TRANSFORM); use(ActiveAbility.FORM_POWER); }, 30, () -> { boolean kept = level.getBlockState(o.offset(2, 0, 0)).is(Blocks.STONE); level.setBlock(o.offset(2, 0, 0), Blocks.AIR.defaultBlockState(), 2); return want(lost(z) > 7.5 && lost(p) == 0 && kept && form() == FORMS.get(2), "mob " + lost(z) + " me " + lost(p) + " block " + kept); });
        add("Guardian laser goes through armor", T, () -> { genes(); Kit.setMeter(p, "dna_guardian", 3); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, 4); z = mob(EntityTypes.IRON_GOLEM, 0, 5, false); use(ActiveAbility.TRANSFORM); p.setYRot(0); p.setXRot(-8); use(ActiveAbility.FORM_POWER); }, 30, () -> want(lost(z) > 8 && form() == FORMS.get(4), "lost " + lost(z) + " form " + form()));
        add("Phantom form can fly, and loses it after", T, () -> { genes(); Kit.setMeter(p, "dna_phantom", 3); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, 3); }, 3, () -> { use(ActiveAbility.TRANSFORM); boolean fly = p.getAttributeValue(net.neoforged.neoforge.common.NeoForgeMod.CREATIVE_FLIGHT) > 0; float max = p.getMaxHealth(); use(ActiveAbility.TRANSFORM); return want(fly && max == 10 && p.getAttributeValue(net.neoforged.neoforge.common.NeoForgeMod.CREATIVE_FLIGHT) <= 0 && p.getMaxHealth() == 20, "fly " + fly + " max " + max); });
        add("Stability runs out and wears you out", T, () -> { genes(); use(ActiveAbility.TRANSFORM); Kit.setMeter(p, "stability", 5); }, 25, () -> { boolean blocked = !use(ActiveAbility.TRANSFORM); return want(form() == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN && blocked && p.hasEffect(MobEffects.SLOWNESS), "form " + form() + " blocked " + blocked); });
        add("Weapons don't help a form, except the Gene Claw", T, () -> { genes(); use(ActiveAbility.TRANSFORM); p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.NETHERITE_SWORD)); z = mob(EntityTypes.IRON_GOLEM, 0, 2, false); }, 30, () -> { p.attack(z); return want(lost(z) > 4 && lost(z) < 7, "lost " + lost(z)); });
        add("Gene Claw adds to a form's hit", T, () -> { genes(); use(ActiveAbility.TRANSFORM); p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModWeapons.GENE_CLAW.get())); z = mob(EntityTypes.IRON_GOLEM, 0, 2, false); }, 30, () -> { p.attack(z); return want(lost(z) > 9, "lost " + lost(z)); });
        add("Suppression turns you human", T, () -> { genes(); use(ActiveAbility.TRANSFORM); Suppression.apply(p, 60, false); }, 5, () -> want(form() == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN && p.getBbHeight() > 1.7, "form " + form()));
        add("Hybrid uses two powers", T, () -> { give(p, T, Secondary.HYBRID); ExtraPowers.tick(p, ModAttachments.get(p)); Kit.setMeter(p, "dna_iron_golem", 3); use(ActiveAbility.TRANSFORM); com.mutationsmod.mutations.ability.extra.TransformerPower.choose(p, 5); }, 3, () -> { boolean a = use(ActiveAbility.HYBRID); z = mob(EntityTypes.IRON_GOLEM, 0, 2.5, false); p.setYRot(0); p.setXRot(0); use(ActiveAbility.FORM_POWER); return want(a && lost(z) > 6, "used " + a + " lost " + lost(z)); });
        add("Apex Chimera flies, hits hard and ends", T, () -> { ExtraPowers.tick(p, ModAttachments.get(p)); ExtraPowers.ultimate(p, ModAttachments.get(p), T); }, 5, () -> { boolean up = form() == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.CHIMERA && p.getMaxHealth() == 40; Powers.clearTimer(p, "apex"); ExtraPowers.tick(p, ModAttachments.get(p)); return want(up && form() == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN, "up " + up + " after " + form()); });
    }

    private static void loreCases() {
        var SELF = com.mutationsmod.mutations.ability.extra.Spells.Aim.SELF;
        var OTHER = com.mutationsmod.mutations.ability.extra.Spells.Aim.OTHER;
        var WORLD = com.mutationsmod.mutations.ability.extra.Spells.Aim.WORLD;
        Mutation LK = Mutation.LORE_KEEPER;
        add("Lore Keeper starts with 3 spells and 14 health", LK, () -> { }, 3, () -> want(LoreKeeperPower.grimoire(ModAttachments.get(p)).size() == 3 && p.getMaxHealth() == 14f,
                LoreKeeperPower.grimoire(ModAttachments.get(p)) + " hp " + p.getMaxHealth()));
        add("Inscribe writes and teaches a book", LK, () -> { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.BOOK)); p.experienceLevel = 30; before = use(ActiveAbility.INSCRIBE) ? 1 : 0; }, 1,
                () -> want(before == 1 && p.getInventory().countItem(Items.ENCHANTED_BOOK) == 1 && p.experienceLevel == 25, "books " + p.getInventory().countItem(Items.ENCHANTED_BOOK) + " levels " + p.experienceLevel));
        add("Studying a book teaches its spell and uses it up", LK, () -> { }, 3, () -> { ItemStack b = book("mending", 1); LoreKeeperPower.study(p, b); var page = LoreKeeperPower.open(ModAttachments.get(p));
                return want(b.isEmpty() && page != null && page.getKey().equals("mending"), "left " + b + ", page " + page); });
        add("Every enchantment in the game has a spell", LK, () -> { }, 1, () -> { List<String> missing = new ArrayList<>();
                level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT).listElements().forEach(e -> { if (!com.mutationsmod.mutations.ability.extra.Spells.known(e.key().identifier().getPath())) missing.add(e.key().identifier().getPath()); });
                return want(missing.isEmpty(), "missing " + missing); });
        add("Casting spends Ink and stops when it's empty", LK, () -> { }, 3, () -> { z = mob(EntityTypes.IRON_GOLEM, 0, 4, false); int ink = meter("ink"); boolean a = spell("flame", OTHER, z, null); int after = meter("ink"); Kit.setMeter(p, "ink", 2);
                boolean b = spell("flame", OTHER, z, null); return want(a && !b && after < ink, "first " + a + " ink " + ink + "->" + after + " broke " + b); });
        add("Weapon rune goes off under a mob", LK, () -> { p.setXRot(55); turn("flame"); before = ExtraPowers.of(LK).weaponUse(p, ModAttachments.get(p), new ItemStack(ModWeapons.SPELLQUILL.get())) ? 1 : 0;
                z = mob(EntityTypes.HUSK, 0, 1.2, false); }, 10, () -> want(before == 1 && lost(z) > 1, "placed " + before + " lost " + lost(z)));
        add("Endless Library hits every enemy for free", LK, () -> { z = mob(EntityTypes.HUSK, 3, 3, false); before = mob(EntityTypes.HUSK, -3, 3, false).getId(); ExtraPowers.ultimate(p, ModAttachments.get(p), LK); spell("power", OTHER, z, null); }, 2,
                () -> { LivingEntity other = (LivingEntity) level.getEntity((int) before); return want((other == null || lost(other) > 2) && meter("ink") >= 99, "other lost " + (other == null ? "all" : lost(other)) + " ink " + meter("ink")); });

        // What the headline spells promise.
        add("Protection gives absorption", LK, () -> spell("protection", SELF, null, null), 2, () -> want(p.getAbsorptionAmount() > 0, "none"));
        add("Projectile Protection bounces arrows", LK, () -> { spell("projectile_protection", SELF, null, null); var a = new net.minecraft.world.entity.projectile.arrow.Arrow(level, p.getX(), p.getY() + 1, p.getZ() + 4, new ItemStack(Items.ARROW), null); a.setDeltaMovement(0, 0.05, -1.5); level.addFreshEntity(a); }, 12, () -> want(lost(p) == 0, "lost " + lost(p)));
        add("Thorns answers a hit once", LK, () -> { z = mob(EntityTypes.HUSK, 0, 2, false); spell("thorns", SELF, null, null); hurt(p, hitBy(z), 3); }, 1, () -> want(lost(z) > 2 && lost(z) < 9, "lost " + lost(z)));
        add("Two Thorns casters don't loop", LK, () -> { give(q, LK); spell("thorns", SELF, null, null); Marks.set(q, "sp_thorns", level.getGameTime() + 200, 4); hurt(q, hitBy(p), 2); }, 1, () -> want(lost(p) <= 4.1f, "lost " + lost(p)));
        add("Sharpness adds damage", LK, () -> { z = mob(EntityTypes.IRON_GOLEM, 0, 2, false); spell("sharpness", SELF, null, null); }, 25, () -> { p.attack(z); return want(lost(z) >= 4, "lost " + lost(z)); });
        add("Smite crushes undead", LK, () -> { z = mob(EntityTypes.HUSK, 0, 4, false); spell("smite", OTHER, z, null); }, 1, () -> want(!z.isAlive() || lost(z) > 12, "lost " + lost(z)));
        add("Frost Walker freezes the target", LK, () -> { z = mob(EntityTypes.HUSK, 0, 4, true); spell("frost_walker", OTHER, z, null); }, 30, () -> want(z.hasEffect(MobEffects.SLOWNESS) && z.distanceToSqr(p) > 9, "dist " + z.distanceTo(p)));
        add("Channeling calls lightning", LK, () -> { z = mob(EntityTypes.HUSK, 0, 5, false); spell("channeling", OTHER, z, null); }, 5, () -> want(lost(z) > 4 || !z.isAlive(), "lost " + lost(z)));
        add("Loyalty turns a mob on its friends", LK, () -> { z = mob(EntityTypes.HUSK, 2, 3, true); mob(EntityTypes.HUSK, 5, 3, false); spell("loyalty", OTHER, z, null); }, 40, () -> want(z.getTarget() != null && z.getTarget() != p, "target " + z.getTarget()));
        add("Loyalty brings you back", LK, () -> { spell("loyalty", SELF, null, null); p.teleportTo(o.getX() + 10.5, o.getY(), o.getZ() + 0.5); spell("loyalty", SELF, null, null); }, 1, () -> want(p.getX() < o.getX() + 2, "at " + p.position()));
        add("Curse of Vanishing erases weak mobs only", LK, () -> { z = mob(EntityTypes.HUSK, 0, 4, false); before = z.getId(); var weak = EntityTypes.HUSK.create(level, EntitySpawnReason.COMMAND); weak.snapTo(o.getX() + 2.5, o.getY(), o.getZ() + 3.5, 0, 0); weak.setNoAi(true); level.addFreshEntity(weak); spell("vanishing_curse", OTHER, weak, null); spell("vanishing_curse", OTHER, z, null);
                z = weak; }, 1, () -> want(z.isRemoved() && level.getEntity((int) before) != null, "weak removed " + z.isRemoved()));
        add("Curse of Vanishing hides a wall, then it returns", LK, () -> { level.setBlock(o.offset(0, 0, 4), Blocks.STONE.defaultBlockState(), 3); spell("vanishing_curse", WORLD, null, o.offset(0, 0, 4)); before = level.getBlockState(o.offset(0, 0, 4)).isAir() ? 1 : 0; }, 110,
                () -> want(before == 1 && level.getBlockState(o.offset(0, 0, 4)).is(Blocks.STONE), "hidden " + before));
        add("Efficiency digs a tunnel", LK, () -> { for (BlockPos b : BlockPos.betweenClosed(o.offset(-2, 0, 4), o.offset(2, 4, 9))) level.setBlock(b, Blocks.STONE.defaultBlockState(), 2);
                LoreKeeperPower.castAt(p, ModAttachments.get(p), List.of(java.util.Map.entry("efficiency", 3)), WORLD, null, o.offset(0, 1, 4), net.minecraft.core.Direction.NORTH); }, 1,
                () -> { int air = 0; for (BlockPos b : BlockPos.betweenClosed(o.offset(-1, 0, 4), o.offset(1, 2, 8))) if (level.getBlockState(b).isAir()) air++; for (BlockPos b : BlockPos.betweenClosed(o.offset(-2, 0, 4), o.offset(2, 4, 9))) level.setBlock(b, Blocks.AIR.defaultBlockState(), 2); return want(air == 45, "air " + air); });
        add("Silk Touch lifts a block whole", LK, () -> { level.setBlock(o.offset(0, 0, 4), Blocks.DIAMOND_ORE.defaultBlockState(), 3); spell("silk_touch", WORLD, null, o.offset(0, 0, 4)); }, 1, () -> want(p.getInventory().countItem(Items.DIAMOND_ORE) == 1, "none"));
        add("Unbreaking keeps gear from wearing", LK, () -> { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.IRON_SWORD)); spell("unbreaking", SELF, null, null); }, 4, () -> { p.getMainHandItem().setDamageValue(50); SpellEvents.tickLevel(level); return want(p.getMainHandItem().getDamageValue() == 0, "damage " + p.getMainHandItem().getDamageValue()); });
        add("Curse of Binding keeps your items", LK, () -> { p.getInventory().add(new ItemStack(Items.DIAMOND, 7)); spell("binding_curse", SELF, null, null); hurt(p, level.damageSources().generic(), 500); }, 3,
                () -> { int dropped = level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new AABB(o).inflate(20), i -> i.getItem().is(Items.DIAMOND)).size(); return want(!p.isAlive() && dropped == 0, "alive " + p.isAlive() + " dropped " + dropped); });
        add("Friendly fire: attack spells spare your pet", LK, () -> { var wolf = mob(EntityTypes.WOLF, 0, 3, false); wolf.tame(p); z = wolf; before = spell("power", OTHER, z, null) ? 1 : 0; }, 1, () -> want(before == 0 && lost(z) == 0, "lost " + lost(z)));

        // And every other spell runs in all three directions without breaking.
        level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT).listElements().forEach(e -> {
            String id = e.key().identifier().getPath();
            add("Spell on yourself: " + id, LK, () -> { p.setItemInHand(InteractionHand.MAIN_HAND, hurtSword()); before = spell(id, SELF, null, null) ? 1 : 0; }, 30, () -> want(before == 1, "did nothing"));
            add("Spell on a mob: " + id, LK, () -> { z = id.equals("fortune") ? mob(EntityTypes.VILLAGER, 0, 4, true) : mob(EntityTypes.HUSK, 0, 4, true); if (id.equals("silk_touch") || !com.mutationsmod.mutations.ability.extra.Spells.known(id)) z.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.IRON_SWORD));
                    if (id.equals("mending")) { z.discard(); z = mob(EntityTypes.COW, 0, 4, true); z.setHealth(2); }
                    LivingEntity t = id.equals("infinity") ? q : z; before = id.equals("vanishing_curse") ? 1 : spell(id, OTHER, t, null) ? 1 : 0; }, 30, () -> want(before == 1, "did nothing"));
            add("Spell on the world: " + id, LK, () -> { stage(id); mob(EntityTypes.HUSK, 1, 4, true); boolean ahead = id.equals("power") || id.equals("punch"); if (ahead) p.setXRot(22); before = ahead ? LoreKeeperPower.castAt(p, ModAttachments.get(p), List.of(java.util.Map.entry(id, 3)), WORLD, null, o.offset(0, 0, 4), net.minecraft.core.Direction.NORTH) ? 1 : 0 : spell(id, WORLD, null, o.offset(0, id.equals("frost_walker") || id.equals("soul_speed") ? -1 : 0, 4)) ? 1 : 0; }, 50, () -> { boolean ok = before == 1; for (BlockPos b : BlockPos.betweenClosed(o.offset(-6, 0, -2), o.offset(6, 6, 12))) level.setBlock(b, Blocks.AIR.defaultBlockState(), 2);
                    for (BlockPos b : BlockPos.betweenClosed(o.offset(-20, -1, -20), o.offset(20, -1, 20))) if (!level.getBlockState(b).is(Blocks.STONE)) level.setBlock(b, Blocks.STONE.defaultBlockState(), 2); if (id.equals("channeling")) level.getServer().setWeatherParameters(12000, 0, false, false); return want(ok, "did nothing"); });
        });
    }

    private static ItemStack hurtSword() {
        ItemStack s = new ItemStack(Items.IRON_SWORD);
        s.setDamageValue(100);
        return s;
    }

    private static void turn(String id) {
        ExtraPowers.of(Mutation.LORE_KEEPER).tick(p, ModAttachments.get(p), level.getGameTime());
        var all = LoreKeeperPower.grimoire(ModAttachments.get(p));
        for (int i = 0; i < all.size(); i++) if (all.get(i).getKey().equals(id)) LoreKeeperPower.openPage(p, i);
    }

    /** Puts down whatever a world spell needs to work on. */
    private static void stage(String id) {
        BlockPos at = o.offset(0, 0, 4);
        level.setBlock(at, (switch (id) {
            case "infinity", "binding_curse" -> Blocks.CHEST;
            case "quick_charge" -> Blocks.FURNACE;
            case "mending" -> Blocks.CRACKED_STONE_BRICKS;
            case "sharpness" -> Blocks.COBWEB;
            case "fortune" -> Blocks.IRON_ORE;
            case "power", "punch" -> Blocks.DIRT;
            case "luck_of_the_sea" -> Blocks.WATER;
            case "frost_walker", "soul_speed", "flame", "fire_aspect", "thorns", "impaling", "multishot", "aqua_affinity" -> Blocks.AIR;
            default -> Blocks.STONE;
        }).defaultBlockState(), 3);
        if (id.equals("looting")) level.addFreshEntity(new net.minecraft.world.entity.item.ItemEntity(level, o.getX() + 5, o.getY() + 1, o.getZ() + 5, new ItemStack(Items.APPLE)));
        if (id.equals("sweeping_edge")) {
            level.setBlock(at.below(), Blocks.FARMLAND.defaultBlockState(), 2);
            level.setBlock(at, ((net.minecraft.world.level.block.CropBlock) Blocks.WHEAT).getStateForAge(7), 2);
        }
    }

    private static void use2(ActiveAbility a, Secondary s) {
        give(p, s.base(), s);
        use(a);
    }

    // ------------------------------------------------------------------ running

    public static void tick(ServerLevel sl) {
        if (p == null || sl != level) return;
        for (ServerPlayer sp : new ServerPlayer[]{p, q}) {
            try { sp.doTick(); } catch (Throwable t) { MutationsMod.LOGGER.error("SELFTEST player tick crashed", t); }
        }
        if (fightOn > 0 && acted && com.mutationsmod.mutations.world.Challenges.cleared() < fightOn) {
            com.mutationsmod.mutations.world.Challenges.hurry();
            kill(com.mutationsmod.mutations.world.Challenges.mobs());
        }
        pc.outboundMessages().clear();
        qc.outboundMessages().clear();
        if (sl.getGameTime() < next) return;
        if (index >= CASES.size()) {
            MutationsMod.LOGGER.info("SELFTEST DONE: {} passed, {} failed", passed, failed);
            reset(null);
            level.getServer().getPlayerList().remove(p);
            level.getServer().getPlayerList().remove(q);
            p = q = null;
            return;
        }
        Case c = CASES.get(index);
        String problem = null;
        try {
            if (!acted) {
                if (!p.isAlive()) { level.getServer().getPlayerList().remove(p); p = login("SelfTestA", true); }
                if (!q.isAlive()) { level.getServer().getPlayerList().remove(q); q = login("SelfTestB", false); }
                reset(c.m);
                c.act.run();
                acted = true;
                next = sl.getGameTime() + c.ticks;
                if (c.ticks > 0) return;
            }
            problem = c.check.run();
        } catch (Throwable t) {
            problem = "CRASHED " + t;
            MutationsMod.LOGGER.error("SELFTEST {} crashed", c.name, t);
        }
        if (problem == null) { passed++; MutationsMod.LOGGER.info("SELFTEST PASS {}", c.name); }
        else { failed++; MutationsMod.LOGGER.warn("SELFTEST FAIL {}: {}", c.name, problem); }
        index++;
        acted = false;
        next = sl.getGameTime() + 2;
    }
}
