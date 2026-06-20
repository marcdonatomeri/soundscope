#!/usr/bin/env python3
import shutil, glob, os

src_dir = "static/Graficos_ANOVA"
dst_dir = "/Users/marcdonatomeri/.gemini/antigravity/brain/3d9c58ea-9cad-4574-819b-ae3e819d7bc2/artifacts"
os.makedirs(dst_dir, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src_dir, "*.png"))):
    dst = os.path.join(dst_dir, os.path.basename(f))
    shutil.copy2(f, dst)
    print(f"OK: {os.path.basename(f)}")
