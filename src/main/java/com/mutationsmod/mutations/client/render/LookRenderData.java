package com.mutationsmod.mutations.client.render;

import com.mutationsmod.mutations.MutationsMod;
import java.util.List;
import net.minecraft.resources.Identifier;
import net.minecraft.util.context.ContextKey;

/**
 * Which mutation looks to draw over a player's skin.
 *
 * @param names    model names in assets/mutations/mesh
 * @param circling whether the floating parts orbit the player
 * @param spread   Fierce Wings: 0 folded, 1 fully spread
 * @param beat     Fierce Wings: progress of the current flap, 0 to 1
 */
public record LookRenderData(List<String> names, boolean circling, float spread, float beat) {
    public static final ContextKey<LookRenderData> KEY =
            new ContextKey<>(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "look"));
}
