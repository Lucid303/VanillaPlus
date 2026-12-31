package com.vanillaplus;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(VanillaPlus.MODID);

    /** Every wood type except oak (vanilla already has an oak ladder). */
    public static final List<String> WOODS = List.of(
            "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
            "cherry", "pale_oak", "bamboo", "crimson", "warped", "poplar");

    public static final Map<String, DeferredBlock<LadderBlock>> LADDERS = new LinkedHashMap<>();

    public static final DeferredBlock<RotatedPillarBlock> WITHER_BONE_BLOCK = BLOCKS.registerBlock(
            "wither_bone_block", RotatedPillarBlock::new,
            () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("bone_block")));

    static {
        for (String wood : WOODS) {
            LADDERS.put(wood, BLOCKS.registerBlock(wood + "_ladder", LadderBlock::new,
                    () -> BlockBehaviour.Properties.ofFullCopy(Blocks.LADDER)));
        }
    }
}
