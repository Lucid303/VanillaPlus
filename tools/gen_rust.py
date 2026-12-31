#!/usr/bin/env python3
"""Rusting cut iron: cut iron -> exposed -> weathered -> rusted (blocks, slabs, stairs) plus waxed versions.
Rust spreads in rain/snow (open sky) or next to water; honeycomb waxes, an axe scrapes/unwaxes.
Run:  python3 tools/gen_rust.py   (after gen_metal.py; generate_all.py handles the order)"""
from common import *
import vanilla

STAGES = ["", "exposed", "weathered", "rusted"]
BASE = {"": "c4c4c4", "exposed": "bfae9d", "weathered": "b07e5c", "rusted": "93502f"}
SPOTS = {"": 0.0, "exposed": .07, "weathered": .2, "rusted": .36}
RUST = (0x8b, 0x4a, 0x2b, 255)
LABEL = {"": "", "exposed": "Exposed ", "weathered": "Weathered ", "rusted": "Oxidized "}

def pal_of(base): return [shade(base, k) for k in (.62, .8, 1.0, 1.18, 1.38)]

def _old_cut_tex(stage, r):
    pal = pal_of(BASE[stage]); im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), r.choices(pal, (0, .1, .8, .1, 0))[0])
    for y in range(16):
        for x in range(16):
            tx, ty = x % 8, y % 8
            if tx == 7 or ty == 7: im.putpixel((x, y), pal[0])
            elif tx == 0 or ty == 0: im.putpixel((x, y), pal[3])
            elif tx == 6 or ty == 6: im.putpixel((x, y), pal[1])
    for y in range(16):
        for x in range(16):
            if r.random() < SPOTS[stage]: im.putpixel((x, y), RUST if r.random() < .6 else shade("6b3820", 1.0))
    return im


_RUSTTPL = {"": "cut_copper", "exposed": "exposed_cut_copper", "weathered": "weathered_cut_copper", "rusted": "oxidized_cut_copper"}
def cut_tex(stage, r):
    t = vanilla.tex(_RUSTTPL[stage])
    return vanilla.retone(t, vanilla.hexrgb(BASE[stage]), .9) if t is not None else _old_cut_tex(stage, r)

def bid(stage, waxed, suffix=""):
    return ("waxed_" if waxed else "") + (stage + "_" if stage else "") + "cut_iron" + suffix

lang, tags = {}, {"pickaxe": [], "slabs": [], "stairs": [], "stone": []}
java, nxt, wax = [], {}, {}
os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)

for waxed in (False, True):
    for stage in STAGES:
        full, slab, stairs = bid(stage, waxed), bid(stage, waxed, "_slab"), bid(stage, waxed, "_stairs")
        tex_owner = bid(stage, False)                   # waxed blocks share the unwaxed texture
        if not waxed: cut_tex(stage, rnd(full)).save(f"{ASSETS}/textures/block/{full}.png")
        tex = f"{MOD}:block/{tex_owner}"
        name = ("Waxed " if waxed else "") + LABEL[stage] + "Cut Iron"
        # full block
        wj(f"{ASSETS}/models/block/{full}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": tex}})
        wj(f"{ASSETS}/blockstates/{full}.json", {"variants": {"": {"model": f"{MOD}:block/{full}"}}})
        item_def(full, f"{MOD}:block/{full}"); loot_self(full); lang[f"block.{MOD}.{full}"] = name
        # slab
        tx = {"bottom": tex, "top": tex, "side": tex}
        wj(f"{ASSETS}/models/block/{slab}.json", {"parent": "minecraft:block/slab", "textures": tx})
        wj(f"{ASSETS}/models/block/{slab}_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
        wj(f"{ASSETS}/blockstates/{slab}.json", {"variants": {"type=bottom": {"model": f"{MOD}:block/{slab}"},
            "type=top": {"model": f"{MOD}:block/{slab}_top"}, "type=double": {"model": f"{MOD}:block/{full}"}}})
        item_def(slab, f"{MOD}:block/{slab}"); loot_self(slab, double_slab=True); lang[f"block.{MOD}.{slab}"] = name + " Slab"
        # stairs
        for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
            wj(f"{ASSETS}/models/block/{stairs}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
        wj(f"{ASSETS}/blockstates/{stairs}.json", stairs_state(f"{MOD}:block/{stairs}"))
        item_def(stairs, f"{MOD}:block/{stairs}"); loot_self(stairs); lang[f"block.{MOD}.{stairs}"] = name + " Stairs"
        for i_ in (full, slab, stairs): tags["pickaxe"].append(N(i_)); tags["stone"].append(N(i_))
        tags["slabs"].append(N(slab)); tags["stairs"].append(N(stairs))

        ticking = (not waxed) and stage != "rusted"
        pr = '() -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("iron_block"))' + (".randomTicks()" if ticking else "")
        fc, sc = ("RustBlocks.Full::new", "RustBlocks.Slab::new") if ticking else ("Block::new", "SlabBlock::new")
        stc = (f'p -> new RustBlocks.Stair(BY_ID.get("{full}").get().defaultBlockState(), p)' if ticking
               else f'p -> new StairBlock(BY_ID.get("{full}").get().defaultBlockState(), p)')
        java.append(f'        add("{full}", {fc}, {pr});')
        java.append(f'        add("{slab}", {sc}, {pr});')
        java.append(f'        add("{stairs}", {stc}, {pr});')
        # relations
        for suf in ("", "_slab", "_stairs"):
            a = bid(stage, waxed, suf)
            if not waxed and stage != "rusted": nxt[a] = bid(STAGES[STAGES.index(stage) + 1], False, suf)
            if not waxed: wax[a] = bid(stage, True, suf)

prev = {v: k for k, v in nxt.items()}
unwax = {v: k for k, v in wax.items()}

# recipes: base cut iron + slab + stairs, honeycomb waxing
R("cut_iron_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": "minecraft:iron_block"},
                        "pattern": ["BB", "BB"], "result": {"id": N("cut_iron"), "count": 4}})
