#!/usr/bin/env python3
"""Generates the stone families (marble, limestone): textures, models, blockstates, loot tables,
recipes, tags, worldgen and the Java registration file GeneratedBlocks.java.
Run from the project root AFTER tools/generate.py:   python3 tools/gen_stone.py
To add a stone type, add an entry to STONES and re-run."""
import json, os, random, math, hashlib
from PIL import Image
import vanilla
from common import loot_self as _loot

MOD = "vanillaplus"
RES = "src/main/resources"
ASSETS = f"{RES}/assets/{MOD}"
DATA = f"{RES}/data/{MOD}"
MC = f"{RES}/data/minecraft"
JAVA = "src/main/java/com/vanillaplus/GeneratedBlocks.java"

def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)

# pal = deep, dark, mid, light, lighter
def P(*cols): return [hx(c) for c in cols]
STONES = {
    # new stones (own natural block + worldgen)
    "marble":     dict(name="Marble",     new=True, pal=P("a9a6a0", "cfccc5", "e4e2dc", "f0eee9", "fbfaf7"), face="creeper",  map="QUARTZ", size=64, count=3),
    "limestone":  dict(name="Limestone",  new=True, pal=P("b3a47e", "cbbd97", "dfd3b0", "ebe2c6", "f4eedb"), face="skeleton", map="SAND",   size=56, count=3),
    # vanilla stones (variants are made from the vanilla block)
    "stone":      dict(name="Stone",      base="minecraft:stone",      pal=P("5a5a5a", "6b6b6b", "7d7d7d", "8f8f8f", "a0a0a0"), face="zombie",   map="STONE"),
    "granite":    dict(name="Granite",    base="minecraft:granite",    pal=P("6f4a3d", "85594a", "9a6b5b", "ae7c6a", "c0907c"), face="pig",      map="DIRT"),
    "diorite":    dict(name="Diorite",    base="minecraft:diorite",    pal=P("8f8f8f", "a5a5a5", "bdbdbd", "d0d0d0", "e2e2e2"), face="spider",   map="QUARTZ"),
    "andesite":   dict(name="Andesite",   base="minecraft:andesite",   pal=P("6a6a68", "7a7a78", "898987", "999997", "a9a9a7"), face="enderman", map="STONE"),
    "deepslate":  dict(name="Deepslate",  base="minecraft:deepslate",  pal=P("2c2c30", "38383d", "47474c", "57575c", "67676c"), face="villager", map="DEEPSLATE"),
    "tuff":       dict(name="Tuff",       base="minecraft:tuff",       pal=P("4f5348", "5f6358", "6e7266", "7e8276", "8e9286"), face="blaze",    map="TERRACOTTA_GRAY"),
    "blackstone": dict(name="Blackstone", base="minecraft:blackstone", pal=P("1b171c", "262126", "312b32", "3d363e", "4a424b"), face="piglin",   map="COLOR_BLACK"),
    "calcite":    dict(name="Calcite",    base="minecraft:calcite",    pal=P("c7c4b8", "d8d5ca", "e8e6dd", "f2f0e9", "fbfaf6"), face="creeper",  map="TERRACOTTA_WHITE"),
    "smooth_basalt": dict(name="Smooth Basalt", base="minecraft:smooth_basalt", pal=P("232226", "2b2a2f", "343338", "3e3d42", "49484e"), face="skeleton", map="COLOR_BLACK"),
    "end_stone":  dict(name="End Stone",  base="minecraft:end_stone",  pal=P("c9c7a0", "d6d4ab", "e2e0b4", "ece8c0", "f4f1cb"), face="spider",   map="SAND"),
    "netherrack": dict(name="Netherrack", base="minecraft:netherrack", pal=P("5a2323", "6c2b2b", "7e3434", "914040", "a44c4c"), face="ghast",    map="NETHER"),
    "nether_brick":     dict(name="Nether",     base="minecraft:nether_bricks",     pal=P("1e0f12", "2a1519", "30181c", "3d1f24", "4a272d"), face="skeleton", map="NETHER"),
    "red_nether_brick": dict(name="Red Nether", base="minecraft:red_nether_bricks", pal=P("2a0304", "3a0405", "440507", "52070a", "60090c"), face="blaze", map="NETHER"),
    "purpur":           dict(name="Purpur",     base="minecraft:purpur_block",      pal=P("8a618a", "9c709c", "ac7bac", "bb8bbb", "ca9bca"), face="enderman", map="COLOR_MAGENTA"),
}
# Mid tones of the vanilla families come from the real vanilla textures, so the new shapes match their base block.
_VBASE = {"nether_brick": "nether_bricks", "red_nether_brick": "red_nether_bricks", "purpur": "purpur_block"}
def _retune_from_vanilla():
    for k, S_ in STONES.items():
        if S_.get("new"): continue
        t_ = vanilla.tex(_VBASE.get(k, k))
        if t_ is None: continue
        m_ = vanilla.median_color(t_)[:3]
        if k == "blackstone": m_ = (40, 37, 38)   # neutral dark grey (the raw median skews brown)
        S_["pal"] = [tuple(min(255, int(c * f)) for c in m_) + (255,) for f in (.62, .8, 1.0, 1.15, 1.3)]
