package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ModAttachments;
import com.mutationsmod.mutations.ability.Powers;
import com.mutationsmod.mutations.ability.Suppression;
import com.mutationsmod.mutations.data.MutationData;
import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.ActiveAbility;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.mutation.Secondary;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.EnchantmentTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import net.minecraft.world.item.enchantment.ItemEnchantments;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Lore Keeper: learns enchantments from books and casts them as spells. The spells themselves are in {@link Spells}. */
public class LoreKeeperPower implements ExtraPower {
    @Override public Mutation mutation() { return Mutation.LORE_KEEPER; }

    public static final String INK = "ink", PAGE = "page", FREE = "free_spells";
    /** Client -> server ability slots from here up mean "open the Grimoire to page (slot - PAGE_SLOT)". */
    public static final int PAGE_SLOT = 1000;
    private static final String SPELL = "sp_";
    private static final Map<UUID, Integer> LAST_XP = new HashMap<>();
    /** The last two different spells each player cast, newest first, for Combine Pages. */
    private static final Map<UUID, List<String>> RECENT = new HashMap<>();

    // ------------------------------------------------------------------ the Grimoire (stored with the other meters)

    /** Learned spells in reading order: enchantment id -> level. Minecraft's own have no namespace. */
    public static List<Map.Entry<String, Integer>> grimoire(MutationData d) {
        List<Map.Entry<String, Integer>> out = new ArrayList<>();
        d.cooldowns().forEach((k, v) -> {
            if (k.startsWith("t:m_" + SPELL) && v > 0) out.add(Map.entry(k.substring(4 + SPELL.length()), v.intValue()));
        });
        out.sort(Map.Entry.comparingByKey());
        return out;
    }

    public static Map.Entry<String, Integer> open(MutationData d) {
        var all = grimoire(d);
        return all.isEmpty() ? null : all.get(Math.floorMod(Kit.meter(d, PAGE), all.size()));
    }

    public static Component name(HolderLookup.Provider registries, String id, int level) {
        Identifier key = Identifier.tryParse(id);
        if (key != null) {
            var ench = registries.lookupOrThrow(Registries.ENCHANTMENT).get(ResourceKey.create(Registries.ENCHANTMENT, key));
            if (ench.isPresent()) return Enchantment.getFullname(ench.get(), level).copy().withStyle(ChatFormatting.WHITE);
        }
        return Component.literal(id);
    }

    private static String idOf(Holder<Enchantment> e) {
        Identifier id = e.unwrapKey().map(ResourceKey::identifier).orElse(null);
        return id == null ? "" : id.getNamespace().equals("minecraft") ? id.getPath() : id.toString();
    }

    /** Learns a spell, or improves it. True if it was news. */
    private static boolean learn(ServerPlayer p, String id, int level) {
        if (id.isEmpty() || Kit.meter(ModAttachments.get(p), SPELL + id) >= level) return false;
        var before = open(ModAttachments.get(p));
        Kit.setMeter(p, SPELL + id, level);
        if (before != null) turnTo(p, before.getKey());         // a new page in between mustn't change the open one
        return true;
    }

    private static void turnTo(ServerPlayer p, String id) {
        var all = grimoire(ModAttachments.get(p));
        for (int i = 0; i < all.size(); i++) if (all.get(i).getKey().equals(id)) Kit.setMeter(p, PAGE, i);
    }

    private static void starterSpells(ServerPlayer p) {
        for (String s : new String[]{"protection", "flame", "efficiency"}) learn(p, s, 1);
        Kit.setMeter(p, INK, 100);
        turnTo(p, "flame");
        p.sendSystemMessage(Component.literal("Your Grimoire opens: Protection, Flame and Efficiency. Sneak and right-click an enchanted book to learn its spell.").withStyle(ChatFormatting.GOLD));
    }

    public static int maxInk(net.minecraft.world.entity.player.Player p, MutationData d) {
        return (Catalysts.holding(p, Mutation.LORE_KEEPER) ? 200 : 100) + (d.has(Secondary.DEEP_POCKETS) ? 50 : 0);
    }

