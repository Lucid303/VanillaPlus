package com.vanillaplus;

import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(VanillaPlus.MODID);

    public static final DeferredItem<net.minecraft.world.item.Item> RAVAGER_TUSK =
            ITEMS.registerSimpleItem("ravager_tusk");

    static {
        // Block items for every ladder.
        ModBlocks.LADDERS.values().forEach(ITEMS::registerSimpleBlockItem);
    }
}