SHAPES = ["rough", "cobbled", "large_bricks", "small_bricks", "tiles", "pillar", "chiseled", "cut", "polished"]
STATES = [None, "mossy", "cracked"]
DERIVE_SHAPES = {None, "rough", "cobbled", "large_bricks", "small_bricks", "tiles", "cut", "polished"}

_retune_from_vanilla()

FACES = {
    "creeper":  ["........", ".XX..XX.", ".XX..XX.", "...XX...", "..XXXX..", "..XXXX..", "..X..X..", "........"],
    "skeleton": ["........", ".XX..XX.", ".XX..XX.", "...XX...", "........", ".X.XX.X.", ".XXXXXX.", "........"],
    "zombie":   ["........", ".XX..XX.", ".XX..XX.", "........", "..XXXX..", ".X....X.", "........", "........"],
    "pig":      ["........", "........", ".XX..XX.", "........", ".XXXXXX.", ".X.XX.X.", ".XXXXXX.", "........"],
    "spider":   ["X..XX..X", ".X.XX.X.", "..XXXX..", ".XX..XX.", ".XX..XX.", "..XXXX..", ".X.XX.X.", "X..XX..X"],
    "enderman": ["........", "........", "XXX..XXX", "XXX..XXX", "........", "........", "........", "........"],
    "villager": ["........", ".XX..XX.", "........", "...XX...", "...XX...", "...XX...", "........", "........"],
    "blaze":    ["........", "XX....XX", "XX....XX", "........", ".XXXXXX.", "........", "........", "........"],
    "piglin":   ["........", ".XX..XX.", "........", ".XXXXXX.", ".X.XX.X.", ".XXXXXX.", "........", "........"],
    "ghast":    ["........", ".XXXXXX.", "........", ".X....X.", "........", "...XX...", "...XX...", "........"],
}

# ---------------------------------------------------------------- helpers
def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)
def wj(path, obj): w(path, json.dumps(obj, indent=2) + "\n")
def merge_tag(path, values):
    cur = json.load(open(path))["values"] if os.path.exists(path) else []
    wj(path, {"replace": False, "values": sorted(set(cur) | set(values))})
def rnd(seed): return random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))
def darker(c, k): return (int(c[0]*k), int(c[1]*k), int(c[2]*k), 255)

def speck(r, pal, wts):
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), r.choices(pal, wts)[0])
    return im

def fnoise(r, gx, gy):
    """Tileable value noise on 16x16: random grid gx*gy, smoothly interpolated. Values 0..1."""
    grid = [[r.random() for _ in range(gx)] for _ in range(gy)]
    out = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            fx, fy = x * gx / 16.0, y * gy / 16.0
            x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
            tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            a = grid[y0 % gy][x0 % gx]; b = grid[y0 % gy][(x0 + 1) % gx]
            c = grid[(y0 + 1) % gy][x0 % gx]; d = grid[(y0 + 1) % gy][(x0 + 1) % gx]
            out[y][x] = (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
    return out

def field(r, gx=4, gy=4, jitter=.2):
    f1, f2 = fnoise(r, gx, gy), fnoise(r, gx * 2, gy * 2)
    return [[min(1, max(0, .62 * f1[y][x] + .38 * f2[y][x] + r.uniform(-jitter, jitter))) for x in range(16)] for y in range(16)]

def quant(v, pal, lo=1, hi=3):
    """Map 0..1 to a palette index in [lo, hi], keeping the extremes rare."""
    n = hi - lo + 1
    i = lo + min(n - 1, int(v * n))
    if v < .06 and lo > 0: i = lo - 1
    elif v > .94 and hi < len(pal) - 1: i = hi + 1
    return pal[i]

def grain(r, pal, gx=4, gy=4, lo=1, hi=3, jitter=.2):
    f = field(r, gx, gy, jitter)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), quant(f[y][x], pal, lo, hi))
    return im

