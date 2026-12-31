#!/usr/bin/env python3
"""Armor sets from the wishlist, built on vanilla textures (tinted) so no model art is needed:
  - turtle armor (chestplate, leggings, boots; vanilla already has the helmet) and a full armadillo armor set
  - wolf armor in copper, iron, gold, diamond, netherite and turtle tiers
Run: python3 tools/gen_armor.py"""
from common import *
import vanilla

def h(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
def dec(s): return int(s, 16)

TEMPLATES = {
 "helmet": ["................", "................", ".....######.....", "....#XXXXXX#....", "...#X++XXXXo#...", "...#X+XXXXXo#...", "...#XXXXXXXo#...",
            "...#XXXXXXXo#...", "...#XX#..#Xo#...", "...#Xo#..#oo#...", "...####..####..."],
 "chestplate": ["................", "..####....####..", ".#XXXX####XXXX#.", ".#X++XXXXXXXXo#.", ".#X+XXXXXXXXXo#.", ".#XXXXXXXXXXXo#.",
               "..#XXXXXXXXXXo#.", "...#XXXXXXXXo#..", "...#XXXXXXXXo#..", "...#XXXXXXXXo#..", "...#XXXXXXXoo#..", "...#XXXXXXooo#..", "....##########.."],
 "leggings": ["................", "...##########...", "..#XXXXXXXXXXo#.", "..#X+XXXXXXXXo#.", "..#X+XXXXXXXXo#.", "..#XXXXXXXXXXo#.",
              "..#XXXX##XXXXo#.", "..#XXXo#.#XXXo#.", "..#XXXo#.#XXXo#.", "..#XXXo#.#XXXo#.", "..#XXXo#.#XXoo#.", "..#XXoo#.#Xooo#.", "..###.##.###.##."],
 "boots": ["................", "................", "................", "................", "....####..####..", "...#XXXo##XXXo#.", "...#X+Xo##X+Xo#.",
           "...#XXXo##XXXo#.", "...#XXXo##XXXo#.", "..#XXXXo##XXXXo#", "..#X++Xo##X++Xo#", "..################"],
 "wolf": ["................", "................", "....########....", "...#XXXXXXXXo#..", "..#X++XXXXXXXo#.", "..#X+X#XX#XXXo#.", "..#XXX#XX#XXXo#.",
          "..#XXXXXXXXXXo#.", "...#XXXXXXXXo#..", "....########...."],
}

_VI = {"helmet": "iron_helmet", "chestplate": "iron_chestplate", "leggings": "iron_leggings", "boots": "iron_boots", "wolf": "wolf_armor"}
REF = {"turtle": ("item", "turtle_helmet"), "armadillo": ("item", "armadillo_scute"), "copper": ("block", "copper_block"), "iron": ("block", "iron_block"),
       "gold": ("block", "gold_block"), "diamond": ("block", "diamond_block"), "netherite": ("block", "netherite_block")}
def icon(kind, base, key=None):
    t = vanilla.tex(_VI[kind], "item")
    if t is not None:
        ref = vanilla.tex(REF[key][1], REF[key][0]) if key in REF else None
        if ref is not None:
            out = vanilla.ramp_map(t, ref)
            if key == "iron": out = vanilla.tint(out, (255, 255, 255), (200, 200, 205))   # iron block is near-white; keep the icon visible
            return out
        return vanilla.retone(t, tuple(int(base[i:i+2], 16) for i in (0, 2, 4)), 1.0)
    return _icon_old(kind, base)

def _icon_old(kind, base):
    rows = TEMPLATES[kind]; im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    col = {"X": shade(base, 1.0), "+": shade(base, 1.3), "o": shade(base, .72), "#": shade(base, .42)}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row[:16]):
            if ch in col: im.putpixel((x, y), col[ch])
    return im

# humanoid sets: id -> (display, base colour, scute item, material numbers, tint (decimal) used on the vanilla leather textures)
HUMANOID = {
    "turtle":    dict(name="Turtle",    base="3f9a47", scute="minecraft:turtle_scute",    dur=25, d=dict(boots=2, leggings=4, chestplate=6, helmet=2), ench=9,  tint=dec("4ca64c"), pieces=("chestplate", "leggings", "boots")),
    "armadillo": dict(name="Armadillo", base="b08a62", scute="minecraft:armadillo_scute", dur=15, d=dict(boots=1, leggings=3, chestplate=4, helmet=1), ench=10, tint=dec("b8906b"), pieces=("helmet", "chestplate", "leggings", "boots")),
}
for _k, (_f, _n) in (("turtle", REF["turtle"]), ("armadillo", REF["armadillo"])):
    _t = vanilla.tex(_n, _f)
    if _t is not None:
        _m = vanilla.median_color(_t)[:3]
        HUMANOID[_k]["tint"] = (min(255, int(_m[0] * 1.45)) << 16) | (min(255, int(_m[1] * 1.45)) << 8) | min(255, int(_m[2] * 1.45))
PATTERNS = {"helmet": ["SSS", "S S"], "chestplate": ["S S", "SSS", "SSS"], "leggings": ["SSS", "S S", "S S"], "boots": ["S S", "S S"]}

