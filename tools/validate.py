#!/usr/bin/env python3
"""Sanity-checks the generated resources: every model/texture/blockstate/item/lang/loot reference for this mod's own
namespace must exist. Prints problems (and exits 0 so a warning never blocks the build).  Run after the generators."""
import glob, json, os, re, sys

MOD = "vanillaplus"
A = f"src/main/resources/assets/{MOD}"
D = f"src/main/resources/data/{MOD}"
problems = []

def exists(p): return os.path.exists(p)
def ours(ref): return ref.startswith(MOD + ":")
def path_of(ref): return ref.split(":", 1)[1]

def check_model_ref(ref, where):
    if ours(ref) and not exists(f"{A}/models/{path_of(ref)}.json"):
        problems.append(f"{where}: missing model {ref}")

def check_texture_ref(ref, where):
    if ref.startswith("#"): return
    if ours(ref) and not exists(f"{A}/textures/{path_of(ref)}.png"):
        problems.append(f"{where}: missing texture {ref}")

def walk_models(obj, where):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "model" and isinstance(v, str): check_model_ref(v, where)
            else: walk_models(v, where)
    elif isinstance(obj, list):
        for v in obj: walk_models(v, where)

for f in glob.glob(f"{A}/blockstates/*.json"):
    walk_models(json.load(open(f)), os.path.basename(f))
for f in glob.glob(f"{A}/items/*.json"):
    walk_models(json.load(open(f)), "items/" + os.path.basename(f))
for f in glob.glob(f"{A}/models/**/*.json", recursive=True):
    m = json.load(open(f)); name = os.path.relpath(f, A)
    if "parent" in m: check_model_ref(m["parent"], name)
    for ref in (m.get("textures") or {}).values(): check_texture_ref(ref, name)

# registered ids (from the generated Java + hand-written registrations)
java = "".join(open(f).read() for f in glob.glob("src/main/java/com/vanillaplus/*.java"))
blocks = set(re.findall(r'(?:add|addBlockOnly|registerBlock)\(\s*"([a-z0-9_]+)"', java))
blocks |= {f"{w}_ladder" for w in re.findall(r'"([a-z_]+)"', re.search(r"WOODS = List\.of\((.*?)\);", java, re.S).group(1))}
items = set(re.findall(r'(?:registerItem|registerSimpleItem|reg|pie)\(\s*"([a-z0-9_]+)"', java))
items |= {f"{t}_elytra_chestplate" for t in re.findall(r'elytraChestplate\("([a-z]+)"', java)}
items |= {f"{t}_multitool" for t in re.findall(r'\n\s+multitool\("([a-z]+)"', java)}
items |= set(re.findall(r'scaffolding\("([a-z0-9_]+)"', java))
lang = json.load(open(f"{A}/lang/en_us.json"))
for b in sorted(blocks):
    for what, p in (("blockstate", f"{A}/blockstates/{b}.json"), ("item definition", f"{A}/items/{b}.json"), ("loot table", f"{D}/loot_table/blocks/{b}.json")):
        if not exists(p): problems.append(f"block {b}: missing {what}")
    if f"block.{MOD}.{b}" not in lang: problems.append(f"block {b}: missing lang entry")
for i in sorted(items - blocks):
    if not exists(f"{A}/items/{i}.json"): problems.append(f"item {i}: missing item definition")
    if f"item.{MOD}.{i}" not in lang and f"block.{MOD}.{i}" not in lang: problems.append(f"item {i}: missing lang entry")

# recipes / trades / advancements must only reference our own ids that exist
known = blocks | items | {"marble", "limestone"}
def walk_ids(obj, where):
    if isinstance(obj, dict):
        for v in obj.values(): walk_ids(v, where)
    elif isinstance(obj, list):
        for v in obj: walk_ids(v, where)
    elif isinstance(obj, str) and obj.startswith(MOD + ":"):
        pid = path_of(obj)
        if pid not in known and not pid.endswith(("_logs",)) and not exists(f"{D}/villager_trade/{pid}.json") and not exists(f"{D}/advancement/{pid}.json"):
            problems.append(f"{where}: unknown id {obj}")
for kind in ("recipe", "villager_trade", "advancement"):
    for f in glob.glob(f"{D}/{kind}/*.json"):
        walk_ids(json.load(open(f)), f"{kind}/{os.path.basename(f)}")

# every json must parse
for f in glob.glob("src/main/resources/**/*.json", recursive=True):
    try: json.load(open(f))
    except Exception as e: problems.append(f"{f}: invalid JSON ({e})")

if problems:
    print(f"VALIDATION: {len(problems)} problem(s)")
    for p in problems[:80]: print("  -", p)
else:
    print(f"VALIDATION OK: {len(blocks)} blocks, {len(items - blocks)} items checked")
sys.exit(0)