# ---------------------------------------------------------------- textures
def tex_natural(r, stone, pal):
    if stone == "marble":
        im = grain(r, pal, 4, 4, 2, 3, .14)
        for _ in range(2):  # thin veins running diagonally
            x, y = r.randint(0, 15), r.randint(0, 15)
            for _ in range(r.randint(10, 15)):
                im.putpixel((x % 16, y % 16), pal[1])
                if r.random() < .5: im.putpixel(((x + 1) % 16, y % 16), pal[2])
                x += 1; y += r.choice((0, 1, 1))
        return im
    return grain(r, pal, 2, 4, 1, 3, .22)  # stretched horizontally: slight strata

def polished(r, pal):
    return grain(r, pal, 4, 4, 2, 3, .16)

def cobble(r, pal, mortar):
    pts = [(r.uniform(0, 16), r.uniform(0, 16)) for _ in range(10)]
    tone = [r.uniform(.25, .85) for _ in pts]
    f = field(r, 4, 4, .1)
    def dist(x, y, p):
        return min((math.hypot(x+.5-(p[0]+dx), y+.5-(p[1]+dy)), dx, dy) for dx in (-16, 0, 16) for dy in (-16, 0, 16))
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            ds = sorted((dist(x, y, p)[0], i) for i, p in enumerate(pts))
            (d1, i1), (d2, _) = ds[0], ds[1]
            gap = d2 - d1
            if gap < 1.0:
                im.putpixel((x, y), darker(pal[1], .8))
            else:
                v = min(1, max(0, tone[i1] * .55 + f[y][x] * .45))
                c = quant(v, pal, 1, 3)
                p = pts[i1]
                # light rim toward the upper-left of each stone, shaded toward the lower-right
                if gap < 2.4:
                    if x + .5 < p[0] % 16 + 0.5 and y + .5 < p[1] % 16 + 0.5: c = pal[min(4, pal.index(c) + 1)]
                    elif x + .5 > p[0] % 16 + 0.5 and y + .5 > p[1] % 16 + 0.5: c = pal[max(0, pal.index(c) - 1)]
                im.putpixel((x, y), c)
    return im

