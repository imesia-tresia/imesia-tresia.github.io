"""乱れ・領域・形の比較の指標(simulation/analysis/fourier_disorder.py、ver1.3.07.06 第 1 段階)のテスト。合否だけを確かめる。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.fourier_disorder import (
    far_background, fill_reference, gamma_profile, phase_prediction, power_budget, reference_spectra,
)
from simulation.analysis.fourier_features import ab_spectrum, expected_kset
from simulation.analysis.unitcell import tile

RADII = (0, 1, 2, 3, 5, 8)


def disk(n, rad):
    y, x = np.indices((n, n))
    return np.hypot(y - n / 2, x - n / 2) < rad


class TestBudget(unittest.TestCase):
    def test_disjoint_and_sums_to_one(self):
        """4 つの領域は重ならず、どの r でも足すと 1。点の数も盤の点の数に一致する。"""
        rng = np.random.default_rng(1)
        p = tile("dstripe2", (64, 64))
        p = np.where(rng.random(p.shape) < 0.2, -p, p) * disk(64, 25)
        S, ky, kx, _ = ab_spectrum(p)
        ks = expected_kset("dstripe2", (64, 64))[0]
        for r in RADII + (30,):
            b = power_budget(S, ky, kx, ks, r)
            self.assertAlmostEqual(b["frac_center"] + b["frac_around"] + b["frac_zero"] + b["frac_other"], 1.0, places=12)
            self.assertEqual(b["n_center"] + b["n_around"] + b["n_zero"] + b["n_other"], 64 * 64)
        self.assertEqual(power_budget(S, ky, kx, ks, 0)["n_around"], 0)


class TestGamma(unittest.TestCase):
    def test_perfect_full_board_is_one(self):
        p = tile("dstripe2", (64, 64))
        S, *_ = ab_spectrum(p)
        ref = reference_spectra(np.ones((64, 64), bool), "dstripe2")
        ks = expected_kset("dstripe2", (64, 64))[0]
        for row in gamma_profile(S, ref, ks, RADII):
            self.assertAlmostEqual(row["gamma_raw"], 1.0, places=12)

    def test_perfect_on_shape(self):
        """同じ占有に完全な構造: 位相ごとの比の平均はちょうど 1、位相 0 の Γ_raw も 1 に近い。"""
        m = disk(100, 30)
        ref = reference_spectra(m, "dstripe2")
        ks = expected_kset("dstripe2", (100, 100))[0]
        per_phase = []
        for ph, S in zip(ref["phases"], ref["S_phase"]):
            rows = gamma_profile(S, ref, ks, RADII)
            per_phase.append([r["I_obs"] for r in rows])
            for r in rows:
                self.assertLess(abs(r["gamma_raw"] - 1), 0.05)
        I_ref = [r["I_ref"] for r in gamma_profile(ref["S_mean"], ref, ks, RADII)]
        np.testing.assert_allclose(np.mean(per_phase, axis=0), I_ref, rtol=1e-12)

    def test_vacancies_raw_near_one_statistically(self):
        """ランダム空孔(同じ占有を相手にする): Γ_raw(0) の 10 seed の平均は 1 に近い。Γ_corrected は合否に使わない。"""
        ks = expected_kset("dstripe2", (64, 64))[0]
        g = []
        for s in range(10):
            m = np.random.default_rng(100 + s).random((64, 64)) >= 0.3
            p = fill_reference(m, "dstripe2", (0, 0))
            S, *_ = ab_spectrum(p)
            g.append(gamma_profile(S, reference_spectra(m, "dstripe2"), ks, (0,))[0]["gamma_raw"])
        self.assertLess(abs(np.mean(g) - 1), 0.05)

    def test_antiphase_halves_zero_and_predicted(self):
        """左右で逆位相(\\ を x に 2 ずらすと符号が反転): ちょうどの点は 0、予測も 0。"""
        a = tile("dstripe2", (64, 64))
        b = tile("dstripe2", (64, 64), (0, 2))
        np.testing.assert_array_equal(b, -a)
        p = a.copy()
        p[:, 32:] = b[:, 32:]
        S, ky, kx, _ = ab_spectrum(p)
        ks = expected_kset("dstripe2", (64, 64))[0]
        ref = reference_spectra(np.ones((64, 64), bool), "dstripe2")
        self.assertLess(gamma_profile(S, ref, ks, (0,))[0]["gamma_raw"], 1e-20)
        labels = np.zeros((64, 64), int)
        labels[:, 32:] = 1
        pred = phase_prediction(labels, {0: (0, 0), 1: (0, 2)}, ks, ky, kx, ref["S_mean"])
        self.assertLess(pred["weighted"], 1e-20)
        one = phase_prediction(np.zeros((64, 64), int), {0: (0, 1)}, ks, ky, kx)
        self.assertAlmostEqual(one["weighted"], 1.0)

    def test_negative_and_invalid_kept(self):
        """背景を引いて負になっても丸めない。分母が 0 以下なら valid=False と理由。"""
        ref = reference_spectra(np.ones((32, 32), bool), "dstripe2")
        ks = expected_kset("dstripe2", (32, 32))[0]
        S = np.full((32, 32), 0.5)
        row = gamma_profile(S, ref, ks, (0,), b_obs=1.0, b_ref=0.0)[0]
        self.assertLess(row["gamma_corr"], 0)
        self.assertTrue(row["valid_corr"])
        row = gamma_profile(S, ref, ks, (0,), b_obs=0.0, b_ref=1e9)[0]
        self.assertFalse(row["valid_corr"])
        self.assertEqual(row["why_corr"], "den_le0")
        row = gamma_profile(S, ref, np.zeros((32, 32), bool), (0,))[0]      # 空の集合: 分母 0
        self.assertFalse(row["valid_raw"])
        self.assertEqual(row["why_raw"], "ref_small")


class TestChance(unittest.TestCase):
    def test_chance_matches_random_mean(self):
        """Γ_chance = |K_r| / I_ref は、ランダムな ±1 の並びの Γ_raw の平均に近い(円板、30 枚)。"""
        m = disk(64, 25)
        ref = reference_spectra(m, "dstripe2")
        ks = expected_kset("dstripe2", (64, 64))[0]
        rng = np.random.default_rng(7)
        g = {0: [], 3: []}
        for _ in range(30):
            p = np.where(m, rng.choice(np.array([-1, 1], np.int8), m.shape), 0)
            S, *_ = ab_spectrum(p)
            for row in gamma_profile(S, ref, ks, (0, 3)):
                g[row["r"]].append(row["gamma_raw"])
        for row in gamma_profile(ref["S_mean"], ref, ks, (0, 3)):
            self.assertLess(abs(np.mean(g[row["r"]]) / row["gamma_chance"] - 1), 0.25)

    def test_valid_chance_independent_of_old(self):
        """小さい結晶: 従来の基準(f_ref ≥ 1%)では r = 0 が外れるが、偶然の水準の基準では ok。"""
        m = np.zeros((100, 100), bool)
        m[46:54, 46:54] = True
        ref = reference_spectra(m, "dstripe2")
        ks = expected_kset("dstripe2", (100, 100))[0]
        row = gamma_profile(ref["S_mean"], ref, ks, (0,))[0]
        self.assertFalse(row["valid_raw"])
        self.assertTrue(row["valid_chance"])
        self.assertAlmostEqual(row["gamma_chance"], row["n_points"] / row["I_ref"])
        row = gamma_profile(ref["S_mean"], ref, ks, (0,), chance_max=1e-6)[0]
        self.assertEqual(row["why_chance"], "chance_high")


class TestBackground(unittest.TestCase):
    def test_ideal_full_board_is_zero(self):
        S, ky, kx, _ = ab_spectrum(tile("dstripe2", (64, 64)))
        ks = [expected_kset(c, (64, 64))[0] for c in ("dstripe2", "dstripe2r")]
        for r in (2, 4, 8):
            self.assertAlmostEqual(far_background(S, ky, kx, ks, r)["median"], 0.0)

    def test_wider_exclusion_uses_fewer_points(self):
        S, ky, kx, _ = ab_spectrum(tile("dstripe2", (64, 64)))
        ks = [expected_kset("dstripe2", (64, 64))[0]]
        n = [far_background(S, ky, kx, ks, r)["n_points"] for r in (2, 4, 8)]
        self.assertGreater(n[0], n[1])
        self.assertGreater(n[1], n[2])


if __name__ == "__main__":
    unittest.main()
