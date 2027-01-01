#!/usr/bin/env python3
"""Per-wood workstations (crafting/smithing/cartography/fletching tables, loom, grindstone, lectern, composter, scaffolding, smoker, campfires)
and per-stone furnaces / blast furnaces. Every one is a recoloured clone of the vanilla block.   Run: python3 tools/gen_workstations.py"""
from common import *
import vanilla, variants, gen_stone

WOODS = {"oak": "Oak", "spruce": "Spruce", "birch": "Birch", "jungle": "Jungle", "acacia": "Acacia", "dark_oak": "Dark Oak", "mangrove": "Mangrove",
         "cherry": "Cherry", "pale_oak": "Pale Oak", "bamboo": "Bamboo", "crimson": "Crimson", "warped": "Warped", "poplar": "Poplar"}
LOG = {"bamboo": "bamboo_block", "crimson": "crimson_stem", "warped": "warped_stem"}
# kind: (vanilla id, display suffix, Java factory, block-entity group)
KINDS = {
    "crafting_table":   ("crafting_table", "Crafting Table", "WorkstationBlocks.Crafting::new", None),
    "smithing_table":   ("smithing_table", "Smithing Table", "WorkstationBlocks.Smithing::new", None),
    "cartography_table": ("cartography_table", "Cartography Table", "WorkstationBlocks.Cartography::new", None),
    "loom":             ("loom", "Loom", "WorkstationBlocks.Loom::new", None),
    "grindstone":       ("grindstone", "Grindstone", "WorkstationBlocks.Grind::new", None),
    "fletching_table":  ("fletching_table", "Fletching Table", "Block::new", None),
    "lectern":          ("lectern", "Lectern", "LecternBlock::new", "LECTERNS"),
    "composter":        ("composter", "Composter", "ComposterBlock::new", None),
    "scaffolding":      ("scaffolding", "Scaffolding", "WorkstationBlocks.Scaffold::new", None),
    "smoker":           ("smoker", "Smoker", "WorkstationBlocks.WoodSmoker::new", "SMOKERS"),
    "campfire":         ("campfire", "Campfire", "p -> new CampfireBlock(true, 1, p)", "CAMPFIRES"),
    "soul_campfire":    ("soul_campfire", "Soul Campfire", "p -> new CampfireBlock(false, 2, p)", "CAMPFIRES"),
}
java, entries = [], []
mine_axe, mine_pick, camp = [], [], []

def wood_tone_fn(wood):
    return lambda im, name: (vanilla.wood_tone(im, wood) or im)

def log_tone_fn(wood):
    name = LOG.get(wood, wood + "_log")
    bark, top = vanilla.tex(name), vanilla.tex(name + "_top")
    wl = lambda p: p[0] >= p[1] >= p[2] and 14 <= p[0] - p[2] < 110      # wood pixels only, not the glowing embers
    def f(im, n):
        if bark is None: return im
        out = vanilla.ramp_lum(im, bark, lambda p: wl(p) and vanilla.lum(p) < 135, True)
        if top is not None:   # the light sawn end of the log uses the log's end-grain colours
            end = vanilla.ramp_lum(im, top, lambda p: wl(p) and vanilla.lum(p) >= 135, True)
            for y in range(im.size[1]):
                for x in range(im.size[0]):
                    p = im.getpixel((x, y))
                    if p[3] and wl(p) and vanilla.lum(p) >= 135: out.putpixel((x, y), end.getpixel((x, y)))
        return out
    return f

def add_entry(bid, kind, vid, factory, group, pick=False):
    java.append((bid, factory, vid.upper(), group, kind))
    (mine_pick if pick else mine_axe).append(N(bid))

