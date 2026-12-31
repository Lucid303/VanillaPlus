#!/usr/bin/env python3
"""Gold and netherite lanterns and chains (vanilla has iron and copper). Models are hand-built, textures are generated.
Run: python3 tools/gen_lanterns.py"""
from common import *
import vanilla

METALS = {  # id: (display, metal colour, glow colour, nugget item, ingot item, tier tag)
    "gold":      ("Gold",      "eab93a", "ffe07a", "minecraft:gold_nugget",     "minecraft:gold_ingot",      "needs_iron_tool"),
    "netherite": ("Netherite", "4d474e", "ff9a3a", "minecraft:netherite_scrap", "minecraft:netherite_ingot", "needs_diamond_tool"),
}
def hexc(s, a=255): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (a,)
lang, java, tags, tiers = {}, [], [], {"needs_iron_tool": [], "needs_diamond_tool": []}
os.makedirs(f"{ASSETS}/textures/block", exist_ok=True); os.makedirs(f"{ASSETS}/textures/item", exist_ok=True)

def _old_lantern_tex(base, glow, r):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dark, mid, light = shade(base, .6), shade(base, 1.0), shade(base, 1.25)
    g_hi, g_lo = hexc(glow), shade(glow, .78)
    for y in range(7):                      # body window (uv 0,0 .. 6,7)
        for x in range(6):
            edge = x in (0, 5) or y in (0, 6)
            im.putpixel((x, y), dark if edge else (g_hi if (x + y) % 3 else g_lo))
    for y in range(6):                      # body top/bottom (uv 6,0 .. 12,6)
        for x in range(6, 12):
            edge = x in (6, 11) or y in (0, 5)
            im.putpixel((x, y), mid if edge else dark)
    for y in range(7, 9):                   # cap sides (uv 0,7 .. 4,9)
        for x in range(4): im.putpixel((x, y), light if y == 7 else mid)
    for y in range(7, 11):                  # cap top/bottom (uv 4,7 .. 8,11)
        for x in range(4, 8): im.putpixel((x, y), mid if (x in (4, 7) or y in (7, 10)) else light)
    for y in range(7, 16):                  # ring / handle (uv 8,7 .. 10,16)
        for x in range(8, 10): im.putpixel((x, y), light if x == 8 else mid)
    return im


def _metal_retone(t, base, g=1.0):
    out = _metal_retone0(t, base)
    return vanilla.gain(out, g, lambda p: vanilla.lum(p) < 150) if g != 1.0 else out

