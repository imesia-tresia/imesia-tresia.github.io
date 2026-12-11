"""フーリエ空間の特徴(simulation/analysis/fourier_features.py、ver1.3.07.05)のテスト。"""
import math
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.fourier_features import (
    ab_spectrum, angular_profile, balance, dilate_kset, expected_kset, find_peaks, local_spectra, peak_width,
    radial_profile, spectral_weights, threshold,
)
from simulation.analysis.unitcell import CELLS_IMAGE, tile

EXPECTED = {   # 模様: (ピークの対の数, λ = 1/|k|, θ)
    "hstripe": (1, 2.0, 90.0), "vstripe": (1, 2.0, 0.0), "checker": (1, math.sqrt(2), 45.0),
    "hstripe2": (1, 4.0, 90.0), "vstripe2": (1, 4.0, 0.0),
    "dstripe2": (1, 2 * math.sqrt(2), 45.0), "dstripe2r": (1, 2 * math.sqrt(2), 135.0),
    "checker2": (2, 2 * math.sqrt(2), None),
}


class TestPeaks(unittest.TestCase):
    def test_basic8(self):
        for name, (n, lam, th) in EXPECTED.items():
            S, ky, kx, b = ab_spectrum(tile(name, (64, 64)))
            pk, _ = find_peaks(S, ky, kx, b)
            self.assertEqual(len(pk), n, name)
            self.assertAlmostEqual(pk[0]["lambda"], lam, places=9)
            if th is not None:
                self.assertAlmostEqual(pk[0]["theta_deg"], th, places=9)
            self.assertAlmostEqual(sum(p["S_pair"] for p in pk), 64 * 64, places=6)

    def test_threshold(self):
        S, ky, kx, b = ab_spectrum(tile("checker", (60, 60)))
        self.assertAlmostEqual(threshold(S, b), math.log((3600 - 1) / 0.01))
        S, ky, kx, b = ab_spectrum(tile("checker", (60, 60)), window="hann")
        self.assertLess(b, 0.2)                  # Hann で背景の水準が下がる

    def test_centroid_improves_off_grid(self):
        """一辺 62(周期 4 の倍数でない)では格子の点がずれるが、重心は 0.25 に近づく。"""
        S, ky, kx, b = ab_spectrum(tile("hstripe2", (62, 62)))
        p = find_peaks(S, ky, kx, b)[0][0]
        self.assertLess(abs(p["ky_c"] - 0.25), abs(p["ky"] - 0.25))


class TestWeights(unittest.TestCase):
    def test_own_weight_and_overlap(self):
        sets = {c: expected_kset(c, (64, 64))[0] for c in CELLS_IMAGE}
        for c in CELLS_IMAGE:
            S, ky, kx, _ = ab_spectrum(tile(c, (64, 64)))
            self.assertAlmostEqual(spectral_weights(S, ky, kx, {c: sets[c]})[c]["W"], 1.0)
        np.testing.assert_array_equal(sets["checker2"], sets["dstripe2"] | sets["dstripe2r"])
        S, ky, kx, _ = ab_spectrum(tile("checker2", (64, 64)))
        w = spectral_weights(S, ky, kx, sets)
        self.assertAlmostEqual(w["dstripe2"]["W"], 0.5)
        self.assertAlmostEqual(balance(w["dstripe2"]["W"], w["dstripe2r"]["W"]), 0.0)

    def test_kset_ignores_numerical_zeros(self):
        m, cap = expected_kset("dstripe2", (64, 64))
        self.assertEqual(int(m.sum()), 2)
        self.assertGreaterEqual(cap, 1 - 1e-6)

    def test_half_domain_gives_a_squared(self):
        """左半分が \\、右半分が / の盤: \\ のちょうどの点の重みは面積の割合 1/2 ではなく (1/2)² = 0.25。
        残りは周りに漏れ、半径 2 点まで広げると 0.4 を超える。"""
        p = tile("dstripe2", (64, 64))
        p[:, 32:] = tile("dstripe2r", (64, 64))[:, 32:]
        sets = {c: expected_kset(c, (64, 64))[0] for c in ("dstripe2", "dstripe2r")}
        S, ky, kx, _ = ab_spectrum(p)
        w = spectral_weights(S, ky, kx, sets)
        self.assertAlmostEqual(w["dstripe2"]["W"], 0.25, places=6)
        w2 = spectral_weights(S, ky, kx, {c: dilate_kset(m, 2) for c, m in sets.items()})
        self.assertGreater(w2["dstripe2"]["W"], 0.4)


class TestProfiles(unittest.TestCase):
    def test_q2_q4(self):
        S, ky, kx, _ = ab_spectrum(tile("hstripe2", (64, 64)))
        a = angular_profile(S, ky, kx)
        self.assertAlmostEqual(a["Q2"], 1.0)
        self.assertAlmostEqual(a["Q4"], 1.0)       # 1 つの向きだけでも Q4 = 1
        S, ky, kx, _ = ab_spectrum(tile("checker2", (64, 64)))
        a = angular_profile(S, ky, kx)
        self.assertLess(a["Q2"], 0.01)
        self.assertAlmostEqual(a["Q4"], 1.0, places=2)

    def test_ring_radius(self):
        y, x = np.indices((100, 100))
        p = np.where(np.cos(2 * np.pi * np.hypot(y - 49.5, x - 49.5) / 4) >= 0, 1, -1).astype(np.int8)
        S, ky, kx, _ = ab_spectrum(p)
        r = radial_profile(S, ky, kx)
        self.assertAlmostEqual(r["ring_k"], 0.25, places=9)
        self.assertLess(r["ring_Q4"], 0.1)

    def test_peak_width_ideal(self):
        S, ky, kx, b = ab_spectrum(tile("dstripe2", (64, 64)))
        pw = peak_width(S, ky, kx, find_peaks(S, ky, kx, b)[0][0])
        self.assertAlmostEqual(pw["sigma_k"], 0.0)
        self.assertAlmostEqual(pw["center_frac"], 1.0)


class TestLocal(unittest.TestCase):
    def test_checker2_vs_halves(self):
        a = local_spectra(tile("checker2", (64, 64)))
        self.assertEqual(a["frac_balanced"], 1.0)
        p = tile("dstripe2", (64, 64))
        p[:, 32:] = tile("dstripe2r", (64, 64))[:, 32:]
        b = local_spectra(p)
        self.assertGreater(b["frac_one_sided"], 0.8)

    def test_empty_windows_skipped(self):
        p = tile("dstripe2", (64, 64))
        p[:, :40] = 0
        r = local_spectra(p)
        self.assertLess(r["n_windows"], 49)


if __name__ == "__main__":
    unittest.main()
