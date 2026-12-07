Put your own 16x16 PNG textures here to replace the generated ones. The build copies them over the
generated textures, so they survive every update.

The folders mirror the mod's textures folder:
  custom_textures/block/birch_ladder.png     replaces the birch ladder block texture
  custom_textures/block/marble_cobbled.png   replaces cobbled marble
  custom_textures/block/gold_door_top.png    (doors have _top and _bottom; pillars/chiseled/cut have a _top end texture)
  custom_textures/item/ravager_tusk.png      replaces the ravager tusk item
  custom_textures/item/gold_door.png         door item icon

The file name is the block/item id: lowercase name with underscores (e.g. "Large Granite Bricks" = granite_large_bricks).
Slabs, stairs and walls reuse the texture of the block they're made from, so changing marble_cobbled.png
also changes cobbled marble slabs, stairs and walls.
Keep the same size (16x16) and keep transparent pixels for ladders, doors, trapdoors.
