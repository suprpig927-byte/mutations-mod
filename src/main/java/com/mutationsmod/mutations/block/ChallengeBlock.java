package com.mutationsmod.mutations.block;

import com.mutationsmod.mutations.world.Challenges;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** The Arena Gong and the Pit Bell: ring to start the waves, ring again to take your winnings and leave. */
public class ChallengeBlock extends Block {
    private final Challenges.Kind kind;

    public ChallengeBlock(Challenges.Kind kind, Properties props) {
        super(props);
        this.kind = kind;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player instanceof ServerPlayer p) Challenges.ring(p, pos, kind, null);
        return InteractionResult.SUCCESS;
    }
}
