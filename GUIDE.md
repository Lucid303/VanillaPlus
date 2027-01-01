# Vanilla Plus: player guide

Everything lives in three creative tabs: **Stone & Glass**, **Wood & Plants** and **Metal & Gear** (the Multitool, armor and a few
ingredients also appear in the matching vanilla tabs). Almost every block has a crafting recipe, and most can also be cut at the
**Saw Table** (the renamed stonecutter).

## New items and how to get them
| Item | How |
|---|---|
| **Multitool** | Shapeless: diamond pickaxe + axe + shovel + hoe + netherite ingot. Mines like a diamond pickaxe/axe/shovel/hoe. Right-click a log to strip it, or the top of dirt-type blocks to make a path. |
| **Elytra Chestplate** | Rows: phantom membrane, any chestplate, phantom membrane / phantom membrane, elytra, phantom membrane / echo shard, nether star, echo shard. Netherite-level armor that also glides. |
| **Wither bone** | Dropped by wither skeletons (more with Looting). |
| **Withered bone meal** | 1 wither bone makes 3. Right-click a small flower to turn it into a wither rose. |
| **Wither bone block** | 9 withered bone meal (it breaks back into 9). |
| **Ravager tusk** | Dropped by ravagers. Decorative ingredient for now. |
| **Bark** | Dropped when you strip a log with an axe or the Multitool. Right-click a stripped log with bark to put it back. 3 bark craft into 3 paper. |

## Block families
- **Marble and limestone** generate underground. Marble, limestone, granite, diorite, andesite, stone, deepslate, tuff, blackstone,
  netherrack, calcite, smooth basalt and end stone all have: rough, cobbled, large bricks, small bricks, tiles, pillar, chiseled (with a
  mob face), cut and polished, each also mossy and cracked, with slabs, stairs and walls. Polished = 2x2 of the base block. Everything else
  is one Saw Table cut from the base block. Mossy = block + vine. Cracked = smelt the block.
- **Natural blocks:** slabs and stairs for dirt, sand, snow, moss, mycelium and more; slabs, stairs and walls for terracotta (all colors), packed
  mud, netherrack, obsidian, calcite, dripstone and clay.
- **Layers:** stackable 1-8 layer blocks for dirt, coarse dirt, path, rooted dirt, soul sand, soul soil, sand, red sand and gravel.
  1 block makes 8 layers in the crafting grid and back.
- **Glass:** framed, cut, vertically cut and horizontally cut glass, plus vertical/horizontal glass trapdoors, for clear, tinted and all 16 stained
  colors. Cut = 2x2 glass, framed = ring of 8 glass, vertical/horizontal cut = 2 cut glass, trapdoors = 6 of the matching cut glass.
- **Wood:** ladders, bookshelves, barrels and jukeboxes for every wood except oak. Bookshelves power enchanting tables.
- **Charred wood:** black, non-flammable wood set. Cook any burnable log on a campfire to get a charred log; axes strip it.
- **Dead leaves** (smoke any leaves in a smoker) and **hay carpet** (2 hay blocks make 3).
- **Metal:** cut iron/gold/netherite (4 metal blocks make 4) with slabs and stairs; ladders in iron, copper, gold, netherite; gold and netherite
  doors, trapdoors, bars (6 ingots make 16), lanterns (8 nuggets + torch; netherite uses scrap) and chains; iron, gold and netherite hoppers
  (1x, 2x, 4x speed, vanilla hopper recipe).
- **Rust:** cut iron rusts (exposed, weathered, rusted) in rain/snow with open sky or next to water. Honeycomb waxes it; an axe removes wax or
  scrapes off one layer of rust.
- **Pet beds:** 16 colors, 3 wool + 3 planks (decorative).
- **Armor:** turtle armor (chestplate, leggings, boots), a full armadillo set, and wolf armor in copper, iron, gold, diamond, netherite
  (smithing upgrade from diamond) and turtle tiers.

## Small changes
- Copper bulbs: 4 copper ingots + 1 redstone.
- Anvils: damaged -> chipped -> normal with 4 iron ingots each step.
- Husks also drop sand. Wither skeletons drop wither bones. Ravagers drop tusks.
- Punching something while holding a torch sets it on fire. Right-click a ripe crop to harvest and replant it.
- Dropped cactus items survive cactus. Villagers follow emeralds. Armored legs and feet (not leather) block sweet berry damage.
- Mobs always drop the gear they spawn with. Wool silences noises made in or next to it.
- Trades: librarians sell chiseled bookshelves; masons sell polished marble/limestone; wandering traders sell the new blocks and wither bones.
- A "Vanilla Plus" advancement tab with 9 advancements.

## Changing textures
Put 16x16 PNGs in `custom_textures/block/` or `custom_textures/item/` with the same name as the generated one (see custom_textures/README.txt).

## Not done yet
See "Wishlist status" at the bottom of this file.

