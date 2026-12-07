"""Shared helpers for the generator scripts (gen_natural.py, gen_wood.py, ...)."""
import json, os, random, hashlib
from PIL import Image

MOD = "vanillaplus"
RES = "src/main/resources"
ASSETS = f"{RES}/assets/{MOD}"
DATA = f"{RES}/data/{MOD}"
MC = f"{RES}/data/minecraft"
JAVA_DIR = "src/main/java/com/vanillaplus"

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)
def wj(path, obj): w(path, json.dumps(obj, indent=2) + "\n")
def rnd(seed): return random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))
def shade(hexs, k):
    r, g, b = (int(hexs[i:i+2], 16) for i in (0, 2, 4))
    return (min(255, int(r*k)), min(255, int(g*k)), min(255, int(b*k)), 255)
def N(i): return f"{MOD}:{i}"
def R(name, obj): wj(f"{DATA}/recipe/{name}.json", obj)
def item_def(i, model): wj(f"{ASSETS}/items/{i}.json", {"model": {"type": "minecraft:model", "model": model}})

def merge_tag(path, values):
    cur = json.load(open(path))["values"] if os.path.exists(path) else []
    wj(path, {"replace": False, "values": sorted(set(cur) | set(values))})

def merge_lang(d):
    lp = f"{ASSETS}/lang/en_us.json"
    cur = json.load(open(lp)) if os.path.exists(lp) else {}
    cur.update(d); wj(lp, cur)

# Loot tables use the 26.3 format: a pool takes ONE "condition" object, predicates name their kind with "type",
# loot functions use "type" and live in an entry's "modifier" list.
def loot_self(i, double_slab=False, half_lower=False):
    if double_slab:
        entry = {"type": "minecraft:item", "name": N(i), "modifier": [
            {"type": "minecraft:set_count", "count": 2, "add": False,
             "condition": {"type": "minecraft:match_block", "blocks": N(i), "state": {"type": "double"}}},
            {"type": "minecraft:explosion_decay"}]}
        pool = {"rolls": 1, "bonus_rolls": 0.0, "entries": [entry]}
    else:
        entry = {"type": "minecraft:item", "name": N(i)}
        if half_lower:
            entry["condition"] = {"type": "minecraft:match_block", "blocks": N(i), "state": {"half": "lower"}}
        pool = {"rolls": 1, "bonus_rolls": 0.0, "condition": {"type": "minecraft:survives_explosion"}, "entries": [entry]}
    wj(f"{DATA}/loot_table/blocks/{i}.json", {"type": "minecraft:block", "pools": [pool]})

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
