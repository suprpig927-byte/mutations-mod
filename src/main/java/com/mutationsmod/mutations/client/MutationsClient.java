package com.mutationsmod.mutations.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.MutationsMod;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.network.ModPayloads;
import java.util.List;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.resources.Identifier;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import com.mutationsmod.mutations.ability.Telekinesis;
import com.mutationsmod.mutations.ability.power.Absorber;
import com.mutationsmod.mutations.ability.power.Chameleon;
import com.mutationsmod.mutations.ability.power.Host;
import com.mutationsmod.mutations.mastery.Mastery;
import com.mutationsmod.mutations.mutation.Secondary;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.common.NeoForge;
import com.google.common.reflect.TypeToken;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;
import com.mutationsmod.mutations.client.render.HostLayer;
import com.mutationsmod.mutations.client.render.CryoLayer;
import com.mutationsmod.mutations.client.render.ColossusLayer;
import com.mutationsmod.mutations.client.render.PyroFlamesModel;
import com.mutationsmod.mutations.client.render.PyroLayer;
import com.mutationsmod.mutations.client.render.PyroRenderData;
import com.mutationsmod.mutations.client.render.StormFxModel;
import com.mutationsmod.mutations.client.render.StormLayer;
import com.mutationsmod.mutations.client.render.StormRenderData;
import com.mutationsmod.mutations.client.render.ColossusRenderData;
import com.mutationsmod.mutations.client.render.CryoRenderData;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import com.mutationsmod.mutations.client.render.FirstPersonTendrils;
import com.mutationsmod.mutations.client.render.HostRenderData;
import com.mutationsmod.mutations.client.render.HostRenderLogic;
import com.mutationsmod.mutations.client.render.TendrilModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.world.entity.player.PlayerModelType;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