if vanilla.available():
    # ---- wood ----
    for w_, wn in WOODS.items():
        log = f"minecraft:{LOG.get(w_, w_ + '_log')}"
        planks, slab = f"minecraft:{w_}_planks", f"minecraft:{w_}_slab"
        tone = wood_tone_fn(w_)
        for kind, (vid, suffix, factory, group) in KINDS.items():
            bid = f"{w_}_{kind}"
            keep = (lambda n: "fire" in n and "log" not in n) if "campfire" in kind else (lambda n: False)
            if not variants.clone(vid, bid, log_tone_fn(w_) if "campfire" in kind else tone, f"{wn} {suffix}", keep): continue
            add_entry(bid, kind, vid, factory, group)
        P_ = planks
        R(f"{w_}_crafting_table", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"P": P_}, "pattern": ["PP", "PP"], "result": {"id": N(f"{w_}_crafting_table")}})
        R(f"{w_}_smithing_table", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"I": "minecraft:iron_ingot", "P": P_}, "pattern": ["II", "PP", "PP"], "result": {"id": N(f"{w_}_smithing_table")}})
        R(f"{w_}_cartography_table", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"A": "minecraft:paper", "P": P_}, "pattern": ["AA", "PP", "PP"], "result": {"id": N(f"{w_}_cartography_table")}})
        R(f"{w_}_fletching_table", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"F": "minecraft:flint", "P": P_}, "pattern": ["FF", "PP", "PP"], "result": {"id": N(f"{w_}_fletching_table")}})
        R(f"{w_}_loom", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": "minecraft:string", "P": P_}, "pattern": ["SS", "PP"], "result": {"id": N(f"{w_}_loom")}})
        R(f"{w_}_grindstone", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": "minecraft:stick", "B": "minecraft:stone_slab", "P": P_}, "pattern": ["SBS", "P P"], "result": {"id": N(f"{w_}_grindstone")}})
        R(f"{w_}_lectern", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": slab, "B": N(f"{w_}_bookshelf")}, "pattern": ["SSS", " B ", " S "], "result": {"id": N(f"{w_}_lectern")}})
        R(f"{w_}_composter", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": slab}, "pattern": ["S S", "S S", "SSS"], "result": {"id": N(f"{w_}_composter")}})
        R(f"{w_}_scaffolding", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"B": "minecraft:bamboo", "S": "minecraft:string", "P": P_}, "pattern": ["BPB", "BSB", "B B"], "result": {"id": N(f"{w_}_scaffolding"), "count": 6}})
        R(f"{w_}_smoker", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"L": log, "F": "minecraft:furnace"}, "pattern": [" L ", "LFL", " L "], "result": {"id": N(f"{w_}_smoker")}})
        R(f"{w_}_campfire", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": "minecraft:stick", "C": "#minecraft:coals", "L": log}, "pattern": [" S ", "SCS", "LLL"], "result": {"id": N(f"{w_}_campfire")}})
        R(f"{w_}_soul_campfire", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"S": "minecraft:stick", "C": "#minecraft:soul_fire_base_blocks", "L": log}, "pattern": [" S ", "SCS", "LLL"], "result": {"id": N(f"{w_}_soul_campfire")}})
        camp += [N(f"{w_}_campfire"), N(f"{w_}_soul_campfire")]

    # ---- stone furnaces and blast furnaces ----
    def stone_tone(ref):
        def f(im, name):
            return vanilla.ramp_map(im, ref, lambda p: (max(p[:3]) - min(p[:3])) < 28 and p[3] > 0)
        return f
    for fam, S_ in gen_stone.STONES.items():
        if fam == "stone": continue
        refp = f"{ASSETS}/textures/block/{fam}_cobbled.png"
        if not os.path.exists(refp): continue
        ref = Image.open(refp).convert("RGBA").crop((0, 0, 16, 16))
        tone = stone_tone(ref); nm = S_["name"]
        for kind, vid, suffix, factory in (("furnace", "furnace", "Furnace", "WorkstationBlocks.StoneFurnace::new"), ("blast_furnace", "blast_furnace", "Blast Furnace", "WorkstationBlocks.StoneBlast::new")):
            bid = f"{fam}_{kind}"
            if variants.clone(vid, bid, tone, f"{nm} {suffix}"): add_entry(bid, kind, vid, factory, "FURNACES" if kind == "furnace" else "BLAST_FURNACES", pick=True)
        R(f"{fam}_furnace", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"C": N(f"{fam}_cobbled")}, "pattern": ["CCC", "C C", "CCC"], "result": {"id": N(f"{fam}_furnace")}})
        R(f"{fam}_blast_furnace", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"I": "minecraft:iron_ingot", "F": N(f"{fam}_furnace"), "S": N(f"{fam}_polished")}, "pattern": ["III", "IFI", "SSS"], "result": {"id": N(f"{fam}_blast_furnace")}})

# Oak has its own versions too: the vanilla recipes now produce them (the vanilla items are hidden from the creative tabs).
import shutil
for kind in KINDS:
    src = f"{DATA}/recipe/oak_{kind}.json"
    if os.path.exists(src):
        os.makedirs(f"{MC}/recipe", exist_ok=True); shutil.copy(src, f"{MC}/recipe/{kind}.json")

merge_tag(f"{MC}/tags/block/mineable/axe.json", mine_axe)
merge_tag(f"{MC}/tags/block/mineable/pickaxe.json", mine_pick)
merge_tag(f"{MC}/tags/block/campfires.json", camp)
merge_tag(f"{MC}/tags/block/climbable.json", [b for b in mine_axe if b.endswith("_scaffolding")])

# ---- Java registration ----
groups = ["LECTERNS", "SMOKERS", "CAMPFIRES", "FURNACES", "BLAST_FURNACES"]
lines = []
for bid, factory, vconst, group, kind in java:
    if kind == "scaffolding":
        lines.append(f'        scaffolding("{bid}", () -> BlockBehaviour.Properties.ofFullCopy(Blocks.{vconst}));')
    else:
        g = f', {group}' if group else ', null'
        lines.append(f'        add("{bid}", {factory}, () -> BlockBehaviour.Properties.ofFullCopy(Blocks.{vconst}){g});')
w(f"{JAVA_DIR}/GeneratedWorkstations.java", f"""package com.vanillaplus;
// GENERATED by tools/gen_workstations.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.item.ScaffoldingBlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedWorkstations {{
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();
{chr(10).join(f"    public static final List<DeferredBlock<Block>> {g} = new ArrayList<>();" for g in groups)}

    private GeneratedWorkstations() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    private static DeferredBlock<Block> add(String id, Function<BlockBehaviour.Properties, Block> factory,
                                            Supplier<BlockBehaviour.Properties> props, List<DeferredBlock<Block>> group) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, factory, props);
        ModItems.ITEMS.registerSimpleBlockItem(b);
        ALL.add(b);
        if (group != null) group.add(b);
        return b;
    }}

    private static void scaffolding(String id, Supplier<BlockBehaviour.Properties> props) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, WorkstationBlocks.Scaffold::new, props);
        ModItems.ITEMS.registerItem(id, p -> new ScaffoldingBlockItem(b.get(), p.useBlockDescriptionPrefix()));
        ALL.add(b);
    }}

    static {{
{chr(10).join(lines)}
    }}
}}
""")
print("workstations:", len(java))