R("cut_iron_from_block_stonecutting", {"type": "minecraft:stonecutting", "ingredient": "minecraft:iron_block", "result": {"id": N("cut_iron"), "count": 4}})
for waxed in (False, True):
    for stage in STAGES:
        full, slab, stairs = bid(stage, waxed), bid(stage, waxed, "_slab"), bid(stage, waxed, "_stairs")
        R(f"{slab}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"S": N(full)}, "pattern": ["SSS"], "result": {"id": N(slab), "count": 6}})
        R(f"{stairs}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"S": N(full)}, "pattern": ["S  ", "SS ", "SSS"], "result": {"id": N(stairs), "count": 4}})
        R(f"{slab}_from_cut_stonecutting", {"type": "minecraft:stonecutting", "ingredient": N(full), "result": {"id": N(slab), "count": 2}})
        R(f"{stairs}_from_cut_stonecutting", {"type": "minecraft:stonecutting", "ingredient": N(full), "result": {"id": N(stairs), "count": 1}})
        if not waxed:
            for suf in ("", "_slab", "_stairs"):
                R(f"{bid(stage, True, suf)}_waxing", {"type": "minecraft:crafting_shapeless", "category": "building",
                    "ingredients": [N(bid(stage, False, suf)), "minecraft:honeycomb"], "result": {"id": N(bid(stage, True, suf)), "count": 1}})

merge_tag(f"{MC}/tags/block/mineable/pickaxe.json", tags["pickaxe"])
merge_tag(f"{MC}/tags/block/needs_stone_tool.json", tags["stone"])
for n in ("slabs", "stairs"):
    merge_tag(f"{MC}/tags/block/{n}.json", tags[n]); merge_tag(f"{MC}/tags/item/{n}.json", tags[n])
merge_lang(lang)

def jmap(name, d): return "\n".join(f'        {name}.put("{k}", "{v}");' for k, v in d.items())
w(f"{JAVA_DIR}/GeneratedRust.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_rust.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedRust {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();
    private static final Map<String, DeferredBlock<Block>> BY_ID = new HashMap<>();
    private static final Map<String, String> NEXT = new HashMap<>();
    private static final Map<String, String> PREVIOUS = new HashMap<>();
    private static final Map<String, String> WAXED = new HashMap<>();
    private static final Map<String, String> UNWAXED = new HashMap<>();

    private GeneratedRust() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    /** The next rust stage of this block, or null. */
    public static Block next(Block block) {{ return lookup(NEXT, block); }}
    /** The previous (less rusty) stage, or null. */
    public static Block previous(Block block) {{ return lookup(PREVIOUS, block); }}
    /** The waxed version of this block, or null. */
    public static Block waxed(Block block) {{ return lookup(WAXED, block); }}
    /** The unwaxed version of this block, or null. */
    public static Block unwaxed(Block block) {{ return lookup(UNWAXED, block); }}

    private static Block lookup(Map<String, String> map, Block block) {{
        Identifier key = BuiltInRegistries.BLOCK.getKey(block);
        if (!VanillaPlus.MODID.equals(key.getNamespace())) return null;
        String to = map.get(key.getPath());
        return to == null ? null : BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(VanillaPlus.MODID, to));
    }}

    private static DeferredBlock<Block> add(String id, Function<BlockBehaviour.Properties, Block> factory,
                                            Supplier<BlockBehaviour.Properties> props) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, factory, props);
        ModItems.ITEMS.registerSimpleBlockItem(b);
        ALL.add(b);
        BY_ID.put(id, b);
        return b;
    }}

    static {{
{jmap("NEXT", nxt)}
{jmap("PREVIOUS", prev)}
{jmap("WAXED", wax)}
{jmap("UNWAXED", unwax)}
{chr(10).join(java)}
    }}
}}
""")
print("rusting cut iron blocks:", len(java))
