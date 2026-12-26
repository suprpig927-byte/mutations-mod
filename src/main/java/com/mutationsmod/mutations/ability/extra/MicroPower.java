package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.mutation.Secondary;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Micro: shrink tiny or grow big at will. */
public class MicroPower implements ExtraPower {
    @Override public Mutation mutation() { return Mutation.MICRO; }

    public static final int NORMAL = 0, TINY = 1, BIG = 2;

    public static int size(MutationData d) { return (int) d.timer("size"); }

    static void sizeMods(LivingEntity e, String id, double scale, double health, double attack, double speed, double reach) {
        Powers.mult(e, Attributes.SCALE, id, scale);
        Powers.mult(e, Attributes.MAX_HEALTH, id, health);
        Powers.mult(e, Attributes.ATTACK_DAMAGE, id, attack);
        Powers.mult(e, Attributes.MOVEMENT_SPEED, id, speed);
        Powers.add(e, Attributes.ENTITY_INTERACTION_RANGE, id, reach);
        Powers.add(e, Attributes.BLOCK_INTERACTION_RANGE, id, reach);
        if (e.getHealth() > e.getMaxHealth()) e.setHealth(e.getMaxHealth());
    }

    /** Is there headroom to stand here at {@code scale}? */
    private static boolean fits(ServerPlayer p, double scale) {
        double w = 0.25;
        return p.level().noCollision(p, new net.minecraft.world.phys.AABB(p.getX() - w, p.getY() + 0.01, p.getZ() - w,
                p.getX() + w, p.getY() + 1.8 * scale, p.getZ() + w));
    }

    // Minecraft refuses to let anything ride a player, so both of these move the rider along by hand.

    /** Giant's Grip: the mob each big player is holding. */
    private static final Map<UUID, Mob> HELD = new HashMap<>();

    /** Pocket Rider: an invisible seat that follows the carrier's shoulder. {@code seat} is null until the rider lets go of sneak. */
    private record Seat(ServerPlayer carrier, Entity seat, long since) {}
    private static final Map<UUID, Seat> SEATS = new HashMap<>();

    private static void carryHeld(ServerPlayer p) {
        Mob m = HELD.get(p.getUUID());
        if (m == null) return;
        if (!m.isAlive() || m.level() != p.level()) { HELD.remove(p.getUUID()); return; }
        m.resetFallDistance();
        if (p.isShiftKeyDown()) {
            HELD.remove(p.getUUID());
            Powers.impulse(m, p.getLookAngle().scale(1.6).add(0, 0.4, 0), true);
            Powers.sound(p, SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1f, 0.7f);
            return;
        }
        Vec3 hand = p.getEyePosition().add(p.getLookAngle().scale(1.8)).subtract(0, m.getBbHeight() * 0.5, 0);
        m.setDeltaMovement(Vec3.ZERO);
        m.teleportTo(hand.x, Math.max(hand.y, p.getY() + 0.1), hand.z);
    }

    private static void rideShoulder(ServerPlayer p, long now) {
        Seat s = SEATS.get(p.getUUID());
        if (s == null) return;
        boolean gone = !s.carrier.isAlive() || s.carrier.level() != p.level() || size(ModAttachments.get(p)) != TINY;
        if (s.seat == null) {                                      // sneaking also means "get off", so wait for it to end
            if (gone || now - s.since > 60) { SEATS.remove(p.getUUID()); return; }
            if (p.isShiftKeyDown()) return;
            Entity seat = EntityTypes.BLOCK_DISPLAY.create((ServerLevel) p.level(), EntitySpawnReason.TRIGGERED);
            if (seat == null) { SEATS.remove(p.getUUID()); return; }
            seat.addTag(Minions.TAG);                              // never comes back from disk
            Vec3 at = shoulder(s.carrier);
            seat.snapTo(at.x, at.y, at.z, 0, 0);
            p.level().addFreshEntity(seat);
            p.startRiding(seat, true, false);
            SEATS.put(p.getUUID(), new Seat(s.carrier, seat, now));
            return;
        }
        if (gone || p.getVehicle() != s.seat) { dismount(p); return; }
        Vec3 at = shoulder(s.carrier);
        s.seat.teleportTo(at.x, at.y, at.z);
        p.resetFallDistance();
    }

    private static Vec3 shoulder(ServerPlayer c) {
        double yaw = Math.toRadians(c.yBodyRot);
        double side = c.getBbWidth() * 0.55;
        return c.position().add(Math.cos(yaw) * side, c.getBbHeight() * 0.8, Math.sin(yaw) * side);
    }

