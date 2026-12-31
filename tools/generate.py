#!/usr/bin/env python3
"""Generates all textures, models, blockstates, recipes, loot tables, tags and lang
entries for Vanilla Plus. Run from the project root:  python3 tools/generate.py
Requires Pillow (pip install pillow). Add new wood types / items below and re-run."""
import json, math, os
from PIL import Image

MOD = "vanillaplus"
RES = "src/main/resources"
ASSETS = f"{RES}/assets/{MOD}"
DATA = f"{RES}/data/{MOD}"
MC_DATA = f"{RES}/data/minecraft"

# wood id -> (display name, mid plank tone, planks item id)
WOODS = {
    "oak":      ("Oak",      "af8f55", "minecraft:oak_planks"),
    "spruce":   ("Spruce",   "7d5c35", "minecraft:spruce_planks"),
    "birch":    ("Birch",    "a8975f", "minecraft:birch_planks"),
    "jungle":   ("Jungle",   "a97b57", "minecraft:jungle_planks"),
    "acacia":   ("Acacia",   "a9633a", "minecraft:acacia_planks"),
    "dark_oak": ("Dark Oak", "4f3418", "minecraft:dark_oak_planks"),
    "mangrove": ("Mangrove", "7a3b3b", "minecraft:mangrove_planks"),
    "cherry":   ("Cherry",   "d9a39f", "minecraft:cherry_planks"),
    "pale_oak": ("Pale Oak", "d8cdc0", "minecraft:pale_oak_planks"),
    "bamboo":   ("Bamboo",   "c4b04c", "minecraft:bamboo_planks"),
    "crimson":  ("Crimson",  "7a3b57", "minecraft:crimson_planks"),
    "warped":   ("Warped",   "2f7a74", "minecraft:warped_planks"),
    "poplar":   ("Poplar",   "9c9086", "minecraft:poplar_planks"),
}

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)

def merge_tag(path, values):
    cur = json.load(open(path))["values"] if os.path.exists(path) else []
    wj(path, {"replace": False, "values": sorted(set(cur) | set(values))})
def wj(path, obj): w(path, json.dumps(obj, indent=2) + "\n")

def shade(hexs, k):
    r, g, b = (int(hexs[i:i+2], 16) for i in (0, 2, 4))
    return (min(255, int(r*k)), min(255, int(g*k)), min(255, int(b*k)), 255)

import vanilla
def make_ladder(base):
    wood = {b: w_ for w_, (_, b, _p) in WOODS.items()}.get(base)
    r_ = vanilla.wood_tone(vanilla.tex("ladder"), wood) if wood else None
    if r_ is not None: return r_
    return _make_ladder_old(base)

def _make_ladder_old(base):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rail_dark, rail_mid, rail_light = shade(base, .84), shade(base, 1.0), shade(base, 1.15)
    rung_light, rung_dark, grain = shade(base, 1.28), shade(base, 1.0), shade(base, .92)
    for y in range(16):
        for x0 in (2, 12):
            img.putpixel((x0, y), rail_light if y % 5 else rail_mid)
            img.putpixel((x0+1, y), rail_dark)
    for (x, y) in [(2,3),(3,7),(12,5),(13,11),(2,12),(12,14),(3,0)]:
        img.putpixel((x, y), grain)
    for r in (1, 5, 9, 13):
        for x in range(4, 12):
            img.putpixel((x, r), rung_light)
            img.putpixel((x, r+1), rung_dark)
        img.putpixel((6, r), shade(base, 1.2)); img.putpixel((9, r+1), grain)
    return img

def make_tusk():
    h = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
    outline, dark, mid, light, hi = h("4a4439"), h("857d69"), h("b3ab96"), h("d6cfbb"), h("ece6d4")
    base_d, base_m = h("5b4a3a"), h("77634d")
    t = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    P0, P1, P2 = (3.0, 13.5), (11.0, 12.0), (13.5, 1.5)
    cells = {}
    for i in range(201):
        s = i/200
        x = (1-s)**2*P0[0] + 2*(1-s)*s*P1[0] + s**2*P2[0]
        y = (1-s)**2*P0[1] + 2*(1-s)*s*P1[1] + s**2*P2[1]
        wd = 2.6*(1-s) + 0.5*s
        for yy in range(16):
            for xx in range(16):
                if math.hypot(xx+.5-x, yy+.5-y) <= wd:
                    cells[(xx, yy)] = (s, ((xx+.5-x)+(yy+.5-y))/max(wd, .5))
    for (x, y), (s, side) in cells.items():
        c = hi if (side < -.35 and s > .15) else light if side < .1 else mid if side < .55 else dark
        if side < -.35 and s <= .15: c = light
        if s < .16: c = base_m if side < .3 else base_d
        t.putpixel((x, y), c)
    for (x, y) in list(cells):
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x+dx, y+dy
            if 0 <= nx < 16 and 0 <= ny < 16 and (nx, ny) not in cells:
                t.putpixel((nx, ny), outline)
    for (x, y), (s, side) in cells.items():
        if (.34 < s < .38 and side > -.2) or (.58 < s < .62 and side > -.1):
            t.putpixel((x, y), dark)
    return t

