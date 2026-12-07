#!/usr/bin/env python3
"""Runs every generator in the right order (generate.py first, then every gen_*.py alphabetically).
The GitHub workflow runs this before building, so the repo only needs the scripts, not the generated files.
Locally:  pip install pillow && python3 tools/generate_all.py"""
import glob, os, subprocess, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
scripts = ["tools/generate.py"] + sorted(glob.glob("tools/gen_*.py"))
for s in scripts:
    print(f"== {s}")
    subprocess.run([sys.executable, s], check=True)
print("all generators done")
