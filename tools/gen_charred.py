#!/usr/bin/env python3
"""Charred wood: a black, non-flammable wood type with a full block set (log, stripped log, wood, stripped wood,
planks, slab, stairs, fence, fence gate, door, trapdoor, button, pressure plate). Run: python3 tools/gen_charred.py"""
from common import *
import vanilla

def h(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
CH = [tuple(int(v_ * .5) for v_ in h(c)[:3]) + (255,) for c in ("171615", "24221f", "322f2b", "443f3a", "5a544d")]   # char black -> ash grey, 50% darker   # char black -> ash grey
EMBER = CH[1]   # no orange ember pixels
os.makedirs(f"{ASSETS}/textures/block", exist_ok=True); os.makedirs(f"{ASSETS}/textures/item", exist_ok=True)

def _old_planks(r):
    im = Image.new("RGBA", (16, 16)); tones = [r.choice(CH[1:4]) for _ in range(4)]
    for y in range(16):
        for x in range(16):
            c = tones[y // 4]
            if y % 4 == 3: c = CH[0]
            elif r.random() < .16: c = r.choice(CH[1:5])
            im.putpixel((x, y), c)
    return im


def _ch(name, folder="block", contrast=1.1):
    t = vanilla.tex(name, folder)
    return vanilla.retone(t, CH[3][:3], contrast) if t is not None else None

def planks(r): return _ch("oak_planks") or _old_planks(r)

def _old_log_side(r, stripped):
    im = Image.new("RGBA", (16, 16))
    for x in range(16):
        col = r.choice(CH[0:3] if not stripped else CH[1:4])
        for y in range(16):
            c = col if r.random() > .25 else r.choice(CH[0:4])
            if not stripped and r.random() < .015: c = EMBER
            im.putpixel((x, y), c)
    if not stripped:
        for _ in range(5):
            x, y = r.randint(0, 15), r.randint(0, 9)
            for k in range(r.randint(3, 6)): im.putpixel((x, y + k), CH[0])
    return im


def log_side(r, stripped):
    im = _ch("stripped_oak_log" if stripped else "oak_log")
    if im is None: return _old_log_side(r, stripped)
    if not stripped:
        for _ in range(3): im.putpixel((r.randint(0, 15), r.randint(0, 15)), EMBER)
    return im

def _old_log_top(r, stripped):
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.5: c = CH[1] if not stripped else CH[3]
            else: c = CH[2 + int(d) % 2] if d > 1.5 else CH[4]
            im.putpixel((x, y), c)
    return im


def log_top(r, stripped): return _ch("stripped_oak_log_top" if stripped else "oak_log_top") or _old_log_top(r, stripped)

def _old_door_top(r):
    im = planks(r)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, CH[0])
    for (x0, y0) in ((3, 3), (9, 3), (3, 8), (9, 8)):
        for dx in range(4):
            for dy in range(3): im.putpixel((x0 + dx, y0 + dy), CH[0] if (dx + dy) % 2 else h("0c0b0b"))
    return im


def door_top(r): return _ch("oak_door_top") or _old_door_top(r)

def _old_door_bottom(r):
    im = planks(r)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, CH[0])
    for i in range(3, 13):
        for p in ((i, 3), (i, 12), (3, i), (12, i)): im.putpixel(p, CH[0])
    for p in ((13, 7), (13, 8), (14, 7), (14, 8)): im.putpixel(p, CH[4])
    return im


def door_bottom(r): return _ch("oak_door_bottom") or _old_door_bottom(r)

def _old_door_item(r):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(1, 15):
        for x in range(4, 12):
            im.putpixel((x, y), CH[0] if (x in (4, 11) or y in (1, 14)) else CH[2] if y < 8 else CH[3])
    for (x0, y0) in ((5, 2), (8, 2), (5, 5), (8, 5)):
        for dx in range(2):
            for dy in range(2): im.putpixel((x0 + dx, y0 + dy), h("0c0b0b"))
    im.putpixel((9, 8), CH[4]); im.putpixel((9, 9), CH[4])
    return im


def door_item(r): return _ch("oak_door", "item") or _old_door_item(r)

def _old_trapdoor(r):
    im = planks(r)
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)): im.putpixel(p, CH[0])
    for i in range(1, 15):
        for k in (5, 10): im.putpixel((k, i), CH[0]); im.putpixel((i, k), CH[0])
    return im


