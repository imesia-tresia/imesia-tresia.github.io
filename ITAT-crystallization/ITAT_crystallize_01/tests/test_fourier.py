"""2 次元フーリエ解析(simulation/analysis/fourier.py、ver1.3.07.04)のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from simulation.analysis.fourier import fourier_analysis, preprocess, summary_row, top_points
from simulation.analysis.unitcell import tile

CONDITIONS = [dict(), dict(mean_sub=True), dict(window="hann"), dict(pad=2),
              dict(mean_sub=True, window="hann", pad=2)]


def sample_board():
    p = tile("dstripe2", (24, 20))
    p[:, :6] = 0
    p[3, 10] *= -1
    return p


class TestParseval(unittest.TestCase):
    def test_all_conditions(self):
        """Σ P = Ny'·Nx'·Σ|f'|²(f' は前処理後、Ny'×Nx' はゼロ埋め後の配列の大きさ)。どの条件でも。"""
        p = sample_board()
        for cond in CONDITIONS:
            r = fourier_analysis(p, **cond)
            for name in ("occ", "ab"):
                f = preprocess(p != 0 if name == "occ" else p, **{k: v for k, v in cond.items()})
                rhs = f.size * float((f ** 2).sum())
                self.assertAlmostEqual(r[name]["parseval_lhs"] / rhs, 1.0, places=10, msg=(cond, name))
                self.assertEqual(r[name]["fft_shape"], list(f.shape))
                n = int((p != 0).sum())
                self.assertAlmostEqual(r[name]["sum_S"], rhs / n, delta=1e-8 * rhs)

    def test_ab_mean_is_one_without_preprocessing(self):
        """前処理なしの A/B 画像では Σ S = Ny·Nx(並びによらない恒等式)。"""
        for p in (sample_board(), np.random.default_rng(0).choice(np.array([-1, 1], np.int8), (30, 40))):
            self.assertAlmostEqual(fourier_analysis(p)["ab"]["mean_S"], 1.0, places=10)

    def test_occ_s0_is_n_sites(self):
        p = sample_board()
        self.assertAlmostEqual(fourier_analysis(p)["occ"]["S0"], float((p != 0).sum()))


class TestSymmetryAndOrientation(unittest.TestCase):
    def test_symmetry(self):
        """実数の画像なので S(k) = S(−k)(fftshift 後、縦横が偶数の配列)。"""
        for cond in CONDITIONS:
            S = fourier_analysis(sample_board(), **cond)["ab"]["S"]
            Sm = np.roll(np.flip(S, (0, 1)), 1, axis=(0, 1))
            np.testing.assert_allclose(S, Sm, rtol=1e-9, atol=1e-9)

    def peaks(self, name, n=2):
        return {(p["kx"], p["ky"]) for p in fourier_analysis(tile(name, (40, 40)))["ab"]["top"][:n]}

    def test_orientation(self):
        """\\ は kx と ky の符号が同じ側、/ は逆の側にピーク。横しまは ky = ±0.5(kx = 0)、縦しまは kx = 0.5。"""
        self.assertEqual(self.peaks("dstripe2"), {(0.25, 0.25), (-0.25, -0.25)})
        self.assertEqual(self.peaks("dstripe2r"), {(0.25, -0.25), (-0.25, 0.25)})
        self.assertEqual(self.peaks("hstripe", 1), {(0.0, -0.5)})
        self.assertEqual(self.peaks("vstripe", 1), {(-0.5, 0.0)})
        self.assertEqual(self.peaks("checker", 1), {(-0.5, -0.5)})

    def test_perfect_peak_height(self):
        """横しま(1 行ごと)の盤では、A/B 画像の強度はすべて k = (0, ±0.5) に集まり、S = n_sites。"""
        r = fourier_analysis(tile("hstripe", (40, 40)))["ab"]
        self.assertAlmostEqual(r["top"][0]["S"], 1600.0)


class TestOutputs(unittest.TestCase):
    def test_conditions_recorded(self):
        c = fourier_analysis(sample_board(), mean_sub=True, window="hann", pad=2)["conditions"]
        self.assertEqual((c["mean_sub"], c["window"], c["pad"]), (True, "hann", 2))
        self.assertEqual(c["normalization"], "S = |F|^2 / n_sites")
        row = summary_row(fourier_analysis(sample_board(), pad=2))
        self.assertEqual(row["ab_fft_shape"], "48x40")

    def test_top_points_excludes_zero_and_sorted(self):
        r = fourier_analysis(sample_board())["occ"]
        vals = [p["S"] for p in r["top"]]
        self.assertEqual(vals, sorted(vals, reverse=True))
        self.assertTrue(all((p["kx"], p["ky"]) != (0.0, 0.0) for p in r["top"]))
        self.assertEqual(len(top_points(r["S"], r["ky"], r["kx"], 3)), 3)

    def test_bad_options(self):
        with self.assertRaises(ValueError):
            fourier_analysis(sample_board(), window="gauss")
        with self.assertRaises(ValueError):
            fourier_analysis(sample_board(), pad=3)

    def test_empty(self):
        r = fourier_analysis(np.zeros((8, 8), np.int8))
        self.assertEqual(r["conditions"]["n_sites"], 0)
        self.assertEqual(r["ab"]["top"], [])


if __name__ == "__main__":
    unittest.main()
