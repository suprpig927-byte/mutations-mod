package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.ability.Suppression;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.mutation.Secondary;
import com.mutationsmod.mutations.registry.ModWeapons;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.projectile.hurtingprojectile.SmallFireball;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.TridentItem;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForgeMod;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Transformer: collect creatures' DNA, then become them. */
public class TransformerPower implements ExtraPower {
    @Override public Mutation mutation() { return Mutation.TRANSFORMER; }

    /** Client -> server ability slots from here up choose form (slot - FORM_SLOT). */
    public static final int FORM_SLOT = 3000;
    public static final int FULL = 1200, NEEDED = 3;

    /** The forms. HUMAN is what you are when you're not transformed; CHIMERA is the ultimate. */
    public enum Form {
        //        name          size  speed  attack health armor reach  model
        HUMAN("Human",           0,     0,     0,    0,    0,   0,   1f, "Beast Claw: one heavy swipe"),
        WOLF("Wolf",            -0.4,   0.45,  5,    0,    2,   0,   1f, "Fast, pounces"),
        SPIDER("Spider",        -0.5,   0.15,  4,    0,    2,   0,   1f, "Climbs walls, shoots webs"),
        CREEPER("Creeper",      -0.1,   0,     3,    0,    2,   0,   1f, "Explodes and survives"),
        PHANTOM("Phantom",      -0.45,  0.1,   5,   -0.5,  0,   0,   1f, "Flies and swoops"),
        GUARDIAN("Guardian",    -0.4,  -0.25,  4,    0,    6,   0,   1f, "Breathes water, fires a laser"),
        IRON_GOLEM("Iron Golem", 0.3,  -0.25, 12,    1,   10,   0.5, 1f, "Tough, hurls enemies"),
        BLAZE("Blaze",           0,     0.1,   5,    0,    4,   0,   1f, "Hovers, throws fireballs"),
        ENDERMAN("Enderman",     0.45,  0.2,   7,    0,    0,   2,   1f, "Long reach, teleports"),
        CHIMERA("Apex Chimera",  0.5,   0.35, 14,    1,   10,   2,   0.62f, "Every form at once");

        public final String title, about;
        final double size, speed, attack, health, armor, reach;
        public final float model;

        Form(String title, double size, double speed, double attack, double health, double armor, double reach, float model, String about) {
            this.title = title; this.size = size; this.speed = speed; this.attack = attack; this.health = health; this.armor = armor;
            this.reach = reach; this.model = model; this.about = about;
        }

        public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
        public static Form byId(int i) { return values()[Math.floorMod(i, values().length)]; }

        /** The form this creature's DNA teaches, or null. */
        public static Form from(EntityType<?> t) {
            if (t == EntityTypes.WOLF) return WOLF;
            if (t == EntityTypes.SPIDER || t == EntityTypes.CAVE_SPIDER) return SPIDER;
            if (t == EntityTypes.CREEPER) return CREEPER;
            if (t == EntityTypes.PHANTOM) return PHANTOM;
            if (t == EntityTypes.GUARDIAN || t == EntityTypes.ELDER_GUARDIAN) return GUARDIAN;
            if (t == EntityTypes.IRON_GOLEM) return IRON_GOLEM;
            if (t == EntityTypes.BLAZE) return BLAZE;
            if (t == EntityTypes.ENDERMAN) return ENDERMAN;
            return null;
        }
    }

    public static final List<Form> LEARNABLE = List.of(Form.WOLF, Form.SPIDER, Form.CREEPER, Form.PHANTOM, Form.GUARDIAN, Form.IRON_GOLEM, Form.BLAZE, Form.ENDERMAN);

    public static Form form(MutationData d) { return Form.byId(Kit.meter(d, "form")); }
    public static int dna(MutationData d, Form f) { return f == Form.WOLF ? NEEDED : Kit.meter(d, "dna_" + f.id()); }
    public static boolean knows(MutationData d, Form f) { return dna(d, f) >= NEEDED; }
    public static Form chosen(MutationData d) {
        Form f = Form.byId(Kit.meter(d, "chosen"));
        return LEARNABLE.contains(f) && knows(d, f) ? f : Form.WOLF;
    }
    /** The traits of the form you just left, with Leftovers. */
    public static Form leftover(MutationData d, long now) { return d.timer("leftover") > now ? Form.byId(Kit.meter(d, "last_form")) : Form.HUMAN; }
    /** True if you have this form's body, are the Chimera, or still carry its traits. */
    public static boolean has(MutationData d, Form f, long now) { Form is = form(d); return is == f || is == Form.CHIMERA || leftover(d, now) == f; }

