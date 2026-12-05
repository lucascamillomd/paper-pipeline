#!/usr/bin/env python3
"""Measure blank area and panel gaps in a figure rendered at print size.

Usage: layout_check.py FIGURE.png --width-mm 183 [--panels panels.json]

This is the empty-space check of references/style.md §9. Switch off any background wash, row band
or period shading before rendering the image. panels.json lists each panel's ink bounds in mm from
the image's top left: [{"name": "a", "x": 0, "y": 0, "w": 60, "h": 45}, ...]. Exit status is 1 when
a limit is exceeded. Needs numpy and Pillow.
"""

import argparse
import json
import sys

import numpy as np
from PIL import Image

PX_PER_MM = 300 / 25.4
FIGURE_LIMITS = {10: 20.0, 15: 5.0}  # square side in mm: largest blank share of the figure, in %
PANEL_LIMIT, PANEL_MIN_MM, GAP_RANGE_MM = 30.0, 30.0, (1.5, 3.0)


def opened(blank, side):
    """Return the part of `blank` covered by side x side squares of blank pixels."""
    height, width = blank.shape
    if min(height, width) < side:
        return np.zeros_like(blank)
    total = np.pad(blank, ((1, 0), (1, 0))).astype(np.int64).cumsum(0).cumsum(1)
    inside = total[side:, side:] - total[:-side, side:] - total[side:, :-side] + total[:-side, :-side]
    rows, columns = np.nonzero(inside == side * side)
    marks = np.zeros((height + 1, width + 1), np.int64)
    for down, across, sign in ((0, 0, 1), (side, 0, -1), (0, side, -1), (side, side, 1)):
        np.add.at(marks, (rows + down, columns + across), sign)
    return marks.cumsum(0).cumsum(1)[:height, :width] > 0


def share(blank, side_mm):
    return 100 * opened(blank, round(side_mm * PX_PER_MM)).mean() if blank.size else 0.0


def gaps(panels):
    """Yield (first, second, mm) for panels that face each other with no panel between them."""
    for index, a in enumerate(panels):
        for b in panels[index + 1 :]:
            for along, across, length, depth in (("x", "y", "w", "h"), ("y", "x", "h", "w")):
                first, second = sorted((a, b), key=lambda panel: panel[along])
                low, high = first[along] + first[length], second[along]
                start = max(a[across], b[across])
                stop = min(a[across] + a[depth], b[across] + b[depth])
                if high < low or stop <= start:
                    continue
                blocked = any(
                    c is not a and c is not b
                    and c[along] < high and c[along] + c[length] > low
                    and c[across] < stop and c[across] + c[depth] > start
                    for c in panels
                )
                if not blocked:
                    yield first["name"], second["name"], high - low


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("figure")
    parser.add_argument("--width-mm", type=float, required=True, help="print width of the image")
    parser.add_argument("--panels", help="JSON list of panel ink bounds in mm")
    arguments = parser.parse_args()

    image = Image.open(arguments.figure).convert("RGB")
    width = round(arguments.width_mm * PX_PER_MM)
    image = image.resize((width, round(image.height * width / image.width)))
    page = (np.asarray(image) > 240).all(2)
    rows, columns = np.nonzero(~page)
    blank = page[rows.min() : rows.max() + 1, columns.min() : columns.max() + 1]

    over = False
    print("Blank area a square of this side fits, as a share of the figure:")
    for side, limit in FIGURE_LIMITS.items():
        value = share(blank, side)
        over |= value > limit
        print(f"  {side} mm: {value:.1f}%{'  OVER' if value > limit else ''} (limit {limit:g}%)")
    if arguments.panels:
        with open(arguments.panels) as handle:
            panels = json.load(handle)
        for panel in panels:
            x, y, w, h = (round(panel[key] * PX_PER_MM) for key in "xywh")
            if min(panel["w"], panel["h"]) < PANEL_MIN_MM:
                print(f"  panel {panel['name']}: under {PANEL_MIN_MM:g} mm, no limit")
                continue
            value = share(page[y : y + h, x : x + w], 10)
            over |= value > PANEL_LIMIT
            flag = "  OVER" if value > PANEL_LIMIT else ""
            print(f"  panel {panel['name']}: {value:.1f}%{flag} (limit {PANEL_LIMIT:g}%)")
        for first, second, gap in gaps(panels):
            note = "" if GAP_RANGE_MM[0] <= gap <= GAP_RANGE_MM[1] else "  outside 1.5-3 mm"
            print(f"  gap {first}-{second}: {gap:.1f} mm{note}")
    return int(over)


if __name__ == "__main__":
    sys.exit(main())
