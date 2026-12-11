"""基本 8 模様の登録(ver1.3.07.03.5)のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from helpers import ideal_pattern
from simulation.analysis.order import classify
from simulation.analysis.unitcell import (
    CELLS_IMAGE, chance_exact, continuation_profile, global_phase_match, match_cells, match_profile,
    minimal_rect_period, phases, tile, translation_phase,
)

BASIC8 = ("checker", "vstripe", "hstripe", "checker2", "vstripe2", "hstripe2", "dstripe2r", "dstripe2")
SHAPES = {"checker": (2, 2), "vstripe": (1, 2), "hstripe": (2, 1), "checker2": (4, 4), "vstripe2": (1, 4),
          "hstripe2": (4, 1), "dstripe2r": (4, 4), "dstripe2": (4, 4)}
N_PHASES = {"checker": 2, "vstripe": 2, "hstripe": 2, "checker2": 8, "vstripe2": 4, "hstripe2": 4,
            "dstripe2r": 4, "dstripe2": 4}


class TestBasic8(unittest.TestCase):
    def test_registered_first_five_unchanged(self):
        """既存の 5 つは前のまま、最初に並ぶ。checker3 は登録しない(保留)。"""
        self.assertEqual(list(CELLS_IMAGE)[:5], ["hstripe", "checker", "checker2", "dstripe2", "dstripe2r"])
        self.assertEqual(set(CELLS_IMAGE), set(BASIC8))
        self.assertNotIn("checker3", CELLS_IMAGE)

    def test_shape_period_phases(self):
        for name in BASIC8:
            self.assertEqual(minimal_rect_period(name), SHAPES[name], name)
            self.assertEqual(len(phases(name)), N_PHASES[name], name)
            self.assertEqual(chance_exact(name), N_PHASES[name] / 2 ** (SHAPES[name][0] * SHAPES[name][1]))

    def test_matches_seed_pattern_and_classify(self):
        for name in BASIC8:
            p = ideal_pattern(name, size=24)
            self.assertIsNotNone(translation_phase(p, name), name)
            self.assertEqual(classify(tile(name, (40, 40)))["pattern"], name)

    def test_all_methods_on_ideal(self):
        for name in BASIC8:
            p = tile(name, (24, 24))
            r, pr = match_profile(p, name)
            self.assertEqual(pr["frac_exact"], 1.0)
            self.assertEqual(pr["n_phases_exact"], 1)
            self.assertEqual(continuation_profile(r)["cont_c_all"], 1.0)
            self.assertEqual(global_phase_match(p, name)["M_max"], 1.0)

    def test_rotation_pairs(self):
        """縦しまと横しま、2×2 縦しまと 2×2 横しま、\\ と / は、90° 回すと互いになる。"""
        for a, b in (("vstripe", "hstripe"), ("vstripe2", "hstripe2"), ("dstripe2", "dstripe2r")):
            for k in (1, 3):
                self.assertIsNotNone(translation_phase(np.rot90(tile(a, (16, 16)), k), b), (a, k))
                self.assertIsNone(translation_phase(np.rot90(tile(a, (16, 16)), k), a), (a, k))

    def test_stripes_do_not_match_each_other(self):
        """縦しまの盤には横しまのセルが完全一致しない(逆も)。"""
        self.assertEqual(match_cells(tile("vstripe", (20, 20)), "hstripe")["n_exact"], 0)
        self.assertEqual(match_cells(tile("hstripe2", (20, 20)), "vstripe2")["n_exact"], 0)


if __name__ == "__main__":
    unittest.main()
