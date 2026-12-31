#!/usr/bin/env python3
"""Smithing templates cost 1 diamond to duplicate: the vanilla recipe flipped (a ring of 7 base blocks around 1 diamond)."""
from common import *

BASES = {
    "bolt_armor_trim": "minecraft:copper_block", "coast_armor_trim": "minecraft:cobblestone", "dune_armor_trim": "minecraft:sandstone",
    "eye_armor_trim": "minecraft:end_stone", "flow_armor_trim": "minecraft:breeze_rod", "host_armor_trim": "minecraft:terracotta",
    "netherite_upgrade": "minecraft:netherrack", "raiser_armor_trim": "minecraft:terracotta", "rib_armor_trim": "minecraft:netherrack",
    "sentry_armor_trim": "minecraft:cobblestone", "shaper_armor_trim": "minecraft:terracotta", "silence_armor_trim": "minecraft:cobbled_deepslate",
    "snout_armor_trim": "minecraft:blackstone", "spire_armor_trim": "minecraft:purpur_block", "tide_armor_trim": "minecraft:prismarine",
    "vex_armor_trim": "minecraft:cobblestone", "ward_armor_trim": "minecraft:cobbled_deepslate", "wayfinder_armor_trim": "minecraft:terracotta",
    "wild_armor_trim": "minecraft:mossy_cobblestone",
}
for name, base in BASES.items():
    tid = f"minecraft:{name}_smithing_template"
    R(f"{name}_template_cheap_copy", {"type": "minecraft:crafting_shaped", "category": "misc",
        "key": {"#": base, "D": "minecraft:diamond", "S": tid}, "pattern": ["#S#", "#D#", "###"], "result": {"id": tid, "count": 2}})
print("trims: cheap duplication recipes:", len(BASES))