def trapdoor(r): return _ch("oak_trapdoor") or _old_trapdoor(r)

lang, java, stripmap = {}, [], {}
tags = {k: [] for k in ("logs", "planks", "slabs", "stairs", "fences", "fence_gates", "doors", "trapdoors", "buttons", "pressure_plates", "axe")}
def T(name, im): im.save(f"{ASSETS}/textures/block/{name}.png")
def blk(i, name, kind): lang[f"block.{MOD}.{i}"] = name; tags["axe"].append(N(i))
def reg(line): java.append(line)
OAK = lambda part: f'Vanilla.block("oak_{part}")'

r = rnd("charred")
T("charred_planks", planks(r))
T("charred_log", log_side(r, False)); T("charred_log_top", log_top(r, False))
T("stripped_charred_log", log_side(r, True)); T("stripped_charred_log_top", log_top(r, True))
T("charred_door_top", door_top(r)); T("charred_door_bottom", door_bottom(r)); door_item(r).save(f"{ASSETS}/textures/item/charred_door.png")
T("charred_trapdoor", trapdoor(r))
P = f"{MOD}:block/charred_planks"

def cube(i):
    wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": P}})
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": f"{MOD}:block/{i}"}}}); item_def(i, f"{MOD}:block/{i}")

def pillar(i, side, top):
    wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_column", "textures": {"end": f"{MOD}:block/{top}", "side": f"{MOD}:block/{side}"}})
    m = f"{MOD}:block/{i}"
    wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"axis=y": {"model": m}, "axis=z": {"model": m, "x": 90}, "axis=x": {"model": m, "x": 90, "y": 90}}})
    item_def(i, m)

# planks
cube("charred_planks"); loot_self("charred_planks"); blk("charred_planks", "Charred Planks", "planks"); tags["planks"].append(N("charred_planks"))
reg(f'        add("charred_planks", Block::new, () -> BlockBehaviour.Properties.ofFullCopy({OAK("planks")}));')
# logs / wood
for i, name, side, top, strip in (("charred_log", "Charred Log", "charred_log", "charred_log_top", "stripped_charred_log"),
                                  ("stripped_charred_log", "Stripped Charred Log", "stripped_charred_log", "stripped_charred_log_top", None),
                                  ("charred_wood", "Charred Wood", "charred_log", "charred_log", "stripped_charred_wood"),
                                  ("stripped_charred_wood", "Stripped Charred Wood", "stripped_charred_log", "stripped_charred_log", None)):
    pillar(i, side, top); loot_self(i); blk(i, name, "log"); tags["logs"].append(N(i))
    if strip: stripmap[i] = strip
    reg(f'        add("{i}", RotatedPillarBlock::new, () -> BlockBehaviour.Properties.ofFullCopy({OAK("log")}));')
R("charred_planks_from_log", {"type": "minecraft:crafting_shapeless", "category": "building",
    "ingredients": ["#" + f"{MOD}:charred_logs"], "result": {"id": N("charred_planks"), "count": 4}})