lang = {}
climbable, axe = [], []

for wood, (name, base, planks) in WOODS.items():
    bid = f"{wood}_ladder"
    os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)
    make_ladder(base).save(f"{ASSETS}/textures/block/{bid}.png")

    wj(f"{ASSETS}/blockstates/{bid}.json", {"variants": {
        "facing=north": {"model": f"{MOD}:block/{bid}"},
        "facing=east":  {"model": f"{MOD}:block/{bid}", "y": 90},
        "facing=south": {"model": f"{MOD}:block/{bid}", "y": 180},
        "facing=west":  {"model": f"{MOD}:block/{bid}", "y": 270}}})
    wj(f"{ASSETS}/models/block/{bid}.json", {
        "parent": "minecraft:block/ladder",
        "textures": {"particle": f"{MOD}:block/{bid}", "texture": f"{MOD}:block/{bid}"}})
    wj(f"{ASSETS}/models/item/{bid}.json", {
        "parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/{bid}"}})
    wj(f"{ASSETS}/items/{bid}.json", {"model": {"type": "minecraft:model", "model": f"{MOD}:item/{bid}"}})

    wj(f"{DATA}/loot_table/blocks/{bid}.json", {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "bonus_rolls": 0.0,
                   "condition": {"type": "minecraft:survives_explosion"},
                   "entries": [{"type": "minecraft:item", "name": f"{MOD}:{bid}"}]}]})
    wj(f"{DATA}/recipe/{bid}.json", {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "key": {"S": "minecraft:stick", "P": planks},
        "pattern": ["S S", "SPS", "S S"],
        "result": {"id": f"{MOD}:{bid}", "count": 3}})
    lang[f"block.{MOD}.{bid}"] = f"{name} Ladder"
    climbable.append(f"{MOD}:{bid}"); axe.append(f"{MOD}:{bid}")

# --- Ravager tusk item + drop ---
os.makedirs(f"{ASSETS}/textures/item", exist_ok=True)
make_tusk().save(f"{ASSETS}/textures/item/ravager_tusk.png")
wj(f"{ASSETS}/models/item/ravager_tusk.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/ravager_tusk"}})
wj(f"{ASSETS}/items/ravager_tusk.json", {"model": {"type": "minecraft:model", "model": f"{MOD}:item/ravager_tusk"}})
lang[f"item.{MOD}.ravager_tusk"] = "Ravager Tusk"
wj(f"{MC_DATA}/loot_table/entities/ravager.json", {
    "type": "minecraft:entity",
    "pools": [
        {"rolls": 1, "bonus_rolls": 0.0,
         "entries": [{"type": "minecraft:item", "name": "minecraft:saddle"}]},
        {"rolls": 1, "bonus_rolls": 0.0,
         "entries": [{"type": "minecraft:item", "name": f"{MOD}:ravager_tusk",
                      "modifier": [
                          {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 2}},
                          {"type": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                           "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}]}]}]})

# --- Copper bulb: 4 copper ingots + 1 redstone (replaces the vanilla recipe) ---
wj(f"{MC_DATA}/recipe/copper_bulb.json", {
    "type": "minecraft:crafting_shapeless", "category": "redstone",
    "ingredients": ["minecraft:copper_ingot"]*4 + ["minecraft:redstone"],
    "result": {"id": "minecraft:copper_bulb", "count": 1}})

# --- every wood (oak included) has its own ladder/barrel/jukebox/bookshelf: the vanilla recipes now craft the oak versions ---
_o = lambda n: f"{MOD}:{n}"
for rid, body in {
    "ladder":    {"key": {"S": "minecraft:stick", "P": "minecraft:oak_planks"}, "pattern": ["S S", "SPS", "S S"], "result": {"id": _o("oak_ladder"), "count": 3}},
    "barrel":    {"key": {"P": "minecraft:oak_planks", "S": "minecraft:oak_slab"}, "pattern": ["PSP", "P P", "PSP"], "result": {"id": _o("oak_barrel"), "count": 1}},
    "jukebox":   {"key": {"P": "minecraft:oak_planks", "D": "minecraft:diamond"}, "pattern": ["PPP", "PDP", "PPP"], "result": {"id": _o("oak_jukebox"), "count": 1}},
    "bookshelf": {"key": {"P": "minecraft:oak_planks", "B": "minecraft:book"}, "pattern": ["PPP", "BBB", "PPP"], "result": {"id": _o("oak_bookshelf"), "count": 1}},
}.items():
    wj(f"{MC_DATA}/recipe/{rid}.json", dict({"type": "minecraft:crafting_shaped", "category": "misc"}, **body))

# --- Tags + lang ---
merge_tag(f"{MC_DATA}/tags/block/climbable.json", climbable)
merge_tag(f"{MC_DATA}/tags/block/mineable/axe.json", axe)
lp = f"{ASSETS}/lang/en_us.json"
cur = json.load(open(lp)) if os.path.exists(lp) else {}
cur.update(lang); wj(lp, cur)
print("generated", len(WOODS), "ladders + tusk + copper bulb recipe")
