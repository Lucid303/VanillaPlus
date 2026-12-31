#!/usr/bin/env python3
"""Per-wood bookshelves, barrels and jukeboxes (all woods except oak). Planks texture is taken from vanilla; only the shelf side is drawn.
Run:  python3 tools/gen_wood.py   (after the other generators)"""
from common import *
import vanilla

WOODS = {  # id: (display, base colour, planks item)
    "spruce": ("Spruce", "7d5c35"), "birch": ("Birch", "a8975f"), "jungle": ("Jungle", "a97b57"),
    "acacia": ("Acacia", "a9633a"), "dark_oak": ("Dark Oak", "4f3418"), "mangrove": ("Mangrove", "7a3b3b"),
    "cherry": ("Cherry", "d9a39f"), "pale_oak": ("Pale Oak", "d8cdc0"), "bamboo": ("Bamboo", "c4b04c"),
    "crimson": ("Crimson", "7a3b57"), "warped": ("Warped", "2f7a74"),
}
BOOKS = ["8b2f2f", "6b4a2b", "4a6b3a", "3a4f8b", "c9a43a", "6b3a8b", "8b5a2f", "2f6b6b"]

def side_tex(base, r):
    im = Image.new("RGBA", (16, 16))
    plank = lambda: shade(base, r.choice((.92, 1.0, 1.0, 1.08)))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), plank())
    for (y0, y1) in ((3, 6), (9, 12)):
        for y in range(y0, y1+1):
            for x in range(1, 15): im.putpixel((x, y), shade(base, .4))
        x = 1
        while x < 15:
            wd = r.choice((2, 2, 3)); col = r.choice(BOOKS); top = y0 + r.choice((0, 0, 1))
            for xx in range(x, min(15, x+wd)):
                for y in range(top, y1+1):
                    c = shade(col, 1.0 if xx != x else .75)
                    im.putpixel((xx, y), c)
            x += wd
    for x in range(16):  # planks shading lines
        im.putpixel((x, 2), shade(base, .8)); im.putpixel((x, 13), shade(base, .8))
    return im


def planks(base, r, horiz=False):
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), shade(base, r.choice((.92, 1.0, 1.0, 1.08))))
    for k in (3, 7, 11, 15):
        for t in range(16): im.putpixel((t, k) if horiz else (k, t), shade(base, .75))
    return im

BAND, BAND_L, BAND_D = (0x5c, 0x5c, 0x62, 255), (0x86, 0x86, 0x90, 255), (0x3c, 0x3c, 0x42, 255)

def barrel_side(base, r):
    im = planks(base, r)
    for y in (1, 2, 13, 14):
        for x in range(16): im.putpixel((x, y), BAND_L if y in (1, 13) else BAND)
    return im

def barrel_top(base, r):
    im = planks(base, r, horiz=True)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, BAND)
        for p in ((i, 1), (i, 14), (1, i), (14, i)): im.putpixel(p, BAND_L)
    return im

def barrel_top_open(base, r):
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            im.putpixel((x, y), BAND if edge == 0 else shade(base, .95) if edge < 3 else shade(base, r.choice((.28, .32, .36))))
    return im

def jukebox_side(base, r):
    im = planks(base, r)
    for y in range(3, 13):
        for x in range(3, 13): im.putpixel((x, y), shade(base, .62))
    for (x, y) in ((5, 5), (10, 5), (5, 10), (10, 10)):
        for dx in (0, 1):
            for dy in (0, 1): im.putpixel((x + dx, y + dy), shade(base, .3))
    return im

def jukebox_top(base, r):
    im = planks(base, r, horiz=True)
    for y in range(5, 11):
        for x in range(5, 11): im.putpixel((x, y), shade(base, .3))
    for p in ((7, 7), (8, 7), (7, 8), (8, 8)): im.putpixel(p, (0x7a, 0xe0, 0xe8, 255))
    return im

# ---- vanilla-template versions (used when the Minecraft jar is available) ----
BASE2WOOD = {b: w_ for w_, (_, b) in WOODS.items()}
def _wood_tint(tpl_name, base):
    wood = BASE2WOOD[base]
    t, op, wp = vanilla.tex(tpl_name), vanilla.tex("oak_planks"), vanilla.tex(f"{wood}_planks")
    if t is None or op is None or wp is None: return None
    return vanilla.tint(t, vanilla.median_color(op), vanilla.median_color(wp))

_old_side, _old_bside, _old_btop, _old_bopen, _old_jside, _old_jtop = side_tex, barrel_side, barrel_top, barrel_top_open, jukebox_side, jukebox_top
def side_tex(base, r):
    wood = BASE2WOOD[base]
    t, op, wp = vanilla.tex("bookshelf"), vanilla.tex("oak_planks"), vanilla.tex(f"{wood}_planks")
    if t is None or op is None or wp is None: return _old_side(base, r)
    pal = set(p[:3] for p in op.getdata())
    out = t.copy()
    for y in range(16):
        for x in range(16):
            c = t.getpixel((x, y))
            if min(sum(abs(c[i] - q[i]) for i in range(3)) for q in pal) < 24: out.putpixel((x, y), wp.getpixel((x, y)))
    return out
def barrel_side(base, r): return _wood_tint("barrel_side", base) or _old_bside(base, r)
def barrel_top(base, r): return _wood_tint("barrel_top", base) or _old_btop(base, r)
def barrel_top_open(base, r): return _wood_tint("barrel_top_open", base) or _old_bopen(base, r)
def jukebox_side(base, r): return _wood_tint("jukebox_side", base) or _old_jside(base, r)
def jukebox_top(base, r): return _wood_tint("jukebox_top", base) or _old_jtop(base, r)

