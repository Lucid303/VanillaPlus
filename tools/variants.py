"""Clone a vanilla block (blockstate, models, textures, item) into a recoloured mod block.
The vanilla files are read from the Minecraft client jar at build time and are never stored in the repo."""
import json, os, copy
from common import *
import vanilla

def _walk_models(node, found):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "model" and isinstance(v, str): found.add(v)
            else: _walk_models(v, found)
    elif isinstance(node, list):
        for v in node: _walk_models(v, found)

def _rename_models(node, mp):
    if isinstance(node, dict):
        return {k: (mp[v] if k == "model" and isinstance(v, str) and v in mp else _rename_models(v, mp)) for k, v in node.items()}
    if isinstance(node, list): return [_rename_models(v, mp) for v in node]
    return node

def _short(ref):  # "minecraft:block/foo" -> ("block", "foo")
    r = ref.split(":", 1)[-1]
    folder, name = r.split("/", 1)
    return folder, name

def _merged_textures(model_ref):
    """Textures of a vanilla model with the ones inherited from its vanilla parents (child wins)."""
    out = {}
    cur = model_ref
    chain = []
    while cur and ("/" in cur):
        folder, name = _short(cur)
        j = vanilla.read_json(f"assets/minecraft/models/{folder}/{name}.json")
        if j is None: break
        chain.append(j); cur = j.get("parent")
    for j in reversed(chain): out.update(j.get("textures", {}))
    return out

def clone(vid, new_id, tone, display, keep=lambda name: False, item_from="block"):
    """Create vanillaplus:<new_id> from vanilla block <vid>. tone(img, name)->img recolours each texture.
    Returns False when the vanilla files are not available."""
    bs = vanilla.read_json(f"assets/minecraft/blockstates/{vid}.json")
    if bs is None: return False
    models = set(); _walk_models(bs, models)
    idef = vanilla.read_json(f"assets/minecraft/items/{vid}.json")
    item_models = set(); _walk_models(idef, item_models)
    models |= item_models
    done_tex = {}
    def new_tex(ref):
        folder, name = _short(ref)
        if keep(name): return ref if ":" in ref else "minecraft:" + ref
        key = (folder, name)
        if key not in done_tex:
            src = vanilla.tex_full(name, folder)
            if src is None: done_tex[key] = ref if ":" in ref else "minecraft:" + ref
            else:
                nn = f"{new_id}__{name}"
                os.makedirs(f"{ASSETS}/textures/{folder}", exist_ok=True)
                tone(src, name).save(f"{ASSETS}/textures/{folder}/{nn}.png")
                meta = vanilla.read_asset(f"assets/minecraft/textures/{folder}/{name}.png.mcmeta")
                if meta: open(f"{ASSETS}/textures/{folder}/{nn}.png.mcmeta", "wb").write(meta)
                done_tex[key] = f"{MOD}:{folder}/{nn}"
        return done_tex[key]
    mp = {}
    for m in models:
        folder, name = _short(m)
        j = vanilla.read_json(f"assets/minecraft/models/{folder}/{name}.json")
        if j is None: mp[m] = m; continue
        out = copy.deepcopy(j)
        tx = _merged_textures(m)
        out["textures"] = {k: (new_tex(v) if not v.startswith("#") else v) for k, v in tx.items()}
        nm = f"{new_id}__{name}"
        wj(f"{ASSETS}/models/{folder}/{nm}.json", out)
        mp[m] = f"{MOD}:{folder}/{nm}"
    wj(f"{ASSETS}/blockstates/{new_id}.json", _rename_models(bs, mp))
    wj(f"{ASSETS}/items/{new_id}.json", _rename_models(idef, mp) if idef else {"model": {"type": "minecraft:model", "model": f"{MOD}:block/{new_id}"}})
    merge_lang({f"block.{MOD}.{new_id}": display})
    loot_self(new_id)
    return True
