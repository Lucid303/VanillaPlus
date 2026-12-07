package com.vanillaplus;

import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.Unit;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.equipment.ArmorMaterials;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(VanillaPlus.MODID);

    public static final DeferredItem<Item> RAVAGER_TUSK = ITEMS.registerSimpleItem("ravager_tusk");
    public static final DeferredItem<Item> WITHER_BONE = ITEMS.registerSimpleItem("wither_bone");
    public static final DeferredItem<WitheredBoneMealItem> WITHERED_BONE_MEAL =
            ITEMS.registerItem("withered_bone_meal", WitheredBoneMealItem::new);

    /** Points to assets/vanillaplus/equipment/elytra_chestplate.json (humanoid armor layer + elytra wings). */
    private static final ResourceKey<EquipmentAsset> ELYTRA_CHESTPLATE_ASSET = ResourceKey.create(
            EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(VanillaPlus.MODID, "elytra_chestplate"));

    /** Netherite-level chestplate that also lets you glide like an elytra. */
    public static final DeferredItem<Item> ELYTRA_CHESTPLATE = ITEMS.registerItem("elytra_chestplate",
            props -> new Item(props
                    .humanoidArmor(ArmorMaterials.NETHERITE, ArmorType.CHESTPLATE)
                    .component(DataComponents.MAX_STACK_SIZE, 1)
                    .component(DataComponents.MAX_DAMAGE, 592)
                    .component(DataComponents.DAMAGE, 0)
                    .component(DataComponents.EQUIPPABLE,
                            Equippable.builder(EquipmentSlot.CHEST).setAsset(ELYTRA_CHESTPLATE_ASSET).build())
                    .component(DataComponents.GLIDER, Unit.INSTANCE)));

    static {
        // Block items for every ladder and the wither bone block.
        ModBlocks.LADDERS.values().forEach(ITEMS::registerSimpleBlockItem);
        ITEMS.registerSimpleBlockItem(ModBlocks.WITHER_BONE_BLOCK);
    }
}
