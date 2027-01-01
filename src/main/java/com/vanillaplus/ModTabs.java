package com.vanillaplus;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Three creative tabs that hold all of the mod's blocks and items, so the vanilla tabs stay uncluttered. */
public final class ModTabs {
    private ModTabs() {}

    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, VanillaPlus.MODID);

    /** Marble, limestone and the vanilla-stone variants, natural blocks, layers and glass. */
    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> STONE = TABS.register("stone", () ->
            CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.vanillaplus.stone"))
                    .icon(() -> new ItemStack(GeneratedBlocks.ALL.get(0).get()))
                    .displayItems((parameters, output) -> {
                        GeneratedBlocks.ALL.forEach(output::accept);
                        GeneratedNatural.ALL.forEach(output::accept);
                        GeneratedLayers.ALL.forEach(output::accept);
                        GeneratedGlass.ALL.forEach(output::accept);
                    })
                    .build());

    /** Wood variants, charred wood, dead leaves and hay carpet. */
    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> WOOD = TABS.register("wood", () ->
            CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.vanillaplus.wood"))
                    .icon(() -> new ItemStack(ModBlocks.LADDERS.get("birch").get()))
                    .displayItems((parameters, output) -> {
                        ModBlocks.LADDERS.values().forEach(output::accept);
                        GeneratedWood.ALL.forEach(output::accept);
                        GeneratedCharred.ALL.forEach(output::accept);
                        GeneratedPlants.ALL.forEach(output::accept);
                        output.accept(ModItems.BARK);
                        output.accept(ModItems.PRICKLY_PEAR);
                        ModItems.PIES.values().forEach(output::accept);
                        GeneratedPetBeds.ALL.forEach(output::accept);
                        GeneratedWorkstations.ALL.forEach(output::accept);
                    })
                    .build());

    /** Metals, rust, bars, lanterns, plus the new items and armor. */
    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> METAL = TABS.register("metal", () ->
            CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.vanillaplus.metal"))
                    .icon(() -> new ItemStack(ModItems.multitoolIcon().get()))
                    .displayItems((parameters, output) -> {
                        GeneratedMetal.ALL_BUILDING.forEach(output::accept);
                        GeneratedMetal.ALL_FUNCTIONAL.forEach(output::accept);
                        GeneratedRust.ALL.forEach(output::accept);
                        GeneratedBars.ALL.forEach(output::accept);
                        GeneratedLanterns.ALL.forEach(output::accept);
                        GeneratedHoppers.ALL.forEach(output::accept);
                        output.accept(ModBlocks.WITHER_BONE_BLOCK);
                        ModItems.MULTITOOLS.values().forEach(output::accept);
                        ModItems.ELYTRA_CHESTPLATES.values().forEach(output::accept);
                        output.accept(ModItems.RAVAGER_TUSK);
                        output.accept(ModItems.WITHER_BONE);
                        output.accept(ModItems.WITHERED_BONE_MEAL);
                        GeneratedArmor.ALL.forEach(output::accept);
                    })
                    .build());
}
