package com.vanillaplus;

import net.minecraft.world.item.CreativeModeTabs;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;

@Mod(VanillaPlus.MODID)
public class VanillaPlus {
    public static final String MODID = "vanillaplus";

    public VanillaPlus(IEventBus modEventBus) {
        GeneratedBlocks.init();
        GeneratedMetal.init();
        GeneratedNatural.init();
        GeneratedWood.init();
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        modEventBus.addListener(this::addCreative);
        NeoForge.EVENT_BUS.register(new GameplayEvents());
    }

    private void addCreative(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.FUNCTIONAL_BLOCKS) {
            ModBlocks.LADDERS.values().forEach(event::accept);
            GeneratedMetal.ALL_FUNCTIONAL.forEach(event::accept);
            GeneratedWood.ALL.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.BUILDING_BLOCKS) {
            GeneratedBlocks.ALL.forEach(event::accept);
            GeneratedMetal.ALL_BUILDING.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.NATURAL_BLOCKS) {
            GeneratedNatural.ALL.forEach(event::accept);
        }
        if (event.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            event.accept(ModItems.RAVAGER_TUSK);
        }
    }
}
