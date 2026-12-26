package com.mutationsmod.mutations.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mutationsmod.mutations.MutationsMod;
import java.util.function.Function;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.ItemInHandLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Unit;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Mob;

/** Draws a mob with one of the detailed models. The model can change from moment to moment (Subject Zero's forms). */
public class MeshMobRenderer<T extends Mob> extends MobRenderer<T, MeshMobRenderer.State, HumanoidModel<MeshMobRenderer.State>> {
    public static class State extends HumanoidRenderState {
        public String mesh;
    }

    /** Present while a mob reaches for its victim with both arms, like a zombie. */
    public static final ContextKey<Unit> LUNGE = new ContextKey<>(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "lunge"));

    private final ResourceManager resources;
    private final Function<T, String> mesh;
    private final boolean lunges;
    private final String fallback;

    public MeshMobRenderer(EntityRendererProvider.Context context, String fallback, Function<T, String> mesh, float shadow, boolean lunges) {
        super(context, body(MeshModels.get(context.getResourceManager(), fallback)), shadow);
        this.resources = context.getResourceManager();
        this.mesh = mesh;
        this.lunges = lunges;
        this.fallback = fallback;
        this.addLayer(new Extras(this, resources, fallback));
        this.addLayer(new ItemInHandLayer<>(this));
    }

    /** The meshes only ever read plain humanoid state, so any mob's state will do. */
    @SuppressWarnings("unchecked")
    private static HumanoidModel<State> body(MeshModels.Mesh mesh) {
        return (HumanoidModel<State>) (HumanoidModel<?>) mesh.solid();
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(T entity, State state, float partialTicks) {
        super.extractRenderState(entity, state, partialTicks);
        HumanoidMobRenderer.extractHumanoidRenderState(entity, state, partialTicks, this.itemModelResolver);
        state.mesh = mesh.apply(entity);
        state.setRenderData(LUNGE, lunges && entity.isAggressive() ? Unit.INSTANCE : null);
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        this.model = body(MeshModels.get(resources, state.mesh == null ? fallback : state.mesh));
        super.submit(state, poseStack, collector, camera);
    }

    @Override
    public Identifier getTextureLocation(State state) {
        return MeshModels.get(resources, state.mesh == null ? fallback : state.mesh).texture();
    }

    /** Glowing and see-through parts. */
    private static class Extras extends RenderLayer<State, HumanoidModel<MeshMobRenderer.State>> {
        private final ResourceManager resources;
        private final String fallback;

        Extras(RenderLayerParent<State, HumanoidModel<MeshMobRenderer.State>> parent, ResourceManager resources, String fallback) {
            super(parent);
            this.resources = resources;
            this.fallback = fallback;
        }

        @Override
        public void submit(PoseStack poseStack, SubmitNodeCollector collector, int light, State state, float yRot, float xRot) {
            if (state.isInvisible) return;
            LookLayer.extras(MeshModels.get(resources, state.mesh == null ? fallback : state.mesh), state, poseStack, collector, light,
                    LivingEntityRenderer.getOverlayCoords(state, 0f));
        }
    }
}