    // ------------------------------------------------------------------ every tick

    @Override
    public void tick(ServerPlayer p, MutationData d, long now) {
        if (Kit.meter(d, "genes") == 0) {
            ModAttachments.set(p, ModAttachments.get(p).withTimer("m_genes", 1).withTimer("m_stability", FULL).withTimer("m_chosen", Form.WOLF.ordinal()));
            p.sendSystemMessage(Component.literal("Your genes shift. You already know the Wolf form. Defeat 3 of a creature to learn its form, or sneak and right-click a friendly one with an empty hand.").withStyle(ChatFormatting.LIGHT_PURPLE));
            d = ModAttachments.get(p);
        }
        Form f = form(d);
        if (f == Form.CHIMERA && !Powers.timerActive(d, p.level(), "apex")) { become(p, Form.HUMAN); f = Form.HUMAN; }
        if (now % 10 == 0) {
            if (f != Form.HUMAN && f != Form.CHIMERA) {
                Kit.addMeter(p, "stability", d.has(Secondary.STABLE_GENES) ? -5 : -10, FULL);
                if (Kit.meter(ModAttachments.get(p), "stability") <= 0) {
                    become(p, Form.HUMAN);
                    f = Form.HUMAN;
                    if (!d.has(Secondary.SOFT_LANDING)) {
                        Powers.setTimer(p, "form_worn", 200);
                        Powers.effect(p, MobEffects.SLOWNESS, 200, 1);
                        Powers.effect(p, MobEffects.WEAKNESS, 200, 0);
                    }
                    p.sendOverlayMessage(Component.literal("Your genes give out. You're human again.").withStyle(ChatFormatting.RED));
                }
            } else if (f == Form.HUMAN) Kit.addMeter(p, "stability", Catalysts.holding(p, Mutation.TRANSFORMER) ? 30 : 15, FULL);
        }
        d = ModAttachments.get(p);
        body(p, f, d);
        Form left = leftover(d, now);
        boolean climb = has(d, Form.SPIDER, now), water = has(d, Form.GUARDIAN, now), fire = has(d, Form.BLAZE, now);
        if (now % 20 == 0) {
            if (f == Form.SPIDER) Powers.effect(p, MobEffects.NIGHT_VISION, 260, 0);
            if (water) { Powers.effect(p, MobEffects.WATER_BREATHING, 60, 0); if (p.isInWater()) Powers.effect(p, MobEffects.DOLPHINS_GRACE, 60, 0); }
            if (fire) { Powers.effect(p, MobEffects.FIRE_RESISTANCE, 60, 0); p.clearFire(); }
            if (left == Form.WOLF) Powers.effect(p, MobEffects.SPEED, 30, 1);
            if (left == Form.PHANTOM || f == Form.BLAZE) Powers.effect(p, MobEffects.SLOW_FALLING, 30, 0);
            if ((f == Form.WOLF || f == Form.CHIMERA)) for (LivingEntity e : Kit.hostiles(p, 16)) Kit.glow(e, 30);
            if ((f == Form.BLAZE || f == Form.ENDERMAN) && p.isInWaterOrRain()) Powers.hurtSelf(p, 1f);
        }
        if (climb || f == Form.WOLF) p.resetFallDistance();
        if (now % 5 == 0 && f != Form.HUMAN) {
            var fx = switch (f) { case BLAZE -> ParticleTypes.SMOKE; case ENDERMAN -> ParticleTypes.PORTAL; case GUARDIAN -> ParticleTypes.BUBBLE; case CHIMERA -> ParticleTypes.CHERRY_LEAVES; default -> null; };
            if (fx != null) Powers.particles(p, fx, 2, 0.4, 0.02);
        }
    }

