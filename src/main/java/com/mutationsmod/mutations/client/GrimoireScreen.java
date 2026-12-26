package com.mutationsmod.mutations.client;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.extra.LoreKeeperPower;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.network.ModPayloads;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;

/** The Lore Keeper's Grimoire: every spell you've learned, a button each. Clicking one opens that page. */
public class GrimoireScreen extends Screen {
    private static final int COLUMNS = 3, ROWS = 8, W = 156, H = 20;
    private int sheet;

    public GrimoireScreen() {
        super(Component.literal("Grimoire"));
    }

    @Override
    protected void init() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        MutationData d = mc.player.getData(ModAttachments.DATA);
        List<Map.Entry<String, Integer>> spells = LoreKeeperPower.grimoire(d);
        int perSheet = COLUMNS * ROWS, sheets = Math.max(1, (spells.size() + perSheet - 1) / perSheet);
        sheet = Math.min(sheet, sheets - 1);
        int left = (width - COLUMNS * (W + 4)) / 2, top = Math.max(34, (height - ROWS * (H + 3)) / 2);
        var open = LoreKeeperPower.open(d);
        for (int i = sheet * perSheet; i < Math.min(spells.size(), (sheet + 1) * perSheet); i++) {
            var spell = spells.get(i);
            int page = i, k = i % perSheet;
            Component label = Component.literal(open != null && open.getKey().equals(spell.getKey()) ? "\u2726 " : "")
                    .append(LoreKeeperPower.name(mc.player.registryAccess(), spell.getKey(), spell.getValue()))
                    .append("  " + LoreKeeperPower.cost(mc.player.registryAccess(), spell.getKey(), spell.getValue()));
            addRenderableWidget(Button.builder(label, b -> {
                ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(LoreKeeperPower.PAGE_SLOT + page));
                onClose();
            }).bounds(left + k % COLUMNS * (W + 4), top + k / COLUMNS * (H + 3), W, H).build());
        }
        int bottom = top + ROWS * (H + 3) + 4;
        addRenderableWidget(Button.builder(Component.literal("<"), b -> { sheet--; rebuildWidgets(); }).bounds(left, bottom, 20, H).build()).active = sheet > 0;
        addRenderableWidget(Button.builder(Component.literal(">"), b -> { sheet++; rebuildWidgets(); }).bounds(left + 24, bottom, 20, H).build()).active = sheet < sheets - 1;
        addRenderableWidget(Button.builder(Component.literal("Done"), b -> onClose()).bounds(left + COLUMNS * (W + 4) - 64, bottom, 60, H).build());
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(graphics, mouseX, mouseY, partialTick);
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        int known = LoreKeeperPower.grimoire(mc.player.getData(ModAttachments.DATA)).size();
        graphics.centeredText(font, Component.literal("Grimoire: " + known + " spells"), width / 2, 12, 0xFFFFC24A);
        graphics.centeredText(font, Component.literal("The number is the Ink it costs"), width / 2, 23, 0xFFB0B0B0);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
