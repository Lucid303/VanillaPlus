package com.vanillaplus;

import java.util.List;

import net.minecraft.core.HolderGetter;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.level.block.Block;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.BlockTags;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.Unit;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.equipment.ArmorMaterials;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;
import net.minecraft.world.item.component.Tool;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(VanillaPlus.MODID);

    public static final DeferredItem<Item> RAVAGER_TUSK = ITEMS.registerSimpleItem("ravager_tusk");
    public static final DeferredItem<Item> WITHER_BONE = ITEMS.registerSimpleItem("wither_bone");
    /** Dropped when a log is stripped with an axe; right-click a stripped log with it to put the bark back. */
    public static final DeferredItem<Item> PRICKLY_PEAR = ITEMS.registerItem("prickly_pear",
            props -> new Item(props.food(new FoodProperties.Builder().nutrition(3).saturationModifier(0.3F).build())));
    public static final DeferredItem<Item> SWEET_BERRY_PIE = ITEMS.registerItem("sweet_berry_pie",
            props -> new Item(props.food(new FoodProperties.Builder().nutrition(8).saturationModifier(0.3F).build())));
    public static final DeferredItem<Item> BARK = ITEMS.registerSimpleItem("bark");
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

    /** Pickaxe + axe + shovel + hoe in one: mines all four block types at diamond-tool speed. Right-click strips logs and makes paths. */
    public static final DeferredItem<Item> MULTITOOL = ITEMS.registerItem("multitool",
            props -> multitool(props));

    private static Item multitool(Item.Properties props) {
        // Same lookup vanilla tools use: it works while items register, before tags are bound.
        HolderGetter<Block> blocks = BuiltInRegistries.acquireBootstrapRegistrationLookup(BuiltInRegistries.BLOCK);
        return new Item(props
                    .component(DataComponents.MAX_STACK_SIZE, 1)
                    .component(DataComponents.MAX_DAMAGE, 2031)
                    .component(DataComponents.DAMAGE, 0)
                    .component(DataComponents.TOOL, new Tool(List.of(
                            Tool.Rule.deniesDrops(blocks.getOrThrow(BlockTags.INCORRECT_FOR_DIAMOND_TOOL)),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_PICKAXE), 8.0F),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_AXE), 8.0F),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_SHOVEL), 8.0F),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_HOE), 8.0F)),
                            1.0F, 1, true)));
    }

    static {
        // Block items for every ladder and the wither bone block.
        ModBlocks.LADDERS.values().forEach(ITEMS::registerSimpleBlockItem);
        ITEMS.registerSimpleBlockItem(ModBlocks.WITHER_BONE_BLOCK);
    }
}
