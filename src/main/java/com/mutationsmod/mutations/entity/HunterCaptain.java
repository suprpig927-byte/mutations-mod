package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.registry.ModContent;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/** Hunter Captain: a fan of Nullite bolts, a net that pins you, and reinforcements at half health. */
public class HunterCaptain extends PrisonBoss {
    private int volley = 80, net = 160;
    private boolean called;

    public HunterCaptain(EntityType<? extends Monster> type, Level level) { super(type, level, BossEvent.BossBarColor.GREEN); }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 170).add(Attributes.ATTACK_DAMAGE, 5).add(Attributes.ARMOR, 8)
                .add(Attributes.MOVEMENT_SPEED, 0.28).add(Attributes.KNOCKBACK_RESISTANCE, 0.5).add(Attributes.FOLLOW_RANGE, 32);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (!called && getHealth() < getMaxHealth() / 2) {
            called = true;
            for (Player p : level.players()) if (p.distanceToSqr(this) < 48 * 48) p.sendSystemMessage(Component.literal("Hunter Captain: To me! Take it alive!").withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD));
            playSound(SoundEvents.RAID_HORN.value(), 4f, 1.2f);
            for (int i = 0; i < 2; i++) {
                MutantHunter h = ModContent.MUTANT_HUNTER.get().create(level, EntitySpawnReason.MOB_SUMMONED);
                if (h == null) continue;
                h.snapTo(getX() + (i == 0 ? 1.5 : -1.5), getY(), getZ(), getYRot(), 0);
                h.finalizeSpawn(level, level.getCurrentDifficultyAt(blockPosition()), EntitySpawnReason.MOB_SUMMONED, null);
                h.setTarget(getTarget());
                level.addFreshEntity(h);
            }
        }
        LivingEntity t = getTarget();
        if (t == null || !hasLineOfSight(t)) return;
        double d = distanceToSqr(t);
        if (--volley <= 0 && d > 9) {
            volley = 110;
            for (int i = -1; i <= 1; i++) MutantHunter.shoot(this, t, 2.0, i * 9f);
        }
        if (--net <= 0 && d < 12 * 12) {
            net = 240;
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 45, 4), this);
            MutantHunter.nullify(t, 80);
            level.sendParticles(ParticleTypes.ITEM_COBWEB, t.getX(), t.getY() + 0.8, t.getZ(), 50, 0.6, 0.8, 0.6, 0.02);
            t.playSound(SoundEvents.FISHING_BOBBER_THROW, 1f, 0.5f);
        }
    }
}
