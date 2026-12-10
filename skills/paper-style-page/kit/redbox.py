#!/usr/bin/env python3
"""Crop a screenshot to the part that matters and draw red boxes / labels on it.

usage: redbox.py IN.png OUT.png [--crop X,Y,W,H] [--box X,Y,W,H]... [--label "text"]... [--max-width 1400]

--crop   keep only this region of the input (pixel coords of the input)
--box    red rectangle, coords are in the CROPPED image; repeat for several boxes
--label  small red caption drawn above the matching --box (same order)
Upload the result with WriteCanvasAsset and show it with ShotCarousel (<= 260 px thumb, click to enlarge).
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--crop"); ap.add_argument("--box", action="append", default=[]); ap.add_argument("--label", action="append", default=[])
ap.add_argument("--max-width", type=int, default=1400)
a = ap.parse_args()
im = Image.open(a.inp).convert("RGB")
if a.crop:
    x, y, w, h = map(int, a.crop.split(",")); im = im.crop((x, y, x + w, y + h))
d = ImageDraw.Draw(im)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(14, im.width // 60))
except Exception:
    font = ImageFont.load_default()
lw = max(3, im.width // 300)
for i, b in enumerate(a.box):
    x, y, w, h = map(int, b.split(","))
    d.rectangle([x, y, x + w, y + h], outline="#D00000", width=lw)
    if i < len(a.label):
        d.text((x, max(0, y - font.size - 6)), a.label[i], fill="#D00000", font=font)
if im.width > a.max_width:
    im = im.resize((a.max_width, int(im.height * a.max_width / im.width)))
im.save(a.out); print("wrote", a.out, im.size)
