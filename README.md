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
Textures, models, blockstates, recipes, loot tables, tags and lang are produced by
`python3 tools/generate.py` (needs `pip install pillow`). Edit the script, re-run, done.

## Included so far
- Ladders for spruce, birch, jungle, acacia, dark oak, mangrove, cherry, pale oak, bamboo, crimson, warped
  (recipe: 6 sticks + 1 matching planks -> 3 ladders; climbable; axe-mineable)
- Ravager tusk item (dropped by ravagers, 1-2, looting increases it)
- Copper bulb recipe changed to 4 copper ingots + 1 redstone
