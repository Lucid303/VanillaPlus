#!/usr/bin/env python3
"""Dead leaf blocks for every tree (made by smoking leaves) and hay carpet.   Run: python3 tools/gen_plants.py"""
from common import *
import vanilla

LEAVES = {  # id: (display, dead colour)
    "oak": ("Oak", "6b5a2e"), "spruce": ("Spruce", "4b3b28"), "birch": ("Birch", "a08a4a"), "jungle": ("Jungle", "5e4a2a"),
    "acacia": ("Acacia", "7a5a2a"), "dark_oak": ("Dark Oak", "3f2f1c"), "mangrove": ("Mangrove", "5a3a24"),
    "cherry": ("Cherry", "8f6b57"), "pale_oak": ("Pale Oak", "8a7a68"), "azalea": ("Azalea", "5a4a2e"),
    "flowering_azalea": ("Flowering Azalea", "5a4a2e"), "poplar": ("Poplar", "7a5a30"),
}
TPL = {"flowering_azalea": "azalea_leaves", "poplar": "yellow_poplar_leaves"}   # flower-free templates
VBLOCK = {"poplar": "yellow_poplar_leaves"}
SMOKE = {"poplar": ["minecraft:yellow_poplar_leaves", "minecraft:orange_poplar_leaves", "minecraft:red_poplar_leaves"]}
lang, java = {}, []
os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)

def _noise(r, g):
    grid = [[r.random() for _ in range(g)] for _ in range(g)]
    out = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            fx, fy = x * g / 16.0, y * g / 16.0; x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
            tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            a, b_ = grid[y0 % g][x0 % g], grid[y0 % g][(x0 + 1) % g]
            c, d = grid[(y0 + 1) % g][x0 % g], grid[(y0 + 1) % g][(x0 + 1) % g]
            out[y][x] = (a * (1 - tx) + b_ * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
    return out

def dead_leaves(base, r):
    """Clumpy leaf texture like vanilla leaves: light and dark clusters with small see-through gaps."""
    n1, n2 = _noise(r, 4), _noise(r, 8)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = .55 * n1[y][x] + .45 * n2[y][x] + r.uniform(-.12, .12)
            if v > .8 and r.random() < .75: im.putpixel((x, y), (0, 0, 0, 0)); continue
            k = .62 if v < .3 else .8 if v < .45 else 1.0 if v < .62 else 1.18
            im.putpixel((x, y), shade(base, k))
    return im

def _brown_ramp(col):
    b = tuple(int(col[i:i+2], 16) for i in (0, 2, 4)); hi = (196, 160, 104)
    steps = []
    for k in range(12):
        f = k / 11.0
        if f < .5: c = tuple(int(v * (.38 + .62 * f / .5)) for v in b)
        else: c = tuple(int(v + (h_ - v) * ((f - .5) / .5) * .55) for v, h_ in zip(b, hi))
        steps.append(c)
    return vanilla.ramp_image(steps)

def _dead(col, r, tree="oak"):
    t = vanilla.tex(TPL.get(tree, f"{tree}_leaves"))
    if t is None: return dead_leaves(col, r)
    out = vanilla.ramp_map(t, _brown_ramp(col))
    dark = tuple(int(c * .55) for c in tuple(int(col[i:i+2], 16) for i in (0, 2, 4))) + (255,)
    for y in range(16):          # no see-through holes: the gaps become deep brown shadow
        for x in range(16):
            if out.getpixel((x, y))[3] < 255: out.putpixel((x, y), dark)
    return out

for tree, (name, col) in LEAVES.items():
    i = f"dead_{tree}_leaves"
    _dead(col, rnd(i), tree).save(f"{ASSETS}/textures/block/{i}.png")
    wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{i}"}})
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": f"{MOD}:block/{i}"}}})
    item_def(i, f"{MOD}:block/{i}"); loot_self(i); lang[f"block.{MOD}.{i}"] = f"Dead {name} Leaves"
    R(f"{i}_smoking", {"type": "minecraft:smoking", "category": "misc", "ingredient": SMOKE.get(tree, f"minecraft:{tree}_leaves"),
                        "result": {"id": N(i)}, "experience": 0.1, "cookingtime": 100})
    _vb = VBLOCK.get(tree, f"{tree}_leaves")
    java.append(f'        add("{i}", Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{_vb}")));')

# hay carpet (vanilla hay texture, vanilla carpet model)
wj(f"{ASSETS}/models/block/hay_carpet.json", {"parent": "minecraft:block/carpet", "textures": {"wool": "minecraft:block/hay_block_side"}})
wj(f"{ASSETS}/blockstates/hay_carpet.json", {"variants": {"": {"model": f"{MOD}:block/hay_carpet"}}})
item_def("hay_carpet", f"{MOD}:block/hay_carpet"); loot_self("hay_carpet"); lang[f"block.{MOD}.hay_carpet"] = "Hay Carpet"
R("hay_carpet_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"H": "minecraft:hay_block"},
                          "pattern": ["HH"], "result": {"id": N("hay_carpet"), "count": 3}})