# wolf armor tiers: id -> (display, colour, material item, durability mult, body defense, enchantability, toughness, knockback resistance)
WOLF = {
    "copper":    ("Copper",    "c0714f", "minecraft:copper_ingot",    15, 6, 8, 0.0, 0.0),
    "iron":      ("Iron",      "cfcfcf", "minecraft:iron_ingot",      15, 8, 9, 0.0, 0.0),
    "gold":      ("Gold",      "f2d14a", "minecraft:gold_ingot",      7,  7, 25, 0.0, 0.0),
    "diamond":   ("Diamond",   "4be0d0", "minecraft:diamond",         33, 10, 10, 2.0, 0.0),
    "netherite": ("Netherite", "4d474e", "minecraft:netherite_ingot", 37, 12, 15, 3.0, 0.1),
    "turtle":    ("Turtle",    "3f9a47", "minecraft:turtle_scute",    25, 8, 9, 0.0, 0.0),
}
REPAIR = {"turtle": "minecraft:turtle_scute", "armadillo": "minecraft:armadillo_scute", "copper": "minecraft:copper_ingot",
          "iron": "minecraft:iron_ingot", "gold": "minecraft:gold_ingot", "diamond": "minecraft:diamond", "netherite": "minecraft:netherite_ingot"}

os.makedirs(f"{ASSETS}/textures/item", exist_ok=True)
lang, java_mats, java_items, ids = {}, [], [], []

for tag, item in REPAIR.items():
    wj(f"{DATA}/tags/item/repairs_{tag}.json", {"values": [item]})

def item_assets(i, name, base, kind, key=None):
    icon(kind, base, key).save(f"{ASSETS}/textures/item/{i}.png")
    wj(f"{ASSETS}/models/item/{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{i}"}})
    item_def(i, f"{MOD}:item/{i}"); lang[f"item.{MOD}.{i}"] = name; ids.append(i)

# ---- humanoid sets ----
for key, S in HUMANOID.items():
    asset = f"{key}_armor"
    wj(f"{ASSETS}/equipment/{asset}.json", {"layers": {
        "humanoid": [{"texture": "minecraft:leather", "dyeable": {"color_when_undyed": S["tint"]}}, {"texture": "minecraft:leather_overlay"}],
        "humanoid_leggings": [{"texture": "minecraft:leather", "dyeable": {"color_when_undyed": S["tint"]}}, {"texture": "minecraft:leather_overlay"}]}})
    d = S["d"]
    java_mats.append(f'    private static final ArmorMaterial {key.upper()} = mat({S["dur"]}, {d["boots"]}, {d["leggings"]}, {d["chestplate"]}, {d["helmet"]}, 0, {S["ench"]}, 0.0F, 0.0F, "repairs_{key}", "{asset}");')
    for piece in S["pieces"]:
        i = f"{key}_{piece}"
        item_assets(i, f"{S['name']} {piece.capitalize()}", S["base"], piece, key)
        R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "equipment", "key": {"S": S["scute"]}, "pattern": PATTERNS[piece], "result": {"id": N(i), "count": 1}})
        java_items.append(f'        reg("{i}", p -> p.humanoidArmor({key.upper()}, ArmorType.{piece.upper()}));')

# ---- wolf armor tiers ----
for key, (name, base, mat, dur, body, ench, tough, kb) in WOLF.items():
    asset = f"{key}_wolf_armor"; i = f"{key}_wolf_armor"
    wj(f"{ASSETS}/equipment/{asset}.json", {"layers": {"wolf_body": [
        {"texture": "minecraft:armadillo_scute"},
        {"texture": "minecraft:armadillo_scute_overlay", "dyeable": {"color_when_undyed": dec(base)}}]}})
    java_mats.append(f'    private static final ArmorMaterial WOLF_{key.upper()} = mat({dur}, 0, 0, 0, 0, {body}, {ench}, {tough}F, {kb}F, "repairs_{key}", "{asset}");')
    item_assets(i, f"{name} Wolf Armor", base, "wolf", key)
    java_items.append(f'        reg("{i}", p -> p.wolfArmor(WOLF_{key.upper()}));')
    if key == "netherite":
        R(f"{i}_smithing", {"type": "minecraft:smithing_transform", "template": "minecraft:netherite_upgrade_smithing_template",
                            "base": N("diamond_wolf_armor"), "addition": "minecraft:netherite_ingot", "result": {"id": N(i)}})
    else:
        R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "equipment", "key": {"X": mat},
                            "pattern": ["X  ", "XXX", "X X"], "result": {"id": N(i), "count": 1}})
merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedArmor.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_armor.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.function.UnaryOperator;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.neoforged.neoforge.registries.DeferredItem;

public final class GeneratedArmor {{
    public static final List<DeferredItem<Item>> ALL = new ArrayList<>();

    private GeneratedArmor() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    private static ArmorMaterial mat(int durability, int boots, int leggings, int chestplate, int helmet, int body,
                                     int enchantability, float toughness, float knockbackResistance, String repairTag, String asset) {{
        Map<ArmorType, Integer> defense = new EnumMap<>(ArmorType.class);
        defense.put(ArmorType.BOOTS, boots);
        defense.put(ArmorType.LEGGINGS, leggings);
        defense.put(ArmorType.CHESTPLATE, chestplate);
        defense.put(ArmorType.HELMET, helmet);
        defense.put(ArmorType.BODY, body);
        return new ArmorMaterial(durability, defense, enchantability, SoundEvents.ARMOR_EQUIP_GENERIC, toughness, knockbackResistance,
                TagKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(VanillaPlus.MODID, repairTag)),
                ResourceKey.create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(VanillaPlus.MODID, asset)));
    }}

    private static void reg(String id, UnaryOperator<Item.Properties> properties) {{
        ALL.add(ModItems.ITEMS.registerItem(id, p -> new Item(properties.apply(p))));
    }}

{chr(10).join(java_mats)}

    static {{
{chr(10).join(java_items)}
    }}
}}
""")
print("armor items:", len(ids))
