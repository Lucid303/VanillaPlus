package com.vanillaplus;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BrushableBlock;
import net.minecraft.world.level.block.CakeBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

/** Hand-written one-off blocks: suspicious red sand, suspicious soul sand and the sweet berry cake. */
public final class ModExtras {
    private ModExtras() {}

    public static void init() {}

    public static final DeferredBlock<Block> SUSPICIOUS_RED_SAND = ModBlocks.BLOCKS.registerBlock("suspicious_red_sand",
            p -> new BrushableBlock(Blocks.RED_SAND, SoundEvents.BRUSH_SAND, SoundEvents.BRUSH_SAND_COMPLETED, p),
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.SUSPICIOUS_SAND));
    public static final DeferredBlock<Block> SUSPICIOUS_SOUL_SAND = ModBlocks.BLOCKS.registerBlock("suspicious_soul_sand",
            p -> new BrushableBlock(Blocks.SOUL_SAND, SoundEvents.BRUSH_SAND, SoundEvents.BRUSH_SAND_COMPLETED, p),
            () -> BlockBehaviour.Properties.ofFullCopy(Blocks.SUSPICIOUS_SAND));
    public static final DeferredBlock<Block> SWEET_BERRY_CAKE = ModBlocks.BLOCKS.registerBlock("sweet_berry_cake",
            CakeBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.CAKE));

    static {
        ModItems.ITEMS.registerSimpleBlockItem(SUSPICIOUS_RED_SAND);
        ModItems.ITEMS.registerSimpleBlockItem(SUSPICIOUS_SOUL_SAND);
        ModItems.ITEMS.registerSimpleBlockItem(SWEET_BERRY_CAKE, p -> p.stacksTo(1));
    }
}
