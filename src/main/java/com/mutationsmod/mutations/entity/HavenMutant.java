package com.mutationsmod.mutations.entity;

import com.mutationsmod.mutations.item.Catalysts;
import com.mutationsmod.mutations.mutation.Mutation;
import com.mutationsmod.mutations.registry.ModContent;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.InteractGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.LookAtTradingPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.TradeWithPlayerGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.npc.villager.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.saveddata.maps.MapDecorationTypes;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.core.registries.Registries;
import org.jspecify.annotations.Nullable;

/** A mutant living in the hidden Haven. Trades depend on their role; Keepers guard one mutation's Catalyst. */
public class HavenMutant extends AbstractVillager {
    public enum Role {
        QUARTERMASTER, ARCHIVIST, KEEPER, CARTOGRAPHER, COOK, ELDER, GENE_SMITH, HEALER, BEAST_HANDLER, HAVEN_GUARD, TRAINER, MUTANT_KIDS, BLACK_MARKET_DEALER, CAPTIVE, SURVIVOR;
        public static Role byId(int i) { return values()[Math.floorMod(i, values().length)]; }
        public String id() { return name().toLowerCase(); }
        /** The model to draw them with. Captives and survivors come in several looks. */
        public String mesh(Mutation m) {
            return switch (this) {
                case CAPTIVE -> new String[]{"keeper", "beast_handler", "trainer"}[m.ordinal() % 3];
                case SURVIVOR -> new String[]{"cook", "archivist", "healer", "cartographer"}[m.ordinal() % 4];
                default -> id();
            };
        }
        public String title() {
            return switch (this) {
                case QUARTERMASTER -> "Haven Quartermaster";
                case ARCHIVIST -> "Haven Archivist";
                case CARTOGRAPHER -> "Haven Cartographer";
                case COOK -> "Haven Cook";
                case ELDER -> "The Elder";
                case GENE_SMITH -> "Gene-Smith";
                case HEALER -> "Haven Healer";
                case BEAST_HANDLER -> "Beast Handler";
                case HAVEN_GUARD -> "Haven Guard";
                case TRAINER -> "Haven Trainer";
                case MUTANT_KIDS -> "Mutant Kid";
                case BLACK_MARKET_DEALER -> "Black Market Dealer";
                case CAPTIVE -> "Caged Mutant";
                case SURVIVOR -> "Survivor";
                default -> "Keeper";
            };
        }
    }

    private static final EntityDataAccessor<Integer> ROLE = SynchedEntityData.defineId(HavenMutant.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> MUTATION = SynchedEntityData.defineId(HavenMutant.class, EntityDataSerializers.INT);
    private static final TagKey<Structure> LAB_MAPS = TagKey.create(Registries.STRUCTURE, Identifier.fromNamespaceAndPath("mutations", "on_lab_maps"));
    private static final TagKey<Structure> PRISON_MAPS = TagKey.create(Registries.STRUCTURE, Identifier.fromNamespaceAndPath("mutations", "on_prison_maps"));
    private static final TagKey<Structure> WONDER_MAPS = TagKey.create(Registries.STRUCTURE, Identifier.fromNamespaceAndPath("mutations", "on_wonder_maps"));
    private static final TagKey<Structure> CRATER_MAPS = TagKey.create(Registries.STRUCTURE, Identifier.fromNamespaceAndPath("mutations", "on_crater_maps"));

    public HavenMutant(EntityType<? extends AbstractVillager> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 30.0).add(Attributes.MOVEMENT_SPEED, 0.5).add(Attributes.FOLLOW_RANGE, 16.0)
                .add(Attributes.ATTACK_DAMAGE, 7.0).add(Attributes.ARMOR, 0.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ROLE, 0);
        builder.define(MUTATION, 0);
    }

    public Role role() { return Role.byId(this.entityData.get(ROLE)); }
    public Mutation mutation() { return Mutation.values()[Math.floorMod(this.entityData.get(MUTATION), Mutation.values().length)]; }

