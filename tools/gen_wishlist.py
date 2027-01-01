#!/usr/bin/env python3
"""Wishlist batch: suspicious red/soul sand, sweet berry cake, efficiency on swords, explorer maps for more structures."""
from common import *
import vanilla
lang = {}
TEX = f"{ASSETS}/textures"
os.makedirs(f"{TEX}/block", exist_ok=True); os.makedirs(f"{TEX}/item", exist_ok=True)

# ---- suspicious red sand / suspicious soul sand (brushable like suspicious sand) ----
for bid, name, ref in (("suspicious_red_sand", "Suspicious Red Sand", "red_sand"), ("suspicious_soul_sand", "Suspicious Soul Sand", "soul_sand")):
    states = {}
    for n in range(4):
        t, r = vanilla.tex(f"suspicious_sand_{n}"), vanilla.tex(ref)
        im = vanilla.retone(t, vanilla.median_color(r), 1.0) if t is not None and r is not None else Image.new("RGBA", (16, 16), (170, 110, 60, 255))
        im.save(f"{TEX}/block/{bid}_{n}.png")
        wj(f"{ASSETS}/models/block/{bid}_{n}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{bid}_{n}"}})
        states[f"dusted={n}"] = {"model": f"{MOD}:block/{bid}_{n}"}
    wj(f"{ASSETS}/blockstates/{bid}.json", {"variants": states})
    item_def(bid, f"{MOD}:block/{bid}_0"); lang[f"block.{MOD}.{bid}"] = name
    wj(f"{DATA}/loot_table/blocks/{bid}.json", {"type": "minecraft:block", "random_sequence": f"{MOD}:blocks/{bid}"})

# ---- sweet berry cake ----
BERRY = (170, 50, 85)
variants = {}
for part in ("top", "side", "bottom", "inner"):
    t = vanilla.tex(f"cake_{part}")
    im = vanilla.tint(t, vanilla.median_color(t), tuple(int((a + b) / 2) for a, b in zip(vanilla.median_color(t)[:3], BERRY))) if t is not None and part in ("top", "inner", "side") else (t if t is not None else Image.new("RGBA", (16, 16), (200, 170, 190, 255)))
    im.save(f"{TEX}/block/sweet_berry_cake_{part}.png")
tx = {"particle": f"{MOD}:block/sweet_berry_cake_side", "bottom": f"{MOD}:block/sweet_berry_cake_bottom",
      "top": f"{MOD}:block/sweet_berry_cake_top", "side": f"{MOD}:block/sweet_berry_cake_side"}
for b in range(7):
    parent = "minecraft:block/cake" if b == 0 else f"minecraft:block/cake_slice{b}"
    t = dict(tx)
    if b: t["inside"] = f"{MOD}:block/sweet_berry_cake_inner"
    wj(f"{ASSETS}/models/block/sweet_berry_cake_{b}.json", {"parent": parent, "textures": t})
    variants[f"bites={b}"] = {"model": f"{MOD}:block/sweet_berry_cake_{b}"}
wj(f"{ASSETS}/blockstates/sweet_berry_cake.json", {"variants": variants})
ic = vanilla.tex("cake", "item")
(vanilla.tint(ic, vanilla.median_color(ic), (200, 120, 140)) if ic is not None else Image.new("RGBA", (16, 16), (200, 120, 140, 255))).save(f"{TEX}/item/sweet_berry_cake.png")
wj(f"{ASSETS}/models/item/sweet_berry_cake.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/sweet_berry_cake"}})
item_def("sweet_berry_cake", f"{MOD}:item/sweet_berry_cake"); lang[f"block.{MOD}.sweet_berry_cake"] = "Sweet Berry Cake"
wj(f"{DATA}/loot_table/blocks/sweet_berry_cake.json", {"type": "minecraft:block", "pools": []})
R("sweet_berry_cake_crafting", {"type": "minecraft:crafting_shaped", "category": "misc",
    "key": {"M": "minecraft:milk_bucket", "B": "minecraft:sweet_berries", "E": "minecraft:egg", "W": "minecraft:wheat"},
    "pattern": ["MMM", "BEB", "WWW"], "result": {"id": N("sweet_berry_cake")}})

# ---- efficiency also goes on swords (faster cobwebs) ----
merge_tag(f"{DATA}/tags/item/efficiency_items.json", ["#minecraft:enchantable/mining", "#minecraft:swords"])
wj(f"{MC}/enchantment/efficiency.json", {
    "anvil_cost": 1, "description": {"translate": "enchantment.minecraft.efficiency"},
    "effects": {"minecraft:attributes": [{"amount": {"type": "minecraft:levels_squared", "added": 1.0},
        "attribute": "minecraft:mining_efficiency", "id": "minecraft:enchantment.efficiency", "operation": "add_value"}]},
    "max_cost": {"base": 51, "per_level_above_first": 10}, "max_level": 5,
    "min_cost": {"base": 1, "per_level_above_first": 10}, "slots": ["mainhand"],
    "supported_items": f"#{MOD}:efficiency_items", "weight": 10})

# ---- cartographers sell explorer maps for the structures vanilla has no map for ----
MAPS = {"igloo": ("Igloo", "minecraft:igloo", 10), "shipwreck": ("Shipwreck", "minecraft:shipwreck,minecraft:shipwreck_beached", 10), "pillager_outpost": ("Pillager Outpost", "minecraft:pillager_outpost", 12),
        "ocean_ruin_cold": ("Cold Ocean Ruin", "minecraft:ocean_ruin_cold", 10), "ruined_portal": ("Ruined Portal", "minecraft:ruined_portal,minecraft:ruined_portal_desert,minecraft:ruined_portal_jungle,minecraft:ruined_portal_mountain,minecraft:ruined_portal_nether,minecraft:ruined_portal_ocean,minecraft:ruined_portal_swamp", 10),
        "stronghold": ("Stronghold", "minecraft:stronghold", 14), "trail_ruins": ("Trail Ruins", "minecraft:trail_ruins", 12),
        "bastion_remnant": ("Bastion Remnant", "minecraft:bastion_remnant", 16), "fortress": ("Nether Fortress", "minecraft:fortress", 16),
        "end_city": ("End City", "minecraft:end_city", 20), "nether_fossil": ("Nether Fossil", "minecraft:nether_fossil", 14)}
refs = []
for sid, (title, struct, cost) in MAPS.items():
    values = struct.split(",")
    wj(f"{DATA}/tags/worldgen/structure/on_{sid}_maps.json", {"values": values})
    wj(f"{DATA}/villager_trade/cartographer_{sid}_map.json", {
        "additional_wants": {"id": "minecraft:compass"},
        "given_item_modifier": [
            {"type": "minecraft:exploration_map", "decoration": "minecraft:target_x", "destination": f"#{MOD}:on_{sid}_maps", "search_radius": 100},
            {"type": "minecraft:set_name", "name": {"text": f"{title} Map"}, "target": "item_name"},
            {"type": "minecraft:filtered", "item_filter": {"predicates": {"minecraft:map_id": {}}}, "on_fail": {"type": "minecraft:discard"}}],
        "gives": {"id": "minecraft:filled_map"}, "max_uses": 12, "reputation_discount": 0.2,
        "wants": {"count": cost, "id": "minecraft:emerald"}, "xp": 10})
    refs.append(N(f"cartographer_{sid}_map"))
merge_tag(f"{MC}/tags/villager_trade/cartographer/level_3.json", refs)

merge_lang(lang)
print("wishlist batch: 2 suspicious sands, berry cake, efficiency on swords,", len(MAPS), "explorer maps")
