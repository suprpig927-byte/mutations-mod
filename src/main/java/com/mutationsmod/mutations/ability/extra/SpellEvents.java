package com.mutationsmod.mutations.ability.extra;

import com.mutationsmod.mutations.ability.Powers;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.VanillaGameEvent;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockDropsEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;

/** The lasting side of the Lore Keeper's spells: what marked creatures, warded places and kept belongings do. */
public final class SpellEvents {
    private SpellEvents() {}

    // ------------------------------------------------------------------ wards on places

    /** BLAST: explosions break nothing. HARD: nobody breaks anything. LOCK: only the caster can open it. QUIET: sculk hears nothing. */
    public enum Kind { BLAST, HARD, LOCK, QUIET }
    private record Ward(Level level, BlockPos center, double radius, long until, Kind kind, UUID owner) {
        boolean covers(Level l, BlockPos b) { return l == level && until > l.getGameTime() && center.distSqr(b) <= radius * radius; }
    }
    private static final List<Ward> WARDS = new ArrayList<>();
    /** Glowing ore markers currently in the world. */
    static final List<Entity> LIGHTS = new ArrayList<>();

    static void ward(ServerLevel level, BlockPos center, double radius, int ticks, Kind kind, ServerPlayer owner) {
        WARDS.removeIf(w -> w.until <= w.level.getGameTime());
        WARDS.add(new Ward(level, center.immutable(), radius, level.getGameTime() + ticks, kind, owner.getUUID()));
    }

    /** True if a hardening or lock spell protects this block from {@code who} (null = anyone). */
    static boolean warded(Level level, BlockPos pos, Player who) {
        for (Ward w : WARDS) if ((w.kind == Kind.HARD || w.kind == Kind.LOCK && (who == null || !w.owner.equals(who.getUUID()))) && w.covers(level, pos)) return true;
        return false;
    }

    public static void onBreak(net.neoforged.neoforge.event.level.block.BreakBlockEvent e) {
        if (WARDS.isEmpty() || !(e.getPlayer() instanceof ServerPlayer p) || !warded(p.level(), e.getPos(), p)) return;
        e.setCanceled(true);
        p.sendOverlayMessage(Component.literal("A spell protects this block."));
    }

    public static void onExplosion(ExplosionEvent.Detonate e) {
        if (WARDS.isEmpty() || e.getLevel().isClientSide()) return;
        e.getAffectedBlocks().removeIf(b -> WARDS.stream().anyMatch(w -> w.kind != Kind.QUIET && w.covers(e.getLevel(), b)));
    }

    public static void onUseBlock(PlayerInteractEvent.RightClickBlock e) {
        if (WARDS.isEmpty() || !(e.getEntity() instanceof ServerPlayer p)) return;
        for (Ward w : WARDS) {
            if (w.kind != Kind.LOCK || w.owner.equals(p.getUUID()) || !w.covers(e.getLevel(), e.getPos())) continue;
            e.setCanceled(true);
            p.sendOverlayMessage(Component.literal("It's locked by a spell."));
            return;
        }
    }

    public static void onGameEvent(VanillaGameEvent e) {
        if (e.getLevel().isClientSide()) return;
        if (e.getCause() != null && Marks.has(e.getCause(), "sp_quiet")) { e.setCanceled(true); return; }
        for (Ward w : WARDS) if (w.kind == Kind.QUIET && w.covers(e.getLevel(), BlockPos.containing(e.getEventPosition()))) { e.setCanceled(true); return; }
    }

    // ------------------------------------------------------------------ damage

    private static boolean answering;