R("charred_wood_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"L": N("charred_log")}, "pattern": ["LL", "LL"], "result": {"id": N("charred_wood"), "count": 3}})
R("stripped_charred_wood_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": {"L": N("stripped_charred_log")}, "pattern": ["LL", "LL"], "result": {"id": N("stripped_charred_wood"), "count": 3}})
# slab
tx = {"bottom": P, "top": P, "side": P}
wj(f"{ASSETS}/models/block/charred_slab.json", {"parent": "minecraft:block/slab", "textures": tx})
wj(f"{ASSETS}/models/block/charred_slab_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
wj(f"{ASSETS}/blockstates/charred_slab.json", {"variants": {"type=bottom": {"model": f"{MOD}:block/charred_slab"}, "type=top": {"model": f"{MOD}:block/charred_slab_top"}, "type=double": {"model": f"{MOD}:block/charred_planks"}}})
item_def("charred_slab", f"{MOD}:block/charred_slab"); loot_self("charred_slab", double_slab=True); blk("charred_slab", "Charred Slab", "slab"); tags["slabs"].append(N("charred_slab"))
reg(f'        add("charred_slab", SlabBlock::new, () -> BlockBehaviour.Properties.ofFullCopy({OAK("slab")}));')
# stairs
for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
    wj(f"{ASSETS}/models/block/charred_stairs{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
wj(f"{ASSETS}/blockstates/charred_stairs.json", stairs_state(f"{MOD}:block/charred_stairs"))
item_def("charred_stairs", f"{MOD}:block/charred_stairs"); loot_self("charred_stairs"); blk("charred_stairs", "Charred Stairs", "stairs"); tags["stairs"].append(N("charred_stairs"))
reg(f'        add("charred_stairs", p -> new StairBlock(BY_ID.get("charred_planks").get().defaultBlockState(), p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("stairs")}));')
# fence
for suf, par in (("_post", "fence_post"), ("_side", "fence_side"), ("_inventory", "fence_inventory")):
    wj(f"{ASSETS}/models/block/charred_fence{suf}.json", {"parent": f"minecraft:block/{par}", "textures": {"texture": P}})
ms = [{"apply": {"model": f"{MOD}:block/charred_fence_post"}}]
for d, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
    ap = {"model": f"{MOD}:block/charred_fence_side", "uvlock": True}
    if y: ap["y"] = y
    ms.append({"when": {d: "true"}, "apply": ap})
wj(f"{ASSETS}/blockstates/charred_fence.json", {"multipart": ms})
item_def("charred_fence", f"{MOD}:block/charred_fence_inventory"); loot_self("charred_fence"); blk("charred_fence", "Charred Fence", "fence"); tags["fences"].append(N("charred_fence"))
reg(f'        add("charred_fence", FenceBlock::new, () -> BlockBehaviour.Properties.ofFullCopy({OAK("fence")}));')
# fence gate
for suf, par in (("", "template_fence_gate"), ("_open", "template_fence_gate_open"), ("_wall", "template_fence_gate_wall"), ("_wall_open", "template_fence_gate_wall_open")):
    wj(f"{ASSETS}/models/block/charred_fence_gate{suf}.json", {"parent": f"minecraft:block/{par}", "textures": {"texture": P}})
v = {}
for facing, y in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
    for wall in (False, True):
        for op in (False, True):
            m = f"{MOD}:block/charred_fence_gate" + ("_wall" if wall else "") + ("_open" if op else "")
            e = {"model": m, "uvlock": True}
            if y: e["y"] = y
            v[f"facing={facing},in_wall={str(wall).lower()},open={str(op).lower()}"] = e
wj(f"{ASSETS}/blockstates/charred_fence_gate.json", {"variants": v})
item_def("charred_fence_gate", f"{MOD}:block/charred_fence_gate"); loot_self("charred_fence_gate"); blk("charred_fence_gate", "Charred Fence Gate", "gate"); tags["fence_gates"].append(N("charred_fence_gate"))
reg(f'        add("charred_fence_gate", p -> new FenceGateBlock(WoodType.OAK, p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("fence_gate")}));')
# door
dtx = {"bottom": f"{MOD}:block/charred_door_bottom", "top": f"{MOD}:block/charred_door_top"}
for half in ("bottom", "top"):
    for hinge in ("left", "right"):
        for op in ("", "_open"):
            wj(f"{ASSETS}/models/block/charred_door_{half}_{hinge}{op}.json", {"parent": f"minecraft:block/door_{half}_{hinge}{op}", "textures": dtx})
v = {}
for facing, a in {"east": 0, "south": 90, "west": 180, "north": 270}.items():
    for half, hn in (("lower", "bottom"), ("upper", "top")):
        for hinge in ("left", "right"):
            for op in (False, True):
                m = f"{MOD}:block/charred_door_{hn}_{hinge}" + ("_open" if op else "")
                y = a if not op else ((a + 90) % 360 if hinge == "left" else (a + 270) % 360)
                e = {"model": m}
                if y: e["y"] = y
                v[f"facing={facing},half={half},hinge={hinge},open={'true' if op else 'false'}"] = e
wj(f"{ASSETS}/blockstates/charred_door.json", {"variants": v})
wj(f"{ASSETS}/models/item/charred_door.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/charred_door"}})
item_def("charred_door", f"{MOD}:item/charred_door"); loot_self("charred_door", half_lower=True); blk("charred_door", "Charred Door", "door"); tags["doors"].append(N("charred_door"))
reg(f'        DeferredBlock<Block> b_door = addBlockOnly("charred_door", p -> new DoorBlock(BlockSetType.OAK, p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("door")}));')
reg('        ALL.add(ModItems.ITEMS.registerItem("charred_door", p -> new DoubleHighBlockItem(b_door.get(), p.useBlockDescriptionPrefix())));')
# trapdoor
for suf in ("bottom", "top", "open"):
    wj(f"{ASSETS}/models/block/charred_trapdoor_{suf}.json", {"parent": f"minecraft:block/template_orientable_trapdoor_{suf}", "textures": {"texture": f"{MOD}:block/charred_trapdoor"}})
