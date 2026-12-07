#!/usr/bin/env python3
"""Slabs and stairs for natural blocks (dirt, sand, snow, moss, nylium ...). Uses vanilla textures/models,
so no art is generated.  Run:  python3 tools/gen_natural.py   (after the other generators)"""
from common import *

# id: display, top, bottom, side texture (vanilla), vanilla model (for double slabs), Java block constant, tool tag
NAT = {
    "dirt":           ("Dirt",           "dirt", "dirt", "dirt",                          "dirt", "DIRT", "shovel"),
    "coarse_dirt":    ("Coarse Dirt",    "coarse_dirt", "coarse_dirt", "coarse_dirt",     "coarse_dirt", "COARSE_DIRT", "shovel"),
    "rooted_dirt":    ("Rooted Dirt",    "rooted_dirt", "rooted_dirt", "rooted_dirt",     "rooted_dirt", "ROOTED_DIRT", "shovel"),
    "soul_sand":      ("Soul Sand",      "soul_sand", "soul_sand", "soul_sand",           "soul_sand", "SOUL_SAND", "shovel"),
    "soul_soil":      ("Soul Soil",      "soul_soil", "soul_soil", "soul_soil",           "soul_soil", "SOUL_SOIL", "shovel"),
    "sand":           ("Sand",           "sand", "sand", "sand",                          "sand", "SAND", "shovel"),
    "red_sand":       ("Red Sand",       "red_sand", "red_sand", "red_sand",              "red_sand", "RED_SAND", "shovel"),
    "gravel":         ("Gravel",         "gravel", "gravel", "gravel",                    "gravel", "GRAVEL", "shovel"),
    "snow":           ("Snow",           "snow", "snow", "snow",                          "snow_block", "SNOW_BLOCK", "shovel"),
    "moss":           ("Moss",           "moss_block", "moss_block", "moss_block",        "moss_block", "MOSS_BLOCK", "hoe"),
    "mycelium":       ("Mycelium",       "mycelium_top", "dirt", "mycelium_side",         "mycelium", "MYCELIUM", "shovel"),
    "podzol":         ("Podzol",         "podzol_top", "dirt", "podzol_side",             "podzol", "PODZOL", "shovel"),
    "crimson_nylium": ("Crimson Nylium", "crimson_nylium", "netherrack", "crimson_nylium_side", "crimson_nylium", "CRIMSON_NYLIUM", "pickaxe"),
    "warped_nylium":  ("Warped Nylium",  "warped_nylium", "netherrack", "warped_nylium_side",   "warped_nylium", "WARPED_NYLIUM", "pickaxe"),
}
COLORS = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"]
# slab + stair + wall extras (vanilla textures): id: (display, texture, Java constant, mc id, tool tag, needs-diamond?)
EXTRA = {"terracotta": ("Terracotta", "terracotta", "TERRACOTTA", "minecraft:terracotta", "pickaxe", False)}
for c in COLORS:
    EXTRA[f"{c}_terracotta"] = (f"{c.replace('_', ' ').title()} Terracotta", f"{c}_terracotta", f"{c.upper()}_TERRACOTTA", f"minecraft:{c}_terracotta", "pickaxe", False)
EXTRA.update({
    "packed_mud":    ("Packed Mud",    "packed_mud",    "PACKED_MUD",    "minecraft:packed_mud",    "pickaxe", False),
    "netherrack":    ("Netherrack",    "netherrack",    "NETHERRACK",    "minecraft:netherrack",    "pickaxe", False),
    "obsidian":      ("Obsidian",      "obsidian",      "OBSIDIAN",      "minecraft:obsidian",      "pickaxe", True),
    "calcite":       ("Calcite",       "calcite",       "CALCITE",       "minecraft:calcite",       "pickaxe", False),
    "dripstone":     ("Dripstone",     "dripstone_block", "DRIPSTONE_BLOCK", "minecraft:dripstone_block", "pickaxe", False),
    "clay":          ("Clay",          "clay",          "CLAY",          "minecraft:clay",          "shovel", False),
})
lang, tags, java = {}, {"shovel": [], "hoe": [], "pickaxe": [], "slabs": [], "stairs": [], "walls": [], "diamond": []}, []

