package com.mutationsmod.mutations.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** The Leviathan of the Sunken Lab: circles, charges, and sends out a pulse that drags swimmers in. It never leaves the water. */
public class Leviathan extends PrisonBoss {
    private int phase = 120, charge, pulse = 300, bite;

    public Leviathan(EntityType<? extends Monster> type, Level level) { super(type, level, BossEvent.BossBarColor.BLUE); }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 220).add(Attributes.ATTACK_DAMAGE, 7).add(Attributes.ARMOR, 6)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1).add(Attributes.FOLLOW_RANGE, 36);
    }

    @Override
    protected void registerGoals() {
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, false, false, (e, l) -> e.isInWater()));
    }

    private boolean wet(Vec3 v) { return level().getFluidState(BlockPos.containing(v)).is(FluidTags.WATER); }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        LivingEntity t = getTarget();
        if (t != null && (!t.isInWater() || t.distanceToSqr(this) > 44 * 44)) { setTarget(null); t = null; }
        if (bite > 0) bite--;
        Vec3 goal;
        double speed;
        if (t == null) {
            BlockPos home = getHomePosition();
            Vec3 h = hasHome() ? Vec3.atCenterOf(home) : position();
            double a = tickCount * 0.012;
            goal = h.add(Math.cos(a) * 9, Math.sin(a * 0.7) * 1.5, Math.sin(a) * 6);
            speed = 0.13;
        } else {
            if (charge > 0) {
                charge--;
                goal = t.getBoundingBox().getCenter();
                speed = 0.46;
            } else {
                double a = tickCount * 0.035;
                goal = t.position().add(Math.cos(a) * 9, 1.5 + Math.sin(a * 0.6) * 2, Math.sin(a) * 9);
                speed = 0.26;
                if (--phase <= 0) { phase = 110; charge = 32; playSound(SoundEvents.ELDER_GUARDIAN_AMBIENT, 2f, 0.6f); }
            }
            if (bite == 0 && getBoundingBox().inflate(1.2).intersects(t.getBoundingBox())) {
                bite = 40;
                charge = 0;
                if (doHurtTarget(level, t)) { t.setDeltaMovement(getDeltaMovement().scale(1.4)); t.needsSync = true; }
                playSound(SoundEvents.PHANTOM_BITE, 1.5f, 0.5f);
            }
            if (--pulse <= 0) {
                pulse = 320;
                playSound(SoundEvents.ELDER_GUARDIAN_CURSE, 1.5f, 0.8f);
                level.sendParticles(ParticleTypes.BUBBLE, getX(), getY() + 1, getZ(), 160, 5, 3, 5, 0.3);
                for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(16), q -> q.isInWater() && !q.isCreative() && !q.isSpectator())) {
                    p.setDeltaMovement(position().subtract(p.position()).normalize().scale(1.1));
                    p.needsSync = true;
                    p.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, 100, 0), this);
                }
            }
        }
        Vec3 to = goal.subtract(position());
        Vec3 want = to.lengthSqr() < 0.5 ? Vec3.ZERO : to.normalize().scale(speed);
        if (!wet(position().add(0, 1.6, 0)) && want.y > -0.05) want = new Vec3(want.x, -0.1, want.z);          // stay under
        setDeltaMovement(getDeltaMovement().scale(0.86).add(want.scale(0.14 / 0.9 * 1.1)));
        if (getDeltaMovement().horizontalDistanceSqr() > 1.0e-4) {
            float yaw = (float) (Mth.atan2(getDeltaMovement().z, getDeltaMovement().x) * Mth.RAD_TO_DEG) - 90f;
            setYRot(Mth.approachDegrees(getYRot(), yaw, 8f));
            yBodyRot = getYRot();
            yHeadRot = getYRot();
        }
    }

    @Override
    public void travel(Vec3 input) {
        if (isInWater()) {
            move(MoverType.SELF, getDeltaMovement());
            calculateEntityAnimation(true);
        } else super.travel(input);
    }

    @Override public boolean isNoGravity() { return isInWater() || super.isNoGravity(); }
    @Override public boolean canBreatheUnderwater() { return true; }
    @Override public boolean isPushedByFluid(net.neoforged.neoforge.fluids.FluidType type) { return false; }
    @Override protected SoundEvent getAmbientSound() { return SoundEvents.ELDER_GUARDIAN_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.ELDER_GUARDIAN_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.ELDER_GUARDIAN_DEATH; }
}
