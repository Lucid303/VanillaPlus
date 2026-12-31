package com.vanillaplus;

import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.level.block.Block;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredBlock;

@Mod(VanillaPlus.MODID)
public class VanillaPlus {
    public static final String MODID = "vanillaplus";

    public VanillaPlus(IEventBus modEventBus, ModContainer container) {
        container.registerConfig(ModConfig.Type.CLIENT, ClientConfig.SPEC);
        if (FMLEnvironment.getDist().isClient()) ClientHooks.register(container);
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
        GeneratedArmor.init();
        GeneratedLanterns.init();
        GeneratedPetBeds.init();
        GeneratedHoppers.init();
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        ModTabs.TABS.register(modEventBus);
        modEventBus.addListener(this::addCreative);
        modEventBus.addListener((FMLCommonSetupEvent event) -> event.enqueueWork(DispenserAxe::register));
        modEventBus.addListener(this::addBlockEntityBlocks);
        NeoForge.EVENT_BUS.register(new GameplayEvents());
        NeoForge.EVENT_BUS.register(new UndoRedo());
    }

    /** Our barrels and jukeboxes reuse the vanilla block entities, so they must be added as valid blocks. */
    private void addBlockEntityBlocks(BlockEntityTypeAddBlocksEvent event) {
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("barrel")), GeneratedWood.BARRELS.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("hopper")), GeneratedHoppers.ALL.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("jukebox")), GeneratedWood.JUKEBOXES.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }

    /** The multitool, Elytra Chestplate and a few ingredients also show up in the matching vanilla tabs. */
    private void addCreative(BuildCreativeModeTabContentsEvent event) {
        for (var it : new net.minecraft.world.item.Item[]{net.minecraft.world.item.Items.LADDER, net.minecraft.world.item.Items.BARREL,
                net.minecraft.world.item.Items.JUKEBOX, net.minecraft.world.item.Items.BOOKSHELF}) {
            event.remove(new net.minecraft.world.item.ItemStack(it), net.minecraft.world.item.CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS);
        }
        if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
            event.accept(ModItems.MULTITOOL);
        }
        if (event.getTabKey() == CreativeModeTabs.COMBAT) {
            ModItems.ELYTRA_CHESTPLATES.values().forEach(event::accept);
            GeneratedArmor.ALL.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            event.accept(ModItems.RAVAGER_TUSK);
            event.accept(ModItems.WITHER_BONE);
            event.accept(ModItems.WITHERED_BONE_MEAL);
        }
    }
}
