"""隣への続き方・盤全体方式(ver1.3.07.03)のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.unitcell import (
    CELLS_IMAGE, continuation_profile, global_null, global_phase_match, match_cells, match_profile, phases, tile,
)


def cont(p, cell):
    return continuation_profile(match_cells(p, cell, return_maps=True))


class TestContinuation(unittest.TestCase):
    def test_ideal_is_one(self):
        for name in CELLS_IMAGE:
            c = cont(tile(name, (20, 20)), name)
            self.assertEqual(c["cont_all"], 1.0)
            self.assertEqual(c["n_multi_exact"], 0)

    def test_den_counts(self):
        """完全一致した窓 ny × nx の盤: 右の分母 = ny(nx − 1)、上の分母 = (ny − 1)nx。"""
        c = cont(tile("checker", (10, 10)), "checker")
        self.assertEqual(c["den"]["right"], 9 * 8)
        self.assertEqual(c["den"]["up"], 8 * 9)
        self.assertEqual(c["den_all"], 4 * 72)

    def test_two_domains(self):
        """左右で位相の違う hstripe: 境目の右・左の組だけが続かない。"""
        p = np.concatenate([tile("hstripe", (10, 10), (0, 0)), tile("hstripe", (10, 10), (1, 0))], axis=1)
        c = cont(p, "hstripe")
        self.assertEqual(c["den"]["right"] - c["num"]["right"], 9)
        self.assertEqual(c["cont"]["up"], 1.0)

    def test_chance(self):
        c = cont(tile("hstripe", (10, 10)), "hstripe")       # h = 2, w = 1
        self.assertEqual(c["chance"]["right"], 0.25)
        self.assertEqual(c["chance"]["up"], 0.5)

    def test_random_near_chance(self):
        p = np.random.default_rng(3).choice(np.array([-1, 1], np.int8), (120, 120))
        c = cont(p, "checker")
        self.assertAlmostEqual(c["cont_all"], c["chance_all"], delta=0.05)

    def test_independent_of_existing(self):
        """phase_profile の結果は変わらない(同じ結果から両方を求められる)。"""
        r, prof = match_profile(tile("checker2", (12, 12)), "checker2")
        self.assertEqual(prof["same_phase_frac"], 1.0)
        self.assertEqual(continuation_profile(r)["cont_all"], 1.0)


class TestGlobal(unittest.TestCase):
    def test_ideal(self):
        for name in CELLS_IMAGE:
            for k, a in enumerate(phases(name)):
                g = global_phase_match(tile(name, (16, 16), a), name)
                self.assertEqual(g["M"][k], 1.0)
                self.assertEqual(g["best_phase"], k)

    def test_ignores_empty_and_matches_m_abs(self):
        T = tile("dstripe2", (20, 20))
        p = T.copy()
        p[:, :10] = 0
        p[0, 15] *= -1
        g = global_phase_match(p, "dstripe2")
        f = p != 0
        m_abs = float((p[f] * T[f]).mean())
        self.assertEqual(g["n_sites"], int(f.sum()))
        self.assertAlmostEqual(g["M"][0], (1 + m_abs) / 2)

    def test_antiphase_halves_cancel(self):
        p = tile("dstripe2", (20, 20))
        p[:, 10:] *= -1
        g = global_phase_match(p, "dstripe2")
        self.assertTrue(all(abs(m - 0.5) < 1e-12 for m in g["M"]))

    def test_null_reproducible_and_keeps_composition(self):
        p = tile("checker", (12, 12))
        a = global_null(p, "checker", n=50, seed=1)
        b = global_null(p, "checker", n=50, seed=1)
        self.assertEqual(a, b)
        self.assertLess(a["null_p95"], 1.0)
        self.assertEqual(a["frac_ge"], 0.0)

    def test_empty(self):
        g = global_phase_match(np.zeros((6, 6), np.int8), "checker")
        self.assertEqual(g["n_sites"], 0)
        self.assertTrue(np.isnan(global_null(np.zeros((6, 6), np.int8), "checker")["null_mean"]))


class TestContinuationComplete(unittest.TestCase):
    def test_holes_do_not_lower_cont_c(self):
        """空いたマスがあっても、並びが完全なら cont_c は 1(cont は下がる)。"""
        p = tile("checker2", (24, 24))
        p[::5, ::7] = 0
        c = cont(p, "checker2")
        self.assertEqual(c["cont_c_all"], 1.0)
        self.assertLess(c["cont_all"], 1.0)
        self.assertLessEqual(c["den_c_all"], c["den_all"])


if __name__ == "__main__":
    unittest.main()
