import json
import os
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import two_view as t  # noqa: E402

PLAN = os.path.join(HERE, "..", "starter", "snow_home.py")


def answer(flat, width=2720, height=1530, seed=1):
    """what an image model sends back: squares that do not fall on whole picture pixels, with a little noise"""
    h, w = flat.shape[:2]
    y = (np.arange(height) * w / width).astype(int).clip(0, h - 1)
    x = (np.arange(width) * w / width).astype(int).clip(0, w - 1)
    a = flat[np.ix_(y, x)].astype(int) + np.random.RandomState(seed).randint(-3, 4, (height, width, 1))
    return a.clip(0, 255).astype("u1")


class TwoView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iso, cls.top = t.draw(PLAN, "iso"), t.draw(PLAN, "top")

    def setUp(self):
        self.d = tempfile.mkdtemp()

    def p(self, n):
        return os.path.join(self.d, n)

    def put(self, a, n):
        Image.fromarray(a).save(self.p(n))
        return self.p(n)

    def test_both_views_know_the_same_metres(self):
        iso, top = t.View("iso", (400, 400), (200, 100)), t.View("top", (400, 400), (200, 100))
        self.assertEqual(iso.I(0, 0), top.I(0, 0))
        self.assertEqual(top.I(1, 0), (232, 100))
        self.assertEqual(top.I(0, 1), (200, 124))
        self.assertEqual(top.I(0, 0, 1), (200, 74))
        self.assertEqual(iso.I(1, 1), (200, 123))                    # towards the corner that faces us: straight down
        self.assertEqual(iso.I(0, 0, 1), (200, 72))

    def test_what_stands_in_front_is_drawn_last(self):
        for kind in ("iso", "top"):
            v, seen = t.View(kind, (100, 100), (50, 50)), []
            v.add("near", lambda: seen.append("near"), 2, 5)
            v.add("far", lambda: seen.append("far"), 2, 1)
            v.add("ground", lambda: seen.append("ground"), order=(-9, -9))
            v.finish()
            self.assertEqual(seen, ["ground", "far", "near"])

    def test_end_walls_are_seen_from_the_corner_only(self):
        for kind, n in (("iso", 3), ("top", 2)):
            v = t.View(kind, (200, 200), (100, 100), ground=(0, 0, 0))
            v.box(0, 0, 2, 1, 0, 1, (200, 100, 50))
            a = np.asarray(v.finish()).reshape(-1, 3)
            self.assertEqual(len(np.unique(a, axis=0)) - 1, n)

    def test_skip_leaves_out_and_knows_the_names(self):
        self.assertTrue((t.draw(PLAN, "iso", ["fox"]) != self.iso).any())
        with self.assertRaises(SystemExit):
            t.draw(PLAN, "iso", ["dragon"])

    def test_measure_finds_every_grid_and_take_brings_it_back(self):
        for w in (448, 440):
            a = answer(self.iso[:252, :w])
            across, down, s, d = t.measure(a, 448)
            self.assertEqual(across, w)
            self.assertAlmostEqual(down, w * 1530 / 2720, delta=.5)
            self.assertGreater(min(s, d), .2)
            g = t.take(a, across)
            n = min(len(g), 247)
            self.assertLess((np.abs(g[:n].astype(int) - self.iso[:n, :w]).sum(2) > 30).mean(), .002)

    def test_a_smooth_picture_has_no_grid(self):
        a = np.linspace(0, 255, 2720)[None, :, None].repeat(1530, 0).repeat(3, 2).astype("u1")
        self.put(a, "smooth.png")
        self.assertEqual(t.main(["measure", self.p("smooth.png")]), 1)

    def test_strip_and_join(self):
        first = t.draw(PLAN, "iso", ["scarecrow", "fox", "block", "lamp", "gate", "garden", "sledge", "letter box"])
        whole, without = self.put(self.iso, "whole.png"), self.put(first, "first.png")
        up = self.put(first[:252], "up.png")
        t.main(["strip", "--done", up, "--flat", whole, "--without", without, "--at", "204", "--out", self.p("next.png"), "--whole", self.p("w.png")])
        self.assertEqual(Image.open(self.p("next.png")).size, (448 * 6, 252 * 6))
        self.assertTrue((np.asarray(Image.open(self.p("w.png"))) == self.iso).all())
        low = self.put(self.iso[204:456], "low.png")
        t.main(["join", "--upper", up, "--lower", low, "--at", "204", "--flat", whole, "--without", without, "--out", self.p("j.png")])
        self.assertTrue((np.asarray(Image.open(self.p("j.png"))) == self.iso).all())

    def test_join_wants_an_overlap(self):
        with self.assertRaises(SystemExit):
            t.join(self.iso[:252], self.iso[240:], 240)

    def test_night(self):
        day = np.zeros((90, 120, 3), "u1") + np.array([225, 232, 244], "u1")
        day[20:24, 20:24] = 255, 214, 120
        day[60:64, 90:94] = 120, 226, 232
        n = t.night(day, [[20, 30, 30, 1.]], [[15, 15, 30, 30]], [[92, 62, 6, 24, [96, 232, 232]]]).astype(int)
        self.assertTrue((n[20:24, 20:24] == day[20:24, 20:24]).all() and (n[61, 91] == day[61, 91]).all())
        far = n[5, 110]
        self.assertGreater(n[36, 20].sum(), far.sum() + 60)                        # a warm pool
        self.assertGreater(n[62, 102, 1] - n[62, 102, 0], far[1] - far[0] + 15)    # turquoise round the thing that glows
        self.assertEqual(len(np.unique(n[:10, 80:].reshape(-1, 3), axis=0)), 1)    # equal stays equal

    def test_the_lights_of_the_starter_lie_in_the_picture(self):
        z = json.load(open(os.path.join(HERE, "..", "starter", "snow_home_lights.json")))
        for v in ("iso", "top"):
            for x, y, *_ in z[v]["lamps"] + z[v]["glow"]:
                self.assertTrue(0 <= x < 448 and 0 <= y < 456)

    def test_nothing_is_written_over_what_is_read(self):
        f = self.put(self.iso, "a.png")
        with self.assertRaises(SystemExit):
            t.main(["card", "--picture", f, "--out", f])


if __name__ == "__main__":
    unittest.main()
