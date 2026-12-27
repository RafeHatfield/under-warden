"""The trapped chest: the empty chest Rafe approved (tile 9938) with four iron spikes standing in it. Writes tile 9939.

The game shows a trapped chest as an open chest with spikes, so that a careful player can see it. The new chests had no such picture.
Nothing of the chest is redrawn; no generating. Side and shade are the empty chest's own.
"""
import shutil
from pathlib import Path
from PIL import Image

A = Path(__file__).resolve().parents[2] / "src/Presentation/assets/tier1_ashlar"
SPIKE = ["l..", "l..", "lm.", "lm.", "lmd", "lmd", "lmd"]            # lit from the left, dark to the right
TONE = dict(l=(172, 178, 184, 255), m=(112, 116, 124, 255), d=(66, 68, 76, 255))

im = Image.open(A / "tier1_ashlar_9938.png").convert("RGBA")
for i, x0 in enumerate((8, 12, 16, 20)):
    y0 = 13 - i % 2
    for y, row in enumerate(SPIKE + ["lmd"] * (i % 2)):
        for x, c in enumerate(row):
            if c != ".": im.putpixel((x0 + x, y0 + y), TONE[c])
im.save(A / "tier1_ashlar_9939.png")
for part in ("side", "contact"): shutil.copy(A / f"tier1_ashlar_9938_{part}.png", A / f"tier1_ashlar_9939_{part}.png")