for k, (name, top, bottom, side, model, jb, tool) in NAT.items():
    tx = {"bottom": f"minecraft:block/{bottom}", "top": f"minecraft:block/{top}", "side": f"minecraft:block/{side}"}
    s, t = f"{k}_slab", f"{k}_stairs"
    wj(f"{ASSETS}/models/block/{s}.json", {"parent": "minecraft:block/slab", "textures": tx})
    wj(f"{ASSETS}/models/block/{s}_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
    wj(f"{ASSETS}/blockstates/{s}.json", {"variants": {"type=bottom": {"model": f"{MOD}:block/{s}"},
        "type=top": {"model": f"{MOD}:block/{s}_top"}, "type=double": {"model": f"minecraft:block/{model}"}}})
    item_def(s, f"{MOD}:block/{s}"); loot_self(s, double_slab=True); lang[f"block.{MOD}.{s}"] = f"{name} Slab"
    for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
        wj(f"{ASSETS}/models/block/{t}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
    wj(f"{ASSETS}/blockstates/{t}.json", stairs_state(f"{MOD}:block/{t}"))
    item_def(t, f"{MOD}:block/{t}"); loot_self(t); lang[f"block.{MOD}.{t}"] = f"{name} Stairs"
    tags[tool] += [N(s), N(t)]; tags["slabs"].append(N(s)); tags["stairs"].append(N(t))
    mc = f"minecraft:{'snow_block' if k == 'snow' else 'moss_block' if k == 'moss' else k}"
    R(f"{s}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": mc}, "pattern": ["BBB"], "result": {"id": N(s), "count": 6}})
    R(f"{t}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": mc}, "pattern": ["B  ", "BB ", "BBB"], "result": {"id": N(t), "count": 4}})
    props = f'() -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{jb.lower()}"))'
    java.append(f'        add("{s}", SlabBlock::new, {props});')
    java.append(f'        add("{t}", p -> new StairBlock(Vanilla.block("{jb.lower()}").defaultBlockState(), p), {props});')

for k, (name, tex, jb, mc, tool, diamond) in EXTRA.items():
    t_ref = f"minecraft:block/{tex}"
    tx = {"bottom": t_ref, "top": t_ref, "side": t_ref}
    s_, t_, w_ = f"{k}_slab", f"{k}_stairs", f"{k}_wall"
    full_model = f"minecraft:block/{tex}"
    wj(f"{ASSETS}/models/block/{s_}.json", {"parent": "minecraft:block/slab", "textures": tx})
    wj(f"{ASSETS}/models/block/{s_}_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
    wj(f"{ASSETS}/blockstates/{s_}.json", {"variants": {"type=bottom": {"model": f"{MOD}:block/{s_}"},
        "type=top": {"model": f"{MOD}:block/{s_}_top"}, "type=double": {"model": full_model}}})
    item_def(s_, f"{MOD}:block/{s_}"); loot_self(s_, double_slab=True)
    for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
        wj(f"{ASSETS}/models/block/{t_}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
    wj(f"{ASSETS}/blockstates/{t_}.json", stairs_state(f"{MOD}:block/{t_}"))
    item_def(t_, f"{MOD}:block/{t_}"); loot_self(t_)
    wtx = {"wall": t_ref}
    for suf, par in (("_post", "template_wall_post"), ("_side", "template_wall_side"),
                     ("_side_tall", "template_wall_side_tall"), ("_inventory", "wall_inventory")):
        wj(f"{ASSETS}/models/block/{w_}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": wtx})
    ms = [{"when": {"up": "true"}, "apply": {"model": f"{MOD}:block/{w_}_post"}}]
    for d, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        for h, suf in (("low", "_side"), ("tall", "_side_tall")):
            ap = {"model": f"{MOD}:block/{w_}{suf}", "uvlock": True}
            if y: ap["y"] = y
            ms.append({"when": {d: h}, "apply": ap})
    wj(f"{ASSETS}/blockstates/{w_}.json", {"multipart": ms})
    item_def(w_, f"{MOD}:block/{w_}_inventory"); loot_self(w_)
    lang[f"block.{MOD}.{s_}"] = f"{name} Slab"; lang[f"block.{MOD}.{t_}"] = f"{name} Stairs"; lang[f"block.{MOD}.{w_}"] = f"{name} Wall"
    for i_ in (s_, t_, w_):
        tags[tool].append(N(i_))
        if diamond: tags["diamond"].append(N(i_))
    tags["slabs"].append(N(s_)); tags["stairs"].append(N(t_)); tags["walls"].append(N(w_))
    R(f"{s_}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": mc}, "pattern": ["BBB"], "result": {"id": N(s_), "count": 6}})
    R(f"{t_}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": mc}, "pattern": ["B  ", "BB ", "BBB"], "result": {"id": N(t_), "count": 4}})
    R(f"{w_}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"B": mc}, "pattern": ["BBB", "BBB"], "result": {"id": N(w_), "count": 6}})
    props = f'() -> BlockBehaviour.Properties.ofFullCopy(Vanilla.block("{jb.lower()}"))'
    java.append(f'        add("{s_}", SlabBlock::new, {props});')
    java.append(f'        add("{t_}", p -> new StairBlock(Vanilla.block("{jb.lower()}").defaultBlockState(), p), {props});')
    java.append(f'        add("{w_}", WallBlock::new, {props});')

B = f"{MC}/tags/block"
for tool in ("shovel", "hoe", "pickaxe"): merge_tag(f"{B}/mineable/{tool}.json", tags[tool])
for n in ("slabs", "stairs", "walls"):
    merge_tag(f"{B}/{n}.json", tags[n]); merge_tag(f"{MC}/tags/item/{n}.json", tags[n])
merge_tag(f"{B}/needs_diamond_tool.json", tags["diamond"])
merge_lang(lang)

w(f"{JAVA_DIR}/GeneratedNatural.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_natural.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedNatural {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();

    private GeneratedNatural() {{}}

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
print("natural slabs/stairs:", len(NAT) * 2, "+ extras (slab/stairs/wall):", len(EXTRA) * 3)