v = {}
for facing, (yb, yt) in {"north": (0, 180), "south": (180, 0), "east": (90, 270), "west": (270, 90)}.items():
    v[f"facing={facing},half=bottom,open=false"] = {"model": f"{MOD}:block/charred_trapdoor_bottom"}
    v[f"facing={facing},half=top,open=false"] = {"model": f"{MOD}:block/charred_trapdoor_top"}
    e = {"model": f"{MOD}:block/charred_trapdoor_open"}
    if yb: e["y"] = yb
    v[f"facing={facing},half=bottom,open=true"] = e
    e = {"model": f"{MOD}:block/charred_trapdoor_open", "x": 180}
    if yt: e["y"] = yt
    v[f"facing={facing},half=top,open=true"] = e
wj(f"{ASSETS}/blockstates/charred_trapdoor.json", {"variants": v})
item_def("charred_trapdoor", f"{MOD}:block/charred_trapdoor_bottom"); loot_self("charred_trapdoor"); blk("charred_trapdoor", "Charred Trapdoor", "trapdoor"); tags["trapdoors"].append(N("charred_trapdoor"))
reg(f'        add("charred_trapdoor", p -> new TrapDoorBlock(BlockSetType.OAK, p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("trapdoor")}));')
# button
for suf, par in (("", "button"), ("_pressed", "button_pressed"), ("_inventory", "button_inventory")):
    wj(f"{ASSETS}/models/block/charred_button{suf}.json", {"parent": f"minecraft:block/{par}", "textures": {"texture": P}})
v = {}
for face, xr in (("floor", 0), ("wall", 90), ("ceiling", 180)):
    ys = {"floor": {"east": 90, "north": 0, "south": 180, "west": 270},
          "wall": {"east": 90, "north": 0, "south": 180, "west": 270},
          "ceiling": {"east": 270, "north": 180, "south": 0, "west": 90}}[face]
    for facing, y in ys.items():
        for powered in (False, True):
            e = {"model": f"{MOD}:block/charred_button" + ("_pressed" if powered else "")}
            if xr: e["x"] = xr
            if y: e["y"] = y
            if face == "wall": e["uvlock"] = True
            v[f"face={face},facing={facing},powered={str(powered).lower()}"] = e
wj(f"{ASSETS}/blockstates/charred_button.json", {"variants": v})
item_def("charred_button", f"{MOD}:block/charred_button_inventory"); loot_self("charred_button"); blk("charred_button", "Charred Button", "button"); tags["buttons"].append(N("charred_button"))
reg(f'        add("charred_button", p -> new ButtonBlock(BlockSetType.OAK, 30, p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("button")}));')
# pressure plate
wj(f"{ASSETS}/models/block/charred_pressure_plate.json", {"parent": "minecraft:block/pressure_plate_up", "textures": {"texture": P}})
wj(f"{ASSETS}/models/block/charred_pressure_plate_down.json", {"parent": "minecraft:block/pressure_plate_down", "textures": {"texture": P}})
wj(f"{ASSETS}/blockstates/charred_pressure_plate.json", {"variants": {"powered=false": {"model": f"{MOD}:block/charred_pressure_plate"}, "powered=true": {"model": f"{MOD}:block/charred_pressure_plate_down"}}})
item_def("charred_pressure_plate", f"{MOD}:block/charred_pressure_plate"); loot_self("charred_pressure_plate"); blk("charred_pressure_plate", "Charred Pressure Plate", "plate"); tags["pressure_plates"].append(N("charred_pressure_plate"))
reg(f'        add("charred_pressure_plate", p -> new PressurePlateBlock(BlockSetType.OAK, p), () -> BlockBehaviour.Properties.ofFullCopy({OAK("pressure_plate")}));')

