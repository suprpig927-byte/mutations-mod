package com.mutationsmod.mutations.client;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.extra.ConjurerPower;
import com.mutationsmod.mutations.ability.extra.TransformerPower;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.network.ModPayloads;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;

/** Choices laid out in a ring: the Conjurer's spirits, or the Transformer's forms. */
public class WheelScreen extends Screen {
    private record Choice(String name, String about, boolean open, boolean chosen) {}

    private static final int W = 104, H = 20;
    private final String heading;
    private final int color, slot;
    private final List<Choice> choices;

    private WheelScreen(String heading, int color, int slot, List<Choice> choices) {
        super(Component.literal(heading));
        this.heading = heading;
        this.color = color;
        this.slot = slot;
        this.choices = choices;
    }

    public static WheelScreen spirits(MutationData d) {
        List<Choice> l = new ArrayList<>();
        for (var k : ConjurerPower.SPIRITS) {
            boolean open = ConjurerPower.bonded(d, k);
            l.add(new Choice(open ? k.title : "Level " + k.level, open ? k.about : k.title + " answers at mastery level " + k.level, open, ConjurerPower.chosen(d) == k));
        }
        return new WheelScreen("Choose a spirit", 0xFF8AFFC8, ConjurerPower.SPIRIT_SLOT, l);
    }

    public static WheelScreen forms(MutationData d) {
        List<Choice> l = new ArrayList<>();
        for (var f : TransformerPower.LEARNABLE) {
            boolean open = TransformerPower.knows(d, f);
            l.add(new Choice(open ? f.title : f.title + " " + TransformerPower.dna(d, f) + "/3", open ? f.about : "Defeat 3 to learn this form", open, TransformerPower.chosen(d) == f));
        }
        return new WheelScreen("Choose a form", 0xFFFF5AA8, TransformerPower.FORM_SLOT, l);
    }

    @Override
    protected void init() {
        int n = choices.size(), cx = width / 2, cy = height / 2 + 6;
        double rx = Math.min(150, width / 2.0 - W / 2.0 - 6), ry = Math.min(82, height / 2.0 - 40);
        for (int i = 0; i < n; i++) {
            Choice c = choices.get(i);
            int index = i;
            double a = -Math.PI / 2 + i * 2 * Math.PI / n;
            Button b = Button.builder(Component.literal((c.chosen ? "\u2726 " : "") + c.name), x -> {
                ClientPacketDistributor.sendToServer(new ModPayloads.UseAbility(slot + index));
                onClose();
            }).bounds((int) (cx + Math.cos(a) * rx) - W / 2, (int) (cy + Math.sin(a) * ry) - H / 2, W, H).tooltip(Tooltip.create(Component.literal(c.about))).build();
            b.active = c.open;
            addRenderableWidget(b);
        }
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(graphics, mouseX, mouseY, partialTick);
        graphics.centeredText(font, Component.literal(heading), width / 2, height / 2 - 4, color);
        for (Choice c : choices) if (c.chosen) graphics.centeredText(font, Component.literal(c.about), width / 2, height / 2 + 8, 0xFFB0B0B0);
    }

    @Override public boolean isPauseScreen() { return false; }

    static MutationData mine() { return Minecraft.getInstance().player.getData(ModAttachments.DATA); }
}
