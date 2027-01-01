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
    [N(f"{w}_bookshelf") for w in ("spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak", "bamboo", "crimson", "warped", "poplar")])
adv("rusted_iron", N("rusted_cut_iron"), "Maintenance Required", "Let cut iron rust all the way through", "root", [N("rusted_cut_iron")], "goal")
adv("dirt_layer", N("dirt_layer"), "Spread Thin", "Get a dirt layer", "root", [N("dirt_layer")])
adv("elytra_chestplate", N("netherite_elytra_chestplate"), "Wings of Steel", "Craft an Elytra Chestplate", "root", [N(f"{t}_elytra_chestplate") for t in ("leather", "chainmail", "copper", "iron", "gold", "diamond", "netherite")], "challenge")
adv("multitool", N("diamond_multitool"), "Swiss Army Pickaxe", "Craft a Multitool", "root", [N(t + "_multitool") for t in ("wooden","stone","copper","iron","gold","diamond","netherite")])
adv("pet_bed", N("white_pet_bed"), "Sweet Dreams", "Craft a pet bed", "root", [N("white_pet_bed")])
adv("charred_log", N("charred_log"), "Fire Cured", "Cook a log into a charred log on a campfire", "root", [N("charred_log")])
adv("bark", N("bark"), "Barking Up the Right Tree", "Strip a log to get bark", "root", [N("bark")])
adv("dead_leaves", N("dead_oak_leaves"), "Autumn Years", "Get dead leaves", "root", [N("dead_oak_leaves")])
adv("diamond_wolf_armor", N("diamond_wolf_armor"), "Best Defense", "Craft diamond wolf armor", "root", [N("diamond_wolf_armor")], "goal")
print("misc: 2 anvil recipes, 16 advancements")

# ---- Saw Table (the stonecutter, renamed) can also cut wood and glass ----
wj(f"{RES}/assets/minecraft/lang/en_us.json", {"block.minecraft.stonecutter": "Saw Table", "container.stonecutter": "Saw Table", "block.minecraft.lantern": "Iron Lantern", "block.minecraft.soul_lantern": "Iron Soul Lantern", "block.minecraft.hopper": "Iron Hopper", "block.minecraft.chain": "Iron Chain"})
WOODS = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak", "bamboo", "crimson", "warped", "poplar"]
for wd in WOODS:
    for part, cnt in (("slab", 2), ("stairs", 1)):
        R(f"{wd}_{part}_from_planks_sawing", {"type": "minecraft:stonecutting", "ingredient": f"minecraft:{wd}_planks",
                                              "result": {"id": f"minecraft:{wd}_{part}", "count": cnt}})
print("saw table: renamed + 26 sawing recipes")

# ---- creative tab names ----
merge_lang({"itemGroup.vanillaplus.stone": "Vanilla Plus: Stone & Glass",
            "itemGroup.vanillaplus.wood": "Vanilla Plus: Wood & Plants",
            "itemGroup.vanillaplus.metal": "Vanilla Plus: Metal & Gear"})

# ---- Saw Table: logs into planks ----
for wd, log in (("oak", "oak_log"), ("spruce", "spruce_log"), ("birch", "birch_log"), ("jungle", "jungle_log"), ("acacia", "acacia_log"),
                ("dark_oak", "dark_oak_log"), ("mangrove", "mangrove_log"), ("cherry", "cherry_log"), ("pale_oak", "pale_oak_log"),
                ("bamboo", "bamboo_block"), ("crimson", "crimson_stem"), ("warped", "warped_stem"), ("poplar", "poplar_log")):
    for src in (log, "stripped_" + log):
        R(f"{wd}_planks_from_{src}_sawing", {"type": "minecraft:stonecutting", "ingredient": f"minecraft:{src}",
                                             "result": {"id": f"minecraft:{wd}_planks", "count": 6}})
print("saw table: logs to planks")
