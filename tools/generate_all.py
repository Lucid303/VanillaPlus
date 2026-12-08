#!/usr/bin/env python3
"""Runs every generator in the right order (generate.py first, then every gen_*.py alphabetically),
then copies any PNGs from custom_textures/ over the generated textures.
The GitHub workflow runs this before building, so the repo only needs the scripts, not the generated files.
Locally:  pip install pillow && python3 tools/generate_all.py"""
import glob, os, shutil, subprocess, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
scripts = ["tools/generate.py"] + sorted(glob.glob("tools/gen_*.py"))
for s in scripts:
    print(f"== {s}")
    subprocess.run([sys.executable, s], check=True)

# Your own textures win over the generated ones. Mirror the textures folder:
#   custom_textures/block/birch_ladder.png  ->  assets/vanillaplus/textures/block/birch_ladder.png
custom, dest = "custom_textures", "src/main/resources/assets/vanillaplus/textures"
applied = 0
if os.path.isdir(custom):
    for dirpath, _, files in os.walk(custom):
        for f in files:
            if f.lower().endswith(".png"):
                src = os.path.join(dirpath, f)
                target = os.path.join(dest, os.path.relpath(src, custom))
                if not os.path.exists(target):
                    print(f"  warning: {src} doesn't match any generated texture (check the name/folder)")
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copyfile(src, target); applied += 1
print(f"applied {applied} custom textures")
subprocess.run([sys.executable, "tools/validate.py"], check=False)
print("all generators done")