    private static void dismount(ServerPlayer p) {
        Seat s = SEATS.remove(p.getUUID());
        if (s == null || s.seat == null) return;
        if (p.getVehicle() == s.seat) p.stopRiding();
        s.seat.discard();
    }

    @Override
    public void tick(ServerPlayer p, MutationData d, long now) {
        long pendingAt = d.timer("size_at");
        if (pendingAt > 0 && now >= pendingAt) {
            ModAttachments.set(p, ModAttachments.get(p).withTimer("size", d.timer("size_next")).withTimer("size_at", 0));
            d = ModAttachments.get(p);
            Powers.particles(p, ParticleTypes.POOF, 20, 0.5, 0.05);
            Powers.sound(p, SoundEvents.PUFFER_FISH_BLOW_UP, 1f, size(d) == TINY ? 1.8f : 0.6f);
        }
        boolean giant = Powers.timerActive(d, p.level(), "giant_slayer");
        int s = size(d);
        if (giant) sizeMods(p, "micro", 3.0, 2.0, 1.0, 0, 4);
        else if (s == TINY) sizeMods(p, "micro", -0.75, -0.5, d.has(Secondary.TINY_TERROR) ? 0 : -0.5, 0.5, 0);
        else if (s == BIG) sizeMods(p, "micro", 0.75, 0.5, 0.5, -0.15, 1.5);
        else sizeMods(p, "micro", 0, 0, 0, 0, 0);
        Powers.add(p, Attributes.KNOCKBACK_RESISTANCE, "heavyweight", (s == BIG && d.has(Secondary.HEAVYWEIGHT)) || giant ? 1 : 0);
        if ((s == BIG || giant) && !Catalysts.holding(p, Mutation.MICRO)) p.causeFoodExhaustion(0.01f);
        carryHeld(p);
        rideShoulder(p, now);
        if (giant && now % 10 == 0 && p.onGround() && p.getDeltaMovement().horizontalDistanceSqr() > 0.002) {
            ServerLevel level = (ServerLevel) p.level();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(p.blockPosition().below())), p.getX(), p.getY(), p.getZ(), 30, 2, 0.1, 2, 0.2);
            Powers.sound(p, SoundEvents.ANVIL_LAND, 0.5f, 0.3f);
            for (LivingEntity e : Kit.foes(p, 5)) { Powers.hurt(p, e, 5f * Powers.power(d)); Powers.knockAway(e, p.position(), 1.2, 0.5); }
        }
    }

    @Override
    public void onHurt(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d) {
        if (e.getSource().is(DamageTypes.IN_WALL) && (size(d) == BIG || Powers.timerActive(d, p.level(), "giant_slayer"))) {
            e.setCanceled(true);        // growing into a ceiling shouldn't suffocate you
            return;
        }
        if (size(d) != TINY) return;
        if (e.getSource().is(DamageTypes.FALL)) { e.setCanceled(true); return; }
        if (p.getRandom().nextFloat() < 0.2f) { e.setCanceled(true); Powers.particles(p, ParticleTypes.CLOUD, 4, 0.2, 0.02); }
    }

    @Override
    public boolean ignoredBy(ServerPlayer p, MutationData d, Mob mob) {
        return d.has(Secondary.UNSEEN) && size(d) == TINY && mob.distanceToSqr(p) > 36;
    }

    @Override
    public float cooldownFactor(ServerPlayer p, MutationData d, ActiveAbility a) {
        return a == ActiveAbility.SIZE_SHIFT && d.has(Secondary.QUICK_SHIFT) ? 0.5f : 1f;
    }

    @Override
    public boolean use(ServerPlayer p, MutationData d, ActiveAbility a) {
        ServerLevel level = (ServerLevel) p.level();
        switch (a) {
            case SIZE_SHIFT -> {
                int next = (size(d) + 1) % 3;
                if (next == BIG && !fits(p, 1.75)) next = NORMAL;        // low ceiling: skip big
                if (next == NORMAL && !fits(p, 1.0)) {
                    p.sendOverlayMessage(Component.literal("No room to grow here.").withStyle(ChatFormatting.GRAY));
                    return false;
                }
                int delay = Catalysts.holding(p, Mutation.MICRO) ? 1 : 20;
                ModAttachments.set(p, d.withTimer("size_next", next).withTimer("size_at", level.getGameTime() + delay));
                p.sendOverlayMessage(Component.literal(next == TINY ? "Shrinking..." : next == BIG ? "Growing..." : "Returning to normal size...").withStyle(ChatFormatting.AQUA));
                return true;
            }
            case SHRINK_RAY -> {
                LivingEntity t = Kit.look(p, 16);
                if (t == null) return false;
                sizeMods(t, "shrink_ray", -0.5, -0.5, -0.5, 0, 0);
                Powers.later(level, 200, () -> sizeMods(t, "shrink_ray", 0, 0, 0, 0, 0));
                Powers.line(level, p.getEyePosition(), t.getBoundingBox().getCenter(), ParticleTypes.ELECTRIC_SPARK, 0.4);
                Powers.sound(p, SoundEvents.PUFFER_FISH_BLOW_OUT, 1.5f, 1.6f);
                return true;
            }
            case GROWTH_STOMP -> {
                Powers.mult(p, Attributes.SCALE, "stomp", 1.0);
                Powers.later(level, 10, () -> Powers.mult(p, Attributes.SCALE, "stomp", 0));
                for (LivingEntity e : Kit.foes(p, 4.5)) { Powers.hurt(p, e, 6f * Powers.power(d)); Powers.knockAway(e, p.position(), 1.2, 0.5); }
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(p.blockPosition().below())), p.getX(), p.getY(), p.getZ(), 50, 2.5, 0.1, 2.5, 0.2);
                Powers.sound(p, SoundEvents.ANVIL_LAND, 1f, 0.5f);
                return true;
            }
            case ENLARGE_ALLY -> {
                LivingEntity t = Kit.look(p, 16);
                if (!(t instanceof Player ally)) return false;
                sizeMods(ally, "enlarged", 0.75, 0.5, 0.5, -0.1, 1.5);
                Powers.later(level, 400, () -> sizeMods(ally, "enlarged", 0, 0, 0, 0, 0));
                return true;
            }
            case MICROSCOPIC -> {
                p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 100, 0, false, false));
                Powers.mult(p, Attributes.SCALE, "microscopic", -0.9);
                Powers.later(level, 100, () -> Powers.mult(p, Attributes.SCALE, "microscopic", 0));
                return true;
            }
            default -> { return false; }
        }
    }

    @Override
    public boolean ultimate(ServerPlayer p, MutationData d) {
        Powers.setTimer(p, "giant_slayer", 300);
        Powers.sound(p, SoundEvents.RAVAGER_ROAR, 1.5f, 0.6f);
        return true;
    }

    @Override
    public void weaponHit(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        if (Powers.timerActive(d, p.level(), "giant_slayer") || size(d) == BIG) e.setAmount(e.getAmount() * 1.6f);
        else if (size(d) == TINY) e.setAmount(e.getAmount() * 0.7f);
    }

    @Override
    public void reset(ServerPlayer p) {
        HELD.remove(p.getUUID());
        dismount(p);
        sizeMods(p, "micro", 0, 0, 0, 0, 0);
        Powers.add(p, Attributes.KNOCKBACK_RESISTANCE, "heavyweight", 0);
    }

    /** Pocket Rider and Giant's Grip. */
    public static void onInteract(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        MutationData d = ModAttachments.get(p);
        if (!d.has(Mutation.MICRO) || com.mutationsmod.mutations.ability.Suppression.active(d, p.level())) return;
        if (d.has(Secondary.POCKET_RIDER) && size(d) == TINY && p.isShiftKeyDown() && e.getTarget() instanceof Player other) {
            if (other instanceof ServerPlayer carrier && !SEATS.containsKey(p.getUUID())) {
                SEATS.put(p.getUUID(), new Seat(carrier, null, p.level().getGameTime()));
                p.sendOverlayMessage(Component.literal("Let go of sneak to hop on. Sneak again to hop off.").withStyle(ChatFormatting.AQUA));
            }
            e.setCanceled(true);
        } else if (d.has(Secondary.GIANTS_GRIP) && size(d) == BIG && p.getMainHandItem().isEmpty()) {
            if (!HELD.containsKey(p.getUUID()) && e.getTarget() instanceof Mob m && m.getBbHeight() < 1.2f) {
                HELD.put(p.getUUID(), m);
                p.sendOverlayMessage(Component.literal("Sneak to throw it.").withStyle(ChatFormatting.AQUA));
                e.setCanceled(true);
            }
        }
    }
}
