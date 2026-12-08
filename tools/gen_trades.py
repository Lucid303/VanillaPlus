#!/usr/bin/env python3
"""Villager and wandering trader trades (26.1+ data-driven format). Each trade is a villager_trade file that is added
to the vanilla level/trade pools through a tag.  Run: python3 tools/gen_trades.py"""
from common import *

def trade(name, wants, gives, max_uses=12):
    wj(f"{DATA}/villager_trade/{name}.json", {"wants": wants, "gives": gives, "max_uses": max_uses})
    return N(name)

def item(i, n=1): return {"id": i, "count": n}
EM = "minecraft:emerald"

pools = {}
def add(pool, ref): pools.setdefault(pool, []).append(ref)

# Librarians sell chiseled bookshelves
add("librarian/level_3", trade("librarian_chiseled_bookshelf", item(EM, 9), item("minecraft:chiseled_bookshelf")))
# Masons sell our new stones
add("mason/level_3", trade("mason_polished_marble", item(EM, 1), item(N("marble_polished"), 4), 16))
add("mason/level_3", trade("mason_polished_limestone", item(EM, 1), item(N("limestone_polished"), 4), 16))
# Wandering trader extras
add("wandering_trader/common", trade("wanderer_marble", item(EM, 1), item(N("marble"), 4), 8))
add("wandering_trader/common", trade("wanderer_limestone", item(EM, 1), item(N("limestone"), 4), 8))
add("wandering_trader/common", trade("wanderer_dead_leaves", item(EM, 1), item(N("dead_oak_leaves"), 6), 8))
add("wandering_trader/common", trade("wanderer_framed_glass", item(EM, 2), item(N("framed_glass"), 4), 8))
add("wandering_trader/common", trade("wanderer_charred_planks", item(EM, 1), item(N("charred_planks"), 8), 8))
add("wandering_trader/common", trade("wanderer_wither_bone", item(EM, 6), item(N("wither_bone"), 1), 4))

for pool, refs in pools.items():
    merge_tag(f"{MC}/tags/villager_trade/{pool}.json", refs)
print("trades:", sum(len(v) for v in pools.values()))