    /** Applies (or, for HUMAN, clears) everything a body changes about you. */
    private static void body(ServerPlayer p, Form f, MutationData d) {
        double strong = 1 + (d.has(Secondary.NATURAL_WEAPONS) ? 0.3 : 0);
        Powers.mult(p, Attributes.SCALE, "form", f.size);
        Powers.mult(p, Attributes.MOVEMENT_SPEED, "form", f.speed);
        Powers.add(p, Attributes.ATTACK_DAMAGE, "form", f.attack * strong * Powers.power(d));
        Powers.mult(p, Attributes.MAX_HEALTH, "form", f.health);
        Powers.add(p, Attributes.ARMOR, "form", f.armor);
        Powers.add(p, Attributes.ENTITY_INTERACTION_RANGE, "form", f.reach);
        Powers.add(p, Attributes.BLOCK_INTERACTION_RANGE, "form", f.reach);
        Powers.add(p, Attributes.KNOCKBACK_RESISTANCE, "form", f == Form.IRON_GOLEM || f == Form.CHIMERA ? 1 : 0);
        Powers.add(p, Attributes.STEP_HEIGHT, "form", f == Form.SPIDER || f == Form.WOLF || f.size > 0.2 ? 0.5 : 0);
        boolean fly = f == Form.PHANTOM || f == Form.CHIMERA, had = p.getAttributeValue(NeoForgeMod.CREATIVE_FLIGHT) > 0;
        Powers.add(p, NeoForgeMod.CREATIVE_FLIGHT, "form_flight", fly ? 1 : 0);
        if (had && !fly && p.getAttributeValue(NeoForgeMod.CREATIVE_FLIGHT) <= 0 && p.getAbilities().flying && !p.isCreative() && !p.isSpectator()) {
            p.getAbilities().flying = false;
            p.onUpdateAbilities();
            Powers.effect(p, MobEffects.SLOW_FALLING, 200, 0);
        }
        if (p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
    }

    /** Is there room to stand here with this body? */
    private static boolean fits(ServerPlayer p, Form f) {
        double h = 1.8 * (1 + f.size), w = 0.3 * (1 + f.size) - 0.05;
        return h <= p.getBbHeight() || p.level().noCollision(p, new net.minecraft.world.phys.AABB(p.getX() - w, p.getY() + 0.01, p.getZ() - w, p.getX() + w, p.getY() + h, p.getZ() + w));
    }

    /** Changes body, with all the fuss that goes with it. */
    public static boolean become(ServerPlayer p, Form f) {
        MutationData d = ModAttachments.get(p);
        Form was = form(d);
        if (was == f) return false;
        long now = p.level().getGameTime();
        MutationData next = d.withTimer("m_form", f.ordinal());
        if (was != Form.HUMAN && was != Form.CHIMERA) {
            next = next.withTimer("m_last_form", was.ordinal());
            if (f == Form.HUMAN && d.has(Secondary.LEFTOVERS)) next = next.withTimer("leftover", now + 300);
        }
        if (f != Form.HUMAN) next = next.withTimer("leftover", 0);
        ModAttachments.set(p, next);
        body(p, f, next);
        if (f.health > 0) p.heal((float) (p.getMaxHealth() * 0.25));
        if (d.has(Secondary.FRESH_SKIN) && !Powers.timerActive(d, p.level(), "fresh_skin")) {
            p.heal(4f);
            Powers.setTimer(p, "fresh_skin", 200);
        }
        Powers.particles(p, ParticleTypes.POOF, 25, 0.6, 0.06);
        Powers.particles(p, ParticleTypes.CHERRY_LEAVES, 20, 0.6, 0.1);
        Powers.sound(p, f == Form.HUMAN ? SoundEvents.PUFFER_FISH_BLOW_OUT : SoundEvents.ZOMBIE_VILLAGER_CONVERTED, 0.7f, f == Form.HUMAN ? 1f : 1.5f);
        return true;
    }

    // ------------------------------------------------------------------ DNA

    @Override
    public void onKill(ServerPlayer p, MutationData d, LivingEntity victim) {
        Form f = Form.from(victim.getType());
        if (f != null) sample(p, f, d.has(Secondary.FAST_LEARNER) ? NEEDED : 1);
    }

    static void sample(ServerPlayer p, Form f, int n) {
        MutationData d = ModAttachments.get(p);
        if (knows(d, f)) return;
        int have = Math.min(NEEDED, dna(d, f) + n);
        Kit.setMeter(p, "dna_" + f.id(), have);
        if (have < NEEDED) { p.sendOverlayMessage(Component.literal(f.title + " DNA: " + have + " of " + NEEDED).withStyle(ChatFormatting.LIGHT_PURPLE)); return; }
        p.sendSystemMessage(Component.literal("New form learned: " + f.title + ". " + f.about + ".").withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD));
        Powers.sound(p, SoundEvents.PLAYER_LEVELUP, 0.8f, 1.5f);
        Powers.particles(p, ParticleTypes.CHERRY_LEAVES, 40, 0.8, 0.2);
        Kit.setMeter(p, "chosen", f.ordinal());
    }

