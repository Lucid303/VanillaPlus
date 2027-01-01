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
        ModExtras.init();
        GeneratedWorkstations.init();
        container.registerConfig(ModConfig.Type.LOCAL, ServerConfig.SPEC);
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
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("brushable_block")), ModExtras.SUSPICIOUS_RED_SAND.get(), ModExtras.SUSPICIOUS_SOUL_SAND.get());
        for (var e : new Object[][]{{"lectern", GeneratedWorkstations.LECTERNS}, {"smoker", GeneratedWorkstations.SMOKERS}, {"campfire", GeneratedWorkstations.CAMPFIRES},
                {"furnace", GeneratedWorkstations.FURNACES}, {"blast_furnace", GeneratedWorkstations.BLAST_FURNACES}}) {
            @SuppressWarnings("unchecked") java.util.List<DeferredBlock<Block>> list = (java.util.List<DeferredBlock<Block>>) e[1];
            event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace((String) e[0])), list.stream().map(DeferredBlock::get).toArray(Block[]::new));
        }
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("hopper")), GeneratedHoppers.ALL.stream().map(DeferredBlock::get).toArray(Block[]::new));
        event.modify(BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.withDefaultNamespace("jukebox")), GeneratedWood.JUKEBOXES.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }

    /** The multitool, Elytra Chestplate and a few ingredients also show up in the matching vanilla tabs. */
    private void addCreative(BuildCreativeModeTabContentsEvent event) {
        for (var it : new net.minecraft.world.item.Item[]{net.minecraft.world.item.Items.LADDER, net.minecraft.world.item.Items.BARREL,
                net.minecraft.world.item.Items.JUKEBOX, net.minecraft.world.item.Items.BOOKSHELF,
                net.minecraft.world.item.Items.CRAFTING_TABLE, net.minecraft.world.item.Items.SMITHING_TABLE, net.minecraft.world.item.Items.CARTOGRAPHY_TABLE,
                net.minecraft.world.item.Items.FLETCHING_TABLE, net.minecraft.world.item.Items.LOOM, net.minecraft.world.item.Items.GRINDSTONE,
                net.minecraft.world.item.Items.LECTERN, net.minecraft.world.item.Items.COMPOSTER, net.minecraft.world.item.Items.SCAFFOLDING,
                net.minecraft.world.item.Items.SMOKER, net.minecraft.world.item.Items.CAMPFIRE, net.minecraft.world.item.Items.SOUL_CAMPFIRE}) {
            event.remove(new net.minecraft.world.item.ItemStack(it), net.minecraft.world.item.CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS);
        }
        if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
            ModItems.MULTITOOLS.values().forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.NATURAL_BLOCKS) {
            event.accept(ModExtras.SUSPICIOUS_RED_SAND);
            event.accept(ModExtras.SUSPICIOUS_SOUL_SAND);
        }
        if (event.getTabKey() == CreativeModeTabs.FOOD_AND_DRINKS) {
            event.accept(ModExtras.SWEET_BERRY_CAKE);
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
