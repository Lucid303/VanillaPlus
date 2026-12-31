#!/usr/bin/env python3
"""Glass family: framed, cut, vertically cut and horizontally cut glass, plus vertical and horizontal glass trapdoors,
for clear, tinted and all 16 stained glass types. Textures are generated; 26.x picks the render layer from the
texture's transparency automatically.   Run:  python3 tools/gen_glass.py   (after the other generators)"""
from common import *
import vanilla

COLORS = {"white": "ffffff", "orange": "d87f33", "magenta": "b24cd8", "light_blue": "6699d8", "yellow": "e5e533",
          "lime": "7fcc19", "pink": "f27fa5", "gray": "4c4c4c", "light_gray": "999999", "cyan": "4c7f99",
          "purple": "7f3fb2", "blue": "334cb2", "brown": "664c33", "green": "667f33", "red": "993333", "black": "191919"}

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def mix(c, k): return tuple(min(255, int(v * k)) for v in c)

# type id -> (display, vanilla item, interior RGBA, edge RGBA, frame RGBA, highlight RGBA)
TYPES = {"glass": ("Glass", "minecraft:glass", (255, 255, 255, 0), (212, 228, 234, 255), (143, 160, 168, 255), (255, 255, 255, 255)),
         "tinted_glass": ("Tinted Glass", "minecraft:tinted_glass", (45, 38, 50, 185), (66, 56, 74, 255), (30, 25, 34, 255), (118, 106, 128, 255))}
for c, h in COLORS.items():
    base = rgb(h)
    TYPES[f"{c}_stained_glass"] = (f"{c.replace('_', ' ').title()} Stained Glass", f"minecraft:{c}_stained_glass",
                                   base + (150,), mix(base, 1.05) + (225,), mix(base, .65) + (255,), mix(base, 1.35) + (255,))

def canvas(t):
    return Image.new("RGBA", (16, 16), t[2])

def _old_framed(t):
    _, _, inner, edge, frame, hi = t; im = canvas(t)
    for i in range(16):
        for k in (0, 1): 
            for p in ((i, k), (i, 15-k), (k, i), (15-k, i)): im.putpixel(p, frame)
    for i in range(2, 14):
        for p in ((i, 2), (i, 13), (2, i), (13, i)): im.putpixel(p, edge)
    for p in ((4, 4), (5, 4), (4, 5), (6, 6)): im.putpixel(p, hi)
    return im


def _vt(t):
    return vanilla.tex(t[1].split(":")[1])

def _bc(v):
    c = v.getpixel((0, 8)); return (c[0], c[1], c[2], 255)

def framed(t):
    v = _vt(t)
    if v is None: return _old_framed(t)
    im = v.copy(); b = _bc(v); lt = tuple(min(255, int(c * 1.12)) for c in b[:3]) + (255,)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i), (i, 1), (i, 14), (1, i), (14, i)): im.putpixel(p, b)
    for i in range(2, 14):
        for p in ((i, 2), (i, 13), (2, i), (13, i)): im.putpixel(p, lt)
    return im

def _old_cut(t):
    _, _, inner, edge, frame, hi = t; im = canvas(t)
    for y in range(16):
        for x in range(16):
            tx, ty = x % 8, y % 8
            if tx == 0 or ty == 0: im.putpixel((x, y), edge)
            elif tx == 7 or ty == 7: im.putpixel((x, y), frame)
    for p in ((2, 2), (3, 2), (2, 3), (10, 2), (11, 2), (10, 3), (2, 10), (3, 10), (2, 11), (10, 10), (11, 10), (10, 11)): im.putpixel(p, hi)
    return im


def cut(t):
    v = _vt(t)
    if v is None: return _old_cut(t)
    xs = [0, 2, 4, 6, 9, 11, 13, 15]
    q = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8): q.putpixel((x, y), v.getpixel((xs[x], xs[y])))
    im = Image.new("RGBA", (16, 16))
    for ox in (0, 8):
        for oy in (0, 8): im.paste(q, (ox, oy))
    return im

def _old_vcut(t):
    _, _, inner, edge, frame, hi = t; im = canvas(t)
    for y in range(16):
        for x in (0, 5, 10): im.putpixel((x, y), edge)
        for x in (4, 9, 14): im.putpixel((x, y), frame)
    for x0 in (2, 7, 12):
        for y in (2, 3, 4): im.putpixel((x0 - 1 + 0, y), hi if x0 else hi)
    return im


