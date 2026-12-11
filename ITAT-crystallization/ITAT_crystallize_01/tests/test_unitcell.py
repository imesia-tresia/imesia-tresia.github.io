"""ユニットセル認識(simulation/analysis/unitcell.py)の最低限のテスト。人工構造での系統的な検証は ver1.3.07.02 で行う。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from helpers import ideal_pattern
from simulation.analysis.order import classify
from simulation.analysis.unitcell import (
    CELLS_IMAGE, cell_array, match_all, match_cells, minimal_rect_period, phases, tile,
)


class TestRegistration(unittest.TestCase):
    def test_image_orientation(self):
        """画像の向きで書いたセルは、配列では上下が反転する(1 行目 = 画像の上 = y の大きい側)。"""
        cell = cell_array([[1, 1], [-1, -1]])
        self.assertEqual(cell[0].tolist(), [-1, -1])     # y = 0(画像の下)
        self.assertEqual(cell[1].tolist(), [1, 1])

    def test_cells_match_seed_patterns(self):
        """登録したセルを敷き詰めた配置が、同じ名前の SEED_PATTERNS(x 右・y 上)とどれかの位相で一致する。"""
        for name in CELLS_IMAGE:
            p = ideal_pattern(name, size=16)
            self.assertTrue(any(np.array_equal(tile(name, p.shape, a), p) for a in phases(name)), name)

    def test_cells_classify_as_own_name(self):
        """敷き詰めた配置を相関で判定すると、同じ名前になる(\\ と / の向きの確認)。"""
        for name in CELLS_IMAGE:
            self.assertEqual(classify(tile(name, (40, 40)))["pattern"], name)

    def test_registered_cells_are_minimal(self):
        """登録したセルは、長方形の周期として最小(セルの大きさ = 最小の周期)。"""
        for name in CELLS_IMAGE:
            self.assertEqual(minimal_rect_period(name), get_shape(name), name)

    def test_phase_counts(self):
        """ずらして違う配置になる位相の数(= セルの中で、構造を変えない併進で割った数)。
        checker2 は (2, 2) ずらすと元に戻るので 16 / 2 = 8。斜めは (1, ±1) で戻るので 16 / 4 = 4。"""
        expected = {"hstripe": 2, "checker": 2, "checker2": 8, "dstripe2": 4, "dstripe2r": 4}
        for name, n in expected.items():
            self.assertEqual(len(phases(name)), n, name)

    def test_ab_swap_is_a_phase(self):
        """今のセルでは、A/B の入れ替えはどれかの位相と同じ配置になる(別の構造としては現れない)。"""
        for name in CELLS_IMAGE:
            p = tile(name, (16, 16))
            self.assertTrue(any(np.array_equal(tile(name, p.shape, a), -p) for a in phases(name)), name)


def get_shape(name):
    return cell_array(CELLS_IMAGE[name][1]).shape


class TestMatch(unittest.TestCase):
    def test_perfect_structure_all_exact(self):
        """完全な周期構造では、すべての窓が完全一致し、位相は 1 つだけ。どの位相でも同じ。"""
        for name in CELLS_IMAGE:
            for k, a in enumerate(phases(name)):
                r = match_cells(tile(name, (20, 20), a), name)
                h, w = r["cell_shape"]
                self.assertEqual(r["n_complete"], (21 - h) * (21 - w))
                self.assertEqual(r["frac_exact"], 1.0)
                self.assertEqual(r["coverage"], 1.0)
                self.assertEqual(r["phase_counts"][a], r["n_complete"])
                self.assertEqual(sum(r["phase_counts"].values()), r["n_complete"])

    def test_rotation_is_different(self):
        """\\ の構造は / のセルと完全一致しない。横縞は 90° 回した縦縞と一致しない。"""
        r = match_cells(tile("dstripe2", (20, 20)), "dstripe2r")
        self.assertEqual(r["n_exact"], 0)
        r = match_cells(ideal_pattern("vstripe", 20), "hstripe")
        self.assertEqual(r["n_exact"], 0)

    def test_gap_makes_partial_windows(self):
        """空いた 1 マスに触れる窓は欠損ありになり、分母(完全な窓)に入らない。"""
        p = tile("checker2", (12, 12))
        p[5, 5] = 0
        r = match_cells(p, "checker2", return_maps=True)
        self.assertEqual(r["n_partial"], 16)              # 4×4 の窓のうち (5, 5) を含むもの
        self.assertEqual(r["n_complete"], 81 - 16)
        self.assertEqual(r["frac_exact"], 1.0)

    def test_wrong_site_lowers_score(self):
        """1 マスだけ種類を変えると、それを含む窓は完全一致しなくなり、合わない粒子の数 1 として数えられる。"""
        p = tile("checker", (10, 10))
        p[4, 4] *= -1
        r = match_cells(p, "checker")
        self.assertEqual(r["n_exact"], 81 - 4)
        self.assertEqual(r["mismatch_hist"][1], 4)

    def test_exclude_windows(self):
        p = tile("checker", (10, 10))
        ex = np.zeros(p.shape, bool)
        ex[0, 0] = True
        r = match_cells(p, "checker", exclude=ex)
        self.assertEqual(r["n_excluded_windows"], 1)
        self.assertEqual(r["n_complete"], 80)

    def test_empty_crystal(self):
        r = match_cells(np.zeros((8, 8), np.int8), "checker")
        self.assertEqual(r["n_complete"], 0)
        self.assertTrue(np.isnan(r["frac_exact"]))

    def test_domains_get_different_phases(self):
        """左右で位相のずれた 2 つの領域は、別の位相として数えられる。"""
        left = tile("hstripe", (10, 10), (0, 0))
        right = tile("hstripe", (10, 10), (1, 0))
        p = np.concatenate([left, right], axis=1)
        r = match_cells(p, "hstripe")
        self.assertEqual(sorted(r["phase_counts"].values()), [90, 90])
        self.assertEqual(set(match_all(p)), set(CELLS_IMAGE))


if __name__ == "__main__":
    unittest.main()