    public static int cost(HolderLookup.Provider registries, String id, int level) {
        Identifier key = Identifier.tryParse(id);
        int rarity = key == null ? 2 : registries.lookupOrThrow(Registries.ENCHANTMENT).get(ResourceKey.create(Registries.ENCHANTMENT, key)).map(h -> h.value().getAnvilCost()).orElse(2);
        return Math.min(40, 6 + 4 * level + 2 * rarity);
    }

    // ------------------------------------------------------------------ every tick

    @Override
    public void tick(ServerPlayer p, MutationData d, long now) {
        if (grimoire(d).isEmpty()) starterSpells(p);
        Powers.add(p, Attributes.MAX_HEALTH, "paper_thin", -6);
        if (p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
        int max = maxInk(p, d);
        Integer last = LAST_XP.put(p.getUUID(), p.totalExperience);
        int gained = last == null ? 0 : Math.max(0, Math.min(50, p.totalExperience - last));
        if (now % 20 == 0) gained += 1;
        if (p.isOnFire() && now % 10 == 0 && !d.has(Secondary.FIREPROOF_BINDING) && !p.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE)) gained -= 3;
        if (gained != 0 || Kit.meter(d, INK) > max) Kit.addMeter(p, INK, gained, max);
        if (Powers.timerActive(d, p.level(), "endless_library") && now % 2 == 0) {
            double a = now * 0.25;
            for (int i = 0; i < 6; i++) {
                double t = a + i * 1.047, r = 2.2 + i % 3 * 0.7;
                ((ServerLevel) p.level()).sendParticles(new net.minecraft.core.particles.ItemParticleOption(ParticleTypes.ITEM, Items.ENCHANTED_BOOK),
                        p.getX() + Math.cos(t) * r, p.getY() + 0.6 + i * 0.35, p.getZ() + Math.sin(t) * r, 1, 0, 0, 0, 0);
            }
        }
    }

    @Override
    public void reset(ServerPlayer p) {
        Powers.add(p, Attributes.MAX_HEALTH, "paper_thin", 0);
        LAST_XP.remove(p.getUUID());
        RECENT.remove(p.getUUID());
        Spells.ANCHORS.remove(p.getUUID());
    }

    @Override
    public float cooldownFactor(ServerPlayer p, MutationData d, ActiveAbility a) {
        float f = Marks.has(p, "sp_quick") ? 0.5f : 1f;
        if (a == ActiveAbility.CAST_SPELL && (d.has(Secondary.SPEED_READER) || Powers.timerActive(d, p.level(), "endless_library"))) f *= 0.5f;
        return f;
    }

    @Override
    public boolean ignoredBy(ServerPlayer p, MutationData d, net.minecraft.world.entity.Mob mob) {
        return Marks.has(p, "sp_spiderfriend") && mob.typeHolder().is(net.minecraft.tags.EntityTypeTags.ARTHROPOD);
    }

    @Override
    public void onKill(ServerPlayer p, MutationData d, LivingEntity victim) {
        if (d.has(Secondary.OVERDUE) && Powers.ABILITY_DAMAGE.get()) {
            int xp = victim.getExperienceReward((ServerLevel) p.level(), p);
            if (xp > 0) ExperienceOrb.award((ServerLevel) p.level(), victim.position(), xp);
        }
    }

    // ------------------------------------------------------------------ abilities

