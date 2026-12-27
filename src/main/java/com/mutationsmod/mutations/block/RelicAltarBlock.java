package com.mutationsmod.mutations.block;

import com.mutationsmod.mutations.registry.ModContent;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Prediction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/** The Temple's shrine. Opens once all four trial altars around it are lit, and gives up its relic once. */
public class RelicAltarBlock extends Block {
    public static final BooleanProperty FULL = BooleanProperty.create("full");

    public RelicAltarBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(FULL, true));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FULL); }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(player instanceof ServerPlayer p) || !(level instanceof ServerLevel sl)) return InteractionResult.SUCCESS;
        if (!state.getValue(FULL)) { p.sendOverlayMessage(Component.literal("The shrine is empty.")); return InteractionResult.SUCCESS; }
        int lit = 0;
        for (BlockPos q : BlockPos.betweenClosed(pos.offset(-34, -20, -34), pos.offset(34, -10, 34))) {
            BlockState s = level.getBlockState(q);
            if (s.is(ModContent.TRIAL_ALTAR.get()) && s.getValue(TrialAltarBlock.LIT)) lit++;
        }
        if (lit < 4) {
            p.sendOverlayMessage(Component.literal("The shrine is sealed. Trials passed: " + lit + " of 4").withStyle(ChatFormatting.LIGHT_PURPLE));
            sl.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1f, 0.5f);
            return InteractionResult.SUCCESS;
        }
        level.setBlock(pos, state.setValue(FULL, false), 3);
        p.getInventory().placeItemBackInInventory(new ItemStack(ModContent.FIRST_RELIC.get()), Prediction.SERVER_ONLY);
        p.sendSystemMessage(Component.literal("You take the Relic of the First Mutant.").withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD));
        sl.sendParticles(ParticleTypes.END_ROD, pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 120, 0.5, 1, 0.5, 0.15);
        sl.playSound(null, pos, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.BLOCKS, 1f, 1f);
        return InteractionResult.SUCCESS;
    }
}
