#!/usr/bin/env python3
"""Caption audit for your character training set.
Canon list is YOURS to edit below: REJECT = hard violations, DOWNGRADE = variants to tier down.
Usage: python3 audit_captions.py <dataset_dir>
"""
import os
import re
import sys

# ── EDIT THIS LIST to your character's canon ──
REJECT = re.compile(r"\b(blue eyes|tanned|dark skin|bob cut|short hair)\b")
DOWNGRADE = re.compile(r"\b(brown eyes|smile)\b")


def audit(root):
    reject_hits, downgrade_hits, scanned = [], [], 0
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".txt"):
                continue
            p = os.path.join(dirpath, fn)
            with open(p, encoding="utf-8", errors="replace") as f:
                text = f.read()
            scanned += 1
            m = REJECT.search(text)
            if m:
                reject_hits.append((p, m.group(0)))
            m = DOWNGRADE.search(text)
            if m:
                downgrade_hits.append((p, m.group(0)))
    return scanned, reject_hits, downgrade_hits


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    scanned, rejects, downgrades = audit(sys.argv[1])
    print(f"scanned {scanned} captions under {sys.argv[1]}")
    for p, tag in rejects:
        print(f"REJECT    {tag:12} {p}")
    for p, tag in downgrades:
        print(f"downgrade {tag:12} {p}")
    print(f"SUMMARY: reject={len(rejects)} downgrade={len(downgrades)}")
    sys.exit(1 if rejects else 0)
