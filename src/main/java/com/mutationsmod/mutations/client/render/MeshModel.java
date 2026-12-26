package com.mutationsmod.mutations.client.render;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.util.Mth;

/** A detailed model that moves like a player: same limbs and animations, plus floating parts and wings. */
public class MeshModel<S extends HumanoidRenderState> extends HumanoidModel<S> {
    private final ModelPart floor, rightWing, leftWing;
    private final float[] restRight, restLeft;
    private final List<ModelPart> flames = new ArrayList<>();

    public MeshModel(ModelPart root, Map<String, float[]> rest) {
        super(root, RenderTypes::entityCutout);
        this.floor = root.getChild("floor");
        this.rightWing = root.getChild("right_wing");
        this.leftWing = root.getChild("left_wing");
        this.restRight = rest.get("right_arm");
        this.restLeft = rest.get("left_arm");
        for (ModelPart limb : List.of(head, body, rightArm, leftArm)) if (limb.hasChild("flame")) flames.add(limb.getChild("flame"));
    }

    @Override
    public void setupAnim(S state) {
        super.setupAnim(state);
        // Mobs hold their arms their own way (carrying a book, a staff, one heavy arm).
        rest(rightArm, restRight);
        rest(leftArm, restLeft);
        LookRenderData look = state.getRenderData(LookRenderData.KEY);
        if (state.getRenderData(MeshMobRenderer.LUNGE) != null) {
            float reach = -1.35f + Mth.sin(state.ageInTicks * 0.09f) * 0.08f;
            if (state.swingAnimation <= 0) {
                rightArm.xRot = reach;
                leftArm.xRot = reach * 0.85f;
            }
        }
        // Floating pieces hover, and rings and pages slowly circle.
        floor.y += Mth.sin(state.ageInTicks * 0.07f) * 0.5f;
        if (look != null && look.circling()) floor.yRot = state.ageInTicks * 0.035f;
        if (state.isCrouching) floor.y += 3.2f;
        for (int i = 0; i < flames.size(); i++) {
            flames.get(i).yScale = 0.95f + 0.16f * Mth.sin(state.ageInTicks * 0.8f + i * 1.7f) + 0.08f * Mth.sin(state.ageInTicks * 2.1f + i);
        }
        if (look != null) {
            // Folded wings hang down the back; gliding spreads them, and each flap is a down-stroke.
            float stroke = Mth.sin(look.beat() * Mth.PI) * 0.9f + Mth.sin(state.ageInTicks * 0.08f) * 0.03f;
            float fold = Mth.lerp(look.spread(), 0.62f, -0.12f) + stroke;
            for (ModelPart wing : new ModelPart[]{rightWing, leftWing}) {
                float side = wing == rightWing ? -1 : 1;
                wing.xRot = body.xRot + Mth.lerp(look.spread(), 0.1f, 0f);
                wing.zRot = side * fold;
                wing.yRot = side * Mth.lerp(look.spread(), -0.75f, -0.1f);
                wing.y += body.y;
                wing.xScale = Mth.lerp(look.spread(), 0.72f, 1f);
            }
        }
    }

    private static void rest(ModelPart arm, float[] r) {
        arm.xRot += r[0];
        arm.yRot += r[1];
        arm.zRot += r[2];
    }
}
