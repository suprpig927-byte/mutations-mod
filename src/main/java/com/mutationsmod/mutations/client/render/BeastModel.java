package com.mutationsmod.mutations.client.render;

import java.util.Map;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.util.Mth;

/** A creature with any number of moving parts. Each part's name says how it moves: leg, sleg, arm, wing, head, tail, spin, seg. */
public class BeastModel extends EntityModel<LivingEntityRenderState> {
    private final Map<String, ModelPart> parts;

    public BeastModel(ModelPart root, Map<String, ModelPart> parts) {
        super(root);
        this.parts = parts;
    }

    @Override
    public void setupAnim(LivingEntityRenderState s) {
        super.setupAnim(s);
        float t = s.ageInTicks, walk = s.walkAnimationPos, speed = Math.min(1f, s.walkAnimationSpeed);
        float swing = s instanceof HumanoidRenderState h ? h.swingAnimation : 0f;
        boolean airborne = parts.containsKey("wingl");
        parts.forEach((name, part) -> {
            int n = name.charAt(name.length() - 1) - '0';
            if (name.startsWith("leg")) {
                part.xRot += Mth.cos(walk * 0.6662f + (n == 0 || n == 3 ? 0 : Mth.PI)) * 1.1f * speed;
            } else if (name.startsWith("sleg")) {
                float phase = walk * 1.2f + (n % 4) * 1.57f + (n < 4 ? 0 : Mth.PI);
                part.yRot += Mth.cos(phase) * 0.45f * speed;
                part.zRot += Math.abs(Mth.sin(phase)) * 0.35f * speed * (n < 4 ? 1 : -1);
            } else if (name.startsWith("arm")) {
                part.xRot += Mth.cos(walk * 0.6662f + (n == 0 ? Mth.PI : 0)) * 0.7f * speed;
                part.zRot += (n == 0 ? 1 : -1) * (Mth.cos(t * 0.08f) * 0.03f + 0.03f);
                if (swing > 0) part.xRot -= Mth.sin(Mth.sqrt(swing) * Mth.PI) * (n == 0 ? 1.7f : 0.7f);
            } else if (name.equals("wingl") || name.equals("wingr")) {
                float beat = Mth.sin(t * 0.55f) * 0.55f + 0.1f;
                part.zRot += name.equals("wingl") ? beat : -beat;
            } else if (name.equals("head")) {
                part.yRot += s.yRot * Mth.DEG_TO_RAD * (parts.containsKey("seg0") ? 0.4f : 0.8f);
                part.xRot += s.xRot * Mth.DEG_TO_RAD * 0.7f;
                if (swing > 0) part.xRot += Mth.sin(swing * Mth.PI) * 0.5f;
                if (parts.containsKey("neck")) part.x += Mth.sin(t * 0.09f) * 1.4f;
            } else if (name.equals("neck")) {
                part.x += Mth.sin(t * 0.09f) * 0.8f;
            } else if (name.startsWith("tail")) {
                part.yRot += Mth.sin(t * 0.12f + n) * 0.22f + Mth.cos(walk * 0.6662f) * 0.3f * speed;
                part.xRot += Mth.sin(t * 0.09f + n * 1.3f) * 0.08f;
            } else if (name.startsWith("spin")) {
                part.yRot += t * (n % 2 == 0 ? 0.09f : -0.13f);
                part.y += Mth.sin(t * 0.1f + n * 2) * 0.8f;
            } else if (name.startsWith("seg")) {
                part.x += Mth.sin(t * 0.1f + n * 0.7f) * 3f;
                part.z += Mth.cos(t * 0.1f + n * 0.7f) * 2f;
            }
        });
        if (airborne && !parts.containsKey("leg0")) root().y += Mth.sin(t * 0.15f) * 1.2f;
    }
}
