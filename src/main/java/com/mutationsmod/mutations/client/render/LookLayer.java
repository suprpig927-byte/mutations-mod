package com.mutationsmod.mutations.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mutationsmod.mutations.ability.extra.Looks;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.mutation.Mutation;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.entity.player.Player;

/** Draws each mutation's 3D look (armor plates, crystals, coats, glowing eyes) over the player's own skin. */
public class LookLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    public LookLayer(RenderLayerParent<AvatarRenderState, PlayerModel> parent) {
        super(parent);
    }

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int light, AvatarRenderState state, float yRot, float xRot) {
        LookRenderData data = state.getRenderData(LookRenderData.KEY);
        if (data == null || state.isInvisible) return;
        for (String name : data.names()) draw(MeshModels.get(Minecraft.getInstance().getResourceManager(), "look_" + name), state, poseStack, collector, light);
    }

    static void draw(MeshModels.Mesh mesh, AvatarRenderState state, PoseStack poseStack, SubmitNodeCollector collector, int light) {
        int overlay = LivingEntityRenderer.getOverlayCoords(state, 0f);
        collector.submitModel(mesh.solid(), state, poseStack, RenderTypes.entityCutout(mesh.texture()), light, overlay, state.outlineColor);
        extras(mesh, state, poseStack, collector, light, overlay);
    }

    /** The see-through and glowing parts of a model. */
    static <S extends HumanoidRenderState> void extras(MeshModels.Mesh mesh, S state, PoseStack poseStack, SubmitNodeCollector collector, int light, int overlay) {
        if (mesh.clear() != null) {
            collector.order(1).submitModel(mesh.clear(), state, poseStack, RenderTypes.entityTranslucent(mesh.texture()), light, overlay, state.outlineColor);
        }
        if (mesh.glow() != null) {
            collector.order(1).submitModel(mesh.glow(), state, poseStack, RenderTypes.eyes(mesh.glowTexture()),
                    LightCoordsUtil.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, state.outlineColor);
        }
    }

    /** Decides which looks {@code p} shows right now, or null for none. */
    public static LookRenderData compute(Player p, MutationData d, float partialTick) {
        if (d.timer(Looks.HIDDEN) > 0 || d.mutationList().isEmpty()) return null;
        long now = p.level().getGameTime();
        List<String> names = new ArrayList<>();
        boolean circling = false;
        float spread = 0, beat = 0;
        for (Mutation m : d.mutationList()) {
            boolean show = switch (m) {
                case COLOSSUS -> d.timer("steel") > 0;
                case PYRO -> d.timer("flame_on") > 0;
                case HOST -> d.timer("bonded") > 0;
                default -> Looks.HAS_LOOK.contains(m);
            };
            if (!show) continue;
            names.add(m.name().toLowerCase(Locale.ROOT));
            circling |= switch (m) {
                case CHRONO, SWARM, GRAVITON, LORE_KEEPER, SHADOW, CONJURER, TRANSFORMER -> true;
                default -> false;
            };
            if (m == Mutation.FIERCE_WINGS) {
                spread = p.isFallFlying() ? 1f : p.onGround() || p.isInWater() ? 0f : 0.35f;
                long flap = d.timer("flap_anim") - now;
                if (flap > 0) {
                    beat = Math.max(0f, Math.min(1f, 1f - (flap - partialTick) / 8f));
                    spread = Math.max(spread, 0.8f);
                }
            }
        }
        return names.isEmpty() ? null : new LookRenderData(names, circling, spread, beat);
    }
}