    public static void onDamage(LivingIncomingDamageEvent e) {
        LivingEntity victim = e.getEntity();
        var src = e.getSource();
        if (src.is(DamageTypeTags.IS_EXPLOSION) && Marks.has(victim, "sp_blastproof") || src.is(DamageTypeTags.IS_FALL) && Marks.has(victim, "sp_nofall")) {
            e.setCanceled(true);
            return;
        }
        if (src.is(DamageTypeTags.IS_LIGHTNING) && Marks.has(victim, "sp_soaked")) e.setAmount(e.getAmount() * 1.5f);
        if (!(src.getEntity() instanceof LivingEntity attacker) || attacker == victim || !(victim.level() instanceof ServerLevel level) || answering) return;
        boolean melee = src.getDirectEntity() == attacker && !Powers.ABILITY_DAMAGE.get();
        answering = true;                       // one answer per hit, however many thorns are involved
        try {
            long thorns = Marks.value(victim, "sp_thorns"), thorned = Marks.value(attacker, "sp_thorned");
            if (thorns + thorned > 0) attacker.hurtServer(level, level.damageSources().thorns(victim), thorns + thorned);
        } finally {
            answering = false;
        }
        if (melee) {
            float extra = Marks.value(attacker, "sp_sharp");
            if (victim.isInWaterOrRain() || Marks.has(victim, "sp_soaked")) extra += Marks.value(attacker, "sp_impale");
            if (extra > 0) e.setAmount(e.getAmount() + extra);
            if (Marks.has(attacker, "sp_flamefists")) victim.igniteForSeconds(Marks.value(attacker, "sp_flamefists"));
            if (Marks.has(attacker, "sp_breach")) Spells.attribute(level, victim, Attributes.ARMOR, "breach_hit", -0.12 * (1 + Marks.value(attacker, "sp_breach")), true, 100);
            if (Marks.has(attacker, "sp_pierce")) e.addReductionModifier(DamageContainer.Reduction.ARMOR, (c, reduction) -> 0f);
        } else if (src.getDirectEntity() instanceof Projectile && Marks.has(attacker, "sp_power")) {
            e.setAmount(e.getAmount() + 1.5f * Marks.value(attacker, "sp_power"));
        }
    }

    /** Projectile Protection: shots bounce back the way they came. */
    public static void onImpact(ProjectileImpactEvent e) {
        if (!(e.getRayTraceResult() instanceof EntityHitResult hit) || hit.getEntity().level().isClientSide() || !Marks.has(hit.getEntity(), "sp_deflect")) return;
        Projectile shot = e.getProjectile();
        if (shot.getOwner() == hit.getEntity()) return;
        e.setCanceled(true);
        shot.setDeltaMovement(shot.getDeltaMovement().scale(-0.8));
        shot.setOwner(hit.getEntity());
        shot.needsSync = true;
    }

    // ------------------------------------------------------------------ mining and loot

    public static void onBlockDrops(BlockDropsEvent e) {
        if (!(e.getBreaker() instanceof ServerPlayer p)) return;
        long silk = Marks.value(p, "sp_silk");
        if (silk > 0 && e.getBlockEntity() == null && e.getState().getBlock().asItem() != Items.AIR) {
            Marks.set(p, "sp_silk", silk == 1 ? 0 : p.level().getGameTime() + 2400, silk - 1);
            BlockPos b = e.getPos();
            e.getDrops().clear();
            e.getDrops().add(new ItemEntity(e.getLevel(), b.getX() + 0.5, b.getY() + 0.4, b.getZ() + 0.5, new ItemStack(e.getState().getBlock())));
            e.setDroppedExperience(0);
        } else if (Marks.has(p, "sp_fortune") && e.getState().is(Tags.Blocks.ORES)) {
            for (ItemEntity i : e.getDrops()) {
                ItemStack s = i.getItem();
                if (!(s.getItem() instanceof net.minecraft.world.item.BlockItem)) s.grow(p.getRandom().nextInt((int) Marks.value(p, "sp_fortune") + 1));
            }
        }
    }