def bricks(r, pal, rh, bw, stag, mortar):
    f = field(r, 4, 4, .1); im = Image.new("RGBA", (16, 16)); cache = {}
    for y in range(16):
        row = y // rh
        for x in range(16):
            xs = (x + (stag if row % 2 else 0)) % 16
            if y % rh == rh - 1 or xs % bw == bw - 1:
                im.putpixel((x, y), mortar); continue
            key = (row, xs // bw)
            if key not in cache: cache[key] = r.uniform(.2, .8)
            v = min(1, max(0, cache[key] * .5 + f[y][x] * .5))
            c = quant(v, pal, 1, 3)
            if y % rh == 0 and rh >= 6: c = pal[min(4, pal.index(c) + 1)]       # lit top edge
            im.putpixel((x, y), c)
    return im

def tiles(r, pal, mortar):
    f = field(r, 4, 4, .1); im = Image.new("RGBA", (16, 16)); cache = {}
    for y in range(16):
        for x in range(16):
            tx, ty = x % 8, y % 8
            if tx == 7 or ty == 7:
                im.putpixel((x, y), mortar); continue
            key = (x // 8, y // 8)
            if key not in cache: cache[key] = r.uniform(.25, .75)
            v = min(1, max(0, cache[key] * .55 + f[y][x] * .45))
            c = quant(v, pal, 1, 3)
            if tx == 0 or ty == 0: c = pal[min(4, pal.index(c) + 1)]
            im.putpixel((x, y), c)
    return im

def pillar_side(r, pal):
    im = grain(r, pal, 2, 2, 2, 3, .12)
    for y in range(16):
        for x in (0, 5, 10):
            im.putpixel((x, y), pal[1]); im.putpixel(((x + 1) % 16, y), pal[3])
    return im

def pillar_end(r, pal):
    im = polished(r, pal)
    for i in range(1, 15):
        for p in ((i, 1), (i, 14), (1, i), (14, i)): im.putpixel(p, pal[1])
    return im

def chiseled(r, pal, face):
    im = polished(r, pal)
    for i in range(16):
        for p in ((i, 0), (0, i)): im.putpixel(p, pal[3])
        for p in ((i, 15), (15, i)): im.putpixel(p, pal[1])
    for i in range(2, 14):
        for p in ((i, 2), (i, 13), (2, i), (13, i)): im.putpixel(p, pal[1])
    for fy, row in enumerate(FACES[face]):
        for fx, ch in enumerate(row):
            if ch == "X": im.putpixel((4+fx, 4+fy), pal[0])
    return im

def cut_side(r, pal):
    im = grain(r, pal, 3, 3, 2, 3, .12)
    for x in range(16):
        im.putpixel((x, 7), pal[1]); im.putpixel((x, 8), pal[3])
    return im

def mossy(im, r):
    out = im.copy(); moss = [hx("4f6f2b"), hx("5f8236"), hx("6f9442"), hx("3f5a22")]
    centers = [(r.randint(0, 15), r.randint(0, 15), r.randint(2, 4)) for _ in range(4)]
    for y in range(16):
        for x in range(16):
            for (cx, cy, rad) in centers:
                if math.hypot(x-cx, y-cy) <= rad and r.random() < .75:
                    out.putpixel((x, y), r.choice(moss)); break
    return out

def cracked(im, r):
    out = im.copy()
    for _ in range(2):
        x, y = r.randint(0, 15), r.randint(0, 15)
        for _ in range(r.randint(10, 16)):
            c = out.getpixel((x % 16, y % 16))
            out.putpixel((x % 16, y % 16), (int(c[0]*.55), int(c[1]*.55), int(c[2]*.55), 255))
            x += r.choice((-1, 0, 1, 1)); y += r.choice((0, 1, 1))
    return out

def shape_tex(stone, shape):
    vt = v_shape(stone, shape)
    if vt: return vt
    S = STONES[stone]; pal = S["pal"]; r = rnd(f"{stone}-{shape}"); mortar = darker(pal[0], .92)
    if shape == "rough":        return grain(r, pal, 8, 8, 0, 4, .22), None
    if shape == "cobbled":      return cobble(r, pal, mortar), None
    if shape == "large_bricks": return bricks(r, pal, 8, 8, 4, mortar), None
    if shape == "small_bricks": return bricks(r, pal, 4, 8, 4, mortar), None
    if shape == "tiles":        return tiles(r, pal, mortar), None
    if shape == "polished":     return polished(r, pal), None
    if shape == "pillar":       return pillar_side(r, pal), pillar_end(r, pal)
    if shape == "chiseled":     return chiseled(r, pal, S["face"]), polished(rnd(f"{stone}-end"), pal)
    if shape == "cut":          return cut_side(r, pal), polished(rnd(f"{stone}-end"), pal)


# ---------------------------------------------------------------- vanilla-template textures
VTPL = {"rough": "light_gray_concrete_powder", "cobbled": "cobblestone", "large_bricks": "stone_bricks", "small_bricks": "bricks",
        "tiles": "deepslate_tiles", "polished": "polished_andesite", "pillar": "quartz_pillar_side", "chiseled": "chiseled_stone_bricks",
        "cut": "cut_sandstone"}

def v_shape(stone, shape):
    S = STONES[stone]; mid = S["pal"][2][:3]
    t = vanilla.tex(VTPL[shape])
    if t is None: return None
    ct = 1.0 + max(0.0, 90 - vanilla.lum(mid)) / 40.0   # dark families need extra contrast to keep the pattern readable
    side = vanilla.retone(t, mid, ct)
    end = None
    if shape == "pillar": end = vanilla.retone(vanilla.tex("quartz_pillar_top"), mid, ct)
    elif shape in ("chiseled", "cut"): end = vanilla.retone(vanilla.tex("polished_andesite"), mid, ct)
    if shape == "chiseled":  # replace the centre square with this stone's carved face
        px = [(fx, fy) for fy, row in enumerate(FACES[S["face"]]) for fx, ch in enumerate(row) if ch == "X"]
        x0, x1 = min(p[0] for p in px), max(p[0] for p in px); y0, y1 = min(p[1] for p in px), max(p[1] for p in px)
        ox, oy = (16 - (x1 - x0 + 1)) // 2 - x0, (16 - (y1 - y0 + 1)) // 2 - y0   # centre the face in the block
        lo_x, hi_x = min(5, 8 - (x1 - x0 + 2) // 2), max(10, 7 + (x1 - x0 + 2) // 2)
        lo_y, hi_y = min(5, 8 - (y1 - y0 + 2) // 2), max(10, 7 + (y1 - y0 + 2) // 2)
        flat = tuple(int(c * .97) for c in mid) + (255,)
        for y in range(lo_y, hi_y + 1):
            for x in range(lo_x, hi_x + 1): side.putpixel((x, y), flat)
        dark = tuple(int(c * .45) for c in mid) + (255,)
        for fx, fy in px: side.putpixel((fx + ox, fy + oy), dark)
    return side, end

def v_natural(stone):
    S = STONES[stone]; mid = S["pal"][2][:3]
    t = vanilla.tex("diorite" if stone == "marble" else "sandstone")
    if t is None: return None
    im = vanilla.retone(t, mid)
    if stone == "marble":  # thin grey veins
        r = rnd("veins")
        for _ in range(2):
            x, y = r.randint(0, 15), r.randint(0, 15)
            for _ in range(r.randint(10, 15)):
                im.putpixel((x % 16, y % 16), S["pal"][1]); x += 1; y += r.choice((0, 1, 1))
    return im

_MOSS = {}
def _moss_data(shape):
    key = "cobbled" if shape == "cobbled" else "bricks"
    if key not in _MOSS:
        a, b = ("cobblestone", "mossy_cobblestone") if key == "cobbled" else ("stone_bricks", "mossy_stone_bricks")
        ta, tb = vanilla.tex(a), vanilla.tex(b)
        _MOSS[key] = (vanilla.diff_mask(ta, tb), tb) if ta and tb else None
    return _MOSS[key]

_CRACK = []
def _crack_data():
    if not _CRACK:
        ta, tb = vanilla.tex("stone_bricks"), vanilla.tex("cracked_stone_bricks")
        _CRACK.append((vanilla.diff_mask(ta, tb, 10), ta, tb) if ta and tb else None)
    return _CRACK[0]

def mossy_v(im, r, shape):
    d = _moss_data(shape)
    if not d: return None
    mask, src = d; dx, dy = r.randint(0, 15), r.randint(0, 15)
    out = im.copy()
    for (x, y) in vanilla.shifted(mask, dx, dy):
        sx, sy = (x - dx) % 16, (y - dy) % 16
        out.putpixel((x, y), src.getpixel((sx, sy)))
    return out

def cracked_v(im, r, shape):
    d = _crack_data()
    if not d: return None
    mask, ta, tb = d; dx, dy = r.randint(0, 15), r.randint(0, 15)
    out = im.copy()
    for (x, y) in vanilla.shifted(mask, dx, dy):
        sx, sy = (x - dx) % 16, (y - dy) % 16
        f = vanilla.lum(tb.getpixel((sx, sy))) / max(1.0, vanilla.lum(ta.getpixel((sx, sy))))
        c = out.getpixel((x, y))
        out.putpixel((x, y), (int(c[0] * f), int(c[1] * f), int(c[2] * f), 255))
    return out

# ---------------------------------------------------------------- naming
def bid(stone, shape, state):
    if shape is None: return stone
    return f"{stone}_{shape}" + (f"_{state}" if state else "")

def disp(stone, shape, state):
    n = STONES[stone]["name"]
    t = {None: n, "rough": f"Rough {n}", "cobbled": f"Cobbled {n}", "large_bricks": f"Large {n} Bricks",
         "small_bricks": f"Small {n} Bricks", "tiles": f"{n} Tiles", "pillar": f"{n} Pillar",
         "chiseled": f"Chiseled {n}", "cut": f"Cut {n}", "polished": f"Polished {n}"}[shape]
    return (state.capitalize() + " " if state else "") + t

# ---------------------------------------------------------------- build entry list
entries = []
def ent(**k): entries.append(k); return k

def derive(parent):
    for kind, suf, label in (("slab", "_slab", "Slab"), ("stair", "_stairs", "Stairs"), ("wall", "_wall", "Wall")):
        ent(id=parent["id"] + suf, name=f"{parent['name']} {label}", kind=kind, parent=parent["id"],
            stone=parent["stone"], shape=parent["shape"], state=parent["state"])

for stone, S in STONES.items():
    if S.get("new"):
        nat = ent(id=stone, name=S["name"], kind="cube", side=(v_natural(stone) or tex_natural(rnd(stone), stone, S["pal"])), end=None,
                  stone=stone, shape=None, state=None, parent=None)
        derive(nat)
    for shape in SHAPES:
        for state in STATES:
            side, end = shape_tex(stone, shape)
            if state:
                rr = rnd(f"{stone}-{shape}-{state}")
                f = mossy if state == "mossy" else cracked
                fv = mossy_v if state == "mossy" else cracked_v
                side = fv(side, rr, shape) or f(side, rr)
                end = (fv(end, rnd(f"{stone}-{shape}-{state}-end"), shape) or f(end, rnd(f"{stone}-{shape}-{state}-end"))) if end else None
            kind = "pillar" if shape == "pillar" else ("column" if end else "cube")
            e = ent(id=bid(stone, shape, state), name=disp(stone, shape, state), kind=kind, side=side, end=end,
                    stone=stone, shape=shape, state=state, parent=None)
            if shape in DERIVE_SHAPES: derive(e)

by_id = {e["id"]: e for e in entries}
def tex_ref(e):
    """(side_ref, end_ref) texture references for an entry (derived ones use their parent's textures)."""
    p = by_id[e["parent"]] if e["parent"] else e
    side = f"{MOD}:block/{p['id']}"
    end = f"{MOD}:block/{p['id']}_top" if p["end"] else side
    return side, end

# ---------------------------------------------------------------- write assets
tags = {"pickaxe": [], "slabs": [], "stairs": [], "walls": []}
lang = {}
for e in entries:
    i = e["id"]; side, end = tex_ref(e); k = e["kind"]
    if not e["parent"]:
        os.makedirs(f"{ASSETS}/textures/block", exist_ok=True)
        e["side"].save(f"{ASSETS}/textures/block/{i}.png")
        if e["end"]: e["end"].save(f"{ASSETS}/textures/block/{i}_top.png")
    mref = f"{MOD}:block/{i}"
    item_model = mref
    if k == "cube":
        wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": side}})
        wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": mref}}})
    elif k in ("pillar", "column"):
        wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/cube_column", "textures": {"end": end, "side": side}})
        if k == "pillar":
            wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {
                "axis=y": {"model": mref}, "axis=z": {"model": mref, "x": 90}, "axis=x": {"model": mref, "x": 90, "y": 90}}})
        else:
            wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {"": {"model": mref}}})
    elif k == "slab":
        tx = {"bottom": end, "top": end, "side": side}
        wj(f"{ASSETS}/models/block/{i}.json", {"parent": "minecraft:block/slab", "textures": tx})
        wj(f"{ASSETS}/models/block/{i}_top.json", {"parent": "minecraft:block/slab_top", "textures": tx})
        wj(f"{ASSETS}/blockstates/{i}.json", {"variants": {
            "type=bottom": {"model": mref}, "type=top": {"model": mref + "_top"},
            "type=double": {"model": f"{MOD}:block/{e['parent']}"}}})
    elif k == "stair":
        tx = {"bottom": end, "top": end, "side": side}
        for suf, par in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
            wj(f"{ASSETS}/models/block/{i}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
        base = {"east": 0, "south": 90, "west": 180, "north": 270}
        v = {}
        for facing, a in base.items():
            for half in ("bottom", "top"):
                for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                    m = mref + ("" if shape == "straight" else "_inner" if shape.startswith("inner") else "_outer")
                    if half == "bottom":
                        y = (a + 270) % 360 if shape.endswith("left") else a
                        d = {"model": m, "uvlock": True}
                    else:
                        y = (a + 90) % 360 if shape.endswith("right") else a
                        d = {"model": m, "x": 180, "uvlock": True}
                    if y: d["y"] = y
                    v[f"facing={facing},half={half},shape={shape}"] = d
        wj(f"{ASSETS}/blockstates/{i}.json", {"variants": v})
    elif k == "wall":
        tx = {"wall": side}
        for suf, par in (("_post", "template_wall_post"), ("_side", "template_wall_side"),
                         ("_side_tall", "template_wall_side_tall"), ("_inventory", "wall_inventory")):
            wj(f"{ASSETS}/models/block/{i}{suf}.json", {"parent": f"minecraft:block/{par}", "textures": tx})
        ms = [{"when": {"up": "true"}, "apply": {"model": mref + "_post"}}]
        for d, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            for h, suf in (("low", "_side"), ("tall", "_side_tall")):
                ap = {"model": mref + suf, "uvlock": True}
                if y: ap["y"] = y
                ms.append({"when": {d: h}, "apply": ap})
        wj(f"{ASSETS}/blockstates/{i}.json", {"multipart": ms})
        item_model = mref + "_inventory"
    wj(f"{ASSETS}/items/{i}.json", {"model": {"type": "minecraft:model", "model": item_model}})
    lang[f"block.{MOD}.{i}"] = e["name"]

    _loot(i, double_slab=(k == "slab"))

    tags["pickaxe"].append(f"{MOD}:{i}")
    if k == "slab": tags["slabs"].append(f"{MOD}:{i}")
    if k == "stair": tags["stairs"].append(f"{MOD}:{i}")
    if k == "wall": tags["walls"].append(f"{MOD}:{i}")

merge_tag(f"{MC}/tags/block/mineable/pickaxe.json", tags["pickaxe"])
for t, folder in (("slabs", "slabs"), ("stairs", "stairs"), ("walls", "walls")):
    merge_tag(f"{MC}/tags/block/{folder}.json", tags[t])
    merge_tag(f"{MC}/tags/item/{folder}.json", tags[t])

# ---------------------------------------------------------------- recipes
def R(name, obj): wj(f"{DATA}/recipe/{name}.json", obj)
def N(i): return f"{MOD}:{i}"
def shaped(name, pattern, key, result, count):
    R(name, {"type": "minecraft:crafting_shaped", "category": "building", "key": key, "pattern": pattern,
             "result": {"id": N(result), "count": count}})
def ref(i): return i if ":" in i else N(i)
def cut(src, res, count=1):
    R(f"{res}_from_{src.replace(':', '_')}_stonecutting", {"type": "minecraft:stonecutting", "ingredient": ref(src),
                                         "result": {"id": N(res), "count": count}})

for stone in STONES:
    base = stone if STONES[stone].get("new") else STONES[stone]["base"]
    pol = bid(stone, "polished", None)
    shaped(f"{pol}_crafting", ["SS", "SS"], {"S": ref(base)}, pol, 4)
    shaped(f"{bid(stone,'pillar',None)}_crafting", ["P", "P"], {"P": N(pol)}, bid(stone, "pillar", None), 2)
    shaped(f"{bid(stone,'chiseled',None)}_crafting", ["S", "S"], {"S": N(pol + "_slab")}, bid(stone, "chiseled", None), 1)
    for shape in SHAPES:
        cut(base, bid(stone, shape, None))
    for e in entries:
        if e["stone"] != stone: continue
        i = e["id"]
        if e["kind"] == "slab":   shaped(f"{i}_crafting", ["SSS"], {"S": N(e["parent"])}, i, 6); cut(e["parent"], i, 2)
        if e["kind"] == "stair":  shaped(f"{i}_crafting", ["S  ", "SS ", "SSS"], {"S": N(e["parent"])}, i, 4); cut(e["parent"], i, 1)
        if e["kind"] == "wall":   shaped(f"{i}_crafting", ["SSS", "SSS"], {"S": N(e["parent"])}, i, 6); cut(e["parent"], i, 1)
        if e["parent"] is None and e["state"] == "mossy":
            R(f"{i}_crafting", {"type": "minecraft:crafting_shapeless", "category": "building",
                                "ingredients": [N(bid(stone, e["shape"], None)), "minecraft:vine"],
                                "result": {"id": N(i), "count": 1}})
        if e["parent"] is None and e["state"] == "cracked":
            R(f"{i}_smelting", {"type": "minecraft:smelting", "category": "blocks",
                                "ingredient": N(bid(stone, e["shape"], None)), "result": {"id": N(i)},
                                "experience": 0.1, "cookingtime": 200})

# ---------------------------------------------------------------- worldgen
for stone, S in STONES.items():
    if not S.get("new"): continue
    wj(f"{DATA}/worldgen/feature/ore_{stone}.json", {
        "type": "minecraft:ore", "discard_chance_on_air_exposure": 0.0, "size": S["size"],
        "targets": [{"state": N(stone), "target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"}}]})
    wj(f"{DATA}/worldgen/placed_feature/ore_{stone}.json", {
        "feature": N(f"ore_{stone}"),
        "placement": [{"type": "minecraft:count", "count": S["count"]}, {"type": "minecraft:in_square"},
                      {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform",
                       "min_inclusive": {"absolute": 0}, "max_inclusive": {"absolute": 120}}},
                      {"type": "minecraft:biome"}]})
    wj(f"{DATA}/neoforge/biome_modifier/add_{stone}.json", {
        "type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
        "features": N(f"ore_{stone}"), "step": "underground_ores"})

