#!/usr/bin/env python3
"""Generates metal families: cut iron/gold/netherite (+slabs, stairs), ladders for iron/copper/gold/netherite,
and doors + trapdoors for gold/netherite. Run AFTER generate.py and gen_stone.py:
    python3 tools/gen_metal.py
Add metals/families in the tables below and re-run."""
import vanilla
import json, os, random, hashlib
from PIL import Image
from common import loot_self as _loot

MOD = "vanillaplus"
RES = "src/main/resources"
ASSETS = f"{RES}/assets/{MOD}"
DATA = f"{RES}/data/{MOD}"
MC = f"{RES}/data/minecraft"
JAVA = "src/main/java/com/vanillaplus/GeneratedMetal.java"

# name, display, base colour, vanilla block / ingot, Java block constant, BlockSetType, tool tier tag, families
METALS = {
    "iron":      dict(n="Iron",      base="c4c4c4", block="minecraft:iron_block",      ingot="minecraft:iron_ingot",      jb="IRON_BLOCK",      st="IRON", tier="needs_stone_tool",   fam=("ladder",)),  # cut iron lives in gen_rust.py (it rusts)
    "copper":    dict(n="Copper",    base="c0704f", block="minecraft:copper_block",    ingot="minecraft:copper_ingot",    jb="COPPER_BLOCK",    st="COPPER", tier=None,               fam=("ladder",)),
    "gold":      dict(n="Gold",      base="eab93a", block="minecraft:gold_block",      ingot="minecraft:gold_ingot",      jb="GOLD_BLOCK",      st="GOLD", tier="needs_iron_tool",    fam=("ladder", "cut", "door", "trapdoor")),
    "netherite": dict(n="Netherite", base="4d474e", block="minecraft:netherite_block", ingot="minecraft:netherite_ingot", jb="NETHERITE_BLOCK", st="IRON", tier="needs_diamond_tool", fam=("ladder", "cut", "door", "trapdoor")),
}

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)
def wj(path, obj): w(path, json.dumps(obj, indent=2) + "\n")
def rnd(seed): return random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))
def shade(hexs, k):
    r, g, b = (int(hexs[i:i+2], 16) for i in (0, 2, 4))
    return (min(255, int(r*k)), min(255, int(g*k)), min(255, int(b*k)), 255)
def pal_of(base): return [shade(base, k) for k in (.62, .8, 1.0, 1.18, 1.38)]  # deep dark mid light hi

# ---------------------------------------------------------------- textures
def _old_ladder(base):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rd, rm, rl = shade(base, .84), shade(base, 1.0), shade(base, 1.15)
    ul, ud, gr = shade(base, 1.28), shade(base, 1.0), shade(base, .92)
    for y in range(16):
        for x0 in (2, 12):
            img.putpixel((x0, y), rl if y % 5 else rm); img.putpixel((x0+1, y), rd)
    for p in [(2, 3), (3, 7), (12, 5), (13, 11), (2, 12), (12, 14), (3, 0)]: img.putpixel(p, gr)
    for r0 in (1, 5, 9, 13):
        for x in range(4, 12):
            img.putpixel((x, r0), ul); img.putpixel((x, r0+1), ud)
    return img


def ladder(base):
    t = vanilla.tex("ladder")
    return vanilla.metal_tone(t, base) if t is not None else _old_ladder(base)

def noise(r, pal, w_=(0, .035, .93, .035, 0)):
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), r.choices(pal, w_)[0])
    return im

def _old_cut_tex(r, pal):
    im = noise(r, pal)
    for y in range(16):
        for x in range(16):
            tx, ty = x % 8, y % 8
            if tx == 7 or ty == 7: im.putpixel((x, y), pal[0])
            elif tx == 0 or ty == 0: im.putpixel((x, y), pal[3])
            elif tx == 6 or ty == 6: im.putpixel((x, y), pal[1])
    return im


def cut_tex(r, pal):
    t = vanilla.tex("cut_copper")
    return vanilla.metal_tone(t, pal[2][:3]) if t is not None else _old_cut_tex(r, pal)

