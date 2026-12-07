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

## Regenerating assets
Everything under `src/main/resources` (and `GeneratedBlocks.java`) is produced by scripts. Needs `pip install pillow`.
Run in this order from the project root:
    python3 tools/generate.py     # ladders, ravager tusk, copper bulb recipe
    python3 tools/gen_stone.py    # marble + limestone families, worldgen, husk sand drop
    python3 tools/gen_metal.py    # cut metals, metal ladders, gold/netherite doors + trapdoors
Edit a script, re-run, commit the changed files.

## Included so far
- Ladders for spruce, birch, jungle, acacia, dark oak, mangrove, cherry, pale oak, bamboo, crimson, warped
- Ravager tusk (ravager drop); copper bulb = 4 copper ingots + 1 redstone; husks drop sand
- Marble and limestone: natural block (generates underground in the overworld) plus rough, cobbled, large bricks,
  small bricks, tiles, pillar, chiseled (creeper / skeleton face), cut, polished, each with mossy and cracked versions,
  and slabs/stairs/walls where it makes sense. Crafting + stonecutter recipes included (188 blocks total).
- Cut iron / gold / netherite (+ slabs and stairs); ladders in iron, copper, gold, netherite;
  doors and trapdoors in gold and netherite (redstone-operated like iron). Crafting + stonecutter recipes included.
