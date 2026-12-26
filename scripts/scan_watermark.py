#!/usr/bin/env python3
"""Watermark/garbled-text heuristic scanner (AC gate: 漏洞2 — 自动检测代替纯人眼).
Method: 4-corner crops + edge-density score. Text/sig watermarks are dense small-edge
clusters; cel-art corners are usually smooth. Heuristic TRIAGE (flags for human review),
not OCR — honest about limits: cel-dense corners may false-positive.
Usage: python3 scan_watermark.py img1.png [img2.png ...]  → prints report, exit 1 if any flagged.
"""
import sys
from PIL import Image, ImageFilter

CROP_FRAC = 0.16          # corner crop = 16% of each dimension
EDGE_DENSITY_THRESHOLD = 0.15  # tuned on 12/26 known pair: bad BL=0.21, clean max BL=0.09


def corner_scores(path):
    im = Image.open(path).convert("L")
    w, h = im.size
    cw, ch = int(w * CROP_FRAC), int(h * CROP_FRAC)
    boxes = {"TL": (0, 0, cw, ch), "TR": (w - cw, 0, w, ch),
             "BL": (0, h - ch, cw, h), "BR": (w - cw, h - ch, w, h)}
    out = {}
    for name, box in boxes.items():
        c = im.crop(box).filter(ImageFilter.FIND_EDGES)
        px = list(c.getdata())
        out[name] = sum(1 for v in px if v > 64) / max(len(px), 1)
    return out


def scan(paths):
    flagged = []
    for p in paths:
        scores = corner_scores(p)
        hot = [k for k, v in scores.items() if v > EDGE_DENSITY_THRESHOLD]
        status = "FLAG" if hot else "ok"
        print(f"{status:4} {p}  " + "  ".join(f"{k}={v:.2f}" for k, v in scores.items()))
        if hot:
            flagged.append((p, hot))
    return flagged


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    flagged = scan(sys.argv[1:])
    sys.exit(1 if flagged else 0)