def _old_door_top(r, pal):
    im = noise(r, pal)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, pal[1])
    for (x0, y0) in ((3, 3), (9, 3), (3, 8), (9, 8)):
        for dx in range(4):
            for dy in range(3): im.putpixel((x0+dx, y0+dy), pal[0])
            im.putpixel((x0+dx, y0+3), pal[3])
    return im


def door_top(r, pal):
    t = vanilla.tex("iron_door_top")
    return vanilla.metal_tone(t, pal[2][:3]) if t is not None else _old_door_top(r, pal)

def _old_door_bottom(r, pal):
    im = noise(r, pal)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, pal[1])
    for i in range(3, 13):
        for p in ((i, 3), (i, 12), (3, i), (12, i)): im.putpixel(p, pal[1])
    for p in ((13, 7), (13, 8), (14, 7), (14, 8)): im.putpixel(p, pal[4])
    return im


def door_bottom(r, pal):
    t = vanilla.tex("iron_door_bottom")
    return vanilla.metal_tone(t, pal[2][:3]) if t is not None else _old_door_bottom(r, pal)

def _old_door_item(r, pal):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(1, 15):
        for x in range(4, 12):
            edge = x in (4, 11) or y in (1, 14)
            im.putpixel((x, y), pal[0] if edge else pal[2])
    for (x0, y0) in ((5, 2), (8, 2), (5, 5), (8, 5)):
        for dx in range(2):
            for dy in range(2): im.putpixel((x0+dx, y0+dy), pal[0])
    for y in range(9, 13):
        for x in (5, 6, 7, 8, 9): im.putpixel((x, y), pal[1])
    im.putpixel((9, 8), pal[4]); im.putpixel((9, 9), pal[4])
    return im


def door_item(r, pal):
    t = vanilla.tex("iron_door", "item")
    return vanilla.metal_tone(t, pal[2][:3]) if t is not None else _old_door_item(r, pal)

def _old_trapdoor_tex(r, pal):
    im = noise(r, pal)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, pal[1])
    for i in range(16):
        for k in (5, 10): im.putpixel((i, k), pal[1]); im.putpixel((k, i), pal[1])
    for i in range(1, 15):
        im.putpixel((i, 1), pal[3]); im.putpixel((1, i), pal[3])
    return im


def trapdoor_tex(r, pal):
    t = vanilla.tex("iron_trapdoor")
    return vanilla.metal_tone(t, pal[2][:3]) if t is not None else _old_trapdoor_tex(r, pal)

# ---------------------------------------------------------------- bookkeeping
lang, tags = {}, {"pickaxe": [], "climbable": [], "doors": [], "trapdoors": [], "slabs": [], "stairs": [],
                  "needs_stone_tool": [], "needs_iron_tool": [], "needs_diamond_tool": []}
java_lines = []          # (section, line)
ents = []                # for recipes

def N(i): return f"{MOD}:{i}"
def R(name, obj): wj(f"{DATA}/recipe/{name}.json", obj)
def loot_self(i, extra_cond=None, count_double=False):
    _loot(i, double_slab=count_double, half_lower=bool(extra_cond))

def item_def(i, model): wj(f"{ASSETS}/items/{i}.json", {"model": {"type": "minecraft:model", "model": model}})

def tier(metal, i):
    t = METALS[metal]["tier"]
    if t: tags[t].append(N(i))

def stairs_state(mref):
    base = {"east": 0, "south": 90, "west": 180, "north": 270}; v = {}
    for facing, a in base.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                m = mref + ("" if shape == "straight" else "_inner" if shape.startswith("inner") else "_outer")
                if half == "bottom":
                    y = (a + 270) % 360 if shape.endswith("left") else a; d = {"model": m, "uvlock": True}
                else:
                    y = (a + 90) % 360 if shape.endswith("right") else a; d = {"model": m, "x": 180, "uvlock": True}
                if y: d["y"] = y
                v[f"facing={facing},half={half},shape={shape}"] = d
    return {"variants": v}

