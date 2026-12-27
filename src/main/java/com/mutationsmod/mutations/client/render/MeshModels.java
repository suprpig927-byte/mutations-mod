package com.mutationsmod.mutations.client.render;

import com.mutationsmod.mutations.MutationsMod;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Vector3f;

/**
 * Loads the detailed 3D models in assets/mutations/mesh. Every file holds boxes grouped by body part, split into
 * a solid, a see-through and a glowing set, so one creature is up to three models that move together.
 */
public final class MeshModels {
    private MeshModels() {}

    /** One loaded creature or look. Parts that have nothing to draw are null. */
    public record Mesh(Identifier texture, Identifier glowTexture, MeshModel<HumanoidRenderState> solid,
                       MeshModel<HumanoidRenderState> clear, MeshModel<HumanoidRenderState> glow) {}

    /** Suffix of a body part's fire, which flickers on its own. */
    private static final String FLAME = ".flame";
    private static final Map<String, Mesh> CACHE = new HashMap<>();
    /** Where the body parts hang when a model leaves one out. Same spots as Minecraft's own player model. */
    private static final Map<String, float[]> PIVOTS = new LinkedHashMap<>();
    static {
        PIVOTS.put("head", new float[]{0, 0, 0});
        PIVOTS.put("body", new float[]{0, 0, 0});
        PIVOTS.put("right_arm", new float[]{-5, 2, 0});
        PIVOTS.put("left_arm", new float[]{5, 2, 0});
        PIVOTS.put("right_leg", new float[]{-1.9f, 12, 0});
        PIVOTS.put("left_leg", new float[]{1.9f, 12, 0});
        PIVOTS.put("floor", new float[]{0, 24, 0});
        PIVOTS.put("right_wing", new float[]{-1.5f, 2, 2.6f});
        PIVOTS.put("left_wing", new float[]{1.5f, 2, 2.6f});
    }

    /** Forget everything, so a resource reload picks up changed files. */
    public static void clear() { CACHE.clear(); BEASTS.clear(); }

    public static Mesh get(ResourceManager resources, String name) {
        return CACHE.computeIfAbsent(name, n -> load(resources, n));
    }

    /** A creature with its own set of moving parts. */
    public record Beast(Identifier texture, Identifier glowTexture, BeastModel solid, BeastModel clear, BeastModel glow) {}
    private static final Map<String, Beast> BEASTS = new HashMap<>();

    public static Beast beast(ResourceManager resources, String name) {
        return BEASTS.computeIfAbsent(name, n -> {
            Map<String, Group> groups = new LinkedHashMap<>();
            read(resources, n, groups);
            return new Beast(texture(n), texture(n + "_glow"), beastModel(groups, 0), beastModel(groups, 1), beastModel(groups, 2));
        });
    }

    private static BeastModel beastModel(Map<String, Group> groups, int set) {
        if (set != 0 && groups.values().stream().allMatch(g -> g.sets.get(set).isEmpty())) return null;
        Map<String, ModelPart> parts = new LinkedHashMap<>();
        groups.forEach((name, g) -> parts.put(name, part(g, set, Map.of())));
        return new BeastModel(new ModelPart(List.of(), parts), parts);
    }

    private static final class Group {
        float[] pivot;
        final float[] rest = new float[3];
        final List<List<ModelPart.Polygon>> sets = List.of(new ArrayList<>(), new ArrayList<>(), new ArrayList<>());
        Group(float[] pivot) { this.pivot = pivot; }
    }

    private static Mesh load(ResourceManager resources, String name) {
        Map<String, Group> groups = new LinkedHashMap<>();
        PIVOTS.forEach((part, pivot) -> groups.put(part, new Group(pivot)));
        read(resources, name, groups);
        return new Mesh(texture(name), texture(name + "_glow"), build(groups, 0), build(groups, 1), build(groups, 2));
    }

    private static void read(ResourceManager resources, String name, Map<String, Group> groups) {
        Identifier file = Identifier.fromNamespaceAndPath(MutationsMod.MODID, "mesh/" + name + ".mesh");
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(resources.open(file)))) {
            int parts = in.readInt();
            for (int p = 0; p < parts; p++) {
                Group g = groups.computeIfAbsent(in.readUTF(), k -> new Group(new float[3]));
                g.pivot = new float[]{in.readFloat(), in.readFloat(), in.readFloat()};
                for (int i = 0; i < 3; i++) g.rest[i] = in.readFloat();
                for (List<ModelPart.Polygon> set : g.sets) {
                    int count = in.readInt();
                    for (int q = 0; q < count; q++) {
                        ModelPart.Vertex[] v = new ModelPart.Vertex[4];
                        for (int i = 0; i < 4; i++) v[i] = new ModelPart.Vertex(in.readFloat(), in.readFloat(), in.readFloat(), in.readFloat(), in.readFloat());
                        set.add(new ModelPart.Polygon(v, new Vector3f(in.readFloat(), in.readFloat(), in.readFloat())));
                    }
                }
            }
        } catch (IOException e) {
            throw new IllegalStateException("Could not read model " + file, e);
        }
    }

    private static Identifier texture(String name) {
        return Identifier.fromNamespaceAndPath(MutationsMod.MODID, "textures/entity/mesh/" + name + ".png");
    }

    private static MeshModel<HumanoidRenderState> build(Map<String, Group> groups, int set) {
        if (groups.values().stream().allMatch(g -> g.sets.get(set).isEmpty()) && set != 0) return null;
        Map<String, ModelPart> parts = new LinkedHashMap<>();
        Map<String, float[]> rest = new HashMap<>();
        groups.forEach((name, g) -> {
            if (name.endsWith(FLAME)) return;
            Map<String, ModelPart> inner = new LinkedHashMap<>();
            if (name.equals("head")) inner.put("hat", new ModelPart(List.of(), Map.of()));
            Group fire = groups.get(name + FLAME);
            if (fire != null) inner.put("flame", part(fire, set, Map.of()));
            parts.put(name, part(g, set, inner));
            rest.put(name, g.rest);
        });
        return new MeshModel<>(new ModelPart(List.of(), parts), rest);
    }

    private static ModelPart part(Group g, int set, Map<String, ModelPart> children) {
        ModelPart part = new ModelPart(cubes(g.sets.get(set)), children);
        part.setInitialPose(PartPose.offset(g.pivot[0], g.pivot[1], g.pivot[2]));
        part.resetPose();
        return part;
    }

    /** Packs free-form faces into Minecraft's cubes, up to six at a time. */
    private static List<ModelPart.Cube> cubes(List<ModelPart.Polygon> faces) {
        List<ModelPart.Cube> out = new ArrayList<>();
        Direction[] all = Direction.values();
        for (int i = 0; i < faces.size(); i += 6) {
            int n = Math.min(6, faces.size() - i);
            Set<Direction> sides = EnumSet.noneOf(Direction.class);
            for (int k = 0; k < n; k++) sides.add(all[k]);
            ModelPart.Cube cube = new ModelPart.Cube(0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, false, 16, 16, sides);
            for (int k = 0; k < n; k++) cube.polygons[k] = faces.get(i + k);
            out.add(cube);
        }
        return out;
    }
}
