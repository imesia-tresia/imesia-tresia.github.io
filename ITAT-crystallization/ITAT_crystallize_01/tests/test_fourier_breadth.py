"""積分幅 β・向きごとの積分幅・Γ(r) の回復の距離(simulation/analysis/fourier_breadth.py、ver1.3.07.06 第 3 段階)のテスト。合否だけを確かめる。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_breadth import (
    directional_breadth, gamma_curve, integral_breadth, recovery_distance, value_at,
)
from simulation.analysis.fourier_disorder import gamma_profile, reference_spectra
from simulation.analysis.fourier_features import ab_spectrum, expected_kset
from simulation.analysis.unitcell import tile


def zero_index(ky, kx):
    return int(np.argmin(np.abs(ky))), int(np.argmin(np.abs(kx)))


class TestBreadth(unittest.TestCase):
    def test_occ_whole_window_is_inverse_sqrt_n(self):
        """占有画像で窓を全部にすると、どんな形でも β = 1/sqrt(n)(Parseval)。"""
        rng = np.random.default_rng(3)
        for m in (np.pad(np.ones((20, 30)), ((10, 34), (5, 29))), rng.random((64, 64)) < 0.3):
            occ = fourier_analysis(m.astype(np.int8))["occ"]
            b = integral_breadth(occ["S"], occ["ky"], occ["kx"], zero_index(occ["ky"], occ["kx"]))
            self.assertAlmostEqual(b["beta"], 1 / np.sqrt(m.sum()), places=10)

    def test_perfect_full_board_is_inverse_N(self):
        S, ky, kx, _ = ab_spectrum(tile("dstripe2", (64, 64)))
        c = tuple(np.argwhere(expected_kset("dstripe2", (64, 64))[0])[0])
        for r in (0, 2, 8):            # 窓を全部にすると ± の相手の点も入る(β が √2 倍)ので使わない
            self.assertAlmostEqual(integral_breadth(S, ky, kx, c, r)["beta"], 1 / 64, places=10)

    def test_directional_rectangle(self):
        """長方形 Ly×Lx の占有で窓を全部: β_x = 1/Lx、β_y = 1/Ly。"""
        m = np.zeros((64, 64), np.int8)
        m[20:28, 10:42] = 1
        occ = fourier_analysis(m)["occ"]
        d = directional_breadth(occ["S"], occ["ky"], occ["kx"], zero_index(occ["ky"], occ["kx"]))
        self.assertAlmostEqual(d["beta_x"], 1 / 32, places=10)
        self.assertAlmostEqual(d["beta_y"], 1 / 8, places=10)
        dm = directional_breadth(occ["S"], occ["ky"], occ["kx"], zero_index(occ["ky"], occ["kx"]), denom="max")
        self.assertAlmostEqual(dm["beta_x"], d["beta_x"], places=12)   # 中心が最大なら同じ

    def test_beta_ratio_equals_gamma_ratio(self):
        """ちょうどの点が ± の 1 組なら β_obs² / β_ref² = Γ_raw(r) / Γ_raw(0)。"""
        rng = np.random.default_rng(5)
        a = tile("dstripe2", (64, 64))
        p = np.where(rng.random(a.shape) < 0.2, -a, a)
        p[:, 40:] = tile("dstripe2", (64, 64), (0, 1))[:, 40:]
        S, ky, kx, _ = ab_spectrum(p)
        ks = expected_kset("dstripe2", (64, 64))[0]
        self.assertEqual(ks.sum(), 2)
        ref = reference_spectra(np.ones((64, 64), bool), "dstripe2")
        c = tuple(np.argwhere(ks)[0])
        g = {row["r"]: row["gamma_raw"] for row in gamma_profile(S, ref, ks, (0, 3, 6))}
        for r in (3, 6):
            bo = integral_breadth(S, ky, kx, c, r)["beta"]
            br = integral_breadth(ref["S_mean"], ky, kx, c, r)["beta"]
            self.assertAlmostEqual(bo ** 2 / br ** 2, g[r] / g[0], places=9)


class TestGammaCurve(unittest.TestCase):
    def test_integer_radii_match_gamma_profile(self):
        rng = np.random.default_rng(9)
        m = rng.random((64, 64)) > 0.2
        p = np.where(m, tile("dstripe2", (64, 64)), 0) * np.where(rng.random((64, 64)) < 0.1, -1, 1)
        S, *_ = ab_spectrum(p.astype(np.int8))
        ks = expected_kset("dstripe2", (64, 64))[0]
        ref = reference_spectra(m, "dstripe2")
        cur = gamma_curve(S, ref, ks, 12, b_obs=0.3, b_ref=0.1)
        for row in gamma_profile(S, ref, ks, (0, 1, 2, 3, 5, 8, 12), b_obs=0.3, b_ref=0.1):
            self.assertAlmostEqual(value_at(cur["rho"], cur["gamma_raw"], row["r"]), row["gamma_raw"], places=12)
            self.assertAlmostEqual(value_at(cur["rho"], cur["gamma_corr"], row["r"]), row["gamma_corr"], places=12)
            self.assertAlmostEqual(value_at(cur["rho"], cur["gamma_chance"], row["r"]), row["gamma_chance"], places=12)


class TestRecovery(unittest.TestCase):
    def test_linear_curve(self):
        rho = np.arange(0, 21, dtype=float)
        out = recovery_distance(rho, 0.1 + 0.04 * rho, 100, 20)
        self.assertEqual(out["why"], "ok")
        self.assertAlmostEqual(out["r_50"], 10.0)
        self.assertAlmostEqual(out["xi_50"], 10.0)
        self.assertAlmostEqual(out["r_25"], 5.0)

    def test_flat_is_no_recovery(self):
        rho = np.arange(0, 21, dtype=float)
        out = recovery_distance(rho, np.full(21, 0.6) + 0.001 * rho, 100, 20)
        self.assertEqual(out["why"], "no_recovery")

    def test_step_below_one_point(self):
        rho = np.array([0, 1, 1.414, 2, 3])
        out = recovery_distance(rho, np.array([0.0, 0.9, 0.9, 0.9, 0.9]), 100, 3)
        self.assertEqual(out["why"], "below_1pt")
        self.assertAlmostEqual(out["r_50"], 0.5)


if __name__ == "__main__":
    unittest.main()
