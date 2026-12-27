package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.ability.extra.ConjurerPower;
import com.mutationsmod.mutations.ability.extra.Kit;
import com.mutationsmod.mutations.ability.extra.Marks;
import com.mutationsmod.mutations.ability.extra.Minions;
import com.mutationsmod.mutations.mutation.Secondary;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** One of a Conjurer's spirits. {@link Minions} picks its targets; this class is how each one fights. */
public class SpiritBeast extends PathfinderMob {
    public enum Kind {
        EMBERFOX("Emberfox", 1, 24, 5, 0.40, 0, 0.9f, 1.1f, "Sets enemies on fire"),
        STONEHORN("Stonehorn", 1, 60, 4, 0.25, 10, 1.3f, 1.5f, "Draws attacks to itself"),
        GALE_OWL("Gale Owl", 5, 20, 5, 0.30, 0, 0.8f, 1.2f, "Dives and knocks back"),
        MIST_SERPENT("Mist Serpent", 10, 30, 5, 0.32, 0, 1.1f, 1.4f, "Slows, wraps up and holds"),
        LANTERN_STAG("Lantern Stag", 20, 36, 0, 0.34, 0, 1.0f, 1.9f, "Heals you and your friends"),
        THORNBACK_BEAR("Thornback Bear", 30, 70, 9, 0.28, 4, 1.5f, 1.6f, "Heavy hits, hurts attackers"),
        GREAT_WYRM("Great Wyrm", 75, 200, 12, 0.30, 10, 3f, 5f, "");

        public final String title, about;
        public final int level;
        final double health, damage, speed, armor;
        final float width, height;

        Kind(String title, int level, double health, double damage, double speed, double armor, float width, float height, String about) {
            this.title = title; this.level = level; this.health = health; this.damage = damage; this.speed = speed; this.armor = armor;
            this.width = width; this.height = height; this.about = about;
        }

        public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
        public boolean rideable() { return this == STONEHORN || this == LANTERN_STAG || this == THORNBACK_BEAR; }
        public boolean flies() { return this == GALE_OWL || this == GREAT_WYRM; }
        public static Kind byId(int i) { return values()[Math.floorMod(i, values().length)]; }
    }

    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(SpiritBeast.class, EntityDataSerializers.INT);
    private int dive;                 // flyers: ticks left of a dive (positive) or until the next one (negative)