def _metal_retone0(t, base):
    """Recolour only the grey metal parts of a lantern texture (leave the flame alone)."""
    ref = vanilla.metal_ref(base)
    if ref is not None:
        return vanilla.ramp_map(t, ref, lambda p: (max(p[:3]) - min(p[:3])) < 40)
    mid = vanilla.hexrgb(base)
    metal = [p for p in t.getdata() if p[3] > 0 and (max(p[:3]) - min(p[:3])) < 40]
    if not metal: return t
    med = sorted(vanilla.lum(p) for p in metal)[len(metal) // 2]
    out = t.copy()
    for y in range(16):
        for x in range(16):
            p = t.getpixel((x, y))
            if p[3] > 0 and (max(p[:3]) - min(p[:3])) < 40:
                f = vanilla.lum(p) / max(1.0, med)
                out.putpixel((x, y), (min(255, int(mid[0] * f)), min(255, int(mid[1] * f)), min(255, int(mid[2] * f)), p[3]))
    return out

def lantern_tex(base, glow, r):
    t = vanilla.tex("lantern")
    return _metal_retone(t, base) if t is not None else _old_lantern_tex(base, glow, r)

def _old_lantern_item(base, glow):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dark, mid, light = shade(base, .6), shade(base, 1.0), shade(base, 1.25)
    for (x, y) in ((7, 1), (8, 1), (6, 2), (9, 2), (6, 3), (9, 3)): im.putpixel((x, y), mid)
    for x in range(5, 11): im.putpixel((x, 4), light); im.putpixel((x, 5), mid)
    for y in range(6, 13):
        for x in range(4, 12):
            edge = x in (4, 11)
            im.putpixel((x, y), dark if edge else hexc(glow) if (x + y) % 3 else shade(glow, .78))
    for x in range(4, 12): im.putpixel((x, 13), mid); im.putpixel((x, 14), dark)
    return im


def lantern_item(base, glow):
    t = vanilla.tex("lantern", "item")
    return _metal_retone(t, base, 1.0) if t is not None else _old_lantern_item(base, glow)

def _old_chain_tex(base, r):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dark, mid, light = shade(base, .6), shade(base, 1.0), shade(base, 1.3)
    for col, off in ((0, 0), (3, 2)):
        for y in range(16):
            k = (y + off) % 4
            for dx in range(3):
                if k in (0, 3): c = light if k == 0 else mid
                elif dx in (0, 2): c = mid if dx == 0 else dark
                else: continue
                im.putpixel((col + dx, y), c)
    return im


def chain_tex(base, r):
    t = vanilla.tex("iron_chain")
    return vanilla.metal_tone(t, base, absolute=True) if t is not None else _old_chain_tex(base, r)

def _old_chain_item(base):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dark, mid, light = shade(base, .6), shade(base, 1.0), shade(base, 1.3)
    for y in range(1, 15):
        k = y % 4
        for dx in range(3):
            if k in (0, 3): im.putpixel((6 + dx, y), light if k == 0 else mid)
            elif dx in (0, 2): im.putpixel((6 + dx, y), mid if dx == 0 else dark)
    return im


def chain_item(base):
    t = vanilla.tex("iron_chain", "item")
    return vanilla.metal_tone(t, base, absolute=True) if t is not None else _old_chain_item(base)

def box(frm, to, uv_side, uv_cap):
    face = lambda uv: {"uv": uv, "texture": "#lantern"}
    return {"from": frm, "to": to, "faces": {"north": face(uv_side), "south": face(uv_side), "east": face(uv_side), "west": face(uv_side),
                                             "up": face(uv_cap), "down": face(uv_cap)}}

for metal, (name, base, glow, nugget, ingot, tier) in METALS.items():
    r = rnd(metal + "_lantern")
    L, C = f"{metal}_lantern", f"{metal}_chain"
    lantern_tex(base, glow, r).save(f"{ASSETS}/textures/block/{L}.png")
    lantern_item(base, glow).save(f"{ASSETS}/textures/item/{L}.png")
    chain_tex(base, r).save(f"{ASSETS}/textures/block/{C}.png")
    chain_item(base).save(f"{ASSETS}/textures/item/{C}.png")
    tx = {"particle": f"{MOD}:block/{L}", "lantern": f"{MOD}:block/{L}"}
    wj(f"{ASSETS}/models/block/{L}.json", {"textures": tx, "elements": [
        box([5, 0, 5], [11, 7, 11], [0, 0, 6, 7], [6, 0, 12, 6]),
        box([6, 7, 6], [10, 9, 10], [0, 7, 4, 9], [4, 7, 8, 11]),
        box([7, 9, 7], [9, 11, 9], [8, 7, 10, 9], [8, 7, 10, 9])]})
    wj(f"{ASSETS}/models/block/{L}_hanging.json", {"textures": tx, "elements": [
        box([5, 2, 5], [11, 9, 11], [0, 0, 6, 7], [6, 0, 12, 6]),
        box([6, 9, 6], [10, 11, 10], [0, 7, 4, 9], [4, 7, 8, 11]),
        box([7, 11, 7], [9, 16, 9], [8, 7, 10, 12], [8, 7, 10, 9])]})
    wj(f"{ASSETS}/blockstates/{L}.json", {"variants": {"hanging=false": {"model": f"{MOD}:block/{L}"}, "hanging=true": {"model": f"{MOD}:block/{L}_hanging"}}})
    wj(f"{ASSETS}/models/item/{L}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{L}"}})
    item_def(L, f"{MOD}:item/{L}"); loot_self(L); lang[f"block.{MOD}.{L}"] = f"{name} Lantern"

    ctx = {"particle": f"{MOD}:block/{C}", "all": f"{MOD}:block/{C}"}
    rot = {"angle": 45, "axis": "y", "origin": [8, 8, 8]}
    wj(f"{ASSETS}/models/block/{C}.json", {"textures": ctx, "elements": [
        {"from": [6.5, 0, 8], "to": [9.5, 16, 8], "rotation": rot, "shade": False,
         "faces": {"north": {"uv": [0, 0, 3, 16], "texture": "#all"}, "south": {"uv": [0, 0, 3, 16], "texture": "#all"}}},
        {"from": [8, 0, 6.5], "to": [8, 16, 9.5], "rotation": rot, "shade": False,
         "faces": {"west": {"uv": [3, 0, 6, 16], "texture": "#all"}, "east": {"uv": [3, 0, 6, 16], "texture": "#all"}}}]})
    m = f"{MOD}:block/{C}"
    wj(f"{ASSETS}/blockstates/{C}.json", {"variants": {"axis=y": {"model": m}, "axis=x": {"model": m, "x": 90, "y": 90}, "axis=z": {"model": m, "x": 90}}})
    wj(f"{ASSETS}/models/item/{C}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{C}"}})
    item_def(C, f"{MOD}:item/{C}"); loot_self(C); lang[f"block.{MOD}.{C}"] = f"{name} Chain"
    for i_ in (L, C): tags.append(N(i_)); tiers[tier].append(N(i_))
    R(f"{L}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"N": nugget, "T": "minecraft:torch"},
                        "pattern": ["NNN", "NTN", "NNN"], "result": {"id": N(L), "count": 1}})
    R(f"{C}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"N": nugget, "I": ingot},
                        "pattern": ["N", "I", "N"], "result": {"id": N(C), "count": 1}})
    java.append(f'        add("{L}", LanternBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("lantern")));')
    java.append(f'        add("{C}", ChainBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.firstOf("iron_chain", "chain")));')

merge_tag(f"{MC}/tags/block/mineable/pickaxe.json", tags)
for t, v in tiers.items():
    if v: merge_tag(f"{MC}/tags/block/{t}.json", v)
merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedLanterns.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_lanterns.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.ChainBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedLanterns {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();

    private GeneratedLanterns() {{}}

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
    }}
}}
""")
print("lanterns + chains: gold, netherite")


# ---- vanilla lantern / soul lantern / iron chain: recoloured to match the rest of the iron set ----
_mc = f"{RES}/assets/minecraft/textures"
os.makedirs(f"{_mc}/block", exist_ok=True); os.makedirs(f"{_mc}/item", exist_ok=True)
_metal = lambda p: (max(p[:3]) - min(p[:3])) < 40
for _n, _f, _pred in (("lantern", "block", _metal), ("soul_lantern", "block", _metal), ("lantern", "item", _metal), ("soul_lantern", "item", _metal),
                      ("iron_chain", "block", None), ("iron_chain", "item", None)):
    _t = vanilla.tex(_n, _f)
    if _t is not None: vanilla.iron_tone(_t, _pred).save(f"{_mc}/{_f}/{_n}.png")
