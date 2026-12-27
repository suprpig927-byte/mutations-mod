package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.entity.SpiritBeast;
import com.mutationsmod.mutations.entity.SpiritBeast.Kind;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.mutation.Secondary;
import com.mutationsmod.mutations.registry.ModContent;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/** Conjurer: six spirit creatures that fight for you, two at a time. */
public class ConjurerPower implements ExtraPower {
    @Override public Mutation mutation() { return Mutation.CONJURER; }

    /** Client -> server ability slots from here up choose spirit (slot - SPIRIT_SLOT). */
    public static final int SPIRIT_SLOT = 2000;
    public static final List<Kind> SPIRITS = List.of(Kind.EMBERFOX, Kind.STONEHORN, Kind.GALE_OWL, Kind.MIST_SERPENT, Kind.LANTERN_STAG, Kind.THORNBACK_BEAR);
    private static final int FOREVER = 20 * 60 * 60 * 24;

    public static boolean bonded(MutationData d, Kind k) { return d.level() >= k.level; }
    public static Kind chosen(MutationData d) {
        Kind k = SPIRITS.get(Math.floorMod(Kit.meter(d, "spirit"), SPIRITS.size()));
        return bonded(d, k) ? k : Kind.EMBERFOX;
    }
    /** When a fallen spirit can come back (game time). */
    public static long fallenUntil(MutationData d, Kind k) { return d.timer("fallen_" + k.id()); }
    /** Spirits grow 2% stronger per mastery level, up to triple. */
    public static double strength(MutationData d) { return Math.min(3, 1 + 0.02 * (d.level() - 1)) * Powers.power(d); }
    public static int limit(MutationData d) { return d.has(Secondary.THIRD_BOND) ? 3 : 2; }

    public static List<SpiritBeast> out(ServerPlayer p) {
        List<SpiritBeast> l = new ArrayList<>();
        for (Mob m : Minions.of(p)) if (m instanceof SpiritBeast s && s.kind() != Kind.GREAT_WYRM) l.add(s);
        l.sort(Comparator.comparingInt((SpiritBeast s) -> s.tickCount).reversed());
        return l;
    }

    public static double damageScale(ServerPlayer owner, SpiritBeast spirit, LivingEntity target) {
        MutationData d = ModAttachments.get(owner);
        double s = strength(d);
        if (Marks.has(target, "belled")) s *= 1.25;
        if (d.has(Secondary.PACK_TACTICS)) for (SpiritBeast o : out(owner)) if (o != spirit && o.getTarget() == target) { s *= 1.3; break; }
        return s;
    }

    // ------------------------------------------------------------------ every tick

    @Override
    public void tick(ServerPlayer p, MutationData d, long now) {
        int n = (int) SPIRITS.stream().filter(k -> bonded(d, k)).count(), known = Kit.meter(d, "bonds");
        if (n != known) {
            Kit.setMeter(p, "bonds", n);
            if (n > known) {
                Kind k = SPIRITS.get(n - 1);
                p.sendSystemMessage(Component.literal(known == 0 ? "Two spirits answer you: Emberfox and Stonehorn." : "A new spirit answers you: " + k.title + ". " + k.about + ".").withStyle(ChatFormatting.AQUA));
                Powers.sound(p, SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 0.8f);
            }
        }
        if (d.has(Secondary.WATCHFUL_SPIRITS) && now % 20 == 0 && !out(p).isEmpty()) {
            for (LivingEntity e : Kit.hostiles(p, 16)) if (!p.hasLineOfSight(e) || e.isInvisible()) Kit.glow(e, 30);
        }
        if (p.getVehicle() instanceof SpiritBeast && !Powers.timerActive(d, p.level(), "spirit_ride")) p.stopRiding();
    }

    @Override
    public void onMelee(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        if (!(d.has(Secondary.SHARED_STRENGTH) && !out(p).isEmpty())) e.setAmount(e.getAmount() * 0.6f);
    }

    /** A spirit died: its Conjurer feels it. */
    public static void fallen(ServerPlayer p, Kind k) {
        MutationData d = ModAttachments.get(p);
        boolean gentle = d.has(Secondary.GENTLE_PARTING);
        Powers.setTimer(p, "fallen_" + k.id(), gentle ? 600 : 1200);
        p.sendOverlayMessage(Component.literal(k.title + " has fallen. It can return in " + (gentle ? 30 : 60) + " seconds.").withStyle(ChatFormatting.RED));
        if (!gentle && p.isAlive() && !p.isCreative()) {
            p.setHealth(Math.max(1f, p.getHealth() - 4f));
            Powers.sound(p, SoundEvents.PLAYER_HURT, 1f, 0.8f);
        }
        Powers.sound(p, SoundEvents.BELL_RESONATE, 0.8f, 0.7f);
    }