java.append('        add("hay_carpet", CarpetBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("white_carpet")));')

# ---- lichen: like glow lichen but light green and with no light ----
r = rnd("lichen"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for _ in range(7):
    cx, cy = r.randint(1, 14), r.randint(1, 14)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx*dx + dy*dy <= 4 and r.random() < .85 and 0 <= cx+dx < 16 and 0 <= cy+dy < 16:
                im.putpixel((cx+dx, cy+dy), shade("8fc46a", r.choice((.75, .9, 1.0, 1.1))))
_t = vanilla.tex("glow_lichen")
if _t is not None: im = vanilla.retone(_t, (143, 196, 106), 1.0)
im.save(f"{ASSETS}/textures/block/lichen.png")
wj(f"{ASSETS}/models/block/lichen_face.json", {"textures": {"t": f"{MOD}:block/lichen"}, "elements": [{
    "from": [0, 0, 15.9], "to": [16, 16, 15.9], "faces": {
        "south": {"uv": [0, 0, 16, 16], "texture": "#t"}, "north": {"uv": [0, 0, 16, 16], "texture": "#t"}}}]})
rot = {"south": {}, "west": {"y": 90}, "north": {"y": 180}, "east": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
wj(f"{ASSETS}/blockstates/lichen.json", {"multipart": [
    {"when": {f: "true"}, "apply": dict({"model": f"{MOD}:block/lichen_face"}, **a)} for f, a in rot.items()]})
wj(f"{ASSETS}/models/item/lichen.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/lichen"}})
item_def("lichen", f"{MOD}:item/lichen"); loot_self("lichen"); lang[f"block.{MOD}.lichen"] = "Lichen"
R("lichen_crafting", {"type": "minecraft:crafting_shapeless", "category": "misc",
                      "ingredients": ["minecraft:glow_lichen", "minecraft:green_dye"], "result": {"id": N("lichen"), "count": 2}})
java.append('        add("lichen", GlowLichenBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("glow_lichen")).lightLevel(state -> 0));')

# ---- flowering lily pad ----
r = rnd("flowering_lily_pad"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for y in range(16):
    for x in range(16):
        d = (x - 7.5) ** 2 + (y - 7.5) ** 2
        if d <= 56 and not (x >= 8 and 6 <= y <= 8 and d > 12): im.putpixel((x, y), shade("4a8a30", r.choice((.8, 1.0, 1.0, 1.15))))
for p_ in ((7, 7), (8, 7), (7, 8), (8, 8), (6, 7), (9, 8)): im.putpixel(p_, (245, 150, 190, 255))
im.putpixel((7, 7), (255, 235, 120, 255))
_t = vanilla.tex("lily_pad")
if _t is not None:
    im = vanilla.retone(_t, (74, 138, 48), 1.0)
    for p_ in ((7, 7), (8, 7), (7, 8), (8, 8), (6, 7), (9, 8)): im.putpixel(p_, (245, 150, 190, 255))
    im.putpixel((7, 7), (255, 235, 120, 255))
im.save(f"{ASSETS}/textures/block/flowering_lily_pad.png")
wj(f"{ASSETS}/models/block/flowering_lily_pad.json", {"textures": {"t": f"{MOD}:block/flowering_lily_pad", "particle": f"{MOD}:block/flowering_lily_pad"},
    "elements": [{"from": [0, 0.25, 0], "to": [16, 0.25, 16], "faces": {
        "up": {"uv": [0, 0, 16, 16], "texture": "#t", "tintindex": -1}, "down": {"uv": [0, 0, 16, 16], "texture": "#t"}}}]})
wj(f"{ASSETS}/blockstates/flowering_lily_pad.json", {"variants": {"": {"model": f"{MOD}:block/flowering_lily_pad"}}})
wj(f"{ASSETS}/models/item/flowering_lily_pad.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/flowering_lily_pad"}})
item_def("flowering_lily_pad", f"{MOD}:item/flowering_lily_pad"); loot_self("flowering_lily_pad"); lang[f"block.{MOD}.flowering_lily_pad"] = "Flowering Lily Pad"
R("flowering_lily_pad_crafting", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                  "ingredients": ["minecraft:lily_pad", "#minecraft:small_flowers"], "result": {"id": N("flowering_lily_pad")}})
LILY = '        DeferredBlock<Block> lily = ModBlocks.BLOCKS.registerBlock("flowering_lily_pad", LilyPadBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("lily_pad")));\n        ModItems.ITEMS.registerItem("flowering_lily_pad", p -> new PlaceOnWaterBlockItem(lily.get(), p));\n        ALL.add(lily);'

