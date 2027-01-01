package com.vanillaplus;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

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
import net.minecraft.world.item.equipment.ArmorMaterial;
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
    /** Fruit pies, all eaten like pumpkin pie (id -> item). */
    public static final Map<String, DeferredItem<Item>> PIES = new LinkedHashMap<>();
    private static DeferredItem<Item> pie(String id) {
        DeferredItem<Item> d = ITEMS.registerItem(id,
                props -> new Item(props.food(new FoodProperties.Builder().nutrition(8).saturationModifier(0.3F).build())));
        PIES.put(id, d);
        return d;
    }
    public static final DeferredItem<Item> SWEET_BERRY_PIE = pie("sweet_berry_pie");
    public static final DeferredItem<Item> APPLE_PIE = pie("apple_pie");
    public static final DeferredItem<Item> PRICKLY_PEAR_PIE = pie("prickly_pear_pie");
    public static final DeferredItem<Item> GLOW_BERRY_PIE = pie("glow_berry_pie");
    public static final DeferredItem<Item> MELON_PIE = pie("melon_pie");
    public static final DeferredItem<Item> CHORUS_FRUIT_PIE = pie("chorus_fruit_pie");
    public static final DeferredItem<Item> BARK = ITEMS.registerSimpleItem("bark");
    public static final DeferredItem<WitheredBoneMealItem> WITHERED_BONE_MEAL =
            ITEMS.registerItem("withered_bone_meal", WitheredBoneMealItem::new);

    /** One elytra chestplate per chestplate type: equipment assets are assets/vanillaplus/equipment/<type>_elytra_chestplate.json. */
    public static final Map<String, DeferredItem<Item>> ELYTRA_CHESTPLATES = new LinkedHashMap<>();
    private static void elytraChestplate(String type, ArmorMaterial material) {
        String id = type + "_elytra_chestplate";
        ResourceKey<EquipmentAsset> asset = ResourceKey.create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(VanillaPlus.MODID, id));
        ELYTRA_CHESTPLATES.put(type, ITEMS.registerItem(id,
                props -> new Item(props
                        .humanoidArmor(material, ArmorType.CHESTPLATE)
                        .component(DataComponents.MAX_STACK_SIZE, 1)
                        .component(DataComponents.EQUIPPABLE, Equippable.builder(EquipmentSlot.CHEST).setAsset(asset).build())
                        .component(DataComponents.GLIDER, Unit.INSTANCE))));
    }
    static {
        elytraChestplate("leather", ArmorMaterials.LEATHER);
        elytraChestplate("chainmail", ArmorMaterials.CHAINMAIL);
        elytraChestplate("copper", ArmorMaterials.COPPER);
        elytraChestplate("iron", ArmorMaterials.IRON);
        elytraChestplate("gold", ArmorMaterials.GOLD);
        elytraChestplate("diamond", ArmorMaterials.DIAMOND);
        elytraChestplate("netherite", ArmorMaterials.NETHERITE);
    }

    /** Pickaxe + axe + shovel + hoe in one, one per tool tier. Right-click strips logs and makes paths. */
    public static final Map<String, DeferredItem<Item>> MULTITOOLS = new LinkedHashMap<>();
    private static void multitool(String tier, net.minecraft.tags.TagKey<Block> incorrect, int durability, float speed) {
        MULTITOOLS.put(tier, ITEMS.registerItem(tier + "_multitool", props -> {
            // Same lookup vanilla tools use: it works while items register, before tags are bound.
            HolderGetter<Block> blocks = BuiltInRegistries.acquireBootstrapRegistrationLookup(BuiltInRegistries.BLOCK);
            return new Item(props
                    .component(DataComponents.MAX_STACK_SIZE, 1)
                    .component(DataComponents.MAX_DAMAGE, durability)
                    .component(DataComponents.DAMAGE, 0)
                    .component(DataComponents.TOOL, new Tool(List.of(
                            Tool.Rule.deniesDrops(blocks.getOrThrow(incorrect)),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_PICKAXE), speed),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_AXE), speed),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_SHOVEL), speed),
                            Tool.Rule.minesAndDrops(blocks.getOrThrow(BlockTags.MINEABLE_WITH_HOE), speed)),
                            1.0F, 1, true)));
        }));
    }
    static {
        multitool("wooden", BlockTags.INCORRECT_FOR_WOODEN_TOOL, 59, 2.0F);
        multitool("stone", BlockTags.INCORRECT_FOR_STONE_TOOL, 131, 4.0F);
        multitool("copper", BlockTags.INCORRECT_FOR_COPPER_TOOL, 190, 5.0F);
        multitool("iron", BlockTags.INCORRECT_FOR_IRON_TOOL, 250, 6.0F);
        multitool("gold", BlockTags.INCORRECT_FOR_GOLD_TOOL, 32, 12.0F);
        multitool("diamond", BlockTags.INCORRECT_FOR_DIAMOND_TOOL, 1561, 8.0F);
        multitool("netherite", BlockTags.INCORRECT_FOR_NETHERITE_TOOL, 2031, 9.0F);
    }
    public static DeferredItem<Item> multitoolIcon() { return MULTITOOLS.get("diamond"); }
    public static boolean isMultitool(net.minecraft.world.item.ItemStack stack) {
        for (DeferredItem<Item> d : MULTITOOLS.values()) if (stack.is(d.get())) return true;
        return false;
    }

    static {
        // Block items for every ladder and the wither bone block.
        ModBlocks.LADDERS.values().forEach(ITEMS::registerSimpleBlockItem);
        ITEMS.registerSimpleBlockItem(ModBlocks.WITHER_BONE_BLOCK);
    }
}