    // ------------------------------------------------------------------ abilities

    private static boolean say(ServerPlayer p, String text) {
        p.sendOverlayMessage(Component.literal(text).withStyle(ChatFormatting.GRAY));
        return false;
    }

    public static void choose(ServerPlayer p, int i) {
        MutationData d = ModAttachments.get(p);
        if (!d.has(Mutation.CONJURER) || i < 0 || i >= SPIRITS.size()) return;
        Kind k = SPIRITS.get(i);
        if (!bonded(d, k)) { say(p, k.title + " answers at mastery level " + k.level + "."); return; }
        Kit.setMeter(p, "spirit", i);
        p.sendOverlayMessage(Component.literal(k.title).withStyle(ChatFormatting.AQUA).append(Component.literal("  " + k.about).withStyle(ChatFormatting.GRAY)));
        Powers.sound(p, SoundEvents.NOTE_BLOCK_BELL.value(), 0.7f, 0.8f + i * 0.12f);
    }

    public static SpiritBeast call(ServerPlayer p, Kind k, int ticks, Vec3 at) {
        MutationData d = ModAttachments.get(p);
        SpiritBeast s = Minions.spawn(p, ModContent.SPIRIT_BEAST.get(), at, ticks, k.title);
        if (s != null) s.setup(k, strength(d) / Powers.power(d) * (d.has(Secondary.OLD_FRIENDS) ? 1.4 : 1));
        return s;
    }

    @Override
    public boolean use(ServerPlayer p, MutationData d, ActiveAbility a) {
        ServerLevel level = (ServerLevel) p.level();
        switch (a) {
            case CONJURE -> {
                Kind k = chosen(d);
                List<SpiritBeast> out = out(p);
                for (SpiritBeast s : out) if (s.kind() == k) {
                    level.sendParticles(ParticleTypes.SOUL, s.getX(), s.getY() + 0.8, s.getZ(), 16, 0.4, 0.5, 0.4, 0.04);
                    s.discard();
                    say(p, k.title + " goes home.");
                    return true;
                }
                long wait = fallenUntil(d, k) - level.getGameTime();
                if (wait > 0) return say(p, k.title + " is still recovering (" + (wait + 19) / 20 + "s).");
                for (int i = 0; out.size() - i >= limit(d); i++) out.get(i).discard();
                Vec3 at = Kit.groundNear(level, p.position().add(p.getLookAngle().multiply(1, 0, 1).normalize().scale(2)), 1, p.getRandom());
                if (call(p, k, FOREVER, at) == null) return false;
                level.sendParticles(ParticleTypes.GLOW, at.x, at.y + 0.8, at.z, 40, 0.5, 0.8, 0.5, 0.1);
                Powers.sound(p, SoundEvents.BELL_BLOCK, 1f, 1.4f);
                return true;
            }
            case CHOOSE_SPIRIT -> {
                int i = SPIRITS.indexOf(chosen(d)), step = p.isShiftKeyDown() ? SPIRITS.size() - 1 : 1;
                do i = (i + step) % SPIRITS.size(); while (!bonded(d, SPIRITS.get(i)));
                choose(p, i);
                return true;
            }
            case SPIRIT_COMMAND -> {
                List<SpiritBeast> out = out(p);
                if (out.isEmpty()) return say(p, "Conjure a spirit first.");
                if (p.isShiftKeyDown()) {
                    for (SpiritBeast s : out) { s.setTarget(null); s.teleportTo(p.getX(), p.getY() + (s.kind().flies() ? 2 : 0), p.getZ()); }
                    Powers.sound(p, SoundEvents.BELL_BLOCK, 0.8f, 1.8f);
                    return true;
                }
                LivingEntity t = Kit.look(p, 32);
                boolean stag = false;
                for (SpiritBeast s : out) if (s.kind() == Kind.LANTERN_STAG) { heal(level, p, s); stag = true; }
                if (t == null || t instanceof Player || Minions.isMinion(t)) return stag || say(p, "Look at an enemy to command your spirits.");
                Minions.attack(p, t);
                for (SpiritBeast s : out) s.bigMove(level, p, t);
                Powers.sound(p, SoundEvents.BELL_BLOCK, 1f, 1.1f);
                return true;
            }
            case SPIRIT_RIDE -> {
                SpiritBeast mount = null;
                for (SpiritBeast s : out(p)) if (s.kind().rideable() && (mount == null || s.distanceToSqr(p) < mount.distanceToSqr(p))) mount = s;
                if (mount == null) return say(p, "Conjure your Stonehorn, Lantern Stag or Thornback Bear first.");
                Powers.setTimer(p, "spirit_ride", 600);
                mount.teleportTo(p.getX(), p.getY(), p.getZ());
                return p.startRiding(mount, true, false);
            }
            case TRADE_PLACES -> {
                SpiritBeast to = null;
                double best = -1;
                for (SpiritBeast s : out(p)) {
                    double dot = s.position().subtract(p.position()).normalize().dot(p.getLookAngle());
                    if (dot > best) { best = dot; to = s; }
                }
                if (to == null) return say(p, "Conjure a spirit first.");
                Vec3 mine = p.position(), theirs = to.position();
                to.teleportTo(mine.x, mine.y, mine.z);
                Vec3 safe = Powers.safeSpot(p, theirs);
                Powers.teleport(p, safe == null ? theirs : safe);
                p.resetFallDistance();
                Powers.particles(p, ParticleTypes.GLOW, 30, 0.5, 0.1);
                Powers.sound(p, SoundEvents.ENDERMAN_TELEPORT, 0.7f, 1.4f);
                return true;
            }
            default -> { return false; }
        }
    }