@Mod(value = MutationsMod.MODID, dist = Dist.CLIENT)
public class MutationsClient {
    public static final KeyMapping.Category CATEGORY =
            new KeyMapping.Category(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "mutations"));

    public static final KeyMapping OPEN_SCREEN = key("open_screen", InputConstants.KEY_M);
    /** "Ability 1".."Ability 6" trigger the player's active abilities in roster order. */
    public static final KeyMapping[] ABILITY_KEYS = {
            key("ability_1", InputConstants.KEY_R),
            key("ability_2", InputConstants.KEY_V),
            key("ability_3", InputConstants.KEY_G),
            key("ability_4", InputConstants.KEY_B),
            key("ability_5", InputConstants.KEY_N),
            key("ability_6", InputConstants.KEY_K),
    };
    /** Omega ultimate (unlocks at mastery level 75). */
    public static final KeyMapping ULTIMATE = key("ultimate", InputConstants.KEY_Z);
    /** Hides or shows your mutation's 3D look, for everyone. */
    public static final KeyMapping TOGGLE_LOOK = key("toggle_look", InputConstants.KEY_H);
    public static final KeyMapping SPEED_UP = key("speed_up", InputConstants.KEY_U);
    public static final KeyMapping SPEED_DOWN = key("speed_down", InputConstants.KEY_J);

    private static KeyMapping key(String name, int defaultKey) {
        return new KeyMapping("key." + MutationsMod.MODID + "." + name, defaultKey, CATEGORY);
    }

    public MutationsClient(IEventBus modEventBus) {
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModWeapons.CHAKRAM.get(),
                    ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 1.2f, true));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModWeapons.RIFT_KNIFE_ENTITY.get(),
                    net.minecraft.client.renderer.entity.ThrownItemRenderer::new);
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.BULLET_ROUND.get(),
                    ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 0.5f, true));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.FEATHER_DART.get(),
                    ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 0.75f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.MUTANT_SHOT.get(),
                    ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 0.75f, true));
        });
        modEventBus.addListener(MutationsClient::registerKeys);
        modEventBus.addListener(MutationsClient::registerHud);
        modEventBus.addListener(MutationsClient::registerRenderState);
        modEventBus.addListener(MutationsClient::registerLayerDefinitions);
        modEventBus.addListener((EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.FAILED_EXPERIMENT.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "failed_burning", m -> "failed_" + m.power().id(), 0.5f, true));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.HAVEN_MUTANT.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "npc_quartermaster", m -> "npc_" + m.role().mesh(m.mutation()), 0.5f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.SPIRIT_BEAST.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.BeastRenderer<>(ctx, "spirit_emberfox", m -> "spirit_" + m.kind().id(),
                            m -> switch (m.kind()) { case GREAT_WYRM -> 1.7f; case THORNBACK_BEAR, STONEHORN -> 1.2f; default -> 1f; }, 0.6f));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.MUTANT_HUNTER.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "npc_mutant_hunter", m -> "npc_mutant_hunter", 0.5f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.HUNTER_CAPTAIN.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "npc_hunter_captain", m -> "npc_hunter_captain", 0.5f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.ARENA_CHAMPION.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "npc_arena_champion", m -> "npc_arena_champion", 0.7f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.TEMPLE_SENTINEL.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "npc_temple_sentinel", m -> "npc_temple_sentinel", 0.5f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.LEVIATHAN.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.BeastRenderer<>(ctx, "leviathan", m -> "leviathan", m -> 1.35f, 1.2f));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.WARDEN_DIRECTOR.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "warden_director", m -> "warden_director", 0.6f, false));
            e.registerEntityRenderer(com.mutationsmod.mutations.registry.ModContent.SUBJECT_ZERO.get(), ctx ->
                    new com.mutationsmod.mutations.client.render.MeshMobRenderer<>(ctx, "subject_zero",
                            m -> m.suppressed() ? "subject_zero" : "subject_zero_" + m.form().id(), 0.66f, false));
        });
        modEventBus.addListener(MutationsClient::addLayers);
        NeoForge.EVENT_BUS.addListener(MutationsClient::onClientTick);
        NeoForge.EVENT_BUS.addListener(MutationsClient::onRenderFrame);
        NeoForge.EVENT_BUS.addListener(FirstPersonTendrils::onSubmit);
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, false, net.neoforged.neoforge.client.event.RenderPlayerEvent.Pre.class, com.mutationsmod.mutations.client.render.BeastRenderer::onRenderPlayer);
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.RenderHandEvent e) -> {
            Player me = Minecraft.getInstance().player;                    // no human arm while you're something else
            if (me != null && e.getItemStack().isEmpty() && com.mutationsmod.mutations.ability.extra.TransformerPower.form(me.getData(ModAttachments.DATA)) != com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN) e.setCanceled(true);
        });
        NeoForge.EVENT_BUS.addListener(ColossusLayer::onRenderPre);
        NeoForge.EVENT_BUS.addListener(ColossusLayer::onRenderPost);
    }

    private static void registerKeys(RegisterKeyMappingsEvent event) {
        event.registerCategory(CATEGORY);
        event.register(OPEN_SCREEN);
        for (KeyMapping k : ABILITY_KEYS) event.register(k);
        event.register(ULTIMATE);
        event.register(TOGGLE_LOOK);
        event.register(SPEED_UP);
        event.register(SPEED_DOWN);
    }

    private static void registerHud(RegisterGuiLayersEvent event) {
        event.registerAboveAll(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "hud"), MutationsClient::renderHud);
    }

    /** Siren / Spatial Sense: draws a glowing outline on creatures only this player can sense. */
    private static void registerRenderState(RegisterRenderStateModifiersEvent event) {
        event.registerEntityModifier(new TypeToken<LivingEntityRenderer<LivingEntity, LivingEntityRenderState, ?>>() {},
                (entity, state) -> {
                    if (ClientPowers.GLOWING.contains(entity.getId())) state.outlineColor = 0xFFFFFFFF;
                });
        // Chameleon's Mirror Skin: armor turns invisible along with the player.
        event.registerAvatarEntityModifier(new AvatarRenderStateModifier() {
            @Override
            public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
                // Host: tell the organism layer how to draw this player.
                if (avatar instanceof Player hostPlayer) {
                    MutationData hd = hostPlayer.getData(ModAttachments.DATA);
                    if (hd.timer("suppressed") > hostPlayer.level().getGameTime()) {
                        // Nullite: no mutation looks while suppressed.
                        hd = MutationData.EMPTY;
                    }
                    if (hd.has(Mutation.HOST)) {
                        float pt = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true);
                        state.setRenderData(HostRenderData.KEY, HostRenderLogic.compute(hostPlayer, hd, state.bodyRot, pt));
                    } else {
                        state.setRenderData(HostRenderData.KEY, null);
                    }
                    // Colossus: steel body, cracks while Ground Pound's effect lasts.
                    if (hd.has(Mutation.COLOSSUS) && hd.timer("steel") > 0) {
                        boolean cracks = hd.timer("pound_anim") > hostPlayer.level().getGameTime();
                        state.setRenderData(ColossusRenderData.KEY, new ColossusRenderData(cracks));
                    } else {
                        state.setRenderData(ColossusRenderData.KEY, null);
                    }
                    // Pyro: living flame while Flame On.
                    if (hd.has(Mutation.PYRO) && hd.timer("flame_on") > 0) {
                        float ft = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true);
                        float time = (hostPlayer.level().getGameTime() % 100000L) + ft + hostPlayer.getId() * 7;
                        boolean jets = hd.timer("flame_flight") > hostPlayer.level().getGameTime();
                        state.setRenderData(PyroRenderData.KEY, new PyroRenderData(time, jets));
                    } else {
                        state.setRenderData(PyroRenderData.KEY, null);
                    }
                    // Stormcaller: storm skin always; arcs in the rain, wind rings in flight.
                    if (hd.has(Mutation.STORMCALLER)) {
                        float st = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true);
                        float time = (hostPlayer.level().getGameTime() % 100000L) + st + hostPlayer.getId() * 5;
                        boolean rain = hostPlayer.level().isRainingAt(hostPlayer.blockPosition().above()) || com.mutationsmod.mutations.item.Catalysts.holding(hostPlayer, com.mutationsmod.mutations.mutation.Mutation.STORMCALLER);
                        state.setRenderData(StormRenderData.KEY, new StormRenderData(time, rain, hd.timer("storm_fly") > 0));
                    } else {
                        state.setRenderData(StormRenderData.KEY, null);
                    }
                    // Transformer: another body entirely.
                    var form = hd.has(Mutation.TRANSFORMER) ? com.mutationsmod.mutations.ability.extra.TransformerPower.form(hd) : com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN;
                    state.setRenderData(com.mutationsmod.mutations.client.render.BeastRenderer.FormData.KEY, form == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.HUMAN ? null
                            : new com.mutationsmod.mutations.client.render.BeastRenderer.FormData("form_" + form.id(), form.model,
                                    switch (form) { case PHANTOM -> 0.45f; case GUARDIAN -> 0.5f; default -> 0f; },
                                    form == com.mutationsmod.mutations.ability.extra.TransformerPower.Form.PHANTOM && !hostPlayer.onGround() ? -hostPlayer.getXRot() * 0.6f : 0f));
                    // 3D looks over the player's own skin.
                    state.setRenderData(com.mutationsmod.mutations.client.render.LookRenderData.KEY, com.mutationsmod.mutations.client.render.LookLayer.compute(
                            hostPlayer, hd, Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true)));
                    // Omega: blazing eyes and an aura while an ultimate runs.
                    if (hd.base() != null && hd.timer("omega_glow") > hostPlayer.level().getGameTime()) {
                        float ot = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true);
                        state.setRenderData(com.mutationsmod.mutations.client.render.OmegaRenderData.KEY,
                                new com.mutationsmod.mutations.client.render.OmegaRenderData(hd.base().color() & 0xFFFFFF, (hostPlayer.level().getGameTime() % 100000L) + ot));
                    } else {
                        state.setRenderData(com.mutationsmod.mutations.client.render.OmegaRenderData.KEY, null);
                    }
                    // Cryo: crystals shrink in the heat and pulse on Ice Blast.
                    if (hd.has(Mutation.CRYO)) {
                        float scale = CryoVisuals.hot(hostPlayer) ? 0.5f : 1f;
                        long t = hostPlayer.level().getGameTime();
                        float pulse = Math.max(0, hd.timer("iceblast_anim") - t) / 8f;
                        state.setRenderData(CryoRenderData.KEY, new CryoRenderData(scale * (1f + 0.35f * pulse)));
                    } else {
                        state.setRenderData(CryoRenderData.KEY, null);
                    }
                }
                if (avatar instanceof Player player && player.isInvisible()
                        && (player.getData(ModAttachments.DATA).has(Secondary.MIRROR_SKIN)
                            || player.getData(ModAttachments.DATA).timer("doppel") > player.level().getGameTime())) {
                    state.headEquipment = ItemStack.EMPTY;
                    state.chestEquipment = ItemStack.EMPTY;
                    state.legsEquipment = ItemStack.EMPTY;
                    state.feetEquipment = ItemStack.EMPTY;
                }
            }
        });
    }

    public static final ModelLayerLocation TENDRILS =
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "host_tendrils"), "main");

    public static final ModelLayerLocation PYRO_FLAMES =
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "pyro_flames"), "main");
    public static final ModelLayerLocation STORM_FX =
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "storm_fx"), "main");
    public static final ModelLayerLocation OMEGA_AURA =
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "omega_aura"), "main");
    /** Frost shells slightly bigger than armor: helmet, chestplate, leggings, boots. */
    public static final ModelLayerLocation[] FROST_ARMOR = {
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "frost_armor"), "head"),
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "frost_armor"), "chest"),
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "frost_armor"), "legs"),
            new ModelLayerLocation(Identifier.fromNamespaceAndPath(MutationsMod.MODID, "frost_armor"), "feet")};

    private static void registerLayerDefinitions(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(TENDRILS, TendrilModel::createLayer);
        event.registerLayerDefinition(PYRO_FLAMES, PyroFlamesModel::createLayer);
        event.registerLayerDefinition(STORM_FX, StormFxModel::createLayer);
        event.registerLayerDefinition(OMEGA_AURA, () -> LayerDefinition.create(HumanoidModel.createMesh(new CubeDeformation(0.45f), 0f), 64, 32));
        var frost = HumanoidModel.createArmorMeshSet(new CubeDeformation(0.6f), new CubeDeformation(1.1f));
        event.registerLayerDefinition(FROST_ARMOR[0], () -> LayerDefinition.create(frost.head(), 64, 32));
        event.registerLayerDefinition(FROST_ARMOR[1], () -> LayerDefinition.create(frost.chest(), 64, 32));
        event.registerLayerDefinition(FROST_ARMOR[2], () -> LayerDefinition.create(frost.legs(), 64, 32));
        event.registerLayerDefinition(FROST_ARMOR[3], () -> LayerDefinition.create(frost.feet(), 64, 32));
    }

    /** Adds the Host organism layer to both player models (wide and slim arms). */
    private static void addLayers(EntityRenderersEvent.AddLayers event) {
        com.mutationsmod.mutations.client.render.MeshModels.clear();
        for (PlayerModelType type : event.getSkins()) {
            AvatarRenderer<AbstractClientPlayer> renderer = event.getPlayerRenderer(type);
            if (renderer != null) {
                var models = event.getEntityModels();
                renderer.addLayer(new HostLayer(renderer, new TendrilModel(models.bakeLayer(TENDRILS))));
                renderer.addLayer(new ColossusLayer(renderer));
                renderer.addLayer(new PyroLayer(renderer, new PyroFlamesModel(models.bakeLayer(PYRO_FLAMES))));
                renderer.addLayer(new com.mutationsmod.mutations.client.render.LookLayer(renderer));
                renderer.addLayer(new com.mutationsmod.mutations.client.render.OmegaLayer(renderer, new HumanoidModel<>(models.bakeLayer(OMEGA_AURA))));
                renderer.addLayer(new StormLayer(renderer, new StormFxModel(models.bakeLayer(STORM_FX))));
                renderer.addLayer(new CryoLayer(renderer,
                        new HumanoidModel<>(models.bakeLayer(FROST_ARMOR[0])), new HumanoidModel<>(models.bakeLayer(FROST_ARMOR[1])),
                        new HumanoidModel<>(models.bakeLayer(FROST_ARMOR[2])), new HumanoidModel<>(models.bakeLayer(FROST_ARMOR[3]))));
            }
        }
        FirstPersonTendrils.model = new TendrilModel(event.getEntityModels().bakeLayer(TENDRILS));
    }

    /** Ticks the Turn the Page key has been held, or -1. */
    private static int pageHeld = -1;

    private static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;

        while (OPEN_SCREEN.consumeClick()) {
            mc.gui.setScreen(new MutationScreen());
        }
        List<ActiveAbility> mine = mc.player.getData(ModAttachments.DATA).actives();
        for (int i = 0; i < ABILITY_KEYS.length; i++) {
            if (i < mine.size() && (mine.get(i) == ActiveAbility.TURN_PAGE || mine.get(i) == ActiveAbility.CHOOSE_SPIRIT || mine.get(i) == ActiveAbility.CHOOSE_FORM)) {
                // A tap turns the page; holding the key opens the whole Grimoire.
                while (ABILITY_KEYS[i].consumeClick()) if (pageHeld < 0) pageHeld = 0;
                if (pageHeld < 0) continue;
                if (!ABILITY_KEYS[i].isDown()) {
                    ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(i));
                    pageHeld = -1;
                } else if (++pageHeld >= 7) {
                    pageHeld = -1;
                    MutationData md = mc.player.getData(ModAttachments.DATA);
                    mc.gui.setScreen(mine.get(i) == ActiveAbility.CHOOSE_SPIRIT ? WheelScreen.spirits(md) : mine.get(i) == ActiveAbility.CHOOSE_FORM ? WheelScreen.forms(md) : new GrimoireScreen());
                }
                continue;
            }
            while (ABILITY_KEYS[i].consumeClick()) {
                ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(i));
            }
        }
        while (ULTIMATE.consumeClick()) ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(com.mutationsmod.mutations.ability.Omega.SLOT));
        while (TOGGLE_LOOK.consumeClick()) ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(com.mutationsmod.mutations.ability.extra.Looks.SLOT));
        while (SPEED_UP.consumeClick()) ClientPacketDistributor.sendToServer(new ModPayloads.ChangeSpeed(1));
        while (SPEED_DOWN.consumeClick()) ClientPacketDistributor.sendToServer(new ModPayloads.ChangeSpeed(-1));
        if (mc.level != null) ClientPowers.tick(mc, mc.player, mc.player.getData(ModAttachments.DATA));
        CryoVisuals.tick(mc);
    }

    /**
     * Glues the block you're holding with telekinesis to your view every frame (not just 20 times
     * a second), so it flows smoothly as you look around.
     */
    private static void onRenderFrame(RenderFrameEvent.Pre event) {
        if (ModPayloads.LOCAL_HELD.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.level == null) return;
        long nowMs = System.currentTimeMillis();
        for (var entry : List.copyOf(ModPayloads.LOCAL_HELD.entrySet())) {
            Entity block = mc.level.getEntity(entry.getKey());
            Long seen = ModPayloads.LOCAL_HELD_SEEN.get(entry.getKey());
            if (block == null || seen == null || nowMs - seen > 500) {
                ModPayloads.LOCAL_HELD.remove(entry.getKey());
                ModPayloads.LOCAL_HELD_SEEN.remove(entry.getKey());
                continue;
            }
            placeHeld(event, mc, player, block, entry.getValue());
        }
    }

    private static void placeHeld(RenderFrameEvent.Pre event, Minecraft mc, LocalPlayer player, Entity block, int slot) {
        float pt = event.getPartialTick().getGameTimeDeltaPartialTick(true);
        Vec3 eye = new Vec3(
                Mth.lerp(pt, player.xo, player.getX()),
                Mth.lerp(pt, player.yo, player.getY()) + player.getEyeHeight(),
                Mth.lerp(pt, player.zo, player.getZ()));
        float yaw = player.getViewYRot(pt) * Mth.DEG_TO_RAD;
        float pitch = player.getViewXRot(pt) * Mth.DEG_TO_RAD;
        Vec3 look = new Vec3(-Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
        Vec3 target = Telekinesis.holdPosition(eye, look, slot);

        AABB box = block.getBoundingBox().move(target.subtract(block.position()));
        if (!mc.level.noCollision(block, box)) return; // don't push it through walls
        block.setPos(target);
        block.setDeltaMovement(Vec3.ZERO);
        // Same position for "last tick" too, so the renderer draws it exactly here this frame.
        block.xo = block.xOld = target.x;
        block.yo = block.yOld = target.y;
        block.zo = block.zOld = target.z;
    }

    /** Small top-left HUD: your mutation(s) and each active ability's key and cooldown. */
    private static void renderHud(GuiGraphicsExtractor graphics, DeltaTracker deltaTracker) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        MutationData data = mc.player.getData(ModAttachments.DATA);
        List<Mutation> muts = data.mutationList();
        if (muts.isEmpty()) return;

        Font font = mc.font;
        int x = 4;
        int y = 4;
        Mutation base = muts.get(0);
        MutationIcons.draw(graphics, base, x, y, 16);
        graphics.text(font, base.displayName() + "  • Lv " + data.level(), x + 20, y + 4, base.color(), true);
        y += 20;

        long now = mc.level.getGameTime();
        List<ActiveAbility> actives = data.actives();
        for (int i = 0; i < actives.size() && i < ABILITY_KEYS.length; i++) {
            ActiveAbility a = actives.get(i);
            long left = data.readyAt(a) - now;
            String keyName = ABILITY_KEYS[i].getTranslatedKeyMessage().getString();
            String status = left > 0 ? formatTime(left) : "ready";
            int color = left > 0 ? 0xFF9A9A9A : 0xFFFFFFFF;
            graphics.text(font, "[" + keyName + "] " + a.displayName() + ": " + status, x, y, color, true);
            y += font.lineHeight + 1;
        }
        com.mutationsmod.mutations.mutation.Ultimate ult = com.mutationsmod.mutations.mutation.Ultimate.of(base);
        if (ult != null && data.level() >= com.mutationsmod.mutations.mutation.Ultimate.LEVEL) {
            long left = data.omegaReady() - now;
            String keyName = ULTIMATE.getTranslatedKeyMessage().getString();
            graphics.text(font, "[" + keyName + "] \u03A9 " + ult.displayName() + ": " + (left > 0 ? formatTime(left) : "READY"), x, y,
                    left > 0 ? 0xFF9A9A9A : base.color(), true);
            y += font.lineHeight + 1;
        }
        y += 2;
        for (String line : statusLines(mc, data, now)) {
            graphics.text(font, line, x, y, 0xFFE0E0E0, true);
            y += font.lineHeight + 1;
        }
        if (data.has(Secondary.TUNED_EARS) && data.has(Mutation.SIREN)) {
            for (String line : ClientPowers.tunedEars(mc.level, mc.player)) {
                graphics.text(font, line, x, y, 0xFFFF8FB8, true);
                y += font.lineHeight + 1;
            }
        }
    }

    /** Extra HUD lines: meters and timers for whatever mutations you have. */
    private static List<String> statusLines(Minecraft mc, MutationData d, long now) {
        List<String> out = new java.util.ArrayList<>();
        if (d.has(Mutation.PHASER) && d.speedTier() > 0) out.add("Speed tier " + d.speedTier());
        if (d.has(Mutation.ABSORBER)) {
            float cap = Absorber.capacity(d);
            out.add(String.format("Charge %.0f / %.0f", d.charge(), cap) + (d.charge() > cap ? "  OVERCHARGED!" : ""));
        }
        if (d.has(Mutation.HOST) && d.timer("host_fed") > 0) {
            long left = d.timer("host_fed") + Host.graceTicks(d, mc.player) - now;
            out.add(left > 0 ? "Organism fed: " + formatTime(left) : "Organism STARVING");
        }
        if (d.has(Mutation.PYRO) && d.timer("flame_flight") > now) out.add("Flame Flight: " + formatTime(d.timer("flame_flight") - now));
        if (d.has(Secondary.ITEM_MAGNET) && d.timer("magnet") > 0) out.add("Item Magnet: ON");
        if (d.timer("levitate") > now) out.add("Levitating: " + formatTime(d.timer("levitate") - now));
        if (d.timer("barrier") > now) out.add("Barrier: " + formatTime(d.timer("barrier") - now));
        if (d.timer("suppressed") > now) out.add("SUPPRESSED: " + formatTime(d.timer("suppressed") - now));
        if (d.has(Mutation.HOST)) out.add(d.timer("bonded") > 0 ? "Organism: BONDED" : "Organism: dormant");
        if (d.has(Mutation.PYRO)) out.add(d.timer("flame_on") > 0 ? "Flame On" : "Flames: out");
        if (d.has(Mutation.BULLET)) {
            var ammo = com.mutationsmod.mutations.ability.power.Bullet.selected(d);
            out.add("Ammo: " + ammo.label + " (" + com.mutationsmod.mutations.ability.power.Bullet.count(mc.player, ammo) + ")");
            if (com.mutationsmod.mutations.ability.power.Bullet.overheated(d, now)) out.add("OVERHEATED: " + formatTime(d.timer("overheat") - now));
            else {
                float h = com.mutationsmod.mutations.ability.power.Bullet.heat(d, now) / com.mutationsmod.mutations.ability.power.Bullet.heatCap(d, mc.player);
                if (h > 0.01f) out.add(String.format("Heat %d%%", Math.round(h * 100)));
            }
        }
        if (d.has(Mutation.COLOSSUS)) out.add(d.timer("steel") > 0 ? "Steel Form: ON" : "Steel Form: off");
        if (d.timer("phasing") > now) out.add("Phasing: " + formatTime(d.timer("phasing") - now));
        if (d.timer("vibrate") > now) out.add("Vibrating!");
        if (d.timer("immune") > now) out.add("IMMUNE: " + formatTime(d.timer("immune") - now));
        for (Chameleon.Trait t : Chameleon.Trait.values()) {
            if (d.timer(t.timer()) > now) out.add("Copycat (" + t.label + "): " + formatTime(d.timer(t.timer()) - now));
        }
        ExtraHud.lines(mc, d, now, out);
        if (Mastery.canRoll(d) || !d.rollOptions().isEmpty()) out.add("Secondary roll ready! (" + OPEN_SCREEN.getTranslatedKeyMessage().getString() + ")");
        else if (d.statPoints() > 0) out.add(d.statPoints() + " stat points to spend (" + OPEN_SCREEN.getTranslatedKeyMessage().getString() + ")");
        return out;
    }

    public static String formatTime(long ticks) {
        long secs = (ticks + 19) / 20;
        if (secs >= 60) return (secs / 60) + "m " + (secs % 60) + "s";
        return secs + "s";
    }
}