    @Override
    public boolean use(ServerPlayer p, MutationData d, ActiveAbility a) {
        ServerLevel level = (ServerLevel) p.level();
        switch (a) {
            case CAST_SPELL -> {
                var page = open(d);
                return page != null && castAimed(p, d, List.of(page));
            }
            case TURN_PAGE -> {
                int n = grimoire(d).size();
                if (n == 0) return false;
                openPage(p, (Kit.meter(d, PAGE) + (p.isShiftKeyDown() ? n - 1 : 1)) % n);
                return true;
            }
            case INSCRIBE -> {
                if (!p.getMainHandItem().is(Items.BOOK)) return say(p, "Hold a plain book to write in.");
                if (p.experienceLevel < 5 && !p.isCreative()) return say(p, "Inscribe costs 5 experience levels.");
                List<Holder<Enchantment>> pool = new ArrayList<>();
                level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).listElements().forEach(e -> {
                    if (e.is(EnchantmentTags.CURSE)) return;
                    if (e.is(EnchantmentTags.IN_ENCHANTING_TABLE) || d.has(Secondary.RARE_EDITIONS) && e.is(EnchantmentTags.TREASURE)) pool.add(e);
                });
                if (pool.isEmpty()) return false;
                int total = pool.stream().mapToInt(e -> e.value().getWeight() + 2).sum(), pick = p.getRandom().nextInt(total);
                Holder<Enchantment> chosen = pool.get(0);
                for (Holder<Enchantment> e : pool) { pick -= e.value().getWeight() + 2; if (pick < 0) { chosen = e; break; } }
                int lvl = 1 + p.getRandom().nextInt(chosen.value().getMaxLevel());
                if (!p.isCreative()) p.giveExperienceLevels(-5);
                writeBook(p, chosen, lvl);
                boolean news = learn(p, idOf(chosen), lvl);
                p.sendOverlayMessage(Component.literal(news ? "Learned: " : "Inscribed: ").withStyle(ChatFormatting.GOLD).append(Enchantment.getFullname(chosen, lvl)));
                return true;
            }
            case COMBINE_PAGES -> {
                List<String> last = RECENT.getOrDefault(p.getUUID(), List.of());
                if (last.size() < 2) return say(p, "Cast two different spells first.");
                List<Map.Entry<String, Integer>> two = new ArrayList<>();
                for (var e : grimoire(d)) if (last.contains(e.getKey())) two.add(e);
                return !two.isEmpty() && castAimed(p, d, two);
            }
            case COPY_SPELL -> {
                var page = open(d);
                if (page == null) return false;
                if (!p.getMainHandItem().is(Items.BOOK)) return say(p, "Hold a plain book to copy into.");
                Identifier key = Identifier.tryParse(page.getKey());
                var ench = key == null ? null : level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).get(ResourceKey.create(Registries.ENCHANTMENT, key)).orElse(null);
                if (ench == null) return false;
                writeBook(p, ench, 1);
                return true;
            }
            default -> { return false; }
        }
    }

    private static boolean say(ServerPlayer p, String text) {
        p.sendOverlayMessage(Component.literal(text).withStyle(ChatFormatting.GRAY));
        return false;
    }

    public static void openPage(ServerPlayer p, int index) {
        MutationData d = ModAttachments.get(p);
        int n = grimoire(d).size();
        if (!d.has(Mutation.LORE_KEEPER) || n == 0) return;
        Kit.setMeter(p, PAGE, Math.floorMod(index, n));
        var page = open(ModAttachments.get(p));
        p.sendOverlayMessage(Component.literal("\u2726 ").withStyle(ChatFormatting.GOLD).append(name(p.registryAccess(), page.getKey(), page.getValue())));
        Powers.sound(p, SoundEvents.BOOK_PAGE_TURN, 1f, 1f);
    }

    private static void writeBook(ServerPlayer p, Holder<Enchantment> ench, int lvl) {
        if (!p.isCreative()) p.getMainHandItem().shrink(1);
        ItemStack book = EnchantmentHelper.createBook(new EnchantmentInstance(ench, lvl));
        if (!p.getInventory().add(book)) p.drop(book, false, net.minecraft.util.Prediction.SERVER_ONLY);
        Powers.particles(p, ParticleTypes.ENCHANT, 40, 0.8, 0.5);
        Powers.sound(p, SoundEvents.ENCHANTMENT_TABLE_USE, 1f, 1f);
    }

    /** Sneak + right-click an enchanted book: read its spells into the Grimoire. */
    public static void onUseItem(PlayerInteractEvent.RightClickItem e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || !p.isShiftKeyDown() || !e.getItemStack().is(Items.ENCHANTED_BOOK)) return;
        MutationData d = ModAttachments.get(p);
        if (!d.has(Mutation.LORE_KEEPER) || Suppression.active(d, p.level())) return;
        study(p, e.getItemStack());
        e.setCanceled(true);
    }

    public static boolean study(ServerPlayer p, ItemStack book) {
        ItemEnchantments stored = book.getOrDefault(DataComponents.STORED_ENCHANTMENTS, ItemEnchantments.EMPTY);
        List<Component> learned = new ArrayList<>();
        String first = null;
        for (var entry : stored.entrySet()) {
            String id = idOf(entry.getKey());
            if (!learn(p, id, entry.getIntValue())) continue;
            learned.add(Enchantment.getFullname(entry.getKey(), entry.getIntValue()));
            if (first == null) first = id;
        }
        if (first == null) return say(p, "You already know everything in this book.");
        if (!p.isCreative()) book.shrink(1);
        turnTo(p, first);
        var text = Component.literal("Learned: ").withStyle(ChatFormatting.GOLD);
        for (int i = 0; i < learned.size(); i++) text.append(i == 0 ? "" : ", ").append(learned.get(i));
        p.sendOverlayMessage(text);
        Powers.particles(p, ParticleTypes.ENCHANT, 60, 0.8, 0.6);
        Powers.sound(p, SoundEvents.PLAYER_LEVELUP, 0.7f, 1.4f);
        return true;
    }

    // ------------------------------------------------------------------ casting

    /** Casts every page in {@code pages} at whatever the player is aiming at, for the price of the dearest one. */
    private static boolean castAimed(ServerPlayer p, MutationData d, List<Map.Entry<String, Integer>> pages) {
        Spells.Aim aim;
        LivingEntity target = null;
        BlockHitResult block = null;
        if (p.isShiftKeyDown()) aim = Spells.Aim.SELF;
        else {
            target = Kit.look(p, 32);
            if (target != null) aim = Spells.Aim.OTHER;
            else {
                block = Kit.lookBlock(p, 32);
                if (block.getType() != HitResult.Type.BLOCK) return say(p, "Aim at someone or something, or sneak to cast on yourself.");
                aim = Spells.Aim.WORLD;
            }
        }
        return castAt(p, d, pages, aim, target, block == null ? null : block.getBlockPos(), block == null ? null : block.getDirection());
    }

    public static boolean castAt(ServerPlayer p, MutationData d, List<Map.Entry<String, Integer>> pages, Spells.Aim aim, LivingEntity target, BlockPos at, Direction face) {
        ServerLevel level = (ServerLevel) p.level();
        boolean library = Powers.timerActive(d, level, "endless_library");
        int free = Kit.meter(d, FREE);
        int price = library || free > 0 ? 0 : pages.stream().mapToInt(e -> cost(p.registryAccess(), e.getKey(), e.getValue())).max().orElse(0);
        if (Kit.meter(d, INK) < price) return say(p, "Not enough Ink (" + price + " needed).");
        boolean any = false;
        for (var page : pages) {
            boolean triple = Marks.has(p, "sp_triple") && !page.getKey().equals("multishot");
            if (triple) Marks.clear(p, "sp_triple");
            if (!castOne(p, d, page.getKey(), page.getValue(), aim, target, at, face, library)) continue;
            any = true;
            if (triple) for (int i = 1; i <= 2; i++) {
                Powers.later(level, i * 6, () -> {
                    if (p.isAlive() && (target == null || target.isAlive())) castOne(p, ModAttachments.get(p), page.getKey(), page.getValue(), aim, target, at, face, library);
                });
            }
            if (page.getKey().equals("infinity") && aim == Spells.Aim.SELF) free = 0;          // the five free spells start with the next one
            List<String> recent = RECENT.computeIfAbsent(p.getUUID(), k -> new ArrayList<>());
            recent.remove(page.getKey());
            recent.add(0, page.getKey());
            while (recent.size() > 2) recent.remove(2);
        }
        if (!any) return say(p, "That spell does nothing here.");
        if (price > 0) Kit.addMeter(p, INK, -price, Integer.MAX_VALUE);
        else if (!library && free > 0) Kit.addMeter(p, FREE, -1, 5);
        Powers.sound(p, SoundEvents.EVOKER_CAST_SPELL, 0.8f, 1.3f);
        return true;
    }

    private static boolean castOne(ServerPlayer p, MutationData d, String id, int lvl, Spells.Aim aim, LivingEntity target, BlockPos at, Direction face, boolean library) {
        int power = lvl + (Catalysts.holding(p, Mutation.LORE_KEEPER) ? 1 : 0);
        boolean before = Powers.ABILITY_DAMAGE.get();
        Powers.ABILITY_DAMAGE.set(true);
        try {
            BlockPos open = at == null ? null : p.level().getBlockState(at).canBeReplaced() ? at : at.relative(face);
            boolean done = Spells.cast(new Spells.Cast(p, d, id, power, aim, target, at, open, face));
            if (library && aim != Spells.Aim.WORLD) {
                // The Endless Library: the same page opens for every enemy, or every ally, around you.
                for (LivingEntity e : Powers.around(p, 16)) {
                    if (e == target || e == p) continue;
                    boolean wanted = Spells.helpful(id) ? e instanceof net.minecraft.world.entity.player.Player || Powers.friendly(p, e) : aim == Spells.Aim.OTHER && Spells.foe(p, e);
                    if (wanted) done |= Spells.cast(new Spells.Cast(p, d, id, power, Spells.Aim.OTHER, e, null, null, null));
                }
            }
            return done;
        } finally {
            Powers.ABILITY_DAMAGE.set(before);
        }
    }

    @Override
    public boolean ultimate(ServerPlayer p, MutationData d) {
        Powers.setTimer(p, "endless_library", 400);
        Kit.setMeter(p, INK, maxInk(p, d));
        Powers.particles(p, ParticleTypes.ENCHANT, 200, 3, 1);
        Powers.sound(p, SoundEvents.ENCHANTMENT_TABLE_USE, 2f, 0.6f);
        return true;
    }

    // ------------------------------------------------------------------ Spellquill

    @Override
    public void weaponHit(LivingIncomingDamageEvent e, ServerPlayer p, MutationData d, LivingEntity target) {
        Kit.addMeter(p, INK, 5, maxInk(p, d));
    }

    /** Writes the open spell on the ground. It goes off when a mob steps on it. */
    @Override
    public boolean weaponUse(ServerPlayer p, MutationData d, ItemStack stack) {
        var page = open(d);
        if (page == null) return false;
        if (Spells.helpful(page.getKey())) return say(p, "Open a spell that attacks to write a rune.");
        BlockHitResult hit = Kit.lookBlock(p, 8);
        if (hit.getType() != HitResult.Type.BLOCK) return say(p, "Look at the ground to write a rune.");
        int price = cost(p.registryAccess(), page.getKey(), page.getValue());
        if (Kit.meter(d, INK) < price) return say(p, "Not enough Ink (" + price + " needed).");
        Kit.addMeter(p, INK, -price, Integer.MAX_VALUE);
        Vec3 at = hit.getLocation();
        boolean[] spent = {false};
        Zones.add((ServerLevel) p.level(), at, 1.3, 1200, p.getUUID(), z -> {
            if (spent[0]) return;
            if (z.age() % 6 == 0) for (int i = 0; i < 8; i++) z.level.sendParticles(ParticleTypes.ENCHANT, at.x + Math.cos(i * 0.785 + z.age() * 0.05) * 1.1, at.y + 0.15, at.z + Math.sin(i * 0.785 + z.age() * 0.05) * 1.1, 1, 0, 0, 0, 0);
            ServerPlayer owner = z.ownerPlayer();
            if (owner == null || owner.level() != z.level) return;
            for (LivingEntity e : z.level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(at, at).inflate(1.3, 1.5, 1.3), e -> e.isAlive() && Spells.foe(owner, e))) {
                spent[0] = true;
                castOne(owner, ModAttachments.get(owner), page.getKey(), page.getValue(), Spells.Aim.OTHER, e, null, null, null, false);
                z.level.sendParticles(ParticleTypes.ENCHANTED_HIT, at.x, at.y + 0.3, at.z, 40, 0.6, 0.3, 0.6, 0.2);
                break;
            }
        }, null);
        p.getCooldowns().addCooldown(stack, 20);
        Powers.sound(p, SoundEvents.VILLAGER_WORK_CARTOGRAPHER, 1f, 1.2f);
        return true;
    }
}