    public void setup(Role role, Mutation mutation, BlockPos home) {
        this.entityData.set(ROLE, role.ordinal());
        this.entityData.set(MUTATION, mutation.ordinal());
        setHomeTo(home, role == Role.HAVEN_GUARD ? 16 : role == Role.MUTANT_KIDS ? 12 : 6);
        if (role == Role.MUTANT_KIDS) getAttribute(Attributes.SCALE).setBaseValue(0.62);
        if (role == Role.HAVEN_GUARD) {
            getAttribute(Attributes.MAX_HEALTH).setBaseValue(80);
            getAttribute(Attributes.ARMOR).setBaseValue(12);
            setHealth(80);
        }
        setPersistenceRequired();
        setCustomName(Component.literal(role == Role.KEEPER ? mutation.displayName() + " Keeper" : role.title())
                .withStyle(role == Role.KEEPER ? ChatFormatting.LIGHT_PURPLE : ChatFormatting.GREEN));
        setCustomNameVisible(false);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new TradeWithPlayerGoal(this));
        this.goalSelector.addGoal(1, new PanicGoal(this, 0.5) {
            @Override
            public boolean canUse() { return role() != Role.HAVEN_GUARD && super.canUse(); }
        });
        this.goalSelector.addGoal(2, new net.minecraft.world.entity.ai.goal.MeleeAttackGoal(this, 0.7, true));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.55, 0.2f) {        // children run about
            @Override
            public boolean canUse() { return role() == Role.MUTANT_KIDS && super.canUse(); }
        });
        this.targetSelector.addGoal(1, new net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal<>(this, net.minecraft.world.entity.monster.Monster.class, true) {
            @Override
            public boolean canUse() { return role() == Role.HAVEN_GUARD && super.canUse(); }
        });
        this.goalSelector.addGoal(1, new LookAtTradingPlayerGoal(this));
        this.goalSelector.addGoal(4, new MoveTowardsRestrictionGoal(this, 0.35));
        this.goalSelector.addGoal(8, new WaterAvoidingRandomStrollGoal(this, 0.3));
        this.goalSelector.addGoal(9, new InteractGoal(this, Player.class, 3.0F, 1.0F));
        this.goalSelector.addGoal(10, new LookAtPlayerGoal(this, Mob.class, 8.0F));
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (this.isAlive() && !this.isTrading()) {
            if (player instanceof ServerPlayer sp && hand == InteractionHand.MAIN_HAND && talk(sp)) return InteractionResult.SUCCESS_SERVER;
            if (!this.level().isClientSide()) {
                if (player instanceof ServerPlayer sp) friendTrades(sp);
                if (this.getOffers().isEmpty()) return InteractionResult.CONSUME;
                this.setTradingPlayer(player);
                this.openTradingScreen(player, this.getDisplayName(), 1);
            }
            return InteractionResult.SUCCESS_SERVER;
        }
        return super.mobInteract(player, hand);
    }

    private static final String[] KID_LINES = {"I can make my antennae glow. Want to see?", "You smell like outside!", "Tag! You're it!",
            "The Elder says the tree sings at night.", "I'm going to be a Colossus when I grow up.", "Did you bring candy?"};
    private static final String[] GUARD_LINES = {"All quiet. Keep it that way.", "Mind the river. Nim fell in twice today.",
            "Nothing gets down that stair without my say-so.", "You did well to find us. Most walk right past the rock."};

    /** What people do besides trade. Returns true if that was the whole conversation. */
    private boolean talk(ServerPlayer p) {
        ServerLevel level = (ServerLevel) level();
        long now = level.getGameTime();
        var d = p.getData(com.mutationsmod.mutations.ModAttachments.HAVEN);
        switch (role()) {
            case ELDER -> { HavenQuests.talk(p); return true; }
            case CAPTIVE -> { return rescue(p, level, "You broke the cage? For me? I won't forget this. Find us in the Haven."); }
            case SURVIVOR -> {
                if (!level.getEntitiesOfClass(FailedExperiment.class, getBoundingBox().inflate(20, 8, 20), e -> e.isAlive()).isEmpty()) {
                    say(p, "Not while those things are out there. Clear them out first, please!");
                    return true;
                }
                return rescue(p, level, "It's quiet. It's really quiet! I'll head for the Haven. Thank you.");
            }
            case HAVEN_GUARD -> { say(p, GUARD_LINES[random.nextInt(GUARD_LINES.length)]); return true; }
            case MUTANT_KIDS -> {
                say(p, KID_LINES[random.nextInt(KID_LINES.length)]);
                if (d.ready("candy", now, 24000)) {
                    p.setData(com.mutationsmod.mutations.ModAttachments.HAVEN, d.used("candy", now));
                    ItemStack candy = new ItemStack(ModContent.CRYSTAL_CANDY.get(), 2);
                    p.getInventory().placeItemBackInInventory(candy, net.minecraft.util.Prediction.SERVER_ONLY);
                    say(p, "Here. Don't tell the Cook.");
                }
                playSound(SoundEvents.NOTE_BLOCK_BELL.value(), 0.8f, 1.6f);
                return true;
            }
            case HEALER -> {
                boolean bad = p.getActiveEffects().stream().anyMatch(e -> !e.getEffect().value().isBeneficial());
                if ((p.getHealth() >= p.getMaxHealth() && !bad) || !d.ready("heal", now, 1200)) return false;
                p.setData(com.mutationsmod.mutations.ModAttachments.HAVEN, d.used("heal", now));
                for (var e : new java.util.ArrayList<>(p.getActiveEffects())) if (!e.getEffect().value().isBeneficial()) p.removeEffect(e.getEffect());
                p.heal(p.getMaxHealth());
                level.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, p.getX(), p.getY() + 1, p.getZ(), 24, 0.5, 0.8, 0.5, 0.1);
                level.playSound(null, p.getX(), p.getY(), p.getZ(), SoundEvents.AMETHYST_BLOCK_CHIME, net.minecraft.sounds.SoundSource.NEUTRAL, 1f, 1.2f);
                say(p, "Hold still. There. Good as new.");
                return true;
            }
            case TRAINER -> {
                var data = com.mutationsmod.mutations.ModAttachments.get(p);
                if (data.mutations().isEmpty()) { say(p, "No gift, no lesson. Come back when you have one."); return true; }
                if (!d.ready("train", now, 24000)) { say(p, "Rest. Sore muscles learn nothing. Tomorrow."); return true; }
                if (p.getInventory().countItem(Items.EMERALD) < TRAINING_COST && !p.isCreative()) {
                    say(p, "A lesson is " + TRAINING_COST + " emeralds. I have to eat too.");
                    return true;
                }
                if (!p.isCreative()) HavenQuests.take(p, i -> i.is(Items.EMERALD), TRAINING_COST);
                p.setData(com.mutationsmod.mutations.ModAttachments.HAVEN, d.used("train", now));
                int xp = com.mutationsmod.mutations.mastery.Mastery.xpToNext(data.level());
                com.mutationsmod.mutations.mastery.Mastery.addXp(p, xp);
                swingForAttack(InteractionHand.MAIN_HAND);
                level.sendParticles(net.minecraft.core.particles.ParticleTypes.CRIT, p.getX(), p.getY() + 1, p.getZ(), 20, 0.4, 0.6, 0.4, 0.2);
                playSound(SoundEvents.PLAYER_ATTACK_STRONG, 1f, 1f);
                say(p, "Again! Better! (+" + xp + " mastery XP)");
                return true;
            }
            default -> { return false; }
        }
    }

    public static final int TRAINING_COST = 12;
    /** Rescue this many people and the Haven's Quartermaster and Gene-Smith open their back room to you. */
    public static final int FRIEND = 4;

    public static int rescued(ServerPlayer p) {
        return p.getData(com.mutationsmod.mutations.ModAttachments.HAVEN).times().getOrDefault("rescued", 0L).intValue();
    }

    private boolean rescue(ServerPlayer p, ServerLevel level, String line) {
        say(p, line);
        int n = rescued(p) + 1;
        p.setData(com.mutationsmod.mutations.ModAttachments.HAVEN, p.getData(com.mutationsmod.mutations.ModAttachments.HAVEN).used("rescued", n));
        p.getInventory().placeItemBackInInventory(new ItemStack(Items.EMERALD, 4), net.minecraft.util.Prediction.SERVER_ONLY);
        p.getInventory().placeItemBackInInventory(new ItemStack(ModContent.MUTAGEN_CRYSTAL.get(), 2), net.minecraft.util.Prediction.SERVER_ONLY);
        p.giveExperiencePoints(20);
        p.sendSystemMessage(Component.literal(n == FRIEND ? "The Haven has heard about you. The Quartermaster and the Gene-Smith have better trades for you now."
                : "Rescued: " + n + (n < FRIEND ? " of " + FRIEND + " for better trades in the Haven" : "")).withStyle(ChatFormatting.GREEN));
        level.sendParticles(net.minecraft.core.particles.ParticleTypes.PORTAL, getX(), getY() + 1, getZ(), 40, 0.4, 0.8, 0.4, 0.3);
        level.playSound(null, getX(), getY(), getZ(), SoundEvents.ENDERMAN_TELEPORT, net.minecraft.sounds.SoundSource.NEUTRAL, 0.7f, 1.4f);
        discard();
        return true;
    }

    private @Nullable MerchantOffers friends;

    /** Adds the back-room trades for someone who has earned them, and hides them from everyone else. */
    private void friendTrades(ServerPlayer p) {
        if (role() != Role.QUARTERMASTER && role() != Role.GENE_SMITH) return;
        MerchantOffers all = getOffers();
        if (friends == null) {
            friends = new MerchantOffers();
            if (role() == Role.QUARTERMASTER) {
                friends.add(sell(new ItemStack(ModContent.NULLITE_SHARD.get(), 2), em(12), null, 6));
                friends.add(sell(new ItemStack(ModContent.MASTERY_TOME.get()), em(20), null, 3));
                friends.add(sell(new ItemStack(ModContent.LIFT_ITEM.get(), 2), em(16), null, 4));
            } else {
                friends.add(sell(new ItemStack(ModContent.CONTAINMENT_CHESTPLATE.get()), em(26), null, 2));
                friends.add(sell(new ItemStack(ModContent.CONTAINMENT_LEGGINGS.get()), em(24), null, 2));
                friends.add(sell(new ItemStack(Catalysts.BY_MUTATION.get(mutation()).get()), em(48), crystals(16), 1));
            }
        }
        all.removeAll(friends);
        if (rescued(p) >= FRIEND) all.addAll(friends);
    }

    private void say(ServerPlayer p, String line) {
        p.sendSystemMessage(Component.literal(getDisplayName().getString() + ": ").withStyle(ChatFormatting.AQUA).append(Component.literal(line).withStyle(ChatFormatting.WHITE)));
    }

    private static MerchantOffer sell(ItemStack result, ItemCost a, @Nullable ItemCost b, int maxUses) {
        return new MerchantOffer(a, Optional.ofNullable(b), result, maxUses, 5, 0.05f);
    }

    private static ItemCost em(int n) { return new ItemCost(Items.EMERALD, n); }
    private static ItemCost crystals(int n) { return new ItemCost(ModContent.MUTAGEN_CRYSTAL.get(), n); }

    @Override
    protected void updateTrades(ServerLevel level) {
        MerchantOffers o = this.getOffers();
        switch (role()) {
            case QUARTERMASTER -> {
                o.add(sell(new ItemStack(ModContent.MUTAGEN_CRYSTAL.get(), 4), em(5), null, 12));
                o.add(sell(new ItemStack(ModContent.MUTAGEN_INGOT.get()), em(6), null, 12));
                o.add(sell(new ItemStack(ModContent.NULLITE_SHARD.get()), em(16), crystals(4), 4));
                o.add(sell(new ItemStack(ModContent.CONTAINMENT_ROD.get()), em(24), crystals(6), 2));
                o.add(sell(new ItemStack(Items.EMERALD, 2), crystals(3), null, 16));
            }
            case ARCHIVIST -> {
                o.add(sell(new ItemStack(ModContent.MASTERY_TOME.get()), em(32), crystals(8), 2));
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.PAPER, 24), null, 16));
                o.add(sell(new ItemStack(Items.EMERALD, 2), new ItemCost(Items.BOOK, 4), null, 12));
            }
            case KEEPER -> {
                o.add(sell(new ItemStack(Catalysts.BY_MUTATION.get(mutation()).get()), em(64), crystals(32), 1));
                o.add(sell(new ItemStack(ModContent.SPECIMEN_CHAMBER_ITEM.get()), em(12), crystals(2), 4));
            }
            case CARTOGRAPHER -> {
                map(level, o, LAB_MAPS, "Gene Lab Map", 20);
                map(level, o, CRATER_MAPS, "Meteor Crater Map", 28);
                map(level, o, PRISON_MAPS, "Containment Prison Map", 36);
                map(level, o, WONDER_MAPS, "Map to Somewhere Strange", 30);
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.PAPER, 20), null, 16));
            }
            case COOK -> {
                o.add(sell(new ItemStack(ModContent.GLOWCAP_STEW.get()), em(2), null, 12));
                o.add(sell(new ItemStack(ModContent.CAVE_LOAF.get(), 3), em(1), null, 16));
                o.add(sell(new ItemStack(ModContent.CRYSTAL_CANDY.get(), 6), em(1), null, 16));
                o.add(sell(new ItemStack(ModContent.SMOKED_BLINDFISH.get(), 2), em(2), null, 12));
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.BROWN_MUSHROOM, 12), null, 16));
            }
            case GENE_SMITH -> {
                for (var w : com.mutationsmod.mutations.registry.ModWeapons.ALL) {
                    if (com.mutationsmod.mutations.registry.ModWeapons.owner(w.get()) == mutation()) { o.add(sell(new ItemStack(w.get()), em(40), crystals(12), 1)); break; }
                }
                o.add(sell(new ItemStack(ModContent.MUTAGEN_INGOT.get(), 2), em(10), null, 12));
                o.add(sell(new ItemStack(ModContent.CONTAINMENT_HELMET.get()), em(18), new ItemCost(ModContent.MUTAGEN_INGOT.get(), 2), 2));
                o.add(sell(new ItemStack(ModContent.CONTAINMENT_BOOTS.get()), em(18), new ItemCost(ModContent.MUTAGEN_INGOT.get(), 2), 2));
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.IRON_INGOT, 5), null, 16));
            }
            case HEALER -> {
                o.add(sell(net.minecraft.world.item.alchemy.PotionContents.createItemStack(Items.POTION, net.minecraft.world.item.alchemy.Potions.STRONG_HEALING), em(4), null, 8));
                o.add(sell(net.minecraft.world.item.alchemy.PotionContents.createItemStack(Items.SPLASH_POTION, net.minecraft.world.item.alchemy.Potions.REGENERATION), em(6), null, 6));
                o.add(sell(new ItemStack(Items.GOLDEN_APPLE), em(12), null, 4));
                o.add(sell(new ItemStack(Items.MILK_BUCKET), em(2), new ItemCost(Items.BUCKET), 8));
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.GLISTERING_MELON_SLICE, 3), null, 12));
            }
            case BEAST_HANDLER -> {
                o.add(sell(new ItemStack(Items.WOLF_SPAWN_EGG), em(14), new ItemCost(Items.BONE, 8), 3));
                o.add(sell(new ItemStack(Items.WOLF_ARMOR), em(16), null, 3));
                o.add(sell(new ItemStack(Items.SADDLE), em(8), null, 3));
                o.add(sell(new ItemStack(Items.NAME_TAG), em(10), null, 4));
                o.add(sell(new ItemStack(Items.LEAD, 2), em(3), null, 8));
                o.add(sell(new ItemStack(Items.EMERALD), new ItemCost(Items.BEEF, 10), null, 16));
            }
            case BLACK_MARKET_DEALER -> {
                o.add(sell(new ItemStack(Catalysts.BY_MUTATION.get(mutation()).get()), em(48), crystals(20), 1));
                switch (mutation().ordinal() % 4) {
                    case 0 -> {
                        for (var w : com.mutationsmod.mutations.registry.ModWeapons.ALL)
                            if (com.mutationsmod.mutations.registry.ModWeapons.owner(w.get()) == mutation()) { o.add(sell(new ItemStack(w.get()), em(32), crystals(8), 1)); break; }
                        o.add(sell(net.minecraft.world.item.alchemy.PotionContents.createItemStack(Items.SPLASH_POTION, net.minecraft.world.item.alchemy.Potions.STRONG_HARMING), em(5), null, 8));
                    }
                    case 1 -> {
                        o.add(sell(new ItemStack(ModContent.DIRECTORS_KEYCARD.get()), em(64), crystals(24), 1));
                        o.add(sell(new ItemStack(ModContent.INHIBITOR_COLLAR.get()), em(14), null, 4));
                    }
                    case 2 -> {
                        o.add(sell(new ItemStack(Items.TOTEM_OF_UNDYING), em(56), new ItemCost(Items.GOLD_BLOCK, 2), 1));
                        o.add(sell(new ItemStack(Items.ENDER_PEARL, 4), em(8), null, 6));
                    }
                    default -> {
                        o.add(sell(new ItemStack(ModContent.MASTERY_TOME.get()), em(28), null, 3));
                        o.add(sell(new ItemStack(Items.NETHERITE_SCRAP), em(40), crystals(6), 2));
                    }
                }
                o.add(sell(new ItemStack(Items.EMERALD), crystals(2), null, 24));
            }
            default -> { }
        }
    }

    /** An explorer-style map to the nearest structure of this kind (if one exists within range). */
    private void map(ServerLevel level, MerchantOffers o, TagKey<Structure> tag, String name, int price) {
        BlockPos target = level.findNearestMapStructure(tag, blockPosition(), 100, true);
        if (target == null) return;
        ItemStack stack = MapItem.create(level, target.getX(), target.getZ(), (byte) 2, true, true);
        MapItem.renderBiomePreviewMap(level, stack);
        MapItemSavedData.addTargetDecoration(stack, target, "+", MapDecorationTypes.RED_X);
        stack.set(DataComponents.CUSTOM_NAME, Component.literal(name));
        o.add(sell(stack, em(price), new ItemCost(Items.COMPASS), 1));
    }

    @Override
    protected void rewardTradeXp(MerchantOffer offer) {
        if (offer.shouldRewardExp()) {
            this.level().addFreshEntity(new net.minecraft.world.entity.ExperienceOrb(this.level(), this.getX(), this.getY() + 0.5, this.getZ(),
                    3 + this.random.nextInt(4)));
        }
    }

    @Override
    public @Nullable AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) { return null; }

    @Override
    public boolean showProgressBar() { return false; }

    @Override
    public boolean removeWhenFarAway(double distSqr) { return false; }

    @Override
    protected SoundEvent getAmbientSound() { return isTrading() ? SoundEvents.WANDERING_TRADER_TRADE : SoundEvents.WANDERING_TRADER_AMBIENT; }
    @Override
    protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.WANDERING_TRADER_HURT; }
    @Override
    protected SoundEvent getDeathSound() { return SoundEvents.WANDERING_TRADER_DEATH; }
    @Override
    protected SoundEvent getTradeUpdatedSound(boolean valid) { return valid ? SoundEvents.WANDERING_TRADER_YES : SoundEvents.WANDERING_TRADER_NO; }
    @Override
    public SoundEvent getNotifyTradeSound() { return SoundEvents.WANDERING_TRADER_YES; }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        boolean open = friends != null && getOffers().removeAll(friends);         // back-room trades belong to a player, not the shop
        super.addAdditionalSaveData(output);
        if (open) getOffers().addAll(friends);
        output.putInt("Role", role().ordinal());
        output.putInt("Mutation", mutation().ordinal());
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.entityData.set(ROLE, input.getIntOr("Role", 0));
        this.entityData.set(MUTATION, input.getIntOr("Mutation", 0));
    }
}