lang, java, tags_axe, tags_power = {}, [], [], []
for wood, (name, base) in WOODS.items():
    i = f"{wood}_bookshelf"; r = rnd(i)
    os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)
    side_tex(base, r).save(f"{ASSETS}/textures/block/{i}.png")
    wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_column",
        "textures": {"end": f"minecraft:block/{wood}_planks", "side": f"{MOD}:block/{i}"}})
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": f"{MOD}:block/{i}"}}})
    item_def(i, f"{MOD}:block/{i}")
    wj(f"{DATA}/loot_table/blocks/{i}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0.0, "entries": [
        {"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": N(i), "condition": "minecraft:tool/can_silk_touch"},
            {"type": "minecraft:item", "name": "minecraft:book", "modifier": [
                {"type": "minecraft:set_count", "count": 3}, {"type": "minecraft:explosion_decay"}]}]}]}]})
    R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc",
                        "key": {"P": f"minecraft:{wood}_planks", "B": "minecraft:book"},
                        "pattern": ["PPP", "BBB", "PPP"], "result": {"id": N(i), "count": 1}})
    lang[f"block.{MOD}.{i}"] = f"{name} Bookshelf"
    tags_axe.append(N(i)); tags_power.append(N(i))
    java.append(f'        add("{i}", Block::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("bookshelf")));')

    # ---- barrel ----
    b = f"{wood}_barrel"; rb = rnd(b)
    for suffix, img in (("side", barrel_side(base, rb)), ("top", barrel_top(base, rb)), ("bottom", barrel_top(base, rb)), ("top_open", barrel_top_open(base, rb))):
        img.save(f"{ASSETS}/textures/block/{b}_{suffix}.png")
    tx = {"particle": f"{MOD}:block/{b}_side", "bottom": f"{MOD}:block/{b}_bottom", "side": f"{MOD}:block/{b}_side"}
    wj(f"{ASSETS}/models/block/{b}.json", {"parent": "minecraft:block/cube_bottom_top", "textures": dict(tx, top=f"{MOD}:block/{b}_top")})
    wj(f"{ASSETS}/models/block/{b}_open.json", {"parent": "minecraft:block/cube_bottom_top", "textures": dict(tx, top=f"{MOD}:block/{b}_top_open")})
    rot = {"up": {}, "down": {"x": 180}, "north": {"x": 90}, "east": {"x": 90, "y": 90}, "south": {"x": 90, "y": 180}, "west": {"x": 90, "y": 270}}
    v = {}
    for facing, r_ in rot.items():
        v[f"facing={facing},open=false"] = dict({"model": f"{MOD}:block/{b}"}, **r_)
        v[f"facing={facing},open=true"] = dict({"model": f"{MOD}:block/{b}_open"}, **r_)
    wj(f"{ASSETS}/blockstates/{b}.json", {"variants": v})
    item_def(b, f"{MOD}:block/{b}"); loot_self(b); lang[f"block.{MOD}.{b}"] = f"{name} Barrel"; tags_axe.append(N(b))
    R(f"{b}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc",
                        "key": {"P": f"minecraft:{wood}_planks", "S": f"minecraft:{wood}_slab"},
                        "pattern": ["PSP", "P P", "PSP"], "result": {"id": N(b), "count": 1}})
    java.append(f'        BARRELS.add(add("{b}", BarrelBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("barrel"))));')

    # ---- jukebox ----
    j = f"{wood}_jukebox"; rj = rnd(j)
    jukebox_side(base, rj).save(f"{ASSETS}/textures/block/{j}_side.png")
    jukebox_top(base, rj).save(f"{ASSETS}/textures/block/{j}_top.png")
    wj(f"{ASSETS}/models/block/{j}.json", {"parent": "minecraft:block/cube_bottom_top", "textures": {
        "particle": f"{MOD}:block/{j}_side", "bottom": f"{MOD}:block/{j}_side", "side": f"{MOD}:block/{j}_side", "top": f"{MOD}:block/{j}_top"}})
    wj(f"{ASSETS}/blockstates/{j}.json", {"variants": {"": {"model": f"{MOD}:block/{j}"}}})
    item_def(j, f"{MOD}:block/{j}"); loot_self(j); lang[f"block.{MOD}.{j}"] = f"{name} Jukebox"; tags_axe.append(N(j))
    R(f"{j}_crafting", {"type": "minecraft:crafting_shaped", "category": "misc",
                        "key": {"P": f"minecraft:{wood}_planks", "D": "minecraft:diamond"},
                        "pattern": ["PPP", "PDP", "PPP"], "result": {"id": N(j), "count": 1}})
    java.append(f'        JUKEBOXES.add(add("{j}", JukeboxBlock::new, () -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("jukebox"))));')

merge_tag(f"{MC}/tags/block/mineable/axe.json", tags_axe)
merge_tag(f"{MC}/tags/block/enchantment_power_provider.json", tags_power)
merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedWood.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_wood.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.BarrelBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.JukeboxBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedWood {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();
    /** Barrels and jukeboxes need adding to vanilla block entity types (see VanillaPlus). */
    public static final List<DeferredBlock<Block>> BARRELS = new ArrayList<>();
    public static final List<DeferredBlock<Block>> JUKEBOXES = new ArrayList<>();

    private GeneratedWood() {{}}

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
print("wood bookshelves/barrels/jukeboxes:", len(WOODS) * 3)
