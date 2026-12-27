package com.mutationsmod.mutations.entity;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Arena Champion: a red ring on the floor shows where the next leap will land. Below half health it leaps more often. */
public class ArenaChampion extends PrisonBoss {
    private int leap = 100, land = -1;
    private Vec3 spot;

    public ArenaChampion(EntityType<? extends Monster> type, Level level) { super(type, level, BossEvent.BossBarColor.RED); }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 240).add(Attributes.ATTACK_DAMAGE, 7).add(Attributes.ARMOR, 10)
                .add(Attributes.MOVEMENT_SPEED, 0.28).add(Attributes.KNOCKBACK_RESISTANCE, 0.8).add(Attributes.FOLLOW_RANGE, 40).add(Attributes.SCALE, 1.25);
    }

    @Override protected int attackInterval() { return 45; }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        LivingEntity t = getTarget();
        boolean angry = getHealth() < getMaxHealth() / 2;
        if (land < 0) {
            if (t == null || --leap > 0) return;
            spot = t.position();
            land = 30;
            playSound(SoundEvents.RAVAGER_ROAR, 1.5f, 1.1f);
            return;
        }
        land--;
        if (land % 5 == 0) for (int i = 0; i < 28; i++) {
            double a = i * Math.PI / 14;
            level.sendParticles(new DustParticleOptions(0xFF4060, 1.5f), spot.x + Math.cos(a) * 3.5, spot.y + 0.15, spot.z + Math.sin(a) * 3.5, 1, 0, 0, 0, 0);
        }
        if (land == 12) {
            Vec3 d = spot.subtract(position());
            setDeltaMovement(d.x / 7.5, 0.6, d.z / 7.5);          // air drag eats a good part of it
            needsSync = true;
        }
        if (land > 0) return;
        land = -1;
        leap = angry ? 90 : 150;
        fallDistance = 0;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.5, 1.5, 3.5), e -> e != this && (e instanceof Player || e == getTarget()))) {
            if (!e.hurtServer(level, damageSources().mobAttack(this), 7f)) continue;
            Vec3 away = e.position().subtract(position()).normalize();
            e.setDeltaMovement(away.x * 0.9, 0.45, away.z * 0.9);
            e.needsSync = true;
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1), this);
        }
        level.sendParticles(ParticleTypes.EXPLOSION, getX(), getY() + 0.3, getZ(), 6, 1.6, 0.1, 1.6, 0);
        playSound(SoundEvents.GENERIC_EXPLODE.value(), 1f, 0.8f);
    }

    @Override public boolean causeFallDamage(double distance, float multiplier, net.minecraft.world.damagesource.DamageSource source) { return false; }
}
