package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.data.HavenData;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.registry.ModContent;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** The Elder's jobs. Seven in order; after that the first five come round again. */
public final class HavenQuests {
    private HavenQuests() {}

    /** Bring {@code count} items that match {@code item}, or defeat {@code count} of a mob. */
    public record Quest(String title, String ask, String thanks, int count, Predicate<ItemStack> item, Predicate<LivingEntity> foe) {}

    public static final List<Quest> ALL = List.of(
            new Quest("Feed the Tree", "The Heart Tree is dimming. Bring me 12 Mutagen Crystals and it will shine again.",
                    "Look, the leaves are brighter already.", 12, s -> s.is(ModContent.MUTAGEN_CRYSTAL.get()), null),
            new Quest("What the Labs Left Behind", "Failed Experiments wander too close to our door. Put 5 of them to rest.",
                    "They suffered enough. Thank you.", 5, null, e -> e instanceof FailedExperiment),
            new Quest("Full Bellies", "We have more mouths than bread. Could you bring 16 loaves?",
                    "The children will sleep well tonight.", 16, s -> s.is(Items.BREAD), null),
            new Quest("Know the Enemy", "Hunters carry a green crystal that puts out our gifts. Bring me 3 Nullite Shards so we can study it.",
                    "Cold to the touch. We will learn from it.", 3, s -> s.is(ModContent.NULLITE_SHARD.get()), null),
            new Quest("Their Own Words", "Every Gene Lab kept notes. Bring me one of their books. Our people deserve to know what was done.",
                    "I will read it to them myself.", 1, s -> s.is(Items.WRITTEN_BOOK), null),
            new Quest("The Warden", "The prison still has a master. End the Warden-Director's rule.",
                    "Half of us walked out of that place. None of us thought he could fall.", 1, null, e -> e instanceof WardenDirector),
            new Quest("The First of Us", "Deep under the prison is the first mutant. There is nothing left of them but pain. Give Subject Zero peace.",
                    "Rest now, old friend. And you: you will always have a home here.", 1, null, e -> e instanceof SubjectZero));

    private static int next(int done) { return done < ALL.size() ? done : (done - ALL.size()) % 5; }

    /** A click on the Elder: hand out a job, say how it's going, or take it in. */
    public static void talk(ServerPlayer p) {
        HavenData d = p.getData(ModAttachments.HAVEN);
        if (d.quest() < 0 || d.quest() >= ALL.size()) {
            int q = next(d.done());
            p.setData(ModAttachments.HAVEN, d.withQuest(q, 0));
            say(p, ALL.get(q).ask());
            p.sendSystemMessage(Component.literal("New job: " + ALL.get(q).title()).withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
            p.level().playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.BOOK_PAGE_TURN, SoundSource.NEUTRAL, 1f, 1f);
            return;
        }
        Quest q = ALL.get(d.quest());
        int have = q.item() != null ? count(p, q.item()) : d.progress();
        if (have < q.count()) {
            say(p, q.ask());
            p.sendSystemMessage(Component.literal(q.title() + ": " + have + " of " + q.count()).withStyle(ChatFormatting.GOLD));
            return;
        }
        if (q.item() != null) take(p, q.item(), q.count());
        p.setData(ModAttachments.HAVEN, d.finished());
        say(p, q.thanks());
        p.sendSystemMessage(Component.literal("Job done: " + q.title()).withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD));
        for (ItemStack s : reward(p, d.quest(), d.done() < ALL.size())) p.getInventory().placeItemBackInInventory(s, net.minecraft.util.Prediction.SERVER_ONLY);
        p.giveExperiencePoints(40);
        p.level().playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.PLAYER_LEVELUP, SoundSource.NEUTRAL, 0.8f, 1.2f);
    }

    private static List<ItemStack> reward(ServerPlayer p, int quest, boolean first) {
        List<ItemStack> r = new ArrayList<>();
        switch (quest) {
            case 0 -> { r.add(new ItemStack(Items.EMERALD, 14)); r.add(new ItemStack(ModContent.CRYSTAL_CANDY.get(), 6)); }
            case 1 -> { r.add(new ItemStack(ModContent.MASTERY_TOME.get())); r.add(new ItemStack(Items.EMERALD, 6)); }
            case 2 -> { r.add(new ItemStack(Items.EMERALD, 10)); r.add(new ItemStack(ModContent.CAVE_LOAF.get(), 6)); }
            case 3 -> { r.add(new ItemStack(ModContent.INHIBITOR_COLLAR.get(), 2)); r.add(new ItemStack(Items.EMERALD, 16)); }
            case 4 -> r.add(new ItemStack(ModContent.MASTERY_TOME.get(), first ? 2 : 1));
            case 5 -> {
                // The Catalyst for their own mutation, which is otherwise a 1-in-33 lab.
                Mutation m = ModAttachments.get(p).mutations().stream().map(Mutation::byId).flatMap(java.util.Optional::stream).findFirst().orElse(null);
                r.add(m != null ? new ItemStack(Catalysts.BY_MUTATION.get(m).get()) : new ItemStack(ModContent.MASTERY_TOME.get(), 3));
                r.add(new ItemStack(Items.EMERALD, 24));
            }
            default -> { r.add(new ItemStack(ModContent.MASTERY_TOME.get(), 4)); r.add(new ItemStack(Items.EMERALD, 64)); }
        }
        return r;
    }

    /** Counts a kill towards the current job. Bosses count for everyone who was there. */
    public static void onKill(LivingEntity dead, ServerPlayer killer) {
        if (!(dead instanceof FailedExperiment) && !(dead instanceof PrisonBoss)) return;
        List<ServerPlayer> who = new ArrayList<>();
        if (dead instanceof PrisonBoss) for (var pl : dead.level().players()) { if (pl instanceof ServerPlayer sp && sp.distanceToSqr(dead) < 48 * 48) who.add(sp); }
        if (killer != null && !who.contains(killer)) who.add(killer);
        for (ServerPlayer p : who) {
            HavenData d = p.getData(ModAttachments.HAVEN);
            if (d.quest() < 0 || d.quest() >= ALL.size()) continue;
            Quest q = ALL.get(d.quest());
            if (q.foe() == null || !q.foe().test(dead) || d.progress() >= q.count()) continue;
            p.setData(ModAttachments.HAVEN, d.withQuest(d.quest(), d.progress() + 1));
            p.sendOverlayMessage(Component.literal(q.title() + ": " + (d.progress() + 1) + " of " + q.count()
                    + (d.progress() + 1 == q.count() ? ". Return to the Elder." : "")).withStyle(ChatFormatting.GOLD));
        }
    }

    static void say(ServerPlayer p, String line) {
        p.sendSystemMessage(Component.literal("Elder: ").withStyle(ChatFormatting.AQUA).append(Component.literal(line).withStyle(ChatFormatting.WHITE)));
    }

    private static int count(ServerPlayer p, Predicate<ItemStack> what) {
        int n = 0;
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) { ItemStack s = p.getInventory().getItem(i); if (what.test(s)) n += s.getCount(); }
        return n;
    }

    static void take(ServerPlayer p, Predicate<ItemStack> what, int n) {
        for (int i = 0; i < p.getInventory().getContainerSize() && n > 0; i++) {
            ItemStack s = p.getInventory().getItem(i);
            if (!what.test(s)) continue;
            int k = Math.min(n, s.getCount());
            s.shrink(k);
            n -= k;
        }
    }
}
