#!/usr/bin/env python3
"""Run the figure skill's layout check on drawn fixtures with known answers.

The check needs numpy and Pillow, which a plain system Python may lack; the tests then skip, and
running them in an environment that has both is a manual boundary.
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/multipanel-figure/scripts/layout_check.py"
try:
    import numpy as np
    from PIL import Image
except ImportError:
    np = None


@unittest.skipIf(np is None, "numpy and Pillow are not installed")
class LayoutCheck(unittest.TestCase):
    def run_check(self, pixels, *arguments):
        with tempfile.TemporaryDirectory(prefix="rrs-layout-") as folder:
            image = Path(folder) / "figure.png"
            Image.fromarray(pixels).save(image)
            extra = []
            if arguments:
                panels = Path(folder) / "panels.json"
                panels.write_text(json.dumps(arguments[0]))
                extra = ["--panels", str(panels)]
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(image), "--width-mm", "100", *extra],
                capture_output=True, text=True, check=False, timeout=60,
            )

    def canvas(self):
        # 100 x 50 mm at 10 px per mm, white with a one-pixel ink frame so the crop is the page.
        pixels = np.full((500, 1000, 3), 255, np.uint8)
        pixels[[0, -1], :] = 0
        pixels[:, [0, -1]] = 0
        return pixels

    def test_full_page_passes_and_reports_zero(self):
        pixels = self.canvas()
        pixels[::20, :] = 0  # a line every 2 mm leaves no 10 mm blank square
        result = self.run_check(pixels)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("10 mm: 0.0%", result.stdout)

    def test_half_blank_page_fails_both_limits(self):
        pixels = self.canvas()
        pixels[:, :500][::20, :] = 0  # left half inked, right half blank
        result = self.run_check(pixels)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"10 mm: (49|50)\.\d% +OVER")
        self.assertRegex(result.stdout, r"15 mm: (49|50)\.\d% +OVER")

    def test_a_gap_narrower_than_the_square_is_not_counted(self):
        pixels = self.canvas()
        pixels[::20, :] = 0
        pixels[:, 400:480] = 255  # an 8 mm blank band: no 10 mm square fits
        pixels[[0, -1], 400:480] = 0
        result = self.run_check(pixels)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("10 mm: 0.0%", result.stdout)

    def test_panel_boxes_give_gaps_and_panel_blank_share(self):
        pixels = self.canvas()
        pixels[:, :500][::20, :] = 0
        panels = [
            {"name": "a", "x": 0, "y": 0, "w": 48, "h": 50},
            {"name": "b", "x": 52, "y": 0, "w": 48, "h": 50},
        ]
        result = self.run_check(pixels, panels)
        self.assertIn("gap a-b: 4.0 mm", result.stdout)
        self.assertRegex(result.stdout, r"panel b: \d+\.\d% +OVER")
        self.assertRegex(result.stdout, r"panel a: 0\.0%")


if __name__ == "__main__":
    unittest.main(verbosity=2)
