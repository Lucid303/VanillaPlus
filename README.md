# Vanilla Plus (NeoForge 26.3.0.119, Minecraft 26.3)

See GUIDE.md for what's in the mod and how to get it.

## Building (no local setup needed)
1. Upload this whole folder to a GitHub repository (the `.github` folder must be included).
2. Go to the repo's **Actions** tab. The "Build mod" workflow runs automatically on every push.
3. Open the finished run and download the **vanillaplus-jar** artifact (a zip containing the mod jar).
   For a permanent download link, create a release by pushing a tag like `v0.1.0`; the jar is attached to it.
4. Use that jar in Modrinth / your mods folder (Minecraft 26.3, NeoForge).

If the run fails, open it, copy the red error text from the "Build" step and send it to me.

## Building locally (optional)
JDK 25 + Gradle 9.2: run `gradle build`, jar appears in `build/libs/`. `gradle runClient` launches the game.

## How the repo works
The repo only stores source: build files, hand-written Java, and the generator scripts in `tools/`.
The GitHub workflow runs `tools/generate_all.py` before building, which creates every texture, model, recipe,
loot table, tag, lang entry and `Generated*.java` file. So you never upload the thousands of generated files.
(`generate_all.py` runs `generate.py`, then every `gen_*.py` alphabetically. Needs `pip install pillow` locally.)

## Included so far
- Ladders for spruce, birch, jungle, acacia, dark oak, mangrove, cherry, pale oak, bamboo, crimson, warped
- Ravager tusk (ravager drop); copper bulb = 4 copper ingots + 1 redstone; husks drop sand
- Marble and limestone: natural block (generates underground in the overworld) plus rough, cobbled, large bricks,
  small bricks, tiles, pillar, chiseled (creeper / skeleton face), cut, polished, each with mossy and cracked versions,
  and slabs/stairs/walls where it makes sense. Crafting + stonecutter recipes included (188 blocks total).
- Cut iron / gold / netherite (+ slabs and stairs); ladders in iron, copper, gold, netherite;
  doors and trapdoors in gold and netherite (redstone-operated like iron). Crafting + stonecutter recipes included.
- Slabs and stairs for dirt, coarse dirt, rooted dirt, soul sand, soul soil, sand, red sand, gravel, snow, moss,
  mycelium, podzol, crimson and warped nylium (vanilla textures)
- Bookshelves, barrels and jukeboxes for every wood except oak (bookshelves count as enchanting-table power and drop 3 books
  without Silk Touch; barrels and jukeboxes work like the vanilla ones)
- Right-click fully grown crops to harvest + auto-replant; punching an entity with a torch sets it on fire
- Glass family for clear, tinted and all 16 stained glass types: framed, cut, vertically cut, horizontally cut,
  plus vertical and horizontal glass trapdoors (108 blocks)
- Wither bones (dropped by wither skeletons), withered bone meal (right-click a small flower to make a wither rose),
  wither bone block, and the Elytra Chestplate (netherite-level armor that also glides; recipe from the wishlist)
- Small tweaks: dropped cactus items survive cactus blocks, villagers follow emeralds, armored legs + feet block sweet berry damage
- Cut iron now rusts (exposed, weathered, rusted) in rain/snow with open sky or next to water. Honeycomb waxes it,
  an axe removes wax or scrapes off a layer of rust. (Vanilla iron blocks can't rust without a mixin, so this covers the cut iron family.)
- Stackable layer blocks (1-8 layers, place more on top to stack) for dirt, coarse dirt, path, rooted dirt, soul sand, soul soil,
  sand, red sand and gravel. 1 block = 8 layers in the crafting grid, and back.
- Anvils can be repaired with 4 iron ingots per damage stage (damaged -> chipped -> anvil), and a Vanilla Plus advancement tab (9 advancements)
- Dead leaves for every tree (smoke leaves in a smoker), hay carpet, gold and netherite bars, and a charred (black, non-flammable) wood set
  (log, stripped log, wood, stripped wood, planks, slab, stairs, fence, gate, door, trapdoor, button, pressure plate; axes strip charred logs)
- Trades: librarians sell chiseled bookshelves, masons sell polished marble/limestone, wandering traders sell marble, limestone,
  dead leaves, framed glass, charred planks and wither bones. The stonecutter is renamed Saw Table and also cuts planks (slabs/stairs) and glass.
- Gold and netherite lanterns and chains (8 nuggets + torch for lanterns; nugget/ingot/nugget for chains; netherite uses scrap)
- Multitool (diamond pickaxe + axe + shovel + hoe + netherite ingot, shapeless): mines everything at diamond speed; right-click strips logs and flattens dirt into paths.
- Charred logs are made by cooking any burnable log on a campfire; mobs always drop the armor/items they spawn wearing or holding
- Turtle armor (chestplate, leggings, boots from turtle scutes), a full armadillo armor set, and wolf armor in copper, iron, gold,
  diamond, netherite (smithing upgrade from diamond) and turtle tiers. They reuse tinted vanilla armor textures.
- Three creative tabs (Stone & Glass, Wood & Plants, Metal & Gear) hold all the new blocks/items so the vanilla tabs stay clean
- Pet beds: a small 1x1 cushioned bed in all 16 wool colors (3 wool + 3 planks). Decorative for now; pets don't use them yet.
- Bark: stripping a log with an axe (or the multitool) drops bark; right-click a stripped log with bark to restore it. 3 bark craft into 3 paper.
- Hoppers: iron (normal speed), gold (2x) and netherite (4x). The copper filter hopper isn't done (it needs a custom menu).
- Calcite, smooth basalt and end stone now also get the full variant set (rough, cobbled, bricks, tiles, pillar, chiseled, cut, polished, mossy/cracked)
- Wool muffles sound: noises made inside or right next to a wool block (pistons, doors, note blocks...) are silenced, for silent redstone builds
