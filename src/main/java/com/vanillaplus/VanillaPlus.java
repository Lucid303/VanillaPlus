package com.vanillaplus;

import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.level.block.Block;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredBlock;

@Mod(VanillaPlus.MODID)
public class VanillaPlus {
    public static final String MODID = "vanillaplus";

    public VanillaPlus(IEventBus modEventBus) {
        GeneratedBlocks.init();
        GeneratedMetal.init();
        GeneratedNatural.init();
        GeneratedWood.init();
        GeneratedGlass.init();
        GeneratedRust.init();
        GeneratedLayers.init();
        GeneratedPlants.init();
        GeneratedBars.init();
        GeneratedCharred.init();
        GeneratedLanterns.init();
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        modEventBus.addListener(this::addCreative);
        modEventBus.addListener(this::addBlockEntityBlocks);
        NeoForge.EVENT_BUS.register(new GameplayEvents());
    }

    /** Our barrels and jukeboxes reuse the vanilla block entities, so they must be added as valid blocks. */
    private void addBlockEntityBlocks(BlockEntityTypeAddBlocksEvent event) {
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("barrel")), GeneratedWood.BARRELS.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("jukebox")), GeneratedWood.JUKEBOXES.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }

    private void addCreative(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.FUNCTIONAL_BLOCKS) {
            ModBlocks.LADDERS.values().forEach(event::accept);
            GeneratedMetal.ALL_FUNCTIONAL.forEach(event::accept);
            GeneratedWood.ALL.forEach(event::accept);
            GeneratedLanterns.ALL.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.BUILDING_BLOCKS) {
            GeneratedBlocks.ALL.forEach(event::accept);
            GeneratedMetal.ALL_BUILDING.forEach(event::accept);
            GeneratedGlass.ALL.forEach(event::accept);
            GeneratedRust.ALL.forEach(event::accept);
            GeneratedBars.ALL.forEach(event::accept);
            GeneratedCharred.ALL.forEach(event::accept);
            event.accept(ModBlocks.WITHER_BONE_BLOCK);
        }
        if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
            event.accept(ModItems.MULTITOOL);
        }
        if (event.getTabKey() == CreativeModeTabs.COMBAT) {
            event.accept(ModItems.ELYTRA_CHESTPLATE);
        }
        if (event.getTabKey() == CreativeModeTabs.NATURAL_BLOCKS) {
            GeneratedNatural.ALL.forEach(event::accept);
            GeneratedLayers.ALL.forEach(event::accept);
            GeneratedPlants.ALL.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            event.accept(ModItems.RAVAGER_TUSK);
            event.accept(ModItems.WITHER_BONE);
            event.accept(ModItems.WITHERED_BONE_MEAL);
        }
    }
}