## Added in update 26
- **Glass panes** for every framed, cut, vertically cut and horizontally cut glass block: 6 of the glass block makes 16 panes.
- **Saw Table**: any log or stripped log (or stem / bamboo block) makes 6 planks.
- **Invisible item frame**: craft an item frame with a glass pane.
- **/undo [count]** and **/redo [count]**: reverts or re-applies blocks you placed or broke by hand (up to 500 steps; chests and other block entities are not tracked).
- Six more advancements in the Vanilla Plus tab.

## Added in update 27
- **Lichen**: glow lichen + green dye makes 2. Light green, gives no light.
- **Flowering Lily Pad**: lily pad + any small flower.
- **Prickly Pear**: breaking a cactus has a 30% chance to drop one. Edible.

## Added in update 28
- **Quicksand / Red Quicksand**: 8 sand (or red sand) around a water bucket makes 8. You sink and move slowly in it. It does not spawn naturally yet.
- **Clock / compass HUD**: carry a clock to see the time, a compass to see your facing direction, in the top-left. Change it in Mods > Vanilla Plus > Config: on/off, text colour (hex), opacity.
- **Fixed**: the Multitool crashed the game at startup in builds after update 16.

## Added in update 29
- **Copper bulb**: also craftable from 1 copper block + 4 redstone (gives 4).
- **Sweet Berry Pie**: 3 sweet berries + sugar + egg.
- **Deep Mud**: 8 mud around a water bucket. Like quicksand, you sink and slow down.
- **Dispenser + axe**: a powered dispenser holding an axe strips the log in front of it and drops bark. (Dispensers already carve pumpkins with shears and place armor stands in vanilla.)

## Added in update 30
- **Cheap template copies**: any armor trim template or the netherite upgrade template can be duplicated with 1 diamond: put the template in the top middle, the diamond in the centre, and 7 of its usual base block around them (cobblestone, sandstone, terracotta, etc.). Gives 2.
- **Cattail**: 1 sugar cane + 1 bone meal makes 2. A decorative water-edge plant.
- **Wet Packed Mud**: packed mud + water bucket.
- **Spyglass**: looking through it shows the mob's name and health under the crosshair.

## Added in update 31
- **Gold trim**: wearing any armor piece with a gold trim makes piglins stop targeting you (same effect as wearing gold armor).

## Update 33: textures rebuilt from vanilla's own pixel patterns
Every texture type (stone shapes, wood ladders/bookshelves/barrels/jukeboxes, metal blocks/doors/trapdoors/bars/chains/lanterns/hoppers, rust stages, glass variants, charred wood, dead leaves, quicksand/mud, armor and item icons) is now generated by recolouring the matching vanilla Minecraft texture, so the mod's blocks have the same pixel structure and contrast as vanilla. The generator downloads the official Minecraft client jar at build time (nothing from it is stored in the repo); if that fails it falls back to the older hand-drawn textures.

Metal textures (gold, iron, copper, netherite) are recoloured with the colour ramp of the matching vanilla block, so shadows and highlights shift hue exactly like vanilla gold/iron instead of using one flat colour.

## Update 35: texture fixes, poplar, nether brick and purpur
- Wood ladders, barrels, jukeboxes and bookshelves use each wood's real planks colours (all vanilla woods, plus the new poplar).
- Poplar added everywhere the other woods appear (ladder, bookshelf, barrel, jukebox, dead leaves, saw table recipes).
- Nether brick, red nether brick and purpur get every stone shape in plain, mossy and cracked versions.
- Stone family colours are taken from the real vanilla blocks (basalt lighter, blackstone neutral, netherrack darker, end stone corrected); chiseled faces are centred.
- Dead leaves use their own tree's leaf texture in brown, with no flowers. Deep mud is darker than mud. Charred wood has no orange pixels and is 50% darker.
- New elytra chestplate and multitool icons; turtle and armadillo armor use the real scute colours; gold and netherite bars, chains, lanterns and hoppers keep vanilla iron's darker tones.

## Update 36
- Oak now has its own ladder, bookshelf, barrel and jukebox like every other wood. The vanilla versions are hidden from the creative tabs and their crafting recipes make the oak versions (blocks already in generated structures stay vanilla).
- Iron hopper uses the vanilla hopper textures, so both look identical.
- Elytra chestplates now exist for every chestplate type (leather, chainmail, copper, iron, gold, diamond, netherite). Each is crafted from that chestplate + elytra + phantom membranes, echo shards and a nether star. The icon shows the chestplate in front with the elytra wings behind.
- New pies: apple, prickly pear, glow berry, melon and chorus fruit (sweet berry pie already existed).
- Rusting iron stages are now named like copper: Cut, Exposed, Weathered, Oxidized.
- Dead leaves are solid brown with no see-through holes. Netherite bars are darker, gold small parts brighter.

