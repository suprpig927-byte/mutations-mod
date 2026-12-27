package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.mutation.Mutation;
import java.util.EnumSet;
import java.util.Set;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/** Mutation looks: which mutations change how you look, and the key that hides them for everyone. */
public final class Looks {
    private Looks() {}

    /** Slot number the "hide look" key sends. */
    public static final int SLOT = 97;
    public static final String HIDDEN = "look_hidden";

    public static final Set<Mutation> HAS_LOOK = EnumSet.of(Mutation.COLOSSUS, Mutation.CRYO, Mutation.PYRO, Mutation.STORMCALLER,
            Mutation.HOST, Mutation.FIERCE_WINGS, Mutation.SHADOW, Mutation.RADIATION, Mutation.LUMINARY, Mutation.MAGNETAR,
            Mutation.VENOM, Mutation.VERDANT, Mutation.EARTHSHAPER, Mutation.BEASTCALLER, Mutation.CHRONO, Mutation.SWARM,
            Mutation.GRAVITON, Mutation.TIDECALLER, Mutation.CRYSTALLINE, Mutation.ELASTIC, Mutation.SOULBINDER, Mutation.MICRO,
            Mutation.TAX_MAN, Mutation.LANDLORD, Mutation.LORE_KEEPER, Mutation.CONJURER, Mutation.TRANSFORMER);

    public static void toggle(ServerPlayer p) {
        MutationData d = ModAttachments.get(p);
        if (d.mutationList().stream().noneMatch(HAS_LOOK::contains)) {
            p.sendOverlayMessage(Component.literal("Your mutation doesn't change how you look."));
            return;
        }
        boolean hide = d.timer(HIDDEN) <= 0;
        Powers.setFlag(p, HIDDEN, hide);
        p.sendOverlayMessage(Component.literal(hide ? "Mutation look hidden" : "Mutation look shown"));
    }
}
