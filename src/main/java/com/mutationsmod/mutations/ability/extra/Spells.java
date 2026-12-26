package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.data.MutationData;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.npc.villager.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.entity.projectile.arrow.Arrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.WebBlock;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The Lore Keeper's spellbook. Every enchantment in Minecraft is a spell with three uses: on yourself, on someone
 * else, and on the world. Lasting effects are kept as marks on the target (see {@link Marks}); the event side of
 * those marks lives in {@link SpellEvents}.
 */
public final class Spells {
    private Spells() {}

    public enum Aim { SELF, OTHER, WORLD }

    /** One casting. {@code at} is the block aimed at and {@code open} the space in front of it. */
    public record Cast(ServerPlayer p, MutationData d, String id, int level, Aim aim, LivingEntity target, BlockPos at, BlockPos open, Direction face) {
        ServerLevel world() { return (ServerLevel) p.level(); }
        float scale() { return (0.7f + 0.3f * level) * Powers.power(d); }
        long now() { return p.level().getGameTime(); }
        /** Ticks for a lasting effect on yourself or an ally: longer with Footnotes. */
        int ticks(double seconds) { return (int) (seconds * 20 * (d.has(com.mutationsmod.mutations.mutation.Secondary.FOOTNOTES) ? 2 : 1)); }
        void hit(LivingEntity e, float base) { Powers.hurtStacking(p, e, base * scale()); }
        void mark(LivingEntity e, String key, int ticks, long value) { Marks.set(e, "sp_" + key, now() + ticks, value); }
        Vec3 spot() { return open == null ? p.position() : Vec3.atBottomCenterOf(open); }
        void fx(Vec3 v, ParticleOptions type, int n, double spread, double speed) { world().sendParticles(type, v.x, v.y, v.z, n, spread, spread, spread, speed); }
        void fx(LivingEntity e, ParticleOptions type, int n) { fx(e.getBoundingBox().getCenter(), type, n, 0.4, 0.05); }
        void beam(LivingEntity e, ParticleOptions type) { Powers.line(world(), p.getEyePosition().subtract(0, 0.2, 0).add(p.getLookAngle().scale(0.6)), e.getBoundingBox().getCenter(), type, 0.4); }
        List<LivingEntity> foesNear(Vec3 c, double r) {
            return world().getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(r), e -> e.isAlive() && foe(this.p, e) && e.position().distanceTo(c) <= r + 1);
        }
    }

    /** Spells that help whoever they're cast on. The rest are attacks. */
    private static final Set<String> HELPFUL = Set.of("protection", "fire_protection", "blast_protection", "projectile_protection", "depth_strider",
            "efficiency", "fortune", "unbreaking", "mending", "infinity", "quick_charge", "luck_of_the_sea");

    public static boolean helpful(String id) { return HELPFUL.contains(id) || !known(id); }

    /** True for Minecraft's own enchantments; anything else gets the generic "put it on the held item" spell. */
    public static boolean known(String id) { return Names.ALL.contains(id); }

    static final class Names {
        static final Set<String> ALL = Set.of("aqua_affinity", "bane_of_arthropods", "binding_curse", "blast_protection", "breach", "channeling", "density",
                "depth_strider", "efficiency", "feather_falling", "fire_aspect", "fire_protection", "flame", "fortune", "frost_walker", "impaling", "infinity",
                "knockback", "looting", "loyalty", "luck_of_the_sea", "lunge", "lure", "mending", "multishot", "piercing", "power", "projectile_protection",
                "protection", "punch", "quick_charge", "respiration", "riptide", "sharpness", "silk_touch", "smite", "soul_speed", "sweeping_edge",
                "swift_sneak", "thorns", "unbreaking", "vanishing_curse", "wind_burst");
    }

    /** A player's spells may hurt this: not their own allies, and other players only where PvP is on. */
    static boolean fair(ServerPlayer p, LivingEntity e) {
        if (e == p || Powers.friendly(p, e)) return false;
        return !(e instanceof Player o) || p.canHarmPlayer(o);
    }

    /** Something area spells should hit: a fair target that isn't a peaceful bystander or a player. */
    static boolean foe(ServerPlayer p, LivingEntity e) {
        return fair(p, e) && !(e instanceof Player) && (Powers.isHostile(e) || e instanceof Mob m && m.getTarget() == p);
    }

    // ------------------------------------------------------------------ helpers

    private static void aura(Cast c, LivingEntity holder, double radius, int ticks, int every, Consumer<Zones.Zone> tick) {
        Zones.add(c.world(), holder.position(), radius, ticks, c.p.getUUID(), z -> {
            if (!holder.isAlive() || holder.level() != z.level) return;
            z.center = holder.position();
            if (z.age() % every == 0) tick.accept(z);
        }, null);
    }

    private static void zone(Cast c, double radius, int ticks, int every, Consumer<Zones.Zone> tick) {
        Zones.add(c.world(), c.spot(), radius, ticks, c.p.getUUID(), z -> { if (z.age() % every == 0) tick.accept(z); }, null);
    }

    /** A temporary attribute change that undoes itself. */
    static void attribute(ServerLevel level, LivingEntity e, Holder<Attribute> a, String id, double amount, boolean percent, int ticks) {
        Identifier key = Powers.id("spell_" + id);
        Powers.modifier(e, a, key, amount, percent ? AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL : AttributeModifier.Operation.ADD_VALUE);
        long until = level.getGameTime() + ticks;
        Marks.set(e, "attr_" + id, until, 0);
        Powers.later(level, ticks + 1, () -> { if (!Marks.has(e, "attr_" + id)) Powers.modifier(e, a, key, 0, AttributeModifier.Operation.ADD_VALUE); });
    }

    private static void effect(LivingEntity e, Holder<net.minecraft.world.effect.MobEffect> effect, int ticks, int amp) {
        e.addEffect(new MobEffectInstance(effect, ticks, amp, false, true, true));
    }

    private static void ring(ServerLevel level, Vec3 c, double r, ParticleOptions type, double y) {
        for (int i = 0; i < 24; i++) {
            double a = i * Math.PI / 12;
            level.sendParticles(type, c.x + Math.cos(a) * r, c.y + y, c.z + Math.sin(a) * r, 1, 0.03, 0.03, 0.03, 0);
        }
    }

    /** Blocks of an upright wall facing the caster. */
    private static List<BlockPos> wall(Cast c, int half, int height) {
        Direction side = c.p.getDirection().getClockWise();
        List<BlockPos> out = new ArrayList<>();
        for (int i = -half; i <= half; i++) for (int y = 0; y < height; y++) out.add(c.open.relative(side, i).above(y));
        return out;
    }

    /** Blocks a spell may break or move: nothing unbreakable, very hard, holding items, or protected. */
    private static boolean breakable(Cast c, BlockPos b, float maxHardness) {
        ServerLevel w = c.world();
        BlockState s = w.getBlockState(b);
        float h = s.getDestroySpeed(w, b);
        return !s.isAir() && s.getFluidState().isEmpty() && h >= 0 && h <= maxHardness && w.getBlockEntity(b) == null && c.p.mayInteract(w, b)
                && !SpellEvents.warded(w, b, null);
    }

    /** Blocks of the tunnel mouth, {@code depth} deep, going the way the caster faces the wall. */
    private static List<BlockPos> bore(Cast c, int depth) {
        Direction in = c.face.getOpposite();
        List<BlockPos> out = new ArrayList<>();
        for (int k = 0; k < depth; k++) {
            for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) {
                BlockPos q = c.at.relative(in, k);
                q = switch (in.getAxis()) {
                    case X -> q.offset(0, a, b);
                    case Y -> q.offset(a, 0, b);
                    case Z -> q.offset(a, b, 0);
                };
                out.add(q);
            }
        }
        return out;
    }

    /** Where each caster's Loyalty spell will bring them back to. */
    record Anchor(ResourceKey<net.minecraft.world.level.Level> dimension, Vec3 at) {}
    static final Map<UUID, Anchor> ANCHORS = new HashMap<>();

    // ------------------------------------------------------------------ casting

    /** Casts one spell. False if it couldn't do anything there (no Ink is spent). */
    public static boolean cast(Cast c) {
        ServerLevel w = c.world();
        if (c.aim == Aim.OTHER && !helpful(c.id) && !c.id.equals("respiration") && !fair(c.p, c.target)) return false;
        boolean done = switch (c.aim) {
            case SELF -> self(c, w, c.p);
            case OTHER -> other(c, w, c.target);
            case WORLD -> world(c, w);
        };
        if (done) c.fx(c.p.position().add(0, 1.2, 0), ParticleTypes.ENCHANT, 25, 0.5, 0.6);
        return done;
    }

    private static boolean self(Cast c, ServerLevel w, ServerPlayer p) {
        int L = c.level;
        switch (c.id) {
            case "protection" -> {
                effect(p, MobEffects.ABSORPTION, c.ticks(30), L);
                aura(c, p, 1.2, c.ticks(3), 5, z -> ring(w, z.center, 1.1, ParticleTypes.ENCHANTED_HIT, 0.3 + z.age() % 20 * 0.08));
            }
            case "fire_protection" -> { p.clearFire(); effect(p, MobEffects.FIRE_RESISTANCE, c.ticks(30), 0); }
            case "blast_protection" -> c.mark(p, "blastproof", c.ticks(20), 0);
            case "projectile_protection" -> c.mark(p, "deflect", c.ticks(15), 0);
            case "feather_falling" -> effect(p, MobEffects.SLOW_FALLING, c.ticks(15), 0);
            case "thorns" -> c.mark(p, "thorns", c.ticks(20), 1 + L);
            case "respiration" -> { p.setAirSupply(p.getMaxAirSupply()); effect(p, MobEffects.WATER_BREATHING, c.ticks(60), 0); }
            case "aqua_affinity" -> attribute(w, p, Attributes.SUBMERGED_MINING_SPEED, "aqua", 0.8, false, c.ticks(60));
            case "depth_strider" -> effect(p, MobEffects.DOLPHINS_GRACE, c.ticks(30), 0);
            case "frost_walker" -> aura(c, p, 0, c.ticks(20), 2, z -> {
                for (BlockPos b : BlockPos.betweenClosed(p.blockPosition().offset(-2, -1, -2), p.blockPosition().offset(2, -1, 2))) {
                    BlockState s = w.getBlockState(b);
                    if (!w.getBlockState(b.above()).isAir()) continue;
                    if (s.is(Blocks.WATER)) Powers.freezeTemporary(w, b, Blocks.PACKED_ICE.defaultBlockState(), 60);
                    else if (s.is(Blocks.LAVA)) Powers.freezeTemporary(w, b, Blocks.BASALT.defaultBlockState(), 60);
                }
            });
            case "soul_speed" -> { effect(p, MobEffects.SPEED, c.ticks(15), 2); aura(c, p, 0, c.ticks(15), 5, z -> c.fx(z.center, ParticleTypes.SOUL, 1, 0.2, 0.02)); }
            case "swift_sneak" -> { attribute(w, p, Attributes.SNEAKING_SPEED, "sneak", 0.6, false, c.ticks(30)); c.mark(p, "quiet", c.ticks(30), 0); }
            case "sharpness" -> c.mark(p, "sharp", c.ticks(20), 1 + L);
            case "smite" -> aura(c, p, 2.5, c.ticks(20), 10, z -> { for (LivingEntity e : c.foesNear(z.center, 2)) if (Kit.isUndead(e)) { c.hit(e, 2); e.igniteForSeconds(4); c.fx(e, ParticleTypes.END_ROD, 6); } });
            case "bane_of_arthropods" -> c.mark(p, "spiderfriend", c.ticks(60), 0);
            case "knockback" -> { Vec3 v = p.getLookAngle(); Powers.impulse(p, new Vec3(v.x, Math.max(0.15, v.y), v.z).scale(1.2 + 0.25 * L), true); c.mark(p, "nofall", 60, 0); }
            case "fire_aspect" -> c.mark(p, "flamefists", c.ticks(20), 2 + 2L * L);
            case "looting" -> c.mark(p, "looting", c.ticks(30), L);
            case "sweeping_edge" -> {
                for (LivingEntity e : c.foesNear(p.position(), 4)) { c.hit(e, 5); Powers.knockAway(e, p.position(), 0.6, 0.2); }
                for (int i = 0; i < 8; i++) c.fx(p.position().add(Math.cos(i * 0.785) * 2.2, 1, Math.sin(i * 0.785) * 2.2), ParticleTypes.SWEEP_ATTACK, 1, 0, 0);
                Powers.sound(p, SoundEvents.PLAYER_ATTACK_SWEEP, 1.2f, 0.8f);
            }
            case "efficiency" -> effect(p, MobEffects.HASTE, c.ticks(30), Math.min(4, L));
            case "silk_touch" -> c.mark(p, "silk", c.ticks(120), 20);
            case "fortune" -> c.mark(p, "fortune", c.ticks(30), L);
            case "unbreaking" -> SpellEvents.preserve(p, c.ticks(60));
            case "mending" -> {
                boolean any = false;
                for (EquipmentSlot s : EquipmentSlot.values()) {
                    ItemStack i = p.getItemBySlot(s);
                    if (!i.isDamaged()) continue;
                    i.setDamageValue(Math.max(0, i.getDamageValue() - Math.max(10, i.getMaxDamage() / 10)));
                    any = true;
                }
                if (!any) return false;
            }
            case "power" -> c.mark(p, "power", c.ticks(20), 1 + L);
            case "punch" -> aura(c, p, 3, c.ticks(8), 8, z -> { for (LivingEntity e : c.foesNear(z.center, 3)) Powers.knockAway(e, z.center, 0.9, 0.3); ring(w, z.center, 2.5, ParticleTypes.CLOUD, 0.3); });
            case "flame" -> aura(c, p, 3, c.ticks(8), 6, z -> { ring(w, z.center, 2.4, ParticleTypes.FLAME, 0.4); for (LivingEntity e : c.foesNear(z.center, 3)) { e.igniteForSeconds(4); if (z.age() % 18 == 0) c.hit(e, 2); } });
            case "infinity" -> Kit.setMeter(p, LoreKeeperPower.FREE, 5);
            case "multishot" -> c.mark(p, "triple", c.ticks(30), 0);
            case "piercing" -> c.mark(p, "pierce", c.ticks(20), 0);
            case "quick_charge" -> c.mark(p, "quick", c.ticks(15), 0);
            case "channeling" -> aura(c, p, 6, c.ticks(10), 15, z -> {
                List<LivingEntity> foes = c.foesNear(z.center, 6);
                for (LivingEntity e : foes.subList(0, Math.min(3, foes.size()))) { c.hit(e, 3); Powers.line(w, p.getBoundingBox().getCenter(), e.getBoundingBox().getCenter(), ParticleTypes.ELECTRIC_SPARK, 0.3); }
            });
            case "loyalty" -> {
                Anchor a = ANCHORS.remove(p.getUUID());
                if (a != null && a.dimension.equals(w.dimension())) {
                    c.fx(p, ParticleTypes.REVERSE_PORTAL, 30);
                    Powers.teleport(p, a.at);
                    Powers.sound(p, SoundEvents.TRIDENT_RETURN, 1.5f, 0.9f);
                } else {
                    ANCHORS.put(p.getUUID(), new Anchor(w.dimension(), p.position()));
                    p.sendOverlayMessage(net.minecraft.network.chat.Component.literal("Spot marked. Cast Loyalty on yourself again to return here."));
                }
            }
            case "riptide" -> { Powers.impulse(p, new Vec3(0, 1.1 + 0.25 * L, 0), true); c.mark(p, "nofall", 200, 0); c.fx(p.position(), ParticleTypes.SPLASH, 40, 0.5, 0.2); }
            case "impaling" -> c.mark(p, "impale", c.ticks(20), 2L * L);
            case "density" -> {
                Powers.impulse(p, new Vec3(0, -2.5, 0), true);
                c.mark(p, "nofall", 80, 0);
                boolean[] landed = {false};
                aura(c, p, 0, 80, 1, z -> {
                    if (landed[0] || !p.onGround()) return;
                    landed[0] = true;
                    for (LivingEntity e : c.foesNear(p.position(), 5)) { c.hit(e, 6); Powers.knockAway(e, p.position(), 0.7, 0.4); }
                    c.fx(p.position(), ParticleTypes.EXPLOSION, 3, 1, 0);
                    Powers.sound(p, SoundEvents.MACE_SMASH_GROUND_HEAVY, 1f, 0.8f);
                });
            }
            case "breach" -> c.mark(p, "breach", c.ticks(20), L);
            case "wind_burst" -> { Powers.impulse(p, new Vec3(0, 1.3 + 0.35 * L, 0), true); c.mark(p, "nofall", 200, 0); c.fx(p.position(), ParticleTypes.GUST, 3, 0.5, 0); }
            case "lunge" -> { Vec3 v = p.getLookAngle().multiply(1, 0.3, 1).normalize(); Powers.startRush(p, 12, 6 * c.scale(), 0.8); Powers.impulse(p, v.scale(1.5 + 0.3 * L).add(0, 0.15, 0), true); }
            case "luck_of_the_sea" -> effect(p, MobEffects.LUCK, c.ticks(60), 1);
            case "lure" -> aura(c, p, 16, c.ticks(30), 20, z -> { for (Animal a : w.getEntitiesOfClass(Animal.class, p.getBoundingBox().inflate(16))) if (a.distanceToSqr(p) > 6) a.getNavigation().moveTo(p, 1.2); });
            case "binding_curse" -> c.mark(p, "bound", c.ticks(600), 0);
            case "vanishing_curse" -> effect(p, MobEffects.INVISIBILITY, c.ticks(10), 0);
            default -> { return lend(c, p); }
        }
        return true;
    }

    private static boolean other(Cast c, ServerLevel w, LivingEntity t) {
        int L = c.level;
        ServerPlayer p = c.p;
        switch (c.id) {
            case "protection" -> { effect(t, MobEffects.ABSORPTION, c.ticks(30), L); c.beam(t, ParticleTypes.ENCHANTED_HIT); }
            case "fire_protection" -> { t.clearFire(); effect(t, MobEffects.FIRE_RESISTANCE, c.ticks(30), 0); }
            case "blast_protection" -> {
                if (t instanceof Creeper k) { aura(c, k, 0, 400, 1, z -> k.setSwellDir(-1)); c.fx(k, ParticleTypes.SMOKE, 12); }
                else c.mark(t, "blastproof", c.ticks(20), 0);
            }
            case "projectile_protection" -> c.mark(t, "deflect", c.ticks(15), 0);
            case "feather_falling" -> { effect(t, MobEffects.LEVITATION, 30 + 10 * L, 2); effect(t, MobEffects.SLOW_FALLING, 200, 0); }
            case "thorns" -> { c.mark(t, "thorned", 300, 2 + L); c.beam(t, ParticleTypes.CRIT); }
            case "respiration" -> {
                if (!foe(p, t) && !(t instanceof Player o && p.canHarmPlayer(o) && !p.isAlliedTo(o))) { t.setAirSupply(t.getMaxAirSupply()); effect(t, MobEffects.WATER_BREATHING, c.ticks(60), 0); }
                else aura(c, t, 0, 100, 20, z -> { c.hit(t, 1.6f); c.fx(t.getEyePosition(), ParticleTypes.BUBBLE_POP, 8, 0.2, 0.05); });
            }
            case "aqua_affinity" -> { c.mark(t, "soaked", 300, 0); t.clearFire(); c.fx(t, ParticleTypes.SPLASH, 40); c.beam(t, ParticleTypes.SPLASH); }
            case "depth_strider" -> effect(t, MobEffects.DOLPHINS_GRACE, c.ticks(30), 0);
            case "frost_walker" -> { Kit.root(t, 40 + 20 * L); t.setTicksFrozen(Math.max(t.getTicksFrozen(), 300)); c.hit(t, 3); c.beam(t, ParticleTypes.SNOWFLAKE); c.fx(t, ParticleTypes.ITEM_SNOWBALL, 25); Powers.sound(t, SoundEvents.GLASS_PLACE, 1.2f, 0.6f); }
            case "soul_speed" -> { Kit.root(t, 60 + 10 * L); c.hit(t, 3); aura(c, t, 0, 60, 4, z -> c.fx(z.center, ParticleTypes.SOUL, 3, 0.4, 0.03)); }
            case "swift_sneak" -> { if (!(t instanceof Mob m)) return false; m.setTarget(null); Marks.set(m, "bribed", c.now() + 200 + 40L * L, p.getId()); }
            case "sharpness" -> { for (int i = 0; i < 3; i++) Powers.later(w, i * 4 + 1, () -> { if (t.isAlive()) { c.hit(t, 2.5f); c.fx(t.getBoundingBox().getCenter(), ParticleTypes.SWEEP_ATTACK, 1, 0.3, 0); Powers.sound(t, SoundEvents.PLAYER_ATTACK_SWEEP, 0.8f, 1.3f); } }); }
            case "smite" -> { c.beam(t, ParticleTypes.END_ROD); c.hit(t, Kit.isUndead(t) ? 12 : 4); Powers.sound(t, SoundEvents.BEACON_POWER_SELECT, 1f, 1.7f); }
            case "bane_of_arthropods" -> { boolean bug = t.typeHolder().is(EntityTypeTags.ARTHROPOD); c.hit(t, bug ? 9 : 3); t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, bug ? 120 : 40, 3)); }
            case "knockback" -> { Powers.knockAway(t, p.position(), 1.6 + 0.4 * L, 0.5); c.hit(t, 2); }
            case "fire_aspect" -> { t.igniteForSeconds(4 + 2 * L); c.hit(t, 2); c.beam(t, ParticleTypes.FLAME); }
            case "looting" -> { c.mark(t, "loot", 600, L); Kit.glow(t, 600); }
            case "sweeping_edge" -> {
                List<LivingEntity> chain = new ArrayList<>(List.of(t));
                LivingEntity from = t;
                for (int i = 0; i < 3; i++) {
                    LivingEntity last = from;
                    LivingEntity next = c.foesNear(from.position(), 6).stream().filter(e -> !chain.contains(e)).min(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(last))).orElse(null);
                    if (next == null) break;
                    Powers.line(w, from.getBoundingBox().getCenter(), next.getBoundingBox().getCenter(), ParticleTypes.CRIT, 0.4);
                    chain.add(next);
                    from = next;
                }
                for (LivingEntity e : chain) { c.hit(e, 5); c.fx(e.getBoundingBox().getCenter(), ParticleTypes.SWEEP_ATTACK, 1, 0, 0); }
            }
            case "efficiency" -> effect(t, MobEffects.HASTE, c.ticks(30), Math.min(4, L));
            case "silk_touch" -> {
                ItemStack held = t.getMainHandItem();
                if (held.isEmpty()) return false;
                t.spawnAtLocation(w, held.copy());
                t.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            }
            case "fortune" -> {
                if (!(t instanceof Villager v)) return false;
                v.getGossips().add(p.getUUID(), net.minecraft.world.entity.ai.gossip.GossipType.MINOR_POSITIVE, 10 + 5 * L);
                c.fx(v, ParticleTypes.HAPPY_VILLAGER, 15);
            }
            case "unbreaking" -> SpellEvents.preserve(t, c.ticks(60));
            case "mending" -> { if (foe(p, t)) return false; t.heal((4 + 2 * L) * Powers.power(c.d)); c.fx(t, ParticleTypes.HEART, 8); c.beam(t, ParticleTypes.HAPPY_VILLAGER); }
            case "power" -> { c.beam(t, ParticleTypes.WITCH); c.hit(t, 7); Powers.sound(t, SoundEvents.ENDER_EYE_DEATH, 1f, 0.7f); }
            case "punch" -> { Powers.knockAway(t, p.position(), 1.1, 0.35); c.hit(t, 5); c.fx(t, ParticleTypes.CRIT, 20); Powers.sound(t, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.2f, 0.7f); }
            case "flame" -> { c.beam(t, ParticleTypes.FLAME); c.hit(t, 5); t.igniteForSeconds(6); Powers.sound(p, SoundEvents.BLAZE_SHOOT, 0.8f, 1.2f); }
            case "infinity" -> { if (!(t instanceof ServerPlayer ally)) return false; SpellEvents.endlessArrows(ally, c.ticks(30)); }
            case "multishot" -> {
                Vec3 dir = t.getBoundingBox().getCenter().subtract(p.getEyePosition());
                for (int i = -1; i <= 1; i++) for (LivingEntity e : Kit.beam(p, p.getEyePosition(), dir.yRot(i * 0.21f), 24, 0, ParticleTypes.ENCHANTED_HIT)) if (fair(p, e)) c.hit(e, 4);
            }
            case "piercing" -> { for (LivingEntity e : Kit.beam(p, 28, 0, ParticleTypes.CRIT)) if (fair(p, e)) c.hit(e, 5); }
            case "quick_charge" -> { effect(t, MobEffects.HASTE, c.ticks(15), 2); effect(t, MobEffects.SPEED, c.ticks(15), 0); }
            case "channeling" -> {
                LightningBolt bolt = EntityTypes.LIGHTNING_BOLT.create(w, EntitySpawnReason.TRIGGERED);
                if (bolt == null) return false;
                bolt.snapTo(t.getX(), t.getY(), t.getZ());
                bolt.setCause(p);
                w.addFreshEntity(bolt);
                c.hit(t, Marks.has(t, "sp_soaked") ? 6 : 3);
            }
            case "loyalty" -> {
                if (!(t instanceof Mob m) || !Powers.isHostile(m) || m.getMaxHealth() > 100) return false;
                int ticks = c.ticks(30);
                Marks.set(m, "charmed", c.now() + ticks, p.getId());
                m.setTarget(null);
                aura(c, m, 0, ticks, 10, z -> {
                    c.fx(m.getEyePosition().add(0, 0.5, 0), ParticleTypes.ENCHANT, 3, 0.2, 0.1);
                    if (m.getTarget() != null && m.getTarget().isAlive()) return;
                    c.foesNear(m.position(), 16).stream().filter(e -> e != m && !Marks.has(e, "charmed")).min(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(m))).ifPresent(m::setTarget);
                });
            }
            case "riptide" -> { Vec3 v = p.position().subtract(t.position()); Powers.impulse(t, v.normalize().scale(Math.min(2.2, 0.5 + v.length() * 0.13)).add(0, 0.35, 0), true); c.hit(t, 2); c.beam(t, ParticleTypes.SPLASH); }
            case "impaling" -> { c.beam(t, ParticleTypes.FALLING_WATER); c.hit(t, t.isInWaterOrRain() || Marks.has(t, "sp_soaked") ? 9 : 5); Powers.sound(t, SoundEvents.TRIDENT_HIT, 1f, 1f); }
            case "density" -> { attribute(w, t, Attributes.JUMP_STRENGTH, "heavy", -1, true, 160 + 20 * L); attribute(w, t, Attributes.GRAVITY, "heavy_g", 2, true, 160 + 20 * L); t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 160 + 20 * L, 1)); }
            case "breach" -> { attribute(w, t, Attributes.ARMOR, "breach_target", -Math.min(1, 0.4 + 0.15 * L), true, 200); c.hit(t, 3); Powers.sound(t, SoundEvents.ITEM_BREAK.value(), 1f, 0.8f); }
            case "wind_burst" -> { Powers.impulse(t, new Vec3(0, 0.8 + 0.2 * L, 0), true); c.fx(t.position(), ParticleTypes.GUST, 2, 0.4, 0); }
            case "lunge" -> { Kit.root(t, 60); c.hit(t, 6); c.beam(t, ParticleTypes.CRIT); }
            case "luck_of_the_sea" -> effect(t, MobEffects.LUCK, c.ticks(60), 1);
            case "lure" -> { if (!(t instanceof Mob m)) return false; m.setTarget(p); m.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 200, 0)); }
            case "binding_curse" -> { Kit.root(t, 80 + 20 * L); Vec3 at = t.position(); aura(c, t, 0, 80 + 20 * L, 2, z -> { if (t.position().distanceTo(at) > 1.5) t.teleportTo(at.x, at.y, at.z); ring(w, at, 0.9, ParticleTypes.WITCH, 0.2); }); }
            case "vanishing_curse" -> {
                if (!(t instanceof Mob m) || m.getMaxHealth() > 24 * Powers.power(c.d) || m.isPersistenceRequired() || m.hasCustomName() || !foe(p, m)) return false;
                c.fx(t, ParticleTypes.REVERSE_PORTAL, 50);
                m.discard();
            }
            default -> { return lend(c, t); }
        }
        return true;
    }

    private static boolean world(Cast c, ServerLevel w) {
        int L = c.level;
        ServerPlayer p = c.p;
        BlockPos at = c.at, open = c.open;
        Vec3 spot = c.spot();
        net.minecraft.util.RandomSource r = w.getRandom();
        switch (c.id) {
            case "protection" -> zone(c, 5, 160, 2, z -> {
                for (LivingEntity e : c.foesNear(z.center, 5.5)) { Vec3 out = e.position().subtract(z.center).multiply(1, 0, 1); Powers.impulse(e, (out.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : out.normalize()).scale(0.5).add(0, 0.1, 0), true); }
                for (int i = 0; i < 10; i++) { double a = r.nextDouble() * 6.283, b = r.nextDouble() * 1.57; c.fx(z.center.add(Math.cos(a) * Math.cos(b) * 5, Math.sin(b) * 5, Math.sin(a) * Math.cos(b) * 5), ParticleTypes.ENCHANTED_HIT, 1, 0, 0); }
            });
            case "fire_protection" -> {
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-5, -3, -5), at.offset(5, 3, 5))) {
                    BlockState s = w.getBlockState(b);
                    if (s.is(BlockTags.FIRE)) w.removeBlock(b, false);
                    else if (s.is(Blocks.LAVA)) Powers.freezeTemporary(w, b.immutable(), Blocks.STONE.defaultBlockState(), 600);
                }
                c.fx(spot, ParticleTypes.CLOUD, 40, 2.5, 0.02);
            }
            case "blast_protection" -> { SpellEvents.ward(w, at, 6, 1200, SpellEvents.Kind.BLAST, p); ring(w, spot, 6, ParticleTypes.ENCHANTED_HIT, 0.2); }
            case "projectile_protection" -> {
                List<BlockPos> cells = wall(c, 3, 4);
                zone(c, 5, 200, 1, z -> {
                    if (z.age() % 4 == 0) for (BlockPos b : cells) c.fx(Vec3.atCenterOf(b), ParticleTypes.ENCHANTED_HIT, 1, 0.3, 0);
                    for (Projectile q : w.getEntitiesOfClass(Projectile.class, new AABB(z.center, z.center).inflate(6), q -> q.getOwner() != p))
                        if (cells.stream().anyMatch(b -> b.distToCenterSqr(q.position()) < 2.2 || b.distToCenterSqr(q.position().add(q.getDeltaMovement())) < 1.4)) q.setDeltaMovement(q.getDeltaMovement().scale(-0.1));
                });
            }
            case "feather_falling" -> zone(c, 6, 600, 1, z -> { for (LivingEntity e : w.getEntitiesOfClass(LivingEntity.class, new AABB(z.center, z.center).inflate(6, 12, 6))) { e.resetFallDistance(); if (e.getDeltaMovement().y < -0.6) effect(e, MobEffects.SLOW_FALLING, 30, 0); } if (z.age() % 20 == 0) ring(w, z.center, 5, ParticleTypes.CLOUD, 0.1); });
            case "thorns" -> { for (int i = 0; i < 10; i++) { BlockPos b = BlockPos.containing(Kit.groundNear(w, spot, 3, r)); if (w.getBlockState(b.below()).isFaceSturdy(w, b.below(), Direction.UP)) Powers.placeTemporary(w, b, Blocks.SWEET_BERRY_BUSH.defaultBlockState().setValue(net.minecraft.world.level.block.SweetBerryBushBlock.AGE, 1), 300); } zone(c, 3.5, 300, 10, z -> { for (LivingEntity e : c.foesNear(z.center, 3.5)) { c.hit(e, 1.5f); e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 1)); } }); }
            case "respiration" -> zone(c, 6, 1200, 10, z -> { for (LivingEntity e : w.getEntitiesOfClass(LivingEntity.class, new AABB(z.center, z.center).inflate(6), e -> !foe(p, e))) effect(e, MobEffects.WATER_BREATHING, 30, 0); c.fx(z.center, ParticleTypes.BUBBLE, 30, 3, 0.05); });
            case "aqua_affinity" -> { if (Powers.isNether(w) || !Powers.placeTemporary(w, open, Blocks.WATER.defaultBlockState(), 200)) return false; }
            case "depth_strider" -> { Vec3 dir = p.getLookAngle(); zone(c, 6, 300, 2, z -> { for (Entity e : w.getEntitiesOfClass(Entity.class, new AABB(z.center, z.center).inflate(6), Entity::isInWater)) Powers.impulse(e, dir.scale(0.12), false); c.fx(z.center, ParticleTypes.CURRENT_DOWN, 12, 3, 0.1); }); }
            case "frost_walker" -> {
                Vec3 dir = p.getLookAngle().multiply(1, 0, 1).normalize();
                Vec3 side = new Vec3(-dir.z, 0, dir.x);
                boolean wet = w.getFluidState(at).is(FluidTags.WATER) || w.getFluidState(open).is(FluidTags.WATER);
                int y = wet ? (w.getFluidState(open).is(FluidTags.WATER) ? open.getY() : at.getY()) : p.blockPosition().getY() - 1;
                for (int i = 1; i <= 14 + 4 * L; i++) {
                    int step = i;
                    Powers.later(w, i / 2 + 1, () -> {
                        for (int s = -1; s <= 1; s++) {
                            Vec3 v = p.position();
                            BlockPos b = BlockPos.containing(v.x + dir.x * step + side.x * s, y, v.z + dir.z * step + side.z * s);
                            if (w.getBlockState(b).canBeReplaced()) Powers.placeTemporary(w, b, Blocks.PACKED_ICE.defaultBlockState(), 400);
                            if (step % 4 == 0 && s != 0) for (int h = 1; h <= 2 + step % 3; h++) Powers.placeTemporary(w, b.offset((int) Math.round(side.x * s), h, (int) Math.round(side.z * s)), Blocks.PACKED_ICE.defaultBlockState(), 200);
                        }
                    });
                }
                Powers.sound(p, SoundEvents.GLASS_PLACE, 1.5f, 0.5f);
            }
            case "soul_speed" -> { Vec3 dir = p.getLookAngle().multiply(1, 0, 1).normalize(); for (int i = -3; i <= 5; i++) for (int s = -1; s <= 1; s++) { BlockPos b = at.offset((int) Math.round(dir.x * i - dir.z * s), 0, (int) Math.round(dir.z * i + dir.x * s)); if (w.getBlockState(b).isSolidRender() && breakable(c, b, 10)) Powers.freezeTemporary(w, b, Blocks.SOUL_SAND.defaultBlockState(), 400); } zone(c, 5, 400, 10, z -> { for (LivingEntity e : c.foesNear(z.center, 5)) if (e.getInBlockState().is(Blocks.SOUL_SAND) || w.getBlockState(e.blockPosition().below()).is(Blocks.SOUL_SAND) || w.getBlockState(e.blockPosition()).is(Blocks.SOUL_SAND)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 3)); c.fx(z.center, ParticleTypes.SOUL, 4, 2.5, 0.02); }); }
            case "swift_sneak" -> SpellEvents.ward(w, at, 10, 1200, SpellEvents.Kind.QUIET, p);
            case "sharpness" -> { boolean any = false; for (BlockPos b : BlockPos.betweenClosed(at.offset(-3, -2, -3), at.offset(3, 3, 3))) { BlockState s = w.getBlockState(b); if ((s.getBlock() instanceof LeavesBlock || s.getBlock() instanceof WebBlock || s.getBlock() instanceof net.minecraft.world.level.block.VegetationBlock && !(s.getBlock() instanceof CropBlock)) && breakable(c, b, 5)) { w.destroyBlock(b, true, p); any = true; } } if (!any) return false; }
            case "smite" -> zone(c, 5, 300, 10, z -> { for (LivingEntity e : c.foesNear(z.center, 5)) if (Kit.isUndead(e)) { c.hit(e, 2); e.igniteForSeconds(3); } ring(w, z.center, 4.6, ParticleTypes.END_ROD, 0.1); });
            case "bane_of_arthropods" -> {
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-8, -5, -8), at.offset(8, 5, 8))) if (w.getBlockState(b).is(Blocks.COBWEB) && c.p.mayInteract(w, b)) w.destroyBlock(b, true, p);
                zone(c, 16, 6000, 10, z -> { for (Mob m : w.getEntitiesOfClass(Mob.class, new AABB(z.center, z.center).inflate(16), m -> m.tickCount < 20 && Powers.isHostile(m) && !m.hasCustomName() && m.typeHolder().is(EntityTypeTags.ARTHROPOD))) m.discard(); });
            }
            case "knockback" -> { for (LivingEntity e : c.foesNear(spot, 6)) { Powers.knockAway(e, spot, 1.2 + 0.3 * L, 0.5); c.hit(e, 2); } for (int i = 1; i <= 5; i++) { int k = i; Powers.later(w, i, () -> ring(w, spot, k * 1.2, ParticleTypes.CLOUD, 0.2)); } }
            case "fire_aspect" -> { if (!fire(c, open, 2)) return false; }
            case "looting" -> { List<ItemEntity> items = w.getEntitiesOfClass(ItemEntity.class, new AABB(at).inflate(16 + 4 * L)); if (items.isEmpty()) return false; for (ItemEntity i : items) { i.teleportTo(p.getX(), p.getY() + 0.3, p.getZ()); i.setNoPickUpDelay(); } }
            case "sweeping_edge" -> {
                boolean any = false;
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-4, -1, -4), at.offset(4, 1, 4))) {
                    BlockState s = w.getBlockState(b);
                    if (!(s.getBlock() instanceof CropBlock crop) || !crop.isMaxAge(s) || !p.mayInteract(w, b)) continue;
                    BlockPos q = b.immutable();
                    Block.dropResources(s, w, q, null, p, ItemStack.EMPTY);
                    w.setBlock(q, crop.getStateForAge(0), 2);
                    any = true;
                }
                if (!any) return false;
            }
            case "efficiency" -> { int n = 0; for (BlockPos b : bore(c, 2 + L)) if (breakable(c, b, 10) && w.destroyBlock(b, true, p)) n++; if (n == 0) return false; }
            case "silk_touch" -> {
                BlockState s = w.getBlockState(at);
                if (!breakable(c, at, 50) || s.getBlock().asItem() == Items.AIR) return false;
                w.removeBlock(at, false);
                ItemStack whole = new ItemStack(s.getBlock());
                if (!p.getInventory().add(whole)) p.drop(whole, false, net.minecraft.util.Prediction.SERVER_ONLY);
                c.fx(Vec3.atCenterOf(at), ParticleTypes.ENCHANTED_HIT, 20, 0.4, 0.05);
            }
            case "fortune" -> { if (!revealOres(c, w, at, 8 + 2 * L)) return false; }
            case "unbreaking" -> { SpellEvents.ward(w, at, 3, 1200, SpellEvents.Kind.HARD, p); ring(w, spot, 3, ParticleTypes.WAX_ON, 0.2); }
            case "mending" -> {
                boolean any = false;
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-3, -3, -3), at.offset(3, 3, 3))) {
                    BlockState s = w.getBlockState(b);
                    Block fixed = MENDED.get(s.getBlock());
                    if (fixed == null) continue;
                    w.setBlock(b, fixed.withPropertiesOf(s), 3);
                    c.fx(Vec3.atCenterOf(b), ParticleTypes.HAPPY_VILLAGER, 4, 0.4, 0);
                    any = true;
                }
                if (!any) return false;
            }
            case "power" -> { Vec3 e = p.getEyePosition(), dir = p.getLookAngle(); int n = 0; for (double t = 1; t < 20 && n < 6 + 2 * L; t += 0.5) { BlockPos b = BlockPos.containing(e.add(dir.scale(t))); if (w.getBlockState(b).getCollisionShape(w, b).isEmpty()) continue; if (!breakable(c, b, 2.1f)) break; w.destroyBlock(b, true, p); n++; } Powers.line(w, e.add(dir), e.add(dir.scale(20)), ParticleTypes.WITCH, 0.5); if (n == 0) return false; }
            case "punch" -> { if (!shove(c, w, at, 1 + L / 2)) return false; }
            case "flame" -> { boolean any = false; for (BlockPos b : wall(c, 3, 1)) any |= fire(c, b, 0); if (!any) return false; List<BlockPos> cells = wall(c, 3, 1); zone(c, 5, 160, 4, z -> { for (BlockPos b : cells) c.fx(Vec3.atBottomCenterOf(b).add(0, 1, 0), ParticleTypes.FLAME, 2, 0.4, 0.02); if (z.age() % 12 == 0) for (LivingEntity e : c.foesNear(z.center, 4)) if (cells.stream().anyMatch(b -> b.distSqr(e.blockPosition()) < 2.1)) { e.igniteForSeconds(5); c.hit(e, 2); } }); }
            case "infinity" -> { if (!(w.getBlockEntity(at) instanceof Container)) return false; zone(c, 1, 1200, 20, z -> { if (!(w.getBlockEntity(at) instanceof Container box)) return; int free = -1; for (int i = 0; i < box.getContainerSize(); i++) { if (box.getItem(i).is(Items.ARROW)) return; if (free < 0 && box.getItem(i).isEmpty()) free = i; } if (free >= 0) { box.setItem(free, new ItemStack(Items.ARROW, 8)); box.setChanged(); } }); }
            case "multishot" -> zone(c, 4, 60, 3, z -> { Arrow a = new Arrow(w, z.center.x + (r.nextDouble() - 0.5) * 7, z.center.y + 14, z.center.z + (r.nextDouble() - 0.5) * 7, new ItemStack(Items.ARROW), null); a.setOwner(p); a.pickup = AbstractArrow.Pickup.DISALLOWED; a.setBaseDamage(2 + 0.4 * L); a.setDeltaMovement(0, -1.4, 0); w.addFreshEntity(a); });
            case "piercing" -> { List<LivingEntity> hits = Kit.beam(p, 24, 3, ParticleTypes.CRIT).stream().filter(e -> fair(p, e)).toList(); for (LivingEntity e : hits) c.hit(e, 6); }
            case "quick_charge" -> {
                List<BlockPos> ovens = new ArrayList<>();
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-6, -3, -6), at.offset(6, 3, 6))) if (w.getBlockEntity(b) instanceof AbstractFurnaceBlockEntity) ovens.add(b.immutable());
                if (ovens.isEmpty()) return false;
                zone(c, 6, 600, 1, z -> { for (BlockPos b : ovens) if (w.getBlockEntity(b) instanceof AbstractFurnaceBlockEntity f) { for (int i = 0; i < 1 + L; i++) AbstractFurnaceBlockEntity.serverTick(w, b, w.getBlockState(b), f); if (z.age() % 10 == 0) c.fx(Vec3.atCenterOf(b).add(0, 0.6, 0), ParticleTypes.FLAME, 2, 0.2, 0.01); } });
            }
            case "channeling" -> w.getServer().setWeatherParameters(0, 1200, true, true);
            case "loyalty" -> zone(c, 32, 1200, 5, z -> { for (ItemEntity i : w.getEntitiesOfClass(ItemEntity.class, new AABB(z.center, z.center).inflate(32), i -> i.getOwner() == p)) if (i.position().distanceTo(z.center) > 1.5) i.setDeltaMovement(z.center.add(0, 0.5, 0).subtract(i.position()).normalize().scale(0.7).add(0, 0.1, 0)); ring(w, z.center, 0.8, ParticleTypes.ENCHANT, 0.3); });
            case "riptide" -> zone(c, 2, 100, 4, z -> { for (LivingEntity e : c.foesNear(z.center, 2)) { Powers.impulse(e, new Vec3(0, 0.9, 0), true); if (z.age() % 20 == 0) c.hit(e, 2); } for (int y = 0; y < 5; y++) c.fx(z.center.add(0, y, 0), ParticleTypes.SPLASH, 12, 0.4, 0.2); });
            case "impaling" -> { for (int i = 0; i < 9; i++) { BlockPos b = BlockPos.containing(Kit.groundNear(w, spot, 2.5, r)); BlockState coral = (switch (i % 4) { case 0 -> Blocks.DEAD_FIRE_CORAL_BLOCK; case 1 -> Blocks.DEAD_HORN_CORAL_BLOCK; case 2 -> Blocks.PRISMARINE; default -> Blocks.DARK_PRISMARINE; }).defaultBlockState(); for (int h = 0; h <= i % 3; h++) if (!Powers.placeTemporary(w, b.above(h), coral, 80)) break; } for (LivingEntity e : c.foesNear(spot, 3.5)) { c.hit(e, 7); Powers.impulse(e, new Vec3(0, 0.6, 0), true); } }
            case "density" -> zone(c, 8, 200, 4, z -> { for (LivingEntity e : c.foesNear(z.center.add(0, 5, 0), 12)) if (!e.onGround() && e.position().subtract(z.center).horizontalDistance() < 8) Powers.impulse(e, new Vec3(0, -0.8, 0), false); ring(w, z.center, 7, ParticleTypes.SMOKE, 0.2); });
            case "breach" -> { int n = 0; for (BlockPos b : bore(c, 2)) if (breakable(c, b, 50) && w.destroyBlock(b, true, p)) n++; if (n == 0) return false; c.fx(spot, ParticleTypes.EXPLOSION, 2, 0.5, 0); Powers.sound(p, SoundEvents.GENERIC_EXPLODE.value(), 0.8f, 1.2f); }
            case "wind_burst" -> zone(c, 3, 200, 3, z -> { for (LivingEntity e : w.getEntitiesOfClass(LivingEntity.class, new AABB(z.center, z.center).inflate(2.5, 12, 2.5))) { Vec3 m = e.getDeltaMovement(); if (m.y < 0.55) Powers.impulse(e, new Vec3(0, 0.3, 0), false); e.resetFallDistance(); } c.fx(z.center.add(0, r.nextDouble() * 8, 0), ParticleTypes.CLOUD, 4, 0.8, 0.05); });
            case "lunge" -> { for (LivingEntity e : Kit.beam(p, 30, 0, ParticleTypes.END_ROD)) if (fair(p, e)) c.hit(e, 8); }
            case "luck_of_the_sea" -> {
                BlockPos water = null;
                for (BlockPos b : BlockPos.betweenClosed(at.offset(-3, -2, -3), at.offset(3, 2, 3))) if (w.getFluidState(b).is(FluidTags.WATER)) { water = b.immutable(); break; }
                if (water == null) return false;
                for (int i = 0; i < 1 + L; i++) { ItemEntity fish = new ItemEntity(w, water.getX() + 0.5, water.getY() + 1, water.getZ() + 0.5, new ItemStack(r.nextInt(3) == 0 ? Items.SALMON : Items.COD)); Vec3 v = p.position().subtract(Vec3.atCenterOf(water)).normalize(); fish.setDeltaMovement(v.x * 0.25 + (r.nextDouble() - 0.5) * 0.1, 0.45, v.z * 0.25 + (r.nextDouble() - 0.5) * 0.1); w.addFreshEntity(fish); }
                c.fx(Vec3.atCenterOf(water), ParticleTypes.SPLASH, 40, 0.6, 0.2);
            }
            case "lure" -> zone(c, 16, 300, 10, z -> { for (Mob m : w.getEntitiesOfClass(Mob.class, new AABB(z.center, z.center).inflate(16), m -> foe(p, m) && m.getMaxHealth() <= 100)) { m.setTarget(null); m.getNavigation().moveTo(z.center.x, z.center.y, z.center.z, 1.2); } c.fx(z.center.add(0, 0.5, 0), ParticleTypes.HAPPY_VILLAGER, 3, 0.3, 0); });
            case "binding_curse" -> { BlockState s = w.getBlockState(at); if (!(w.getBlockEntity(at) instanceof Container) && !s.is(BlockTags.DOORS) && !s.is(BlockTags.TRAPDOORS) && !s.is(BlockTags.FENCE_GATES)) return false; SpellEvents.ward(w, at, 1.1, 6000, SpellEvents.Kind.LOCK, p); }
            case "vanishing_curse" -> { int n = 0; for (BlockPos b : bore(c, 3 + L)) if (breakable(c, b, 29) && Powers.freezeTemporary(w, b, Blocks.AIR.defaultBlockState(), 100)) n++; if (n == 0) return false; }
            default -> { p.sendOverlayMessage(net.minecraft.network.chat.Component.literal("This spell only works on someone holding an item.")); return false; }
        }
        return true;
    }

    private static final Map<Block, Block> MENDED = Map.of(Blocks.CRACKED_STONE_BRICKS, Blocks.STONE_BRICKS, Blocks.CRACKED_DEEPSLATE_BRICKS, Blocks.DEEPSLATE_BRICKS,
            Blocks.CRACKED_DEEPSLATE_TILES, Blocks.DEEPSLATE_TILES, Blocks.CRACKED_NETHER_BRICKS, Blocks.NETHER_BRICKS,
            Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS, Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.CHIPPED_ANVIL, Blocks.ANVIL, Blocks.DAMAGED_ANVIL, Blocks.CHIPPED_ANVIL,
            Blocks.INFESTED_CRACKED_STONE_BRICKS, Blocks.STONE_BRICKS);

    /** Magic fire: burns for 10 seconds and then goes out, so it doesn't take the forest with it. */
    private static boolean fire(Cast c, BlockPos center, int radius) {
        boolean any = false;
        ServerLevel w = c.world();
        for (BlockPos b : BlockPos.betweenClosed(center.offset(-radius, -1, -radius), center.offset(radius, 1, radius))) {
            BlockPos q = b.immutable();
            if (w.getBlockState(q).isAir() && w.getBlockState(q.below()).isFaceSturdy(w, q.below(), Direction.UP) && c.p.mayInteract(w, q)
                    && Powers.placeTemporary(w, q, Blocks.FIRE.defaultBlockState(), 200)) any = true;
        }
        return any;
    }

    /** Pushes one block up to {@code steps} spaces away from the caster. */
    private static boolean shove(Cast c, ServerLevel w, BlockPos from, int steps) {
        if (!breakable(c, from, 10)) return false;
        Direction dir = c.face.getOpposite();
        BlockPos to = from;
        for (int i = 0; i < steps && w.getBlockState(to.relative(dir)).canBeReplaced(); i++) to = to.relative(dir);
        if (to.equals(from)) return false;
        BlockState s = w.getBlockState(from);
        w.removeBlock(from, false);
        w.setBlock(to, s, 3);
        Powers.sound(c.p, SoundEvents.PISTON_EXTEND, 0.8f, 0.8f);
        return true;
    }

    /** Ores glow through walls for 15 seconds. */
    private static boolean revealOres(Cast c, ServerLevel w, BlockPos at, int radius) {
        int n = 0;
        for (BlockPos b : BlockPos.betweenClosed(at.offset(-radius, -radius, -radius), at.offset(radius, radius, radius))) {
            BlockState s = w.getBlockState(b);
            if (!s.is(net.neoforged.neoforge.common.Tags.Blocks.ORES)) continue;
            CompoundTag tag = new CompoundTag();
            CompoundTag state = new CompoundTag();
            state.putString("Name", BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString());
            tag.put("block_state", state);
            tag.putBoolean("Glowing", true);
            Entity glow = EntityTypes.BLOCK_DISPLAY.create(w, EntitySpawnReason.TRIGGERED);
            if (glow == null) break;
            glow.load(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING, w.registryAccess(), tag));
            glow.snapTo(b.getX(), b.getY(), b.getZ());
            glow.addTag(Minions.TAG);                              // cleaned up on reload like summoned allies
            w.addFreshEntity(glow);
            SpellEvents.LIGHTS.add(glow);
            Powers.later(w, 300, () -> { glow.discard(); SpellEvents.LIGHTS.remove(glow); });
            if (++n >= 40) break;
        }
        if (n == 0) c.p.sendOverlayMessage(net.minecraft.network.chat.Component.literal("No ores nearby."));
        return n > 0;
    }

    /** Enchantments from other mods: lend the enchantment to whatever the target is holding, for a minute. */
    private static boolean lend(Cast c, LivingEntity e) {
        ItemStack held = e.getMainHandItem();
        Identifier id = Identifier.tryParse(c.id);
        if (held.isEmpty() || id == null) return false;
        Holder<Enchantment> ench = c.world().registryAccess().lookupOrThrow(Registries.ENCHANTMENT).get(ResourceKey.create(Registries.ENCHANTMENT, id)).orElse(null);
        if (ench == null || held.getEnchantmentLevel(ench) > 0) return false;
        held.enchant(ench, c.level);
        Powers.later(c.world(), 1200, () -> net.minecraft.world.item.enchantment.EnchantmentHelper.updateEnchantments(held, m -> m.set(ench, 0)));
        return true;
    }
}
