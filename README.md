# Vanilla Plus (NeoForge 26.3.0.119, Minecraft 26.3)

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
- Bookshelves for every wood except oak (count as enchanting-table power, drop 3 books without Silk Touch)
- Right-click fully grown crops to harvest + auto-replant; punching an entity with a torch sets it on fire
