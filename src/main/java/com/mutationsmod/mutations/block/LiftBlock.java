package com.mutationsmod.mutations.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import org.jspecify.annotations.Nullable;

/** Lift: right-click to ride to the next lift straight above or below, however far that is. */
public class LiftBlock extends Block {
    public LiftBlock(Properties props) { super(props); }

    /** The nearest lift above this one with room to stand on it, or failing that, below. */
    private @Nullable BlockPos other(Level level, BlockPos pos) {
        for (int dir : new int[]{1, -1}) {
            BlockPos.MutableBlockPos p = pos.mutable().move(0, dir, 0);
            for (; !level.isOutsideBuildHeight(p); p.move(0, dir, 0)) {
                if (!level.getBlockState(p).is(this)) continue;
                if (level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty()
                        && level.getBlockState(p.above(2)).getCollisionShape(level, p.above(2)).isEmpty()) return p.immutable();
            }
        }
        return null;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(player instanceof ServerPlayer p) || !(level instanceof ServerLevel sl)) return InteractionResult.SUCCESS;
        BlockPos to = other(level, pos);
        if (to == null) {
            p.sendOverlayMessage(Component.literal("The lift has nowhere to go. It needs another lift straight above or below."));
            return InteractionResult.SUCCESS;
        }
        sl.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.getX(), p.getY() + 0.5, p.getZ(), 25, 0.4, 0.6, 0.4, 0.1);
        p.stopRiding();
        p.teleportTo(to.getX() + 0.5, to.getY() + 1, to.getZ() + 0.5);
        p.resetFallDistance();
        sl.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.getX(), p.getY() + 0.5, p.getZ(), 25, 0.4, 0.6, 0.4, 0.1);
        sl.playSound(null, to, SoundEvents.PISTON_EXTEND, SoundSource.BLOCKS, 0.8f, 0.7f);
        return InteractionResult.SUCCESS;
    }
}
