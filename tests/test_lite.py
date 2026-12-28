#!/usr/bin/env python3
"""Automated tests for CRT & Dither Post-FX Lite (MIT)."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import crt_lite  # noqa: E402
import png_io  # noqa: E402


class TestCrtDitherLite(unittest.TestCase):
    def test_renders_sample_png_with_bayer2x2(self):
        w, h, rows = png_io.read_png(ROOT / "samples" / "harbor_beacon.png")
        out = crt_lite.render_lite(w, h, rows, dither="bayer2x2", scanline=0.30, curvature=0.16)
        data = png_io.encode_png(w, h, out)
        rw, rh, _ = png_io.decode_png(data)
        self.assertEqual((rw, rh), (w, h))

    def test_rejects_pro_dither_modes(self):
        w, h, rows = png_io.read_png(ROOT / "samples" / "harbor_beacon.png")
        for mode in ("bayer4x4", "bayer8x8", "halftone4x4"):
            with self.assertRaises(ValueError):
                crt_lite.render_lite(w, h, rows, dither=mode)

    def test_cli_exit_codes(self):
        self.assertEqual(crt_lite.main(["presets"]), 0)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.png"
            self.assertEqual(crt_lite.main(["render", str(ROOT / "samples" / "harbor_beacon.png"), "--out", str(out)]), 0)
            self.assertTrue(out.exists())
            self.assertEqual(crt_lite.main(["render", str(ROOT / "samples" / "harbor_beacon.png"), "--out", str(out), "--dither", "bayer4x4"]), 2)
            self.assertEqual(crt_lite.main(["render", str(Path(td) / "missing.png"), "--out", str(out)]), 2)

    def test_lite_stays_lite_no_pro_leak(self):
        src = (ROOT / "crt_lite.py").read_text(encoding="utf-8")
        for tok in ("BAYER_4", "BAYER_8", "HALFTONE_4", "export_godot", "export_unity", "phosphor_amber", "emerald_crt", "gdshader"):
            self.assertNotIn(tok, src)

    def test_zero_trademarks_and_cjk(self):
        tm_pat = re.compile(r"\b(?:Aseprite|Trinitron|Sony|NES|SNES|Game Boy|Steam|Photoshop|Figma|Excel|GIMP|PICO-8)\b", re.I)
        for fp in ROOT.rglob("*"):
            if not fp.is_file() or fp.name == "test_lite.py" or "__pycache__" in fp.parts or fp.suffix == ".png":
                continue
            txt = fp.read_text(encoding="utf-8")
            self.assertIsNone(tm_pat.search(txt), f"trademark in {fp.name}")
            self.assertIsNone(re.search(r"[\u4e00-\u9fff]", txt), f"CJK in {fp.name}")


if __name__ == "__main__":
    unittest.main()