# ---------------------------------------------------------------- generate
for metal, M in METALS.items():
    pal = pal_of(M["base"]); r = rnd(metal)
    TEX = f"{ASSETS}/textures"; os.makedirs(f"{TEX}/block", exist_ok=True); os.makedirs(f"{TEX}/item", exist_ok=True)

    if "ladder" in M["fam"]:
        i = f"{metal}_ladder"
        ladder(M["base"]).save(f"{TEX}/block/{i}.png")
        wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {
            "facing=north": {"model": f"{MOD}:block/{i}"}, "facing=east": {"model": f"{MOD}:block/{i}", "y": 90},
            "facing=south": {"model": f"{MOD}:block/{i}", "y": 180}, "facing=west": {"model": f"{MOD}:block/{i}", "y": 270}}})
        wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/ladder", "textures": {"particle": f"{MOD}:block/{i}", "texture": f"{MOD}:block/{i}"}})
        wj(f"{ASSETS}/models/item/{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/{i}"}})
        item_def(i, f"{MOD}:item/{i}")
        loot_self(i); lang[f"block.{MOD}.{i}"] = f"{M['n']} Ladder"
        tags["pickaxe"].append(N(i)); tags["climbable"].append(N(i)); tier(metal, i)
        R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"I": M["ingot"]},
                            "pattern": ["I I", "III", "I I"], "result": {"id": N(i), "count": 3}})
        java_lines.append(("functional", f'        add("{i}", LadderBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.LADDER), true);'))

    if "cut" in M["fam"]:
        c = f"cut_{metal}"
        cut_tex(r, pal).save(f"{TEX}/block/{c}.png")
        wj(f"{ASSETS}/models/block/{c}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{c}"}})
        wj(f"{ASSETS}/blockstates/{c}.json", {"variants": {"": {"model": f"{MOD}:block/{c}"}}})
        item_def(c, f"{MOD}:block/{c}"); loot_self(c); lang[f"block.{MOD}.{c}"] = f"Cut {M['n']}"
        tags["pickaxe"].append(N(c)); tier(metal, c)
        R(f"{c}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": M["block"]},
                            "pattern": ["BB", "BB"], "result": {"id": N(c), "count": 4}})
        R(f"{c}_from_block_stonecutting", {"type": "minecraft:stonecutting", "ingredient": M["block"], "result": {"id": N(c), "count": 4}})
        java_lines.append(("building", f'        DeferredBlock<Block> b_{c} = add("{c}", Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{M["jb"].lower()}")), false);'))
        tx = {"bottom": f"{MOD}:block/{c}", "top": f"{MOD}:block/{c}", "side": f"{MOD}:block/{c}"}
        # slab
        s = f"{c}_slab"
        wj(f"{ASSETS}/models/block/{s}.json", {"parent": "minecraft:block/slab", "textures": tx})
        wj(f"{ASSETS}/models/block/{s}_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
        wj(f"{ASSETS}/blockstates/{s}.json", {"variants": {"type=bottom": {"model": f"{MOD}:block/{s}"},
            "type=top": {"model": f"{MOD}:block/{s}_top"}, "type=double": {"model": f"{MOD}:block/{c}"}}})
        item_def(s, f"{MOD}:block/{s}"); loot_self(s, count_double=True); lang[f"block.{MOD}.{s}"] = f"Cut {M['n']} Slab"
        tags["pickaxe"].append(N(s)); tags["slabs"].append(N(s)); tier(metal, s)
        R(f"{s}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"S": N(c)}, "pattern": ["SSS"], "result": {"id": N(s), "count": 6}})
        R(f"{s}_from_cut_stonecutting", {"type": "minecraft:stonecutting", "ingredient": N(c), "result": {"id": N(s), "count": 2}})
        R(f"{s}_from_block_stonecutting", {"type": "minecraft:stonecutting", "ingredient": M["block"], "result": {"id": N(s), "count": 8}})
        java_lines.append(("building", f'        add("{s}", SlabBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{M["jb"].lower()}")), false);'))
        # stairs
        t = f"{c}_stairs"
        for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
            wj(f"{ASSETS}/models/block/{t}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
        wj(f"{ASSETS}/blockstates/{t}.json", stairs_state(f"{MOD}:block/{t}"))
        item_def(t, f"{MOD}:block/{t}"); loot_self(t); lang[f"block.{MOD}.{t}"] = f"Cut {M['n']} Stairs"
        tags["pickaxe"].append(N(t)); tags["stairs"].append(N(t)); tier(metal, t)
        R(f"{t}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"S": N(c)}, "pattern": ["S  ", "SS ", "SSS"], "result": {"id": N(t), "count": 4}})
        R(f"{t}_from_cut_stonecutting", {"type": "minecraft:stonecutting", "ingredient": N(c), "result": {"id": N(t), "count": 1}})
        R(f"{t}_from_block_stonecutting", {"type": "minecraft:stonecutting", "ingredient": M["block"], "result": {"id": N(t), "count": 4}})
        java_lines.append(("building", f'        add("{t}", p -> new StairBlock(b_{c}.get().defaultBlockState(), p), () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{M["jb"].lower()}")), false);'))

    if "door" in M["fam"]:
        d = f"{metal}_door"
        door_top(r, pal).save(f"{TEX}/block/{d}_top.png"); door_bottom(r, pal).save(f"{TEX}/block/{d}_bottom.png")
        door_item(r, pal).save(f"{TEX}/item/{d}.png")
        tx = {"bottom": f"{MOD}:block/{d}_bottom", "top": f"{MOD}:block/{d}_top"}
        for half in ("bottom", "top"):
            for hinge in ("left", "right"):
                for op in ("", "_open"):
                    wj(f"{ASSETS}/models/block/{d}_{half}_{hinge}{op}.json", {"parent": f"minecraft:block/door_{half}_{hinge}{op}", "textures": tx})
        v = {}
        for facing, a in {"east": 0, "south": 90, "west": 180, "north": 270}.items():
            for half, hn in (("lower", "bottom"), ("upper", "top")):
                for hinge in ("left", "right"):
                    for op in (False, True):
                        key = f"facing={facing},half={half},hinge={hinge},open={'true' if op else 'false'}"
                        m = f"{MOD}:block/{d}_{hn}_{hinge}" + ("_open" if op else "")
                        y = a if not op else ((a + 90) % 360 if hinge == "left" else (a + 270) % 360)
                        e = {"model": m}
                        if y: e["y"] = y
                        v[key] = e
        wj(f"{ASSETS}/blockstates/{d}.json", {"variants": v})
        wj(f"{ASSETS}/models/item/{d}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{d}"}})
        item_def(d, f"{MOD}:item/{d}")
        loot_self(d, extra_cond={"condition": "minecraft:block_state_property", "block": N(d), "properties": {"half": "lower"}})
        lang[f"block.{MOD}.{d}"] = f"{M['n']} Door"
        tags["pickaxe"].append(N(d)); tags["doors"].append(N(d)); tier(metal, d)
        R(f"{d}_crafting", {"type": "minecraft:crafting_shaped", "category": "redstone", "key": {"I": M["ingot"]},
                            "pattern": ["II", "II", "II"], "result": {"id": N(d), "count": 3}})
        java_lines.append(("door", f'        DeferredBlock<Block> b_{d} = addBlockOnly("{d}", p -> new DoorBlock(BlockSetType.{M["st"]}, p), () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("iron_door")));\n'
                                   f'        ALL_FUNCTIONAL.add(ModItems.ITEMS.registerItem("{d}", p -> new DoubleHighBlockItem(b_{d}.get(), p.useBlockDescriptionPrefix())));'))

    if "trapdoor" in M["fam"]:
        t = f"{metal}_trapdoor"
        trapdoor_tex(r, pal).save(f"{TEX}/block/{t}.png")
        tx = {"texture": f"{MOD}:block/{t}"}
        for suf in ("bottom", "top", "open"):
            wj(f"{ASSETS}/models/block/{t}_{suf}.json", {"parent": f"minecraft:block/template_orientable_trapdoor_{suf}", "textures": tx})
        v = {}
        for facing, (yb, yt) in {"north": (0, 180), "south": (180, 0), "east": (90, 270), "west": (270, 90)}.items():
            v[f"facing={facing},half=bottom,open=false"] = {"model": f"{MOD}:block/{t}_bottom"}
            v[f"facing={facing},half=top,open=false"] = {"model": f"{MOD}:block/{t}_top"}
            e = {"model": f"{MOD}:block/{t}_open"}
            if yb: e["y"] = yb
            v[f"facing={facing},half=bottom,open=true"] = e
            e = {"model": f"{MOD}:block/{t}_open", "x": 180}
            if yt: e["y"] = yt
            v[f"facing={facing},half=top,open=true"] = e
        wj(f"{ASSETS}/blockstates/{t}.json", {"variants": v})
        item_def(t, f"{MOD}:block/{t}_bottom"); loot_self(t); lang[f"block.{MOD}.{t}"] = f"{M['n']} Trapdoor"
        tags["pickaxe"].append(N(t)); tags["trapdoors"].append(N(t)); tier(metal, t)
        R(f"{t}_crafting", {"type": "minecraft:crafting_shaped", "category": "redstone", "key": {"I": M["ingot"]},
                            "pattern": ["II", "II"], "result": {"id": N(t), "count": 1}})
        java_lines.append(("functional", f'        add("{t}", p -> new TrapDoorBlock(BlockSetType.{M["st"]}, p), () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("iron_trapdoor")), true);'))

# ---------------------------------------------------------------- tags (merge with what other scripts wrote)
def merge_tag(path, values):
    cur = json.load(open(path))["values"] if os.path.exists(path) else []
    wj(path, {"replace": False, "values": sorted(set(cur) | set(values))})
B = f"{MC}/tags/block"
merge_tag(f"{B}/mineable/pickaxe.json", tags["pickaxe"])
merge_tag(f"{B}/climbable.json", tags["climbable"])
for name in ("doors", "trapdoors", "slabs", "stairs"):
    merge_tag(f"{B}/{name}.json", tags[name])
for name in ("slabs", "stairs"):
    merge_tag(f"{MC}/tags/item/{name}.json", tags[name])
merge_tag(f"{MC}/tags/item/doors.json", tags["doors"]); merge_tag(f"{MC}/tags/item/trapdoors.json", tags["trapdoors"])
for t in ("needs_stone_tool", "needs_iron_tool", "needs_diamond_tool"):
    if tags[t]: merge_tag(f"{B}/{t}.json", tags[t])

lp = f"{ASSETS}/lang/en_us.json"
cur = json.load(open(lp)) if os.path.exists(lp) else {}
cur.update(lang); wj(lp, cur)

# ---------------------------------------------------------------- Java
body = "\n".join(l for _, l in java_lines)
java = f"""package com.vanillaplus;

// GENERATED by tools/gen_metal.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedMetal {{
    public static final List<ItemLike> ALL_BUILDING = new ArrayList<>();
    public static final List<ItemLike> ALL_FUNCTIONAL = new ArrayList<>();

    private GeneratedMetal() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    private static DeferredBlock<Block> add(String id, Function<BlockBehaviour.Properties, Block> factory,
                                            Supplier<BlockBehaviour.Properties> props, boolean functional) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, factory, props);
        ModItems.ITEMS.registerSimpleBlockItem(b);
        (functional ? ALL_FUNCTIONAL : ALL_BUILDING).add(b);
        return b;
    }}

    /** For doors: the block is registered here, the item (a DoubleHighBlockItem) separately. */
    private static DeferredBlock<Block> addBlockOnly(String id, Function<BlockBehaviour.Properties, Block> factory,
                                                     Supplier<BlockBehaviour.Properties> props) {{
        return ModBlocks.BLOCKS.registerBlock(id, factory, props);
    }}

    static {{
{body}
    }}
}}
"""
w(JAVA, java)
print("metal families generated:", len(java_lines), "registrations")
