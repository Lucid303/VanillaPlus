#!/usr/bin/env python3
"""Small data-only extras: anvil repair recipes and a Vanilla Plus advancement tab.  Run: python3 tools/gen_misc.py"""
from common import *

# ---- anvils can be repaired with iron ingots (cheaper than making a new one) ----
R("chipped_anvil_repair", {"type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": ["minecraft:chipped_anvil"] + ["minecraft:iron_ingot"] * 4, "result": {"id": "minecraft:anvil", "count": 1}})
R("damaged_anvil_repair", {"type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": ["minecraft:damaged_anvil"] + ["minecraft:iron_ingot"] * 4, "result": {"id": "minecraft:chipped_anvil", "count": 1}})

# ---- advancements ----
def adv(name, icon, title, desc, parent, items, frame="task"):
    wj(f"{DATA}/advancement/{name}.json", {
        "parent": N(parent),
        "display": {"icon": {"id": icon}, "title": {"text": title}, "description": {"text": desc},
                    "frame": frame, "show_toast": True, "announce_to_chat": True, "hidden": False},
        "criteria": {"obtained": {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": items}]}}}})

wj(f"{DATA}/advancement/root.json", {
    "display": {"icon": {"id": N("marble")}, "title": {"text": "Vanilla Plus"},
                "description": {"text": "A bigger world of blocks and gear."},
                "background": "minecraft:gui/advancements/backgrounds/stone",
                "show_toast": False, "announce_to_chat": False},
    "criteria": {"tick": {"trigger": "minecraft:tick"}}})
adv("marble", N("marble"), "Marble Madness", "Find and mine marble underground", "root", [N("marble")])
adv("limestone", N("limestone"), "Sedimentary, My Dear", "Find and mine limestone underground", "root", [N("limestone")])
adv("ravager_tusk", N("ravager_tusk"), "Tusk Collector", "Defeat a ravager and take its tusk", "root", [N("ravager_tusk")], "goal")
adv("wither_bone", N("wither_bone"), "Brittle Bones", "Get a wither bone from a wither skeleton", "root", [N("wither_bone")], "goal")
adv("framed_glass", N("framed_glass"), "Picture Perfect", "Craft framed glass", "root", [N("framed_glass")])
adv("bookshelf", N("birch_bookshelf"), "Every Wood Has a Story", "Craft a bookshelf from a wood other than oak", "root",
    [N(f"{w}_bookshelf") for w in ("spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak", "bamboo", "crimson", "warped")])
adv("rusted_iron", N("rusted_cut_iron"), "Maintenance Required", "Let cut iron rust all the way through", "root", [N("rusted_cut_iron")], "goal")
adv("dirt_layer", N("dirt_layer"), "Spread Thin", "Get a dirt layer", "root", [N("dirt_layer")])
adv("elytra_chestplate", N("elytra_chestplate"), "Wings of Steel", "Craft an Elytra Chestplate", "root", [N("elytra_chestplate")], "challenge")
print("misc: 2 anvil recipes, 10 advancements")

# ---- Saw Table (the stonecutter, renamed) can also cut wood and glass ----
wj(f"{RES}/assets/minecraft/lang/en_us.json", {"block.minecraft.stonecutter": "Saw Table", "container.stonecutter": "Saw Table"})
WOODS = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak", "bamboo", "crimson", "warped"]
for wd in WOODS:
    for part, cnt in (("slab", 2), ("stairs", 1)):
        R(f"{wd}_{part}_from_planks_sawing", {"type": "minecraft:stonecutting", "ingredient": f"minecraft:{wd}_planks",
                                              "result": {"id": f"minecraft:{wd}_{part}", "count": cnt}})
print("saw table: renamed + 24 sawing recipes")

# ---- creative tab names ----
merge_lang({"itemGroup.vanillaplus.stone": "Vanilla Plus: Stone & Glass",
            "itemGroup.vanillaplus.wood": "Vanilla Plus: Wood & Plants",
            "itemGroup.vanillaplus.metal": "Vanilla Plus: Metal & Gear"})