## Update 37
- The vanilla Hopper, Lantern, Soul Lantern and Chain now use the iron-block colours (same as iron doors and trapdoors) and are renamed Iron Hopper, Iron Lantern, Iron Soul Lantern and Iron Chain. The separate mod iron hopper was removed. Gold and netherite bars, chains, lanterns and hoppers use their own block's colours.
- Dead leaves are the exact vanilla leaf textures (same pixels and transparency) recoloured brown.

## Update 38
- Multitool redesigned as a double-headed tool and now comes in every tier: Wooden, Stone, Copper, Iron, Golden, Diamond and Netherite (`<tier>_multitool`). Each mines at its tier's speed and level; right-click strips logs / makes paths. Craft shapeless from the tier's pickaxe, axe, shovel and hoe plus one of the tier's material (planks, cobblestone, copper/iron/gold ingot, diamond, netherite ingot).

## Update 39
- **Efficiency** can now go on swords (faster cobwebs).
- **Cartographers** (level 3) also sell explorer maps for igloos, shipwrecks, pillager outposts, cold ocean ruins, ruined portals, strongholds, trail ruins, bastions, nether fortresses, end cities and nether fossils.
- **Sweet Berry Cake**: milk buckets, sweet berries, egg, wheat (same layout as the cake).
- **Suspicious Red Sand** and **Suspicious Soul Sand**: brushable like suspicious sand (creative tab only; they do not generate in structures yet).
- **Disable mob griefing**: setting `disableMobGriefing` in the mod's config stops every mob, the Ender Dragon included, from changing blocks.

## Update 40
- **Wood workstations**: every wood, oak included, has its own Crafting Table, Smithing Table, Cartography Table, Fletching Table, Loom, Grindstone, Lectern, Composter, Scaffolding, Smoker, Campfire and Soul Campfire. Each is the vanilla block recoloured with that wood's planks colours (campfires use the wood's log colours) and works the same. Recipes use that wood's planks (or slabs/logs/bookshelf for the lectern, composter, smoker and campfires).
- **Stone furnaces**: every stone type (marble, limestone, granite, diorite, andesite, deepslate, tuff, blackstone, calcite, smooth basalt, end stone, netherrack, nether brick, red nether brick, purpur) has a Furnace (8 cobbled blocks) and Blast Furnace (5 iron ingots, the furnace, 3 polished blocks). They are in the Wood & Plants tab for now.

- The vanilla versions of these blocks are hidden from the creative tabs and their crafting recipes now make the oak versions.

## Wishlist status
**Done:** copper bulb recipes; cactus items; torch ignites; clock/compass HUD with colour/opacity; mobs always drop their gear; husk sand; turtle and armadillo armor; wolf armor in every tier; silent wool; librarian chiseled bookshelves; more wandering trader trades; cartographer maps; metal doors/trapdoors/bars/chains/lanterns/ladders/cut blocks; iron rust; framed/cut/vertical/horizontal glass and glass trapdoors; dead leaves; flowering lily pad; cattail; bark; multitool (all tiers); wither bones, withered bone meal and wither bone block; anvil repair; prickly pear; lichen; hoppers (iron 1x, gold 2x, netherite 4x); dispenser axes; villagers follow emeralds; /undo and /redo; sweet berry bush armor; trim copy recipe; gold trim; sweet berry pie and cake; elytra chestplates; quicksand and deep mud; marble and limestone; charred wood; terracotta shapes; nether brick shapes; all stone variants and natural layers; invisible item frames; saw table; wet packed mud; efficiency on swords; disable mob griefing; suspicious red and soul sand (blocks only).

**Partly done:** wood sets (ladder, bookshelf, barrel, jukebox, crafting/smithing/cartography/fletching table, loom, grindstone, lectern, composter, scaffolding, smoker and both campfires for every wood; still missing chiseled bookshelf, torches, redstone parts, chests, rails, beehive, bed, banner, tools, bow, crossbow, fishing rod, item frame, tripwire hook); pet beds (placeable, but do not set respawn); glass panes (normal placement only, no edge placement); copper hopper (no filter yet).

**Not done:** banner changes (no limit, hanging, horizontal, map size, new patterns); fletching table and bow upgrades; netherite upgrades for tridents/shears/shields/rods; quiver; shulker projectile changes; canvas block; fences with leads on top of vanilla; carpets on stairs; troughs; pots, bowls, bottles and dyeable pots; multi-colour candles and soul candles; wall lanterns and held-light; lit/unlit torches; hammock and sleeping bags; bouncy balls; collars, per-animal saddles, pet crafting block and pet armor rules; glaze patterns; beekeeper villager; trims on tools/elytra/pet armor and glowing trims; HUD for bees and shulker hover; favorite worlds; spyglass zoom; shears stopping growth; coral growth; leaf bushes in pots; extra vines; vertical slabs; 2x2 trees; pedestals and armor stand upgrades; stone armor stands; hanging signs at any angle; all structures, biomes and villages; illusioners in raids; sleeping animals.

**Skipped on your request:** connected textures, new creatures, idle animations, waterfall mist, varied flowers.

