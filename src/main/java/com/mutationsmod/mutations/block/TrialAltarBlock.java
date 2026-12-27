package com.mutationsmod.mutations.block;

import com.mutationsmod.mutations.world.Challenges;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;

/** One of the Temple's four altars: touch it to face that element's Sentinels, and it stays lit once you've won. */
public class TrialAltarBlock extends Block {
    public enum Element implements StringRepresentable {
        FIRE("Fire", 0xFF7A30), FROST("Frost", 0x60D0FF), EARTH("Earth", 0x7AE060), STORM("Storm", 0xD070FF);
        public final String title;
        public final int color;
        Element(String title, int color) { this.title = title; this.color = color; }
        @Override public String getSerializedName() { return name().toLowerCase(); }
    }

    public static final EnumProperty<Element> ELEMENT = EnumProperty.create("element", Element.class);
    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    public TrialAltarBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(ELEMENT, Element.FIRE).setValue(LIT, false));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(ELEMENT, LIT); }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player instanceof ServerPlayer p) {
            if (state.getValue(LIT)) p.sendOverlayMessage(Component.literal("The Trial of " + state.getValue(ELEMENT).title + " is already passed."));
            else Challenges.ring(p, pos, Challenges.Kind.TRIAL, state.getValue(ELEMENT));
        }
        return InteractionResult.SUCCESS;
    }
}