    private static void heal(ServerLevel level, ServerPlayer owner, SpiritBeast stag) {
        for (Player p : level.getEntitiesOfClass(Player.class, owner.getBoundingBox().inflate(10))) {
            p.heal(8f);
            for (var e : List.copyOf(p.getActiveEffects())) if (!e.getEffect().value().isBeneficial() && !e.is(ModContent.SUPPRESSED)) p.removeEffect(e.getEffect());
            level.sendParticles(ParticleTypes.HEART, p.getX(), p.getY() + 1.6, p.getZ(), 6, 0.4, 0.3, 0.4, 0);
        }
        level.sendParticles(ParticleTypes.WAX_ON, stag.getX(), stag.getY() + 1.6, stag.getZ(), 40, 1.5, 1, 1.5, 0.5);
        level.playSound(null, stag.getX(), stag.getY(), stag.getZ(), SoundEvents.AMETHYST_BLOCK_CHIME, stag.getSoundSource(), 1.2f, 1.2f);
    }

    @Override
    public float cooldownFactor(ServerPlayer p, MutationData d, ActiveAbility a) {
        return a == ActiveAbility.SPIRIT_COMMAND && Catalysts.holding(p, Mutation.CONJURER) ? 0.5f : 1f;
    }

    // ------------------------------------------------------------------ the Great Wyrm and the Calling Bell

    @Override
    public boolean ultimate(ServerPlayer p, MutationData d) {
        SpiritBeast w = call(p, Kind.GREAT_WYRM, 500, p.position().add(0, 6, 0));
        if (w == null) return false;
        Powers.particles(p, ParticleTypes.GLOW, 150, 3, 0.4);
        Powers.sound(p, SoundEvents.ENDER_DRAGON_GROWL, 1.2f, 1.5f);
        return true;
    }

    /** The Wyrm breathes spirit fire at the nearest enemy. */
    public static void wyrmBreath(ServerLevel level, ServerPlayer owner, SpiritBeast w) {
        LivingEntity t = Kit.hostiles(owner, 24).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(owner))).orElse(null);
        if (t == null) return;
        Vec3 from = w.position().add(0, 4, 0), to = t.position().add(0, 0.5, 0);
        Powers.line(level, from, to, ParticleTypes.SOUL_FIRE_FLAME, 0.35);
        level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, to.x, to.y, to.z, 60, 1.6, 0.4, 1.6, 0.06);
        level.playSound(null, w.getX(), w.getY(), w.getZ(), SoundEvents.ENDER_DRAGON_SHOOT, w.getSoundSource(), 1f, 1.3f);
        float dmg = (float) (12 * strength(ModAttachments.get(owner)));
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, t.getBoundingBox().inflate(3), LivingEntity::isAlive)) {
            if (e instanceof Player || Minions.isMinion(e)) continue;
            Powers.hurt(owner, e, dmg);
        }
    }

    @Override
    public void weaponHit(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        Marks.set(target, "belled", p.level().getGameTime() + 120, 1);
        Minions.attack(p, target);
        Powers.sound(target, SoundEvents.BELL_BLOCK, 0.7f, 1.6f);
    }
}