    public SpiritBeast(EntityType<? extends PathfinderMob> type, Level level) { super(type, level); }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 24).add(Attributes.ATTACK_DAMAGE, 5).add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FOLLOW_RANGE, 32).add(Attributes.ARMOR, 0).add(Attributes.KNOCKBACK_RESISTANCE, 0).add(Attributes.STEP_HEIGHT, 1.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(KIND, 0);
    }

    public Kind kind() { return Kind.byId(this.entityData.get(KIND)); }

    /** Sets which spirit this is and how strong it is. {@code strength} scales health and damage. */
    public void setup(Kind k, double healthScale) {
        this.entityData.set(KIND, k.ordinal());
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(k.health * healthScale);
        getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(k.damage);
        getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(k.speed);
        getAttribute(Attributes.ARMOR).setBaseValue(k.armor);
        getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(k == Kind.STONEHORN || k == Kind.THORNBACK_BEAR ? 0.8 : 0);
        setHealth(getMaxHealth());
        if (k.flies()) setNoGravity(true);
        refreshDimensions();
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (KIND.equals(key)) refreshDimensions();
    }

    @Override
    protected EntityDimensions getDefaultDimensions(Pose pose) { return EntityDimensions.scalable(kind().width, kind().height); }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.15, true) {
            @Override public boolean canUse() { return !kind().flies() && kind() != Kind.LANTERN_STAG && super.canUse(); }
        });
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7) {
            @Override public boolean canUse() { return !kind().flies() && !isVehicle() && super.canUse(); }
        });
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8f));
    }

    public @Nullable ServerPlayer conjurer() {
        UUID id = Minions.ownerOf(this);
        return id == null || !(level() instanceof ServerLevel sl) ? null : sl.getServer().getPlayerList().getPlayer(id);
    }

    @Override
    public void setTarget(@Nullable LivingEntity target) { super.setTarget(kind() == Kind.LANTERN_STAG ? null : target); }

    // ------------------------------------------------------------------ living

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        ServerPlayer owner = conjurer();
        if (owner == null) return;
        Kind k = kind();
        if (k.flies()) fly(level, owner);
        if (tickCount % 20 == 0) {
            if (k == Kind.STONEHORN) {
                for (Mob m : level.getEntitiesOfClass(Mob.class, getBoundingBox().inflate(10), m -> m.getTarget() == owner && Powers.isHostile(m))) m.setTarget(this);
            } else if (k == Kind.LANTERN_STAG && tickCount % 40 == 0 && distanceToSqr(owner) < 100) {
                for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(10))) {
                    if (p.getHealth() >= p.getMaxHealth()) continue;
                    p.heal(1f);
                    level.sendParticles(ParticleTypes.HEART, p.getX(), p.getY() + p.getBbHeight() + 0.2, p.getZ(), 1, 0.2, 0.1, 0.2, 0);
                }
            }
        }
        if (tickCount % 6 == 0) {
            var fx = switch (k) { case EMBERFOX -> ParticleTypes.FLAME; case GALE_OWL -> ParticleTypes.CLOUD; case MIST_SERPENT -> ParticleTypes.CLOUD;
                case LANTERN_STAG -> ParticleTypes.WAX_ON; case GREAT_WYRM -> ParticleTypes.GLOW; default -> null; };
            if (fx != null) level.sendParticles(fx, getX(), getY() + getBbHeight() * 0.5, getZ(), 1, getBbWidth() * 0.4, getBbHeight() * 0.3, getBbWidth() * 0.4, 0.005);
        }
    }

    /** Owls and the Wyrm circle their Conjurer and swoop at enemies. */
    private void fly(ServerLevel level, ServerPlayer owner) {
        boolean wyrm = kind() == Kind.GREAT_WYRM;
        LivingEntity t = getTarget();
        if (wyrm) {
            noPhysics = true;
            if (tickCount % 30 == 0) ConjurerPower.wyrmBreath(level, owner, this);
        } else if (t != null && t.isAlive() && dive <= -25) dive = 40;
        Vec3 want;
        double top;
        if (dive > 0 && t != null && t.isAlive()) {
            dive--;
            want = t.position().add(0, t.getBbHeight() * 0.6, 0);
            top = 0.75;
            if (distanceToSqr(want) < 3.2) {
                doHurtTarget(level, t);
                dive = 0;
            }
        } else {
            dive = Math.min(dive, 0) - 1;
            double a = tickCount * (wyrm ? 0.05 : 0.07), r = wyrm ? 8 : 2.6;
            want = owner.position().add(Math.cos(a) * r, wyrm ? 7 + Math.sin(tickCount * 0.03) * 1.5 : 3.2, Math.sin(a) * r);
            top = wyrm ? 0.8 : 0.5;
        }
        Vec3 to = want.subtract(position());
        double d = to.length();
        Vec3 v = d < 0.05 ? Vec3.ZERO : to.scale(Math.min(top, d * 0.2) / d);
        setDeltaMovement(getDeltaMovement().scale(0.5).add(v.scale(0.5)));
        needsSync = true;
        Vec3 face = dive > 0 || !wyrm && t == null ? to : getDeltaMovement();
        if (face.horizontalDistanceSqr() > 1e-4) {
            float yaw = (float) (Mth.atan2(face.z, face.x) * Mth.RAD_TO_DEG) - 90f;
            setYRot(Mth.rotLerp(0.3f, getYRot(), yaw));
            yBodyRot = getYRot();
            yHeadRot = getYRot();
        }
    }

    @Override
    public boolean doHurtTarget(ServerLevel level, Entity target) {
        ServerPlayer owner = conjurer();
        if (owner == null || !(target instanceof LivingEntity e)) return super.doHurtTarget(level, target);
        getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(kind().damage * ConjurerPower.damageScale(owner, this, e));
        boolean hit = super.doHurtTarget(level, target);
        if (hit) switch (kind()) {
            case EMBERFOX -> e.setRemainingFireTicks(Math.max(e.getRemainingFireTicks(), 80));
            case GALE_OWL -> { Powers.knockAway(e, position(), 1.0, 0.35); level.playSound(null, getX(), getY(), getZ(), SoundEvents.PHANTOM_SWOOP, getSoundSource(), 0.7f, 1.6f); }
            case MIST_SERPENT -> e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1));
            case STONEHORN -> Powers.knockAway(e, position(), 0.8, 0.25);
            default -> { }
        }
        return hit;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (kind() == Kind.GREAT_WYRM) return false;
        boolean hit = super.hurtServer(level, source, amount);
        if (hit && kind() == Kind.THORNBACK_BEAR && source.getDirectEntity() instanceof LivingEntity foe && !(foe instanceof Player) && !Minions.isMinion(foe)) {
            foe.hurtServer(level, damageSources().thorns(this), 3f);
        }
        return hit;
    }

    @Override
    public void die(DamageSource source) {
        ServerPlayer owner = conjurer();
        super.die(source);
        if (owner != null && kind() != Kind.GREAT_WYRM) ConjurerPower.fallen(owner, kind());
    }

    // ------------------------------------------------------------------ big moves

    /** This spirit's special move, aimed at {@code t}. */
    public void bigMove(ServerLevel level, ServerPlayer owner, LivingEntity t) {
        float power = (float) (ConjurerPower.strength(ModAttachments.get(owner)));
        Vec3 dir = t.position().subtract(position()).multiply(1, 0, 1);
        dir = dir.lengthSqr() < 0.01 ? getLookAngle() : dir.normalize();
        switch (kind()) {
            case EMBERFOX, STONEHORN -> {
                boolean fox = kind() == Kind.EMBERFOX;
                double len = Math.min(16, distanceTo(t) + 3);
                Powers.impulse(this, dir.scale(fox ? 1.9 : 1.5).add(0, 0.25, 0), true);
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(len), e -> e != this && e.isAlive())) {
                    Vec3 rel = e.position().subtract(position());
                    double along = rel.dot(dir);
                    if (along < 0 || along > len || rel.subtract(dir.scale(along)).horizontalDistance() > 1.8) continue;
                    if (!Powers.hurt(owner, e, (fox ? 8f : 7f) * power)) continue;
                    if (fox) e.setRemainingFireTicks(120);
                    else Powers.knockAway(e, position(), 1.8, 0.6);
                }
                for (int i = 0; i < len * 2; i++) {
                    Vec3 at = position().add(dir.scale(i * 0.5));
                    level.sendParticles(fox ? ParticleTypes.FLAME : ParticleTypes.POOF, at.x, at.y + 0.3, at.z, 3, 0.25, 0.2, 0.25, 0.02);
                }
                level.playSound(null, getX(), getY(), getZ(), fox ? SoundEvents.FIRECHARGE_USE : SoundEvents.RAVAGER_ROAR, getSoundSource(), 0.8f, fox ? 1.3f : 1.4f);
            }
            case GALE_OWL -> {
                for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, t.getBoundingBox().inflate(6), LivingEntity::isAlive)) {
                    if (e instanceof Player || Powers.friendly(owner, e) || Minions.isMinion(e)) continue;
                    Powers.hurt(owner, e, 4f * power);
                    Powers.knockAway(e, owner.position(), 2.0, 0.7);
                }
                level.sendParticles(ParticleTypes.CLOUD, t.getX(), t.getY() + 1, t.getZ(), 60, 3, 0.8, 3, 0.25);
                Powers.effect(owner, MobEffects.SLOW_FALLING, 120, 0);
                level.playSound(null, getX(), getY(), getZ(), SoundEvents.ENDER_DRAGON_FLAP, getSoundSource(), 1f, 1.4f);
            }
            case MIST_SERPENT -> {
                teleportTo(t.getX() - dir.x, t.getY(), t.getZ() - dir.z);
                Powers.hurt(owner, t, 5f * power);
                if (t.getMaxHealth() > 100) t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 100, 2));
                else Kit.root(t, 80);
                level.sendParticles(ParticleTypes.CLOUD, t.getX(), t.getY() + 0.8, t.getZ(), 40, 0.8, 0.6, 0.8, 0.02);
                level.playSound(null, getX(), getY(), getZ(), SoundEvents.ELDER_GUARDIAN_FLOP, getSoundSource(), 1f, 1.2f);
            }
            case THORNBACK_BEAR -> {
                if (distanceToSqr(t) > 25) Powers.impulse(this, dir.scale(Math.min(1.6, distanceTo(t) * 0.14)).add(0, 0.5, 0), true);
                Powers.later(level, distanceToSqr(t) > 25 ? 12 : 1, () -> {
                    if (!isAlive()) return;
                    for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(5), LivingEntity::isAlive)) {
                        if (e instanceof Player || Powers.friendly(owner, e) || Minions.isMinion(e)) continue;
                        Powers.hurt(owner, e, 10f * power);
                        Powers.knockAway(e, position(), 0.8, 0.6);
                    }
                    level.sendParticles(ParticleTypes.EXPLOSION, getX(), getY() + 0.4, getZ(), 6, 2, 0.2, 2, 0);
                    level.playSound(null, getX(), getY(), getZ(), SoundEvents.MACE_SMASH_GROUND_HEAVY, getSoundSource(), 1f, 0.8f);
                });
            }
            default -> { }
        }
    }

    // ------------------------------------------------------------------ riding (Spirit Ride)

    @Override
    public @Nullable LivingEntity getControllingPassenger() { return getFirstPassenger() instanceof Player p ? p : super.getControllingPassenger(); }

    @Override
    protected void tickRidden(Player rider, Vec3 input) {
        super.tickRidden(rider, input);
        setRot(rider.getYRot(), rider.getXRot() * 0.5f);
        yRotO = yBodyRot = yHeadRot = getYRot();
    }

    @Override
    protected Vec3 getRiddenInput(Player rider, Vec3 self) { return new Vec3(rider.xxa * 0.5, 0, rider.zza > 0 ? rider.zza : rider.zza * 0.4); }

    @Override
    protected float getRiddenSpeed(Player rider) { return 0.36f; }

    // ------------------------------------------------------------------ odds and ends

    @Override public boolean causeFallDamage(double distance, float modifier, DamageSource source) { return false; }
    @Override public boolean fireImmune() { return kind() == Kind.EMBERFOX || super.fireImmune(); }
    @Override public boolean canBreatheUnderwater() { return true; }
    @Override public boolean removeWhenFarAway(double distSqr) { return false; }
    @Override protected @Nullable SoundEvent getHurtSound(DamageSource source) { return SoundEvents.AMETHYST_BLOCK_HIT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.ALLAY_DEATH; }
}
