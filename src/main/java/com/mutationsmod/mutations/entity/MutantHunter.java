package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.ability.Suppression;
import com.mutationsmod.mutations.registry.ModContent;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RangedAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.RangedAttackMob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.arrow.Arrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** Mutant Hunter: keeps its distance and shoots Nullite bolts that switch powers off for 3 seconds. */
public class MutantHunter extends Monster implements RangedAttackMob {
    public MutantHunter(EntityType<? extends Monster> type, Level level) {
        super(type, level);
        this.xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 28).add(Attributes.ATTACK_DAMAGE, 4).add(Attributes.ARMOR, 5)
                .add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.FOLLOW_RANGE, 24);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new RangedAttackGoal(this, 1.0, 45, 65, 13f));
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 10f));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this, MutantHunter.class, HunterCaptain.class));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public void performRangedAttack(LivingEntity target, float power) {
        shoot(this, target, 2.0, 0);
    }

    /** One Nullite bolt at the target, turned {@code spread} degrees. */
    static void shoot(LivingEntity from, LivingEntity target, double damage, float spread) {
        if (!(from.level() instanceof ServerLevel level)) return;
        Arrow bolt = new Arrow(level, from, new ItemStack(Items.ARROW), null) {
            @Override
            protected void doPostHurtEffects(LivingEntity hit) {
                super.doPostHurtEffects(hit);
                nullify(hit, 60);
            }
        };
        bolt.setBaseDamage(damage);
        double dx = target.getX() - from.getX(), dz = target.getZ() - from.getZ(), dy = target.getY(0.4) - bolt.getY();
        double a = Math.toRadians(spread), x = dx * Math.cos(a) - dz * Math.sin(a), z = dx * Math.sin(a) + dz * Math.cos(a);
        bolt.shoot(x, dy + Math.sqrt(dx * dx + dz * dz) * 0.13, z, 1.9f, 5f);
        level.addFreshEntity(bolt);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, bolt.getX(), bolt.getY(), bolt.getZ(), 4, 0.1, 0.1, 0.1, 0);
        from.playSound(SoundEvents.CROSSBOW_SHOOT, 1f, 0.9f);
    }

    static void nullify(LivingEntity hit, int ticks) {
        if (hit instanceof ServerPlayer p) Suppression.apply(p, ticks, false);
        else hit.addEffect(new MobEffectInstance(ModContent.SUPPRESSED, ticks));
    }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.PILLAGER_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.PILLAGER_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.PILLAGER_DEATH; }
}
