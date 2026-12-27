package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.block.TrialAltarBlock.Element;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import org.jspecify.annotations.Nullable;

/** Temple Sentinel: slow living stone. Its element decides what its fists do. */
public class TempleSentinel extends Monster {
    private static final EntityDataAccessor<Integer> ELEMENT = SynchedEntityData.defineId(TempleSentinel.class, EntityDataSerializers.INT);

    public TempleSentinel(EntityType<? extends Monster> type, Level level) {
        super(type, level);
        this.xpReward = 12;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 44).add(Attributes.ATTACK_DAMAGE, 6).add(Attributes.ARMOR, 10)
                .add(Attributes.MOVEMENT_SPEED, 0.22).add(Attributes.KNOCKBACK_RESISTANCE, 0.8).add(Attributes.FOLLOW_RANGE, 20);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ELEMENT, 0);
    }

    public Element element() { return Element.values()[Math.floorMod(entityData.get(ELEMENT), 4)]; }

    public void setElement(Element e) {
        entityData.set(ELEMENT, e.ordinal());
        setCustomName(Component.literal(e.title + " Sentinel").withColor(e.color));
        setCustomNameVisible(false);
    }

    @Override
    public @Nullable SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason, @Nullable SpawnGroupData data) {
        SpawnGroupData out = super.finalizeSpawn(level, difficulty, reason, data);
        setElement(Element.values()[level.getRandom().nextInt(4)]);
        setHomeTo(blockPosition(), 18);
        return out;
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0, false));
        goalSelector.addGoal(5, new MoveTowardsRestrictionGoal(this, 0.8));
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8f));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public boolean doHurtTarget(ServerLevel level, Entity target) {
        if (!super.doHurtTarget(level, target)) return false;
        if (target instanceof LivingEntity e) switch (element()) {
            case FIRE -> e.igniteForSeconds(4f);
            case FROST -> { e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this); e.setTicksFrozen(Math.max(e.getTicksFrozen(), 160)); }
            case EARTH -> { e.setDeltaMovement(e.getDeltaMovement().add(0, 0.65, 0)); e.needsSync = true; }
            case STORM -> { e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0), this); level.sendParticles(ParticleTypes.ELECTRIC_SPARK, e.getX(), e.getY() + 1, e.getZ(), 24, 0.4, 0.8, 0.4, 0.3); }
        }
        return true;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (tickCount % 10 == 0 && level() instanceof ServerLevel level) {
            level.sendParticles(switch (element()) { case FIRE -> ParticleTypes.FLAME; case FROST -> ParticleTypes.SNOWFLAKE; case EARTH -> ParticleTypes.HAPPY_VILLAGER; case STORM -> ParticleTypes.ELECTRIC_SPARK; },
                    getX(), getY() + 1.2, getZ(), 2, 0.4, 0.7, 0.4, 0.01);
        }
    }

    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.IRON_GOLEM_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt("Element", entityData.get(ELEMENT));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        entityData.set(ELEMENT, input.getIntOr("Element", 0));
    }
}
