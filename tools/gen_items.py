#!/usr/bin/env python3
"""Hand-registered items/blocks: wither bone, withered bone meal, wither bone block, elytra chestplate.
(The Java side lives in ModItems.java / ModBlocks.java / WitheredBoneMealItem.java.)
Run:  python3 tools/gen_items.py   (after the other generators)"""
from common import *
import vanilla

lang = {}
TEX_I = f"{ASSETS}/textures/item"; TEX_B = f"{ASSETS}/textures/block"
os.makedirs(TEX_I, exist_ok=True); os.makedirs(TEX_B, exist_ok=True)

def h(s, a=255): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (a,)
def flat_item(i, name):
    wj(f"{ASSETS}/models/item/{i}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{i}"}})
    item_def(i, f"{MOD}:item/{i}"); lang[f"item.{MOD}.{i}"] = name

# ---------- wither bone (dark bone, diagonal) ----------
r = rnd("wither_bone"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
OUT, BASE, LIGHT, DARK = h("17171b"), h("3d3d45"), h("5a5a66"), h("2a2a31")
cells = {}
for k in range(10):
    x, y = 3 + k, 12 - k
    cells[(x, y)] = BASE; cells[(x+1, y)] = LIGHT if k % 3 else BASE; cells[(x, y+1)] = DARK
for (cx, cy) in ((2, 12), (3, 13), (2, 13), (12, 2), (13, 3), (13, 2), (4, 13), (1, 13), (11, 1), (14, 2)):
    cells.setdefault((cx, cy), LIGHT if r.random() < .5 else BASE)
for p, c in cells.items():
    if 0 <= p[0] < 16 and 0 <= p[1] < 16: im.putpixel(p, c)
for p in list(cells):
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (p[0]+d[0], p[1]+d[1])
        if 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in cells: im.putpixel(q, OUT)
im = (vanilla.retone(vanilla.tex("bone", "item"), (60, 58, 60), 1.1) if vanilla.tex("bone", "item") is not None else im)
im.save(f"{TEX_I}/wither_bone.png"); flat_item("wither_bone", "Wither Bone")

# ---------- withered bone meal (pile of dark powder) ----------
r = rnd("withered_bone_meal"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
for y in range(16):
    for x in range(16):
        d = ((x-7.5)/5.5)**2 + ((y-9)/4.2)**2
        if d < 1 + r.uniform(-.25, .25):
            im.putpixel((x, y), r.choice((DARK, BASE, BASE, LIGHT)))
solid = [(x, y) for x in range(16) for y in range(16) if im.getpixel((x, y))[3]]
for (x, y) in solid:
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (x+dx, y+dy)
        if 0 <= q[0] < 16 and 0 <= q[1] < 16 and im.getpixel(q)[3] == 0: im.putpixel(q, OUT)
im = (vanilla.retone(vanilla.tex("bone_meal", "item"), (70, 66, 72), 1.1) if vanilla.tex("bone_meal", "item") is not None else im)
im.save(f"{TEX_I}/withered_bone_meal.png"); flat_item("withered_bone_meal", "Withered Bone Meal")

# ---------- wither bone block ----------
r = rnd("wither_bone_block"); side = Image.new("RGBA", (16, 16))
for y in range(16):
    for x in range(16):
        c = r.choice((DARK, BASE, BASE, BASE, LIGHT))
        if x in (3, 4, 11, 12): c = r.choice((LIGHT, LIGHT, BASE))
        if x in (7, 8): c = r.choice((DARK, DARK, OUT))
        side.putpixel((x, y), c)
side = (vanilla.retone(vanilla.tex("bone_block_side"), (62, 60, 62), 1.1) if vanilla.tex("bone_block_side") is not None else side)
side.save(f"{TEX_B}/wither_bone_block.png")
top = Image.new("RGBA", (16, 16))
for y in range(16):
    for x in range(16):
        d = max(abs(x-7.5), abs(y-7.5))
        c = LIGHT if d > 6.5 else (DARK if d > 5.5 else (BASE if d > 3.5 else r.choice((DARK, BASE, BASE))))
        top.putpixel((x, y), c)
top = (vanilla.retone(vanilla.tex("bone_block_top"), (62, 60, 62), 1.1) if vanilla.tex("bone_block_top") is not None else top)
top.save(f"{TEX_B}/wither_bone_block_top.png")
mref = f"{MOD}:block/wither_bone_block"
wj(f"{ASSETS}/models/block/wither_bone_block.json", {"parent": "minecraft:block/cube_column", "textures": {"end": mref + "_top", "side": mref}})
wj(f"{ASSETS}/blockstates/wither_bone_block.json", {"variants": {"axis=y": {"model": mref}, "axis=z": {"model": mref, "x": 90}, "axis=x": {"model": mref, "x": 90, "y": 90}}})
item_def("wither_bone_block", mref); loot_self("wither_bone_block"); lang[f"block.{MOD}.wither_bone_block"] = "Wither Bone Block"
merge_tag(f"{MC}/tags/block/mineable/pickaxe.json", [N("wither_bone_block")])

# ---------- elytra chestplates: one per chestplate type, icon = chestplate in front of the elytra wings ----------
ELY = {  # type: (display, chestplate item, vanilla equipment texture, extra layers)
    "leather": "Leather", "chainmail": "Chainmail", "copper": "Copper", "iron": "Iron", "gold": "Golden", "diamond": "Diamond", "netherite": "Netherite"}
_ely = vanilla.tex("elytra", "item")
def _two_layer(cp):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    if _ely is None or cp is None: return cp
    for y in range(16):                      # back layer: the elytra wings, pushed out and up so they peek out behind the armor
        for x in range(16):
            q = _ely.getpixel((x, y)); nx = x - 1 if x < 8 else x + 1
            if q[3] > 0 and 0 <= nx < 16 and y > 0: im.putpixel((nx, y - 1), q)
    for y in range(16):                      # front layer: the chestplate
        for x in range(16):
            q = cp.getpixel((x, y))
            if q[3] > 0: im.putpixel((x, y), q)
    return im
for _t, _n in ELY.items():
    _vn = "golden" if _t == "gold" else _t
    _cp = vanilla.tex(f"{_vn}_chestplate", "item")
    if _cp is not None and _t == "leather":    # vanilla tints the grey leather icon with the dye colour; bake the default brown
        _ov = vanilla.tex("leather_chestplate_overlay", "item")
        _cp = vanilla.tint(_cp, (255, 255, 255), (160, 101, 64))
        if _ov is not None:
            for y in range(16):
                for x in range(16):
                    q = _ov.getpixel((x, y))
                    if q[3] > 0: _cp.putpixel((x, y), q)
    im = _two_layer(_cp) if _cp is not None else Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    i = f"{_t}_elytra_chestplate"
    im.save(f"{TEX_I}/{i}.png"); flat_item(i, f"{_n} Elytra Chestplate")
    wearable = {"texture": f"minecraft:{_t}"}
    layer = [{"texture": "minecraft:leather", "dyeable": {"color_when_undyed": 10511680}}, {"texture": "minecraft:leather_overlay"}] if _t == "leather" else [wearable]
    wj(f"{ASSETS}/equipment/{i}.json", {"layers": {"humanoid": layer, "wings": [{"texture": "minecraft:elytra", "use_player_texture": True}]}})
    R(f"{i}_crafting", {"type": "minecraft:crafting_shaped", "category": "equipment",
        "key": {"P": "minecraft:phantom_membrane", "C": f"minecraft:{_vn}_chestplate", "E": "minecraft:elytra", "S": "minecraft:echo_shard", "N": "minecraft:nether_star"},
        "pattern": ["PCP", "PEP", "SNS"], "result": {"id": N(i), "count": 1}})

# ---------- recipes ----------
R("wither_bone_to_meal", {"type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": [N("wither_bone")], "result": {"id": N("withered_bone_meal"), "count": 3}})
R("wither_bone_block_crafting", {"type": "minecraft:crafting_shaped", "category": "building",
    "key": {"M": N("withered_bone_meal")}, "pattern": ["MMM", "MMM", "MMM"], "result": {"id": N("wither_bone_block"), "count": 1}})
R("withered_bone_meal_from_block", {"type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": [N("wither_bone_block")], "result": {"id": N("withered_bone_meal"), "count": 9}})

# ---------- wither skeletons drop wither bones ----------
LOOT = {"type": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
        "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}
def up_to(n): return {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0, "max": n}}
wj(f"{MC}/loot_table/entities/wither_skeleton.json", {"type": "minecraft:entity", "pools": [
    {"rolls": 1, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:coal", "modifier": [up_to(1), LOOT]}]},
    {"rolls": 1, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:bone", "modifier": [up_to(2), LOOT]}]},
    {"rolls": 1, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": N("wither_bone"), "modifier": [up_to(2), LOOT]}]},
    {"rolls": 1, "bonus_rolls": 0.0,
     "condition": {"type": "minecraft:all_of", "terms": [
         {"type": "minecraft:killed_by_player"},
         {"type": "minecraft:random_chance_with_enchanted_bonus", "enchantment": "minecraft:looting",
          "unenchanted_chance": 0.025, "enchanted_chance": {"type": "minecraft:linear", "base": 0.035, "per_level_above_first": 0.01}}]},
     "entries": [{"type": "minecraft:item", "name": "minecraft:wither_skeleton_skull"}]}]})

# ---------- multitool ----------
im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
HANDLE, HANDLE_D = h("7a5430"), h("4d3320")
D1, D2, D3 = h("4fe0d6"), h("2aa8a0"), h("167a74")
for k in range(10):                          # handle, bottom-left to upper-right
    im.putpixel((2 + k, 13 - k), HANDLE); im.putpixel((3 + k, 13 - k), HANDLE_D)
for (x, y) in ((9, 4), (10, 3), (11, 2), (12, 2), (13, 3), (14, 4), (14, 5), (13, 4), (12, 3), (10, 4), (11, 3)):   # pick head
    im.putpixel((x, y), D1 if y < 4 else D2)
for (x, y) in ((11, 5), (12, 5), (12, 6), (13, 6), (13, 7), (12, 7), (11, 6)):                                      # axe blade
    im.putpixel((x, y), D2 if y < 6 else D3)
for (x, y) in ((9, 6), (9, 7), (8, 7), (8, 8), (9, 8)):                                                              # shovel tip
    im.putpixel((x, y), D3)
_pk, _ax = vanilla.tex("diamond_pickaxe", "item"), vanilla.tex("diamond_axe", "item")
if _pk is not None and _ax is not None:   # a pickaxe with an axe blade added inside the head
    im = _pk.copy()
    for y in range(16):
        for x in range(16):
            q = _ax.getpixel((x, y))
            if im.getpixel((x, y))[3] == 0 and q[3] > 0 and q[1] > q[0] + 25 and q[2] > q[0] + 15: im.putpixel((x, y), q)
im.save(f"{TEX_I}/multitool.png"); flat_item("multitool", "Multitool")
R("multitool_crafting", {"type": "minecraft:crafting_shapeless", "category": "equipment",
    "ingredients": ["minecraft:diamond_pickaxe", "minecraft:diamond_axe", "minecraft:diamond_shovel", "minecraft:diamond_hoe", "minecraft:netherite_ingot"],
    "result": {"id": N("multitool"), "count": 1}})

# ---------- bark ----------
r = rnd("bark"); im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
BK, BK_D, BK_L = h("6b4a2b"), h("45301c"), h("8a6540")
for (cx, cy, w_, h_) in ((2, 3, 6, 9), (8, 2, 5, 8), (6, 8, 7, 6)):          # three curled bark pieces
    for y in range(cy, cy + h_):
        for x in range(cx, cx + w_):
            c = BK_L if x == cx else BK_D if (x == cx + w_ - 1 or y == cy + h_ - 1) else r.choice((BK, BK, BK_D))
            im.putpixel((x, y), c)
im.save(f"{TEX_I}/bark.png"); flat_item("bark", "Bark")
R("paper_from_bark", {"type": "minecraft:crafting_shaped", "category": "misc", "key": {"B": N("bark")}, "pattern": ["BBB"],
                      "result": {"id": "minecraft:paper", "count": 3}})

merge_lang(lang)
print("items: wither bone, withered bone meal, wither bone block, elytra chestplate")
