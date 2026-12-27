package com.mutationsmod.mutations.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.mutationsmod.mutations.MutationsMod;
import java.util.function.Function;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Mob;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;

/** Draws creatures made of moving parts: a Conjurer's spirits, sea monsters, and players in a Transformer's forms. */
public class BeastRenderer<T extends Mob> extends MobRenderer<T, BeastRenderer.State, BeastModel> {
    public static class State extends LivingEntityRenderState {
        public String mesh;
        public float size = 1f;
    }

    public interface Size<T> { float of(T mob); }

    private final ResourceManager resources;
    private final Function<T, String> mesh;
    private final Size<T> size;
    private final String fallback;

    public BeastRenderer(EntityRendererProvider.Context context, String fallback, Function<T, String> mesh, Size<T> size, float shadow) {
        super(context, MeshModels.beast(context.getResourceManager(), fallback).solid(), shadow);
        this.resources = context.getResourceManager();
        this.mesh = mesh;
        this.size = size;
        this.fallback = fallback;
        this.addLayer(new Extras(this));
    }

    private MeshModels.Beast beast(State state) { return MeshModels.beast(resources, state.mesh == null ? fallback : state.mesh); }

    @Override public State createRenderState() { return new State(); }

    @Override
    public void extractRenderState(T mob, State state, float partialTicks) {
        super.extractRenderState(mob, state, partialTicks);
        state.mesh = mesh.apply(mob);
        state.size = size.of(mob);
    }

    @Override
    protected void scale(State state, PoseStack pose) { pose.scale(state.size, state.size, state.size); }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        this.model = beast(state).solid();
        super.submit(state, pose, collector, camera);
    }

    @Override public Identifier getTextureLocation(State state) { return beast(state).texture(); }

    private class Extras extends RenderLayer<State, BeastModel> {
        Extras(RenderLayerParent<State, BeastModel> parent) { super(parent); }

        @Override
        public void submit(PoseStack pose, SubmitNodeCollector collector, int light, State state, float yRot, float xRot) {
            if (!state.isInvisible) extras(beast(state), state, pose, collector, light);
        }
    }

    private static void extras(MeshModels.Beast b, LivingEntityRenderState state, PoseStack pose, SubmitNodeCollector collector, int light) {
        if (b.clear() != null) {
            collector.order(1).submitModel(b.clear(), state, pose, RenderTypes.entityTranslucent(b.texture()), light, LivingEntityRenderer.getOverlayCoords(state, 0f), state.outlineColor);
        }
        if (b.glow() != null) {
            collector.order(1).submitModel(b.glow(), state, pose, RenderTypes.eyes(b.glowTexture()), LightCoordsUtil.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, state.outlineColor);
        }
    }

    // ------------------------------------------------------------------ transformed players

    /** Which form a player is in: its model, how big to draw it, and how far to tip it while flying. */
    public record FormData(String mesh, float size, float drop, float tilt) {
        public static final ContextKey<FormData> KEY = new ContextKey<>(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "form"));
    }

    /** Draws the creature instead of the player. */
    public static void onRenderPlayer(RenderPlayerEvent.Pre<?> event) {
        var state = event.getRenderState();
        FormData form = state.getRenderData(FormData.KEY);
        if (form == null) return;
        event.setCanceled(true);
        if (state.isInvisible) return;
        MeshModels.Beast b = MeshModels.beast(Minecraft.getInstance().getResourceManager(), form.mesh());
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(0, -form.drop(), 0);
        pose.rotateDegrees(Axis.YP, 180f - state.bodyRot);
        if (state.deathTime > 0) pose.rotateDegrees(Axis.ZP, Math.min(90f, state.deathTime * 7f));
        if (form.tilt() != 0) { pose.translate(0, 0.7, 0); pose.rotateDegrees(Axis.XP, form.tilt()); pose.translate(0, -0.7, 0); }
        pose.scale(-form.size(), -form.size(), form.size());
        pose.translate(0, -1.501f, 0);
        event.getSubmitNodeCollector().submitModel(b.solid(), state, pose, RenderTypes.entityCutout(b.texture()), state.lightCoords,
                LivingEntityRenderer.getOverlayCoords(state, 0f), state.outlineColor);
        extras(b, state, pose, event.getSubmitNodeCollector(), state.lightCoords);
        pose.popPose();
    }
}