    /** Sneak + empty hand on a friendly creature: take a sample without hurting it. */
    public static void onInteract(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || !p.isShiftKeyDown() || !p.getMainHandItem().isEmpty() || !(e.getTarget() instanceof Mob m)) return;
        MutationData d = ModAttachments.get(p);
        Form f = Form.from(m.getType());
        if (f == null || !d.has(Mutation.TRANSFORMER) || Suppression.active(d, p.level()) || knows(d, f) || Powers.isHostile(m) || m.getTarget() == p) return;
        sample(p, f, NEEDED);
        e.setCanceled(true);
    }

    // ------------------------------------------------------------------ no hands: weapons and tools

    private static boolean clawed(ItemStack s) { return s.is(ModWeapons.GENE_CLAW.get()); }

    @Override
    public void onMelee(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        Form f = form(d);
        if (f == Form.HUMAN) return;
        ItemStack held = p.getMainHandItem();
        if (!held.isEmpty() && !clawed(held)) {
            float bare = (float) ((1 + f.attack * (d.has(Secondary.NATURAL_WEAPONS) ? 1.3 : 1)) * Powers.power(d));
            e.setAmount(Math.min(e.getAmount(), bare));
        }
        switch (f) {
            case SPIDER -> target.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0));
            case BLAZE -> target.setRemainingFireTicks(80);
            case IRON_GOLEM -> Powers.impulse(target, new Vec3(0, 0.45, 0), false);
            case CHIMERA -> { target.setRemainingFireTicks(80); Powers.knockAway(target, p.position(), 0.8, 0.4); }
            default -> { }
        }
    }

    public static void onUseItem(PlayerInteractEvent.RightClickItem e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        MutationData d = ModAttachments.get(p);
        if (!d.has(Mutation.TRANSFORMER) || form(d) == Form.HUMAN || clawed(e.getItemStack())) return;
        var item = e.getItemStack().getItem();
        if (item instanceof ProjectileWeaponItem || item instanceof TridentItem || ModWeapons.owner(item) != null) {
            p.sendOverlayMessage(Component.literal("You can't use that without hands.").withStyle(ChatFormatting.GRAY));
            e.setCanceled(true);
        }
    }

    public static void onBreakSpeed(PlayerEvent.BreakSpeed e) {
        MutationData d = ModAttachments.get(e.getEntity());
        if (!d.has(Mutation.TRANSFORMER) || form(d) == Form.HUMAN || e.getEntity().getMainHandItem().isEmpty()) return;
        e.setNewSpeed(Math.min(e.getNewSpeed(), form(d) == Form.IRON_GOLEM || form(d) == Form.CHIMERA ? 4f : 1f));
    }

    // ------------------------------------------------------------------ taking damage

    @Override
    public void onHurt(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d) {
        long now = p.level().getGameTime();
        if (e.getSource().is(net.minecraft.tags.DamageTypeTags.IS_FIRE) && has(d, Form.BLAZE, now)) { e.setCanceled(true); p.clearFire(); return; }
        if (e.getSource().is(net.minecraft.tags.DamageTypeTags.IS_FALL) && (has(d, Form.SPIDER, now) || has(d, Form.PHANTOM, now) || form(d) == Form.IRON_GOLEM)) { e.setCanceled(true); return; }
        Form f = form(d);
        if ((f == Form.GUARDIAN || f == Form.CHIMERA) && e.getSource().getDirectEntity() instanceof LivingEntity foe && foe != p) Powers.reflect(p, foe, 3f);
    }

    @Override
    public boolean ignoredBy(ServerPlayer p, MutationData d, Mob mob) {
        Form f = Form.from(mob.getType());
        return f != null && f != Form.WOLF && f != Form.IRON_GOLEM && has(d, f, p.level().getGameTime()) && form(d) != Form.CHIMERA;
    }

    // ------------------------------------------------------------------ abilities

    private static boolean say(ServerPlayer p, String text) {
        p.sendOverlayMessage(Component.literal(text).withStyle(ChatFormatting.GRAY));
        return false;
    }

    public static void choose(ServerPlayer p, int i) {
        MutationData d = ModAttachments.get(p);
        if (!d.has(Mutation.TRANSFORMER) || i < 0 || i >= LEARNABLE.size()) return;
        Form f = LEARNABLE.get(i);
        if (!knows(d, f)) { say(p, "You don't have " + f.title + " DNA yet (" + dna(d, f) + " of " + NEEDED + ")."); return; }
        Kit.setMeter(p, "chosen", f.ordinal());
        p.sendOverlayMessage(Component.literal(f.title).withStyle(ChatFormatting.LIGHT_PURPLE).append(Component.literal("  " + f.about).withStyle(ChatFormatting.GRAY)));
        Powers.sound(p, SoundEvents.SLIME_BLOCK_PLACE, 0.8f, 1.2f);
    }

    @Override
    public boolean use(ServerPlayer p, MutationData d, ActiveAbility a) {
        ServerLevel level = (ServerLevel) p.level();
        Form f = form(d);
        switch (a) {
            case TRANSFORM -> {
                if (f == Form.CHIMERA) return false;
                Form to = f == chosen(d) ? Form.HUMAN : chosen(d);
                return change(p, d, to);
            }
            case CHOOSE_FORM -> {
                int i = LEARNABLE.indexOf(chosen(d)), step = p.isShiftKeyDown() ? LEARNABLE.size() - 1 : 1;
                do i = (i + step) % LEARNABLE.size(); while (!knows(d, LEARNABLE.get(i)));
                choose(p, i);
                return true;
            }
            case FORM_POWER -> {
                boolean done = power(level, p, d, f == Form.CHIMERA ? chosen(d) : f);
                if (Powers.timerActive(d, level, "hybrid")) {
                    Form other = Form.byId(Kit.meter(d, "hybrid_form"));
                    if (other != f) done |= power(level, p, d, other);
                }
                return done;
            }
            case QUICK_CHANGE -> {
                Form last = Form.byId(Kit.meter(d, "last_form"));
                if (last == Form.HUMAN || last == f || f == Form.CHIMERA) return say(p, "You have no other form to go back to.");
                if (!change(p, d, last)) return false;
                for (LivingEntity e : Kit.foes(p, 5)) { Powers.hurt(p, e, 4f * Powers.power(d)); Powers.knockAway(e, p.position(), 1.6, 0.5); }
                level.sendParticles(ParticleTypes.CHERRY_LEAVES, p.getX(), p.getY() + 0.8, p.getZ(), 80, 2, 0.6, 2, 0.3);
                return true;
            }
            case HYBRID -> {
                Form other = f == Form.HUMAN || f == chosen(d) ? Form.byId(Kit.meter(d, "last_form")) : chosen(d);
                if (f == Form.HUMAN || f == Form.CHIMERA || other == Form.HUMAN || other == f) return say(p, "Transform first, and choose a second form to mix in.");
                Powers.setTimer(p, "hybrid", 400);
                Kit.setMeter(p, "hybrid_form", other.ordinal());
                p.sendOverlayMessage(Component.literal(f.title + " + " + other.title).withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD));
                Powers.sound(p, SoundEvents.ZOMBIE_VILLAGER_CURE, 0.6f, 1.6f);
                return true;
            }
            default -> { return false; }
        }
    }

    private static boolean change(ServerPlayer p, MutationData d, Form to) {
        if (to != Form.HUMAN) {
            if (Powers.timerActive(d, p.level(), "form_worn")) return say(p, "You're too worn out to change.");
            if (Kit.meter(d, "stability") < FULL / 10) return say(p, "Your genes need a moment to settle.");
            if (!fits(p, to)) return say(p, "There isn't room for that form here.");
        }
        return become(p, to);
    }

    @Override
    public float cooldownFactor(ServerPlayer p, MutationData d, ActiveAbility a) {
        return a == ActiveAbility.FORM_POWER && form(d) == Form.CHIMERA ? 0.2f : 1f;
    }

    /** The power of one form. */
    private static boolean power(ServerLevel level, ServerPlayer p, MutationData d, Form f) {
        float s = Powers.power(d) * (d.has(Secondary.NATURAL_WEAPONS) ? 1.3f : 1f);
        Vec3 look = p.getLookAngle();
        switch (f) {
            case HUMAN -> {
                for (LivingEntity e : Powers.cone(p, 4, 0.3)) { Powers.hurt(p, e, 7f * s); Powers.knockAway(e, p.position(), 0.6, 0.2); }
                Vec3 at = p.getEyePosition().add(look.scale(1.6));
                level.sendParticles(ParticleTypes.SWEEP_ATTACK, at.x, at.y - 0.3, at.z, 3, 0.5, 0.2, 0.5, 0);
                Powers.sound(p, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.7f);
            }
            case WOLF -> {
                Powers.impulse(p, look.multiply(1, 0.5, 1).normalize().scale(1.5).add(0, 0.35, 0), true);
                Powers.sound(p, SoundEvents.WOLF_SHAKE, 1f, 0.8f);
                for (int i = 3; i <= 15; i += 3) Powers.later(level, i, () -> {
                    if (!p.isAlive()) return;
                    for (LivingEntity e : Kit.foes(p, 2.2)) if (Powers.hurt(p, e, 9f * s)) Kit.root(e, 30);
                });
            }
            case SPIDER -> {
                LivingEntity t = Kit.look(p, 24);
                if (t == null) return say(p, "Look at an enemy to web it.");
                Powers.line(level, p.getEyePosition(), t.getBoundingBox().getCenter(), ParticleTypes.ITEM_COBWEB, 0.4);
                Powers.hurt(p, t, 3f * s);
                if (t.getMaxHealth() > 100) t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 100, 2)); else Kit.root(t, 80);
                level.sendParticles(ParticleTypes.ITEM_COBWEB, t.getX(), t.getY() + 0.8, t.getZ(), 40, 0.5, 0.6, 0.5, 0.02);
                Powers.sound(p, SoundEvents.SPIDER_AMBIENT, 1f, 1.6f);
            }
            case CREEPER -> {
                Powers.sound(p, SoundEvents.CREEPER_PRIMED, 1f, 1.2f);
                Powers.later(level, 12, () -> {
                    if (!p.isAlive()) return;
                    for (LivingEntity e : Kit.foes(p, 5.5)) {
                        Powers.hurt(p, e, (float) (22 * Math.max(0.35, 1 - p.distanceTo(e) / 8)) * s);
                        Powers.knockAway(e, p.position(), 1.4, 0.6);
                    }
                    level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, p.getX(), p.getY() + 0.6, p.getZ(), 1, 0, 0, 0, 0);
                    Powers.sound(p, SoundEvents.GENERIC_EXPLODE.value(), 1.2f, 1f);
                });
            }
            case PHANTOM -> {
                Powers.impulse(p, look.scale(2.0), true);
                Powers.sound(p, SoundEvents.PHANTOM_SWOOP, 1f, 1f);
                java.util.Set<LivingEntity> hit = new java.util.HashSet<>();
                for (int i = 1; i <= 12; i++) Powers.later(level, i, () -> { for (LivingEntity e : Kit.foes(p, 2.4)) if (hit.add(e)) Powers.hurt(p, e, 10f * s); });
            }
            case GUARDIAN -> {
                Powers.sound(p, SoundEvents.GUARDIAN_ATTACK, 1f, 1.4f);
                Powers.later(level, 18, () -> {
                    if (!p.isAlive()) return;
                    boolean before = Powers.ABILITY_DAMAGE.get();
                    Powers.ABILITY_DAMAGE.set(true);
                    try {
                        for (LivingEntity e : Kit.beam(p, 24, 0, ParticleTypes.ELECTRIC_SPARK)) {
                            if (e instanceof net.minecraft.world.entity.player.Player || Minions.isMinion(e)) continue;
                            e.hurtServer(level, p.damageSources().indirectMagic(p, p), 13f * s);
                        }
                    } finally { Powers.ABILITY_DAMAGE.set(before); }
                    Powers.line(level, p.getEyePosition().subtract(0, 0.1, 0), Kit.lookPoint(p, 24), ParticleTypes.BUBBLE_POP, 0.3);
                    Powers.sound(p, SoundEvents.ELDER_GUARDIAN_HURT, 0.8f, 1.6f);
                });
            }
            case IRON_GOLEM -> {
                LivingEntity t = Kit.look(p, 6);
                if (t == null) return say(p, "Get close to an enemy to hurl it.");
                Powers.hurt(p, t, 9f * s);
                Powers.impulse(t, look.multiply(1, 0, 1).scale(0.7).add(0, t.getMaxHealth() > 100 ? 0.5 : 1.4, 0), true);
                Powers.sound(p, SoundEvents.IRON_GOLEM_ATTACK, 1.2f, 0.8f);
            }
            case BLAZE -> {
                for (int i = 0; i < 3; i++) Powers.later(level, i * 4 + 1, () -> {
                    if (!p.isAlive()) return;
                    Vec3 dir = p.getLookAngle();
                    SmallFireball b = new SmallFireball(level, p, dir) {
                        @Override protected void onHitBlock(BlockHitResult hit) { discard(); }       // never sets the scenery alight
                    };
                    b.setPos(p.getX() + dir.x * 0.8, p.getEyeY() - 0.2 + dir.y * 0.8, p.getZ() + dir.z * 0.8);
                    level.addFreshEntity(b);
                    Powers.sound(p, SoundEvents.BLAZE_SHOOT, 0.8f, 1f);
                });
            }
            case ENDERMAN -> {
                Vec3 to = Powers.safeSpot(p, Kit.lookPoint(p, 24).subtract(look.scale(0.6)));
                if (to == null) return say(p, "There is no room there.");
                Powers.particles(p, ParticleTypes.PORTAL, 40, 0.5, 0.5);
                Powers.teleport(p, to);
                p.resetFallDistance();
                Powers.particles(p, ParticleTypes.PORTAL, 40, 0.5, 0.5);
                Powers.sound(p, SoundEvents.ENDERMAN_TELEPORT, 1f, 1f);
            }
            default -> { return false; }
        }
        return true;
    }

    @Override
    public boolean ultimate(ServerPlayer p, MutationData d) {
        if (!fits(p, Form.CHIMERA)) return say(p, "There isn't room for the Apex Chimera here.");
        Powers.setTimer(p, "apex", 400);
        if (form(d) != Form.CHIMERA) become(p, Form.CHIMERA);
        p.heal(p.getMaxHealth());
        for (LivingEntity e : Kit.foes(p, 8)) { Powers.hurt(p, e, 10f * Powers.power(d)); Powers.knockAway(e, p.position(), 1.8, 0.6); }
        Powers.sound(p, SoundEvents.RAVAGER_ROAR, 1.5f, 0.7f);
        return true;
    }

    @Override
    public void weaponHit(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        Kit.addMeter(p, "stability", 40, FULL);
        Powers.particles(target, ParticleTypes.CHERRY_LEAVES, 4, 0.3, 0.05);
    }

    @Override
    public void onDeath(ServerPlayer p, MutationData d) { reset(p); }

    @Override
    public void reset(ServerPlayer p) {
        if (form(ModAttachments.get(p)) != Form.HUMAN) Kit.setMeter(p, "form", 0);
        body(p, Form.HUMAN, ModAttachments.get(p));
    }
}