    public static void onDrops(LivingDropsEvent e) {
        LivingEntity dead = e.getEntity();
        if (!(dead.level() instanceof ServerLevel level)) return;
        if (dead instanceof ServerPlayer p && Marks.has(p, "sp_bound")) {
            Marks.clear(p, "sp_bound");
            List<ItemStack> kept = KEPT.computeIfAbsent(p.getUUID(), k -> new Kept(level, p.position(), new ArrayList<>())).items;
            for (ItemEntity i : e.getDrops()) kept.add(i.getItem().copy());
            e.setCanceled(true);
            return;
        }
        long doubled = Marks.value(dead, "sp_loot");
        long luck = e.getSource().getEntity() instanceof LivingEntity killer ? Marks.value(killer, "sp_looting") : 0;
        if (doubled <= 0 && luck <= 0) return;
        List<ItemEntity> extra = new ArrayList<>();
        for (ItemEntity i : e.getDrops()) {
            if (doubled <= 0 && dead.getRandom().nextFloat() > 0.25f + 0.12f * luck) continue;
            if (i.getItem().getMaxStackSize() == 1 && doubled <= 0) continue;
            extra.add(new ItemEntity(level, i.getX(), i.getY(), i.getZ(), i.getItem().copy()));
        }
        e.getDrops().addAll(extra);
    }

    // ------------------------------------------------------------------ Curse of Binding: belongings that follow you

    private record Kept(ServerLevel level, Vec3 at, List<ItemStack> items) {}
    private static final Map<UUID, Kept> KEPT = new HashMap<>();

    public static void onRespawn(PlayerEvent.PlayerRespawnEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        Kept kept = KEPT.remove(p.getUUID());
        if (kept == null) return;
        for (ItemStack s : kept.items) if (!p.getInventory().add(s) && !s.isEmpty()) p.drop(s, false, net.minecraft.util.Prediction.SERVER_ONLY);
        p.sendSystemMessage(Component.literal("Your belongings were bound to you."));
    }

    // ------------------------------------------------------------------ Unbreaking and Infinity

    private record Preserved(LivingEntity who, long until, Map<EquipmentSlot, Object[]> gear) {}
    private static final Map<UUID, Preserved> PRESERVED = new HashMap<>();
    private static final Map<UUID, long[]> ARROWS = new HashMap<>();       // player -> {until, count to keep}

    static void preserve(LivingEntity e, int ticks) {
        PRESERVED.put(e.getUUID(), new Preserved(e, e.level().getGameTime() + ticks, new EnumMap<>(EquipmentSlot.class)));
    }

    static void endlessArrows(ServerPlayer p, int ticks) {
        ARROWS.put(p.getUUID(), new long[]{p.level().getGameTime() + ticks, 0});
    }

    public static void tickLevel(ServerLevel level) {
        long now = level.getGameTime();
        PRESERVED.values().removeIf(g -> g.until < g.who.level().getGameTime() || g.who.isRemoved());
        for (Preserved g : PRESERVED.values()) {
            if (g.who.level() != level) continue;
            for (EquipmentSlot slot : EquipmentSlot.values()) {
                ItemStack s = g.who.getItemBySlot(slot);
                Object[] was = g.gear.get(slot);
                if (s.isEmpty() || !s.isDamageableItem()) g.gear.remove(slot);
                else if (was != null && was[0] == s) s.setDamageValue(Math.min(s.getDamageValue(), (int) was[1]));
                else g.gear.put(slot, new Object[]{s, s.getDamageValue()});
            }
        }
        for (ServerPlayer p : level.players()) {
            long[] a = ARROWS.get(p.getUUID());
            if (a == null) continue;
            if (a[0] < now) { ARROWS.remove(p.getUUID()); continue; }
            int have = p.getInventory().countItem(Items.ARROW);
            if (have < a[1] && have + 1 >= a[1]) p.getInventory().add(new ItemStack(Items.ARROW));      // one was shot: put it back
            else a[1] = have;
        }
    }

    public static void clear() {
        for (Kept k : KEPT.values()) for (ItemStack s : k.items) k.level.addFreshEntity(new ItemEntity(k.level, k.at.x, k.at.y, k.at.z, s));
        KEPT.clear();
        for (Entity e : LIGHTS) e.discard();
        LIGHTS.clear();
        WARDS.clear();
        PRESERVED.clear();
        ARROWS.clear();
        Spells.ANCHORS.clear();
    }
}