def vcut(t):
    v = _vt(t)
    if v is None: return _old_vcut(t)
    xs = [0, 4, 8, 11, 15]
    s = Image.new("RGBA", (5, 16))
    for y in range(16):
        for x in range(5): s.putpixel((x, y), v.getpixel((xs[x], y)))
    im = Image.new("RGBA", (16, 16))
    for ox in (0, 5, 10): im.paste(s, (ox, 0))
    for y in range(16): im.putpixel((15, y), v.getpixel((15, y)))
    return im

def _old_hcut(t):
    _, _, inner, edge, frame, hi = t; im = canvas(t)
    for x in range(16):
        for y in (0, 5, 10): im.putpixel((x, y), edge)
        for y in (4, 9, 14): im.putpixel((x, y), frame)
    for y0 in (2, 7, 12):
        for x in (2, 3, 4): im.putpixel((x, y0 - 1), hi)
    return im


def hcut(t):
    v = _vt(t)
    if v is None: return _old_hcut(t)
    ys = [0, 4, 8, 11, 15]
    s = Image.new("RGBA", (16, 5))
    for y in range(5):
        for x in range(16): s.putpixel((x, y), v.getpixel((x, ys[y])))
    im = Image.new("RGBA", (16, 16))
    for oy in (0, 5, 10): im.paste(s, (0, oy))
    for x in range(16): im.putpixel((x, 15), v.getpixel((x, 15)))
    return im

def _old_trap(t, vertical):
    _, _, inner, edge, frame, hi = t; im = canvas(t)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, frame)
    for i in range(1, 15):
        for k in (5, 10):
            im.putpixel((k, i) if vertical else (i, k), frame)
            im.putpixel((k+1, i) if vertical else (i, k+1), edge)
    for p in ((2, 2), (3, 2), (2, 3)): im.putpixel(p, hi)
    return im


def trap(t, vertical):
    v = _vt(t)
    if v is None: return _old_trap(t, vertical)
    im = v.copy(); b = _bc(v)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, b)
        for k in (5, 10): im.putpixel((k, i) if vertical else (i, k), b)
    return im

lang, java, trap_tags, rec = {}, [], [], []
os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)

def pane(base_id, label, edge_rgba):
    """Glass pane using the block texture of base_id."""
    i = base_id + "_pane"
    Image.new("RGBA", (16, 16), edge_rgba).save(f"{ASSETS}/textures/block/{i}_edge.png")
    tx = {"pane": f"{MOD}:block/{base_id}", "edge": f"{MOD}:block/{i}_edge"}
    for suf in ("post", "side", "side_alt", "noside", "noside_alt"):
        wj(f"{ASSETS}/models/block/{i}_{suf}.json", {"parent": f"minecraft:block/template_glass_pane_{suf}", "textures": tx})
    m = lambda suf: f"{MOD}:block/{i}_{suf}"
    wj(f"{ASSETS}/blockstates/{i}.json", {"multipart": [
        {"apply": {"model": m("post")}},
        {"when": {"north": "true"}, "apply": {"model": m("side")}},
        {"when": {"east": "true"}, "apply": {"model": m("side"), "y": 90}},
        {"when": {"south": "true"}, "apply": {"model": m("side_alt")}},
        {"when": {"west": "true"}, "apply": {"model": m("side_alt"), "y": 90}},
        {"when": {"north": "false"}, "apply": {"model": m("noside")}},
        {"when": {"east": "false"}, "apply": {"model": m("noside_alt")}},
        {"when": {"south": "false"}, "apply": {"model": m("noside_alt"), "y": 90}},
        {"when": {"west": "false"}, "apply": {"model": m("noside"), "y": 270}}]})
    wj(f"{ASSETS}/models/item/{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:block/{base_id}"}})
    item_def(i, f"{MOD}:item/{i}"); loot_self(i); lang[f"block.{MOD}.{i}"] = label + " Pane"
    R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": N(base_id)},
                        "pattern": ["BBB", "BBB"], "result": {"id": N(i), "count": 16}})
    java.append(f'        add("{i}", IronBarsBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("glass_pane")));')