# ---------------------------------------------------------------- husks drop sand
LOOTING_COUNT = {"type": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                 "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}
UP_TO_2 = {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0, "max": 2}}
wj(f"{MC}/loot_table/entities/husk.json", {"type": "minecraft:entity", "pools": [
    {"rolls": 1, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:rotten_flesh", "modifier": [UP_TO_2, LOOTING_COUNT]}]},
    {"rolls": 1, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:sand", "modifier": [UP_TO_2, LOOTING_COUNT]}]},
    {"rolls": 1, "bonus_rolls": 0.0,
     "condition": {"type": "minecraft:all_of", "terms": [
         {"type": "minecraft:killed_by_player"},
         {"type": "minecraft:random_chance_with_enchanted_bonus", "enchantment": "minecraft:looting",
          "unenchanted_chance": 0.025, "enchanted_chance": {"type": "minecraft:linear", "base": 0.035, "per_level_above_first": 0.01}}]},
     "entries": [{"type": "minecraft:item", "name": "minecraft:iron_ingot"},
                 {"type": "minecraft:item", "name": "minecraft:carrot"},
                 {"type": "minecraft:item", "name": "minecraft:potato"}]}]})

# ---------------------------------------------------------------- lang (merge with existing)
lp = f"{ASSETS}/lang/en_us.json"
cur = json.load(open(lp)) if os.path.exists(lp) else {}
cur.update(lang); wj(lp, cur)

# ---------------------------------------------------------------- Java registration
lines = []
for e in entries:
    i, k = e["id"], e["kind"]; mc = STONES[e["stone"]]["map"]
    if k in ("cube", "column"):  f, p = "Block::new", f"stone(MapColor.{mc})"
    elif k == "pillar":          f, p = "RotatedPillarBlock::new", f"stone(MapColor.{mc})"
    elif k == "slab":            f, p = "SlabBlock::new", f"slab(MapColor.{mc})"
    elif k == "wall":            f, p = "WallBlock::new", f"wall(MapColor.{mc})"
    else:                        f, p = f'p -> new StairBlock(BY_ID.get("{e["parent"]}").get().defaultBlockState(), p)', f"stairs(MapColor.{mc})"
    lines.append(f'        add("{i}", {f}, () -> {p});')

CHUNK = 100
parts = [lines[n:n+CHUNK] for n in range(0, len(lines), CHUNK)]
methods = "\n".join(f"    private static void part{n}() {{\n" + "\n".join(c) + "\n    }\n" for n, c in enumerate(parts))
calls = "\n".join(f"        part{n}();" for n in range(len(parts)))

java = f"""package com.vanillaplus;

// GENERATED by tools/gen_stone.py -- do not edit by hand; edit the script and re-run it.

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;

public final class GeneratedBlocks {{
    /** Every block registered here, in creative-tab order. */
    public static final List<DeferredBlock<Block>> ALL = new ArrayList<>();
    private static final Map<String, DeferredBlock<Block>> BY_ID = new HashMap<>();

    private GeneratedBlocks() {{}}

    /** Touch this class early so the static registrations below run before registry events. */
    public static void init() {{}}

    private static DeferredBlock<Block> add(String id, Function<BlockBehaviour.Properties, Block> factory,
                                            Supplier<BlockBehaviour.Properties> props) {{
        DeferredBlock<Block> b = ModBlocks.BLOCKS.registerBlock(id, factory, props);
        ModItems.ITEMS.registerSimpleBlockItem(b);
        ALL.add(b);
        BY_ID.put(id, b);
        return b;
    }}

    private static BlockBehaviour.Properties stone(MapColor c)  {{ return BlockBehaviour.Properties.ofFullCopy(Blocks.STONE).mapColor(c); }}
    private static BlockBehaviour.Properties slab(MapColor c)   {{ return BlockBehaviour.Properties.ofFullCopy(Blocks.STONE_SLAB).mapColor(c); }}
    private static BlockBehaviour.Properties stairs(MapColor c) {{ return BlockBehaviour.Properties.ofFullCopy(Blocks.STONE_STAIRS).mapColor(c); }}
    private static BlockBehaviour.Properties wall(MapColor c)   {{ return BlockBehaviour.Properties.ofFullCopy(Blocks.COBBLESTONE_WALL).mapColor(c); }}

{methods}
    static {{
{calls}
    }}
}}
"""
w(JAVA, java)
print(f"generated {len(entries)} blocks for {len(STONES)} stone types")
