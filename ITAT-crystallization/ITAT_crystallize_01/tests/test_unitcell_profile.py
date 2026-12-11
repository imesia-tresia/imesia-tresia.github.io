"""位相の分布(phase_profile など、ver1.3.07.02)のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.unitcell import (
    CELLS_IMAGE, chance_exact, flip_exact_theory, match_cells, match_profile, phase_distances, phases,
    tile, translation_phase,
)


class TestProfile(unittest.TestCase):
    def test_existing_outputs_unchanged(self):
        """phase_profile の frac_exact・n_exact は match_cells と同じ。"""
        p = tile("checker2", (20, 20))
        p[3, 7] = 0
        p[10, 10] *= -1
        r, prof = match_profile(p, "checker2")
        self.assertEqual(prof["n_exact"], match_cells(p, "checker2")["n_exact"])
        self.assertEqual(prof["frac_exact"], r["frac_exact"])

    def test_ideal_one_phase_coherent(self):
        for name in CELLS_IMAGE:
            for k, a in enumerate(phases(name)):
                _, prof = match_profile(tile(name, (24, 24), a), name)
                self.assertEqual(prof["n_phases_exact"], 1)
                self.assertEqual(prof["share_of_exact"][k], 1.0)
                self.assertEqual(prof["same_phase_frac"], 1.0)
                self.assertEqual(prof["n_multi_exact"], 0)

    def test_pairs_count(self):
        """完全一致した窓 ny × nx の盤では、組の数は ny(nx − 1) + (ny − 1)nx。"""
        _, prof = match_profile(tile("checker", (10, 10)), "checker")
        self.assertEqual(prof["n_pairs"], 9 * 8 + 8 * 9)

    def test_denominators(self):
        """左右で位相の違う 2 領域: share_of_exact は完全一致した窓、exact_per_complete は完全な窓が分母。"""
        p = np.concatenate([tile("hstripe", (10, 10), (0, 0)), tile("hstripe", (10, 10), (1, 0))], axis=1)
        _, prof = match_profile(p, "hstripe")
        self.assertEqual(prof["share_of_exact"], [0.5, 0.5])
        self.assertEqual(prof["exact_per_complete"], [0.5, 0.5])
        self.assertEqual(prof["n_pairs"] - prof["n_same_pairs"], 9)      # 境目をまたぐ横の組だけ位相が違う

    def test_chance_and_theory(self):
        self.assertEqual(chance_exact("hstripe"), 0.5)
        self.assertEqual(chance_exact("checker"), 2 / 16)
        self.assertEqual(chance_exact("checker2"), 8 / 2 ** 16)
        for name in CELLS_IMAGE:
            own, anyp = flip_exact_theory(name, 0.5)
            self.assertAlmostEqual(anyp, chance_exact(name))
            self.assertEqual(flip_exact_theory(name, 0.0), (1.0, 1.0))
            self.assertEqual(phase_distances(name)[0], 0)

    def test_translation_phase(self):
        self.assertEqual(translation_phase(tile("checker", (8, 8), (0, 1)), "checker"), 1)
        self.assertIsNone(translation_phase(tile("dstripe2", (8, 8)), "dstripe2r"))
        self.assertIsNotNone(translation_phase(np.rot90(tile("dstripe2", (8, 8))), "dstripe2r"))

    def test_empty(self):
        _, prof = match_profile(np.zeros((8, 8), np.int8), "checker")
        self.assertEqual(prof["n_pairs"], 0)
        self.assertTrue(np.isnan(prof["same_phase_frac"]))


if __name__ == "__main__":
    unittest.main()