def block(i, name, img):
    img.save(f"{ASSETS}/textures/block/{i}.png")
    wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{i}"}})
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": f"{MOD}:block/{i}"}}})
    item_def(i, f"{MOD}:block/{i}"); loot_self(i); lang[f"block.{MOD}.{i}"] = name
    java.append(f'        add("{i}", TransparentBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("glass")));')

def trapdoor(i, name, img):
    img.save(f"{ASSETS}/textures/block/{i}.png")
    tx = {"texture": f"{MOD}:block/{i}"}
    for suf in ("bottom", "top", "open"):
        wj(f"{ASSETS}/models/block/{i}_{suf}.json", {"parent": f"minecraft:block/template_orientable_trapdoor_{suf}", "textures": tx})
    v = {}
    for facing, (yb, yt) in {"north": (0, 180), "south": (180, 0), "east": (90, 270), "west": (270, 90)}.items():
        v[f"facing={facing},half=bottom,open=false"] = {"model": f"{MOD}:block/{i}_bottom"}
        v[f"facing={facing},half=top,open=false"] = {"model": f"{MOD}:block/{i}_top"}
        e = {"model": f"{MOD}:block/{i}_open"}
        if yb: e["y"] = yb
        v[f"facing={facing},half=bottom,open=true"] = e
        e = {"model": f"{MOD}:block/{i}_open", "x": 180}
        if yt: e["y"] = yt
        v[f"facing={facing},half=top,open=true"] = e
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": v})
    item_def(i, f"{MOD}:block/{i}_bottom"); loot_self(i); lang[f"block.{MOD}.{i}"] = name
    trap_tags.append(N(i))
    java.append(f'        add("{i}", p -> new TrapDoorBlock(BlockSetType.OAK, p), () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("iron_trapdoor")).sound(SoundType.GLASS));')

for tid, t in TYPES.items():
    name, base_item = t[0], t[1]
    ids = {"framed": f"framed_{tid}", "cut": f"cut_{tid}", "vcut": f"vertical_cut_{tid}", "hcut": f"horizontal_cut_{tid}",
           "vtrap": f"vertical_{tid}_trapdoor", "htrap": f"horizontal_{tid}_trapdoor"}
    block(ids["framed"], f"Framed {name}", framed(t))
    block(ids["cut"], f"Cut {name}", cut(t))
    block(ids["vcut"], f"Vertically Cut {name}", vcut(t))
    block(ids["hcut"], f"Horizontally Cut {name}", hcut(t))
    for key, label in (("framed", f"Framed {name}"), ("cut", f"Cut {name}"), ("vcut", f"Vertically Cut {name}"), ("hcut", f"Horizontally Cut {name}")):
        pane(ids[key], label, t[3])
    trapdoor(ids["vtrap"], f"Vertical {name} Trapdoor", trap(t, True))
    trapdoor(ids["htrap"], f"Horizontal {name} Trapdoor", trap(t, False))
    G = base_item
    def sh(res, pat, key, n): R(f"{res}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": key, "pattern": pat, "result": {"id": N(res), "count": n}})
    sh(ids["cut"], ["GG", "GG"], {"G": G}, 4)
    sh(ids["framed"], ["GGG", "G G", "GGG"], {"G": G}, 8)
    sh(ids["vcut"], ["C", "C"], {"C": N(ids["cut"])}, 2)
    sh(ids["hcut"], ["CC"], {"C": N(ids["cut"])}, 2)
    sh(ids["vtrap"], ["VVV", "VVV"], {"V": N(ids["vcut"])}, 2)
    sh(ids["htrap"], ["HHH", "HHH"], {"H": N(ids["hcut"])}, 2)
    for src, res, cnt in ((G, ids["cut"], 4), (G, ids["framed"], 1), (N(ids["cut"]), ids["vcut"], 2), (N(ids["cut"]), ids["hcut"], 2)):
        R(f"{res}_sawing", {"type": "minecraft:stonecutting", "ingredient": src, "result": {"id": N(res), "count": cnt}})

merge_tag(f"{MC}/tags/block/trapdoors.json", trap_tags)
merge_tag(f"{MC}/tags/item/trapdoors.json", trap_tags)
merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedGlass.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_glass.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedGlass {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();

    private GeneratedGlass() {{}}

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
print("glass blocks:", len(java))
