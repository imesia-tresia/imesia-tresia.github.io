"""ξ_50 の終端の選び方(simulation/analysis/fourier_xi.py、ver1.3.07.07)のテスト。合否だけを確かめる。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.fourier_breadth import recovery_distance
from simulation.analysis.fourier_features import ab_spectrum, expected_kset
from simulation.analysis.fourier_xi import (
    c_endpoint, chance_radius, diagnose, endpoint_cap, r50_all, xi_endpoints,
)
from simulation.analysis.unitcell import tile

RHO = np.arange(0, 40.01, 0.25)


def sigmoid(center, width=1.5, lo=0.0, hi=0.9):
    return lo + (hi - lo) / (1 + np.exp(-(RHO - center) / width))


class TestPieces(unittest.TestCase):
    def test_r50_all_matches_recovery_distance(self):
        g = sigmoid(8) + 0.002 * RHO
        r = r50_all(RHO, g)
        for R in (5.0, 12.0, 25.0, 40.0):
            j = int(np.searchsorted(RHO, R, side="right")) - 1
            want = recovery_distance(RHO, g, 100, R)
            if want["why"] == "no_recovery":
                self.assertTrue(np.isnan(r[j]))
            else:
                self.assertAlmostEqual(r[j], want["r_50"], places=12)

    def test_chance_radius(self):
        ch = RHO ** 2 / 1000          # 0.1 を超えるのは ρ = 10 より後
        self.assertAlmostEqual(chance_radius(RHO, ch), 10.0)
        self.assertEqual(chance_radius(RHO, ch + 1), 0.0)

    def test_cap(self):
        _, ky, kx, _ = ab_spectrum(tile("dstripe2", (100, 100)))
        self.assertAlmostEqual(endpoint_cap(expected_kset("dstripe2", (100, 100))[0], ky, kx), 100 * np.sqrt(2) / 4 - 5, places=6)
        self.assertAlmostEqual(endpoint_cap(expected_kset("vstripe2", (100, 100))[0], ky, kx), 20.0, places=6)


class TestC(unittest.TestCase):
    def test_fixed_point_and_init_independent(self):
        g = sigmoid(6)
        r50s = r50_all(RHO, g)
        first = RHO[np.flatnonzero(np.isfinite(r50s))[0]]
        c = c_endpoint(RHO, r50s, 3, 40, inits={"A": 25, "small": first, "large": 40})
        self.assertEqual(c["status"], "converged")
        j = int(np.searchsorted(RHO, c["R"] + 1e-9, side="right")) - 1
        self.assertAlmostEqual(c["R"], 3 * r50s[j], places=12)           # R = κ·r_50(R)
        self.assertGreaterEqual(c["n_exact"], 1)
        for v in c["per_init"].values():
            self.assertEqual(v["status"], "converged")
        self.assertLess(c["init_spread"], 0.05)

    def test_two_steps_give_two_solutions(self):
        """2 段の曲線(段 3 と段 12)では、κ = 3 の厳密な解が 2 つあり、初期値で行き先が変わる。"""
        g = np.where(RHO >= 3, 0.4, 0.0) + np.where(RHO >= 12, 0.5, 0.0)
        r50s = r50_all(RHO, g)
        first = RHO[np.flatnonzero(np.isfinite(r50s))[0]]
        c = c_endpoint(RHO, r50s, 3, 40, inits={"A": 25, "small": first, "large": 40})
        self.assertGreaterEqual(c["n_exact"], 2)
        R = {k: v["R"] for k, v in c["per_init"].items()}
        self.assertLess(R["small"], 10)
        self.assertGreater(R["large"], 20)
        self.assertEqual(c["status"], "init_dep")

    def test_flat_is_undefined_and_cap(self):
        c = c_endpoint(RHO, r50_all(RHO, np.full(RHO.size, 0.5)), 3, 40, inits={"A": 25})
        self.assertEqual(c["status"], "undefined")
        c = c_endpoint(RHO, r50_all(RHO, sigmoid(6)), 3, 40, inits={"small": 1})   # 回復が出る前から始めると進まない
        self.assertEqual(c["status"], "undefined")
        c = c_endpoint(RHO, r50_all(RHO, sigmoid(30, 2)), 3, 40, inits={"A": 39})
        self.assertEqual(c["status"], "cap")


class TestDiagnose(unittest.TestCase):
    def test_causes(self):
        g = sigmoid(10)
        ch = RHO ** 2 / 400           # r_c = 6.25 < r_q80
        r_c = chance_radius(RHO, ch)
        d = diagnose(RHO, g, ch, 25, {"A": 25, "B": r_c, "C2": 8}, r_c, 30)
        self.assertEqual(d["cause_A"], "ok")
        self.assertEqual(d["cause_B"], "chance_limit")
        self.assertEqual(d["cause_C2"], "end_cutoff")
        self.assertTrue(d["chance_limit"])
        self.assertTrue(d["chance_over_A"])
        d = diagnose(RHO, np.full(RHO.size, 0.3), ch, 25, {"A": 25}, r_c, 30)
        self.assertEqual(d["cause_A"], "recovery_small")

    def test_xi_endpoints_A_equals_old_definition(self):
        g = sigmoid(5) + 0.001 * RHO
        out = xi_endpoints({"rho": RHO, "gamma": g, "chance": RHO ** 2 / 4000}, 100, 30)
        old = recovery_distance(RHO, g, 100, 25)
        self.assertAlmostEqual(out["A_xi_50"], old["xi_50"], places=12)
        self.assertEqual(out["A_why"], old["why"])


if __name__ == "__main__":
    unittest.main()
