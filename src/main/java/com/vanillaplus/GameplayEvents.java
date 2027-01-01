package com.vanillaplus;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.monster.piglin.Piglin;
import net.minecraft.world.item.equipment.trim.ArmorTrim;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.npc.villager.Villager;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.PlayLevelSoundEvent;
import net.neoforged.neoforge.event.entity.EntityInvulnerabilityCheckEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Small gameplay tweaks from the wishlist that don't need new blocks or items. */
public class GameplayEvents {

    /** Optional world setting: no mob (including the Ender Dragon) may grief blocks, without needing cheats. */
    @SubscribeEvent
    public void onMobGriefing(net.neoforged.neoforge.event.entity.EntityMobGriefingEvent event) {
        if (ServerConfig.DISABLE_MOB_GRIEFING.get()) event.setCanGrief(false);
    }

    /** Punching an entity while holding a torch sets it on fire. Armored legs and feet block sweet berry bush damage. */
    @SubscribeEvent
    public void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (event.getSource().is(DamageTypes.SWEET_BERRY_BUSH)) {
            LivingEntity victim = event.getEntity();
            if (isSturdy(victim.getItemBySlot(EquipmentSlot.LEGS)) && isSturdy(victim.getItemBySlot(EquipmentSlot.FEET))) {
                event.setCanceled(true);
                return;
            }
        }
        if (event.getSource().getDirectEntity() instanceof Player player && event.getEntity() != player) {
            ItemStack held = player.getMainHandItem();
            if (held.is(Items.TORCH) || held.is(Items.SOUL_TORCH)) {
                event.getEntity().igniteForSeconds(4.0F);
            }
        }
    }

    /** Right-click a fully grown crop to harvest it and replant automatically. */
    @SubscribeEvent
    public void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() != InteractionHand.MAIN_HAND) return;
        Player player = event.getEntity();
        if (player.isShiftKeyDown() || player.isSpectator()) return;
        Level level = event.getLevel();
        BlockPos pos = event.getPos();
        BlockState state = level.getBlockState(pos);
        if (handleMultitool(event, level, pos, state, player)) return;
        if (handleBark(event, level, pos, state, player)) return;
        if (handleRust(event, level, pos, state, player)) return;
        if (!(state.getBlock() instanceof CropBlock crop) || !crop.isMaxAge(state)) return;
        if (level instanceof ServerLevel serverLevel) {
            List<ItemStack> drops = Block.getDrops(state, serverLevel, pos, null, player, player.getMainHandItem());
            for (ItemStack drop : drops) {
                Block.popResource(serverLevel, pos, drop);
            }
            serverLevel.setBlock(pos, crop.getStateForAge(0), Block.UPDATE_ALL);
            serverLevel.playSound(null, pos, SoundEvents.CROP_BREAK, SoundSource.BLOCKS, 1.0F, 1.0F);
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
    }

    private static boolean isSturdy(ItemStack stack) {
        return !stack.isEmpty() && !stack.is(Items.LEATHER_LEGGINGS) && !stack.is(Items.LEATHER_BOOTS);
    }

    /** Dropped cactus items are no longer destroyed by cactus blocks. */
    @SubscribeEvent
    public void onInvulnerabilityCheck(EntityInvulnerabilityCheckEvent event) {
        if (event.getEntity() instanceof ItemEntity itemEntity && itemEntity.getItem().is(Items.CACTUS)
                && event.getSource().is(DamageTypes.CACTUS)) {
            event.setInvulnerable(true);
        }
    }

    /** Villagers follow players holding an emerald or emerald block; mobs always drop the gear they spawn with. */
    @SubscribeEvent
    public void onEntityJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide()) return;
        if (event.getEntity() instanceof Mob mob) {
            for (EquipmentSlot slot : EquipmentSlot.values()) {
                if (mob.hasItemInSlot(slot)) {
                    mob.setDropChance(slot, 1.0F);
                }
            }
        }
        if (event.getEntity() instanceof Villager villager) {
            villager.goalSelector.addGoal(5, new TemptGoal(villager, 0.6D,
                    stack -> stack.is(Items.EMERALD) || stack.is(Items.EMERALD_BLOCK), false));
        }
    }

    /** Honeycomb waxes rusting iron; an axe removes wax or scrapes off one layer of rust. */
    private boolean handleRust(PlayerInteractEvent.RightClickBlock event, Level level, BlockPos pos, BlockState state, Player player) {
        ItemStack held = player.getMainHandItem();
        Block block = state.getBlock();
        boolean waxing = held.is(Items.HONEYCOMB);
        Block target = null;
        int soundEvent = 0;
        if (waxing) {
            target = GeneratedRust.waxed(block);
        } else if (held.is(ItemTags.AXES)) {
            target = GeneratedRust.unwaxed(block);
            soundEvent = 3004;
            if (target == null) {
                target = GeneratedRust.previous(block);
                soundEvent = 3005;
            }
        }
        if (target == null && held.is(ItemTags.AXES)) {
            target = GeneratedCharred.stripped(block);
            soundEvent = 0;
        }
        if (target == null) return false;
        if (level instanceof ServerLevel serverLevel) {
            serverLevel.setBlock(pos, target.withPropertiesOf(state), Block.UPDATE_ALL);
            if (waxing) {
                if (!player.getAbilities().instabuild) held.shrink(1);
                serverLevel.levelEvent(3003, pos, 0);
            } else {
                held.hurtAndBreak(1, player, EquipmentSlot.MAINHAND);
                if (soundEvent == 0) {
                    serverLevel.playSound(null, pos, SoundEvents.AXE_STRIP.value(), SoundSource.BLOCKS, 1.0F, 1.0F);
                } else {
                    serverLevel.levelEvent(soundEvent, pos, 0);
                }
            }
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
        return true;
    }

    /** Multitool: right-click a log to strip it, or the top of a dirt-type block to flatten it into a path. */
    private boolean handleMultitool(PlayerInteractEvent.RightClickBlock event, Level level, BlockPos pos, BlockState state, Player player) {
        ItemStack held = player.getMainHandItem();
        if (!ModItems.isMultitool(held)) return false;
        Block block = state.getBlock();
        Identifier key = BuiltInRegistries.BLOCK.getKey(block);
        BlockState result = null;
        boolean stripping = false;
        if (state.is(BlockTags.LOGS) && "minecraft".equals(key.getNamespace())) {
            Identifier stripped = Identifier.withDefaultNamespace("stripped_" + key.getPath());
            if (BuiltInRegistries.BLOCK.containsKey(stripped)) {
                result = BuiltInRegistries.BLOCK.getValue(stripped).withPropertiesOf(state);
                stripping = true;
            }
        } else if (state.is(BlockTags.LOGS)) {
            Block charred = GeneratedCharred.stripped(block);
            if (charred != null) {
                result = charred.withPropertiesOf(state);
                stripping = true;
            }
        } else if (event.getFace() == Direction.UP && state.is(BlockTags.DIRT)
                && !key.getPath().equals("moss_block") && !key.getPath().equals("mud")
                && !key.getPath().equals("muddy_mangrove_roots") && level.getBlockState(pos.above()).isAir()) {
            result = Vanilla.block("dirt_path").defaultBlockState();
        }
        if (result == null) return false;
        if (level instanceof ServerLevel serverLevel) {
            serverLevel.setBlock(pos, result, Block.UPDATE_ALL);
            if (stripping) Block.popResource(serverLevel, pos, new ItemStack(ModItems.BARK.get()));
            serverLevel.playSound(null, pos, (stripping ? SoundEvents.AXE_STRIP : SoundEvents.SHOVEL_FLATTEN).value(), SoundSource.BLOCKS, 1.0F, 1.0F);
            held.hurtAndBreak(1, player, EquipmentSlot.MAINHAND);
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
        return true;
    }

    /** Stripping a log with an axe drops bark; right-clicking a stripped log with bark restores the original log. */
    private boolean handleBark(PlayerInteractEvent.RightClickBlock event, Level level, BlockPos pos, BlockState state, Player player) {
        Identifier key = BuiltInRegistries.BLOCK.getKey(state.getBlock());
        if (!"minecraft".equals(key.getNamespace()) || !state.is(BlockTags.LOGS)) return false;
        ItemStack held = player.getMainHandItem();
        String path = key.getPath();
        boolean stripping;
        Identifier targetId;
        if (held.is(ItemTags.AXES) && !path.startsWith("stripped_")) {
            targetId = Identifier.withDefaultNamespace("stripped_" + path);
            stripping = true;
        } else if (held.is(ModItems.BARK.get()) && path.startsWith("stripped_")) {
            targetId = Identifier.withDefaultNamespace(path.substring("stripped_".length()));
            stripping = false;
        } else {
            return false;
        }
        if (!BuiltInRegistries.BLOCK.containsKey(targetId)) return false;
        if (level instanceof ServerLevel serverLevel) {
            serverLevel.setBlock(pos, BuiltInRegistries.BLOCK.getValue(targetId).withPropertiesOf(state), Block.UPDATE_ALL);
            if (stripping) {
                Block.popResource(serverLevel, pos, new ItemStack(ModItems.BARK.get()));
                held.hurtAndBreak(1, player, EquipmentSlot.MAINHAND);
            } else if (!player.getAbilities().instabuild) {
                held.shrink(1);
            }
            serverLevel.playSound(null, pos, SoundEvents.AXE_STRIP.value(), SoundSource.BLOCKS, 1.0F, 1.0F);
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
        return true;
    }

    /** Wool muffles sound: anything that makes a noise in a wool block or right next to one is silenced. */
    @SubscribeEvent
    public void onLevelSound(PlayLevelSoundEvent.AtPosition event) {
        var level = event.getLevel();
        BlockPos pos = BlockPos.containing(event.getPosition());
        if (level.getBlockState(pos).is(BlockTags.WOOL)) {
            event.setCanceled(true);
            return;
        }
        for (Direction direction : Direction.values()) {
            if (level.getBlockState(pos.relative(direction)).is(BlockTags.WOOL)) {
                event.setCanceled(true);
                return;
            }
        }
    }

    /** Armor with a gold trim makes piglins leave you alone, like wearing gold armor does. */
    @SubscribeEvent
    public void onPiglinTarget(LivingChangeTargetEvent event) {
        if (!(event.getEntity() instanceof Piglin) || !(event.getNewAboutToBeSetTarget() instanceof Player player)) return;
        for (EquipmentSlot slot : new EquipmentSlot[] {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
            ArmorTrim trim = player.getItemBySlot(slot).get(DataComponents.TRIM);
            if (trim != null && "minecraft:gold".equals(trim.material().getRegisteredName())) {
                event.setCanceled(true);
                return;
            }
        }
    }
}