# recipes
def sh(res, pat, key, n): R(f"{res}_crafting", {"type": "minecraft:crafting_shaped", "category": "building", "key": key, "pattern": pat, "result": {"id": N(res), "count": n}})
PL = {"P": N("charred_planks")}
sh("charred_slab", ["PPP"], PL, 6); sh("charred_stairs", ["P  ", "PP ", "PPP"], PL, 4)
sh("charred_fence", ["PSP", "PSP"], {"P": N("charred_planks"), "S": "minecraft:stick"}, 3)
sh("charred_fence_gate", ["SPS", "SPS"], {"P": N("charred_planks"), "S": "minecraft:stick"}, 1)
sh("charred_door", ["PP", "PP", "PP"], PL, 3); sh("charred_trapdoor", ["PPP", "PPP"], PL, 2); sh("charred_pressure_plate", ["PP"], PL, 1)
R("charred_button_crafting", {"type": "minecraft:crafting_shapeless", "category": "redstone", "ingredients": [N("charred_planks")], "result": {"id": N("charred_button"), "count": 1}})

# charred logs come from cooking logs over a campfire
R("charred_log_campfire_cooking", {"type": "minecraft:campfire_cooking", "category": "blocks", "ingredient": "#minecraft:logs_that_burn",
                                   "result": {"id": N("charred_log")}, "experience": 0.15, "cookingtime": 600})

# tags (block + item)
M = f"{MC}/tags"
wj(f"{DATA}/tags/block/charred_logs.json", {"values": tags["logs"]}); wj(f"{DATA}/tags/item/charred_logs.json", {"values": tags["logs"]})
for name, key in (("logs", "logs"), ("planks", "planks"), ("wooden_slabs", "slabs"), ("wooden_stairs", "stairs"), ("wooden_fences", "fences"),
                  ("fence_gates", "fence_gates"), ("wooden_doors", "doors"), ("wooden_trapdoors", "trapdoors"),
                  ("wooden_buttons", "buttons"), ("wooden_pressure_plates", "pressure_plates")):
    merge_tag(f"{M}/block/{name}.json", tags[key]); merge_tag(f"{M}/item/{name}.json", tags[key])
for name, key in (("slabs", "slabs"), ("stairs", "stairs")):
    merge_tag(f"{M}/block/{name}.json", tags[key]); merge_tag(f"{M}/item/{name}.json", tags[key])
for name, key in (("doors", "doors"), ("trapdoors", "trapdoors")):
    merge_tag(f"{M}/block/{name}.json", tags[key]); merge_tag(f"{M}/item/{name}.json", tags[key])
merge_tag(f"{M}/block/mineable/axe.json", tags["axe"])
merge_lang(lang)

smap = "\n".join(f'        STRIPPED.put("{k}", "{v}");' for k, v in stripmap.items())
w(f"{JAVA_DIR}/GeneratedCharred.java", f"""package com.vanillaplus;

// GENERATED by tools/gen_charred.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.PressurePlateBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedCharred {{
    public static final List<ItemLike> ALL = new ArrayList<>();
    private static final Map<String, DeferredBlock<Block>> BY_ID = new HashMap<>();
    private static final Map<String, String> STRIPPED = new HashMap<>();

    private GeneratedCharred() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    /** The stripped version of a charred log/wood block, or null. */
    public static Block stripped(Block block) {{
        Identifier key = BuiltInRegistries.BLOCK.getKey(block);
        if (!VanillaPlus.MODID.equals(key.getNamespace())) return null;
        String to = STRIPPED.get(key.getPath());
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

    /** For the door: the block is registered here, its item (a DoubleHighBlockItem) separately. */
    private static DeferredBlock<Block> addBlockOnly(String id, Function<BlockBehaviour.Properties, Block> factory,
                                                     Supplier<BlockBehaviour.Properties> props) {{
        return ModBlocks.BLOCKS.registerBlock(id, factory, props);
    }}

    static {{
{smap}
{chr(10).join(java)}
    }}
}}
""")
print("charred wood: 13 blocks")