# ---- prickly pear: cacti sometimes drop it when broken ----
r = rnd("prickly_pear"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for y in range(16):
    for x in range(16):
        if ((x - 7.5) / 4.2) ** 2 + ((y - 8.5) / 5.8) ** 2 <= 1: im.putpixel((x, y), shade("c2356b", r.choice((.8, 1.0, 1.0, 1.2))))
for p_ in ((6, 6), (9, 8), (7, 11), (10, 5), (5, 9)): im.putpixel(p_, (240, 220, 140, 255))
for p_ in ((7, 3), (8, 3), (8, 2)): im.putpixel(p_, (60, 140, 50, 255))
im.save(f"{ASSETS}/textures/item/prickly_pear.png") if os.path.isdir(f"{ASSETS}/textures/item") else (os.makedirs(f"{ASSETS}/textures/item"), im.save(f"{ASSETS}/textures/item/prickly_pear.png"))
wj(f"{ASSETS}/models/item/prickly_pear.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/prickly_pear"}})
item_def("prickly_pear", f"{MOD}:item/prickly_pear"); lang[f"item.{MOD}.prickly_pear"] = "Prickly Pear"
wj(f"{MC}/loot_table/blocks/cactus.json", {"type": "minecraft:block", "pools": [
    {"rolls": 1, "bonus_rolls": 0.0, "condition": {"type": "minecraft:survives_explosion"}, "entries": [{"type": "minecraft:item", "name": "minecraft:cactus"}]},
    {"rolls": 1, "bonus_rolls": 0.0, "condition": {"type": "minecraft:random_chance", "chance": 0.3}, "entries": [{"type": "minecraft:item", "name": N("prickly_pear")}]}]})

# ---- quicksand / red quicksand ----
for qid, qname, base, sandid in (("quicksand", "Quicksand", "c8b878", "sand"), ("red_quicksand", "Red Quicksand", "b0612f", "red_sand"), ("deep_mud", "Deep Mud", "4a3a2a", "mud")):
    r = rnd(qid); im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), shade(base, r.choice((.62, .7, .78, .78, .86))))
    for _ in range(10):
        x, y = r.randint(0, 14), r.randint(0, 14); im.putpixel((x, y), shade(base, .5)); im.putpixel((x+1, y), shade(base, .55))
    _t = vanilla.tex(sandid)
    if _t is not None: im = vanilla.retone(_t, (46, 44, 49) if qid == "deep_mud" else tuple(int(c * .86) for c in tuple(int(base[i:i+2], 16) for i in (0, 2, 4))), 1.0)
    im.save(f"{ASSETS}/textures/block/{qid}.png")
    wj(f"{ASSETS}/models/block/{qid}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{qid}"}})
    wj(f"{ASSETS}/blockstates/{qid}.json", {"variants": {"": {"model": f"{MOD}:block/{qid}"}}})
    item_def(qid, f"{MOD}:block/{qid}"); loot_self(qid); lang[f"block.{MOD}.{qid}"] = qname
    R(f"{qid}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"S": f"minecraft:{sandid}", "W": "minecraft:water_bucket"},
                          "pattern": ["SSS", "SWS", "SSS"], "result": {"id": N(qid), "count": 8}})
    java.append(f'        add("{qid}", QuicksandBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{sandid}")).noOcclusion().speedFactor(0.5F));')

# ---- copper bulb, second recipe: 1 copper block + 4 redstone ----
R("copper_bulb_from_block", {"type": "minecraft:crafting_shapeless", "category": "redstone",
    "ingredients": ["minecraft:copper_block"] + ["minecraft:redstone"] * 4, "result": {"id": "minecraft:copper_bulb", "count": 4}})

