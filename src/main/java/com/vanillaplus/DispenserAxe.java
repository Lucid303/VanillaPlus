package com.vanillaplus;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DispenserBlock;
import net.minecraft.world.level.block.state.BlockState;

/** A powered dispenser holding an axe strips the log in front of it; the bark drops on the ground. */
public class DispenserAxe {
    public static void register() {
        for (String id : new String[] {"wooden_axe", "stone_axe", "copper_axe", "iron_axe", "golden_axe", "diamond_axe", "netherite_axe"}) {
            Identifier key = Identifier.withDefaultNamespace(id);
            if (!BuiltInRegistries.ITEM.containsKey(key)) continue;
            Item item = BuiltInRegistries.ITEM.getValue(key);
            DispenserBlock.registerBehavior(item, (source, stack) -> {
                ServerLevel level = source.level();
                Direction facing = source.state().getValue(DispenserBlock.FACING);
                BlockPos pos = source.pos().relative(facing);
                BlockState state = level.getBlockState(pos);
                Identifier blockKey = BuiltInRegistries.BLOCK.getKey(state.getBlock());
                if (!state.is(BlockTags.LOGS) || !"minecraft".equals(blockKey.getNamespace()) || blockKey.getPath().startsWith("stripped_")) {
                    return stack;
                }
                Identifier stripped = Identifier.withDefaultNamespace("stripped_" + blockKey.getPath());
                if (!BuiltInRegistries.BLOCK.containsKey(stripped)) return stack;
                level.setBlock(pos, BuiltInRegistries.BLOCK.getValue(stripped).withPropertiesOf(state), Block.UPDATE_ALL);
                Block.popResource(level, pos, new ItemStack(ModItems.BARK.get()));
                level.playSound(null, pos, SoundEvents.AXE_STRIP.value(), SoundSource.BLOCKS, 1.0F, 1.0F);
                if (stack.getDamageValue() + 1 >= stack.getMaxDamage()) stack.shrink(1);
                else stack.setDamageValue(stack.getDamageValue() + 1);
                return stack;
            });
        }
    }
}