# ---- sweet berry pie ----
PIES = {  # id: (name, filling colour, fruit ingredients)
    "sweet_berry_pie":  ("Sweet Berry Pie",  (150, 44, 78),   ["minecraft:sweet_berries"] * 3),
    "apple_pie":        ("Apple Pie",        (205, 150, 72),  ["minecraft:apple"] * 3),
    "prickly_pear_pie": ("Prickly Pear Pie", (190, 55, 120),  [N("prickly_pear")] * 3),
    "glow_berry_pie":   ("Glow Berry Pie",   (220, 150, 45),  ["minecraft:glow_berries"] * 3),
    "melon_pie":        ("Melon Pie",        (212, 86, 86),   ["minecraft:melon_slice"] * 3),
    "chorus_fruit_pie": ("Chorus Fruit Pie", (140, 100, 165), ["minecraft:chorus_fruit"] * 2),
}
for pid, (pname, fill, fruit) in PIES.items():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    _t = vanilla.tex("pumpkin_pie", "item")
    if _t is not None: im = vanilla.tint(_t, vanilla.median_color(_t), fill)
    im.save(f"{ASSETS}/textures/item/{pid}.png")
    wj(f"{ASSETS}/models/item/{pid}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{pid}"}})
    item_def(pid, f"{MOD}:item/{pid}"); lang[f"item.{MOD}.{pid}"] = pname
    R(f"{pid}_crafting", {"type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": fruit + ["minecraft:sugar", "minecraft:egg"], "result": {"id": N(pid)}})

# ---- cattail ----
r = rnd("cattail"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for x in (4, 8, 12):
    top = r.randint(1, 4)
    for y in range(top + 4, 16): im.putpixel((x, y), shade("5f9a3c", r.choice((.8, 1, 1.1))))
    for y in range(top, top + 4):
        for dx in (0, 1):
            im.putpixel((x - dx, y), shade("6b4423", r.choice((.8, 1, 1.15))))
    im.putpixel((x, top - 1 if top > 0 else 0), shade("a88a52", 1))
im.save(f"{ASSETS}/textures/block/cattail.png")
wj(f"{ASSETS}/models/block/cattail.json", {"parent": "minecraft:block/cross", "textures": {"cross": f"{MOD}:block/cattail"}})
wj(f"{ASSETS}/blockstates/cattail.json", {"variants": {"": {"model": f"{MOD}:block/cattail"}}})
wj(f"{ASSETS}/models/item/cattail.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/cattail"}})
item_def("cattail", f"{MOD}:item/cattail"); loot_self("cattail"); lang[f"block.{MOD}.cattail"] = "Cattail"
R("cattail_crafting", {"type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": ["minecraft:sugar_cane", "minecraft:bone_meal"], "result": {"id": N("cattail"), "count": 2}})
java.append('        add("cattail", BushBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("short_grass")).noCollision().instabreak());')

# ---- wet packed mud ----
r = rnd("wet_packed_mud"); im = Image.new("RGBA", (16, 16))
for y in range(16):
    for x in range(16): im.putpixel((x, y), shade("6b4a31", r.choice((.82, .92, 1.0, 1.0, 1.1))))
for y in (0, 5, 10, 15):
    for x in range(16): im.putpixel((x, y), shade("6b4a31", .65))
_t = vanilla.tex("packed_mud")
if _t is not None: im = vanilla.retone(_t, (92, 63, 44), 1.0)
im.save(f"{ASSETS}/textures/block/wet_packed_mud.png")
wj(f"{ASSETS}/models/block/wet_packed_mud.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/wet_packed_mud"}})
wj(f"{ASSETS}/blockstates/wet_packed_mud.json", {"variants": {"": {"model": f"{MOD}:block/wet_packed_mud"}}})
item_def("wet_packed_mud", f"{MOD}:block/wet_packed_mud"); loot_self("wet_packed_mud"); lang[f"block.{MOD}.wet_packed_mud"] = "Wet Packed Mud"
R("wet_packed_mud_crafting", {"type": "minecraft:crafting_shapeless", "category": "building",
    "ingredients": ["minecraft:packed_mud", "minecraft:water_bucket"], "result": {"id": N("wet_packed_mud")}})
java.append('        add("wet_packed_mud", Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("packed_mud")));')

merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedPlants.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_plants.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.item.PlaceOnWaterBlockItem;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.GlowLichenBlock;
import net.minecraft.world.level.block.LilyPadBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedPlants {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();

    private GeneratedPlants() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    private static DeferredBlock<Block> add(String id, Function<BlockBehaviour.Properties, Block> factory,
                                            Supplier<BlockBehaviour.Properties> props) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, factory, props);
        ModItems.ITEMS.registerSimpleBlockItem(b);
        ALL.add(b);
        return b;
    }}

    static {{
{chr(10).join(java)}
{LILY}
    }}
}}
""")
print("plants: 11 dead leaves + hay carpet")
