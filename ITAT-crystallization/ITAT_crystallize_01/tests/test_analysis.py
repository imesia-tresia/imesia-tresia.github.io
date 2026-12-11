"""模様の判定のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from helpers import ideal_pattern
from simulation.analysis.order import KEYS, SIGNATURES, classify, domain_fractions
from simulation.core.state import SEED_PATTERNS


class TestClassify(unittest.TestCase):
    def test_ideal_patterns(self):
        for name in SEED_PATTERNS:
            self.assertEqual(classify(ideal_pattern(name))["pattern"], name)

    def test_signatures_match_ideal_correlations(self):
        """SIGNATURES の値が、理想的な模様(周期的に並べたもの)の相関と一致する。"""
        from simulation.analysis.order import VECTORS
        for name in SEED_PATTERNS:
            p = ideal_pattern(name, size=60)
            for k, (dx, dy) in VECTORS.items():
                g = (p * np.roll(p, (-dy, -dx), (0, 1))).mean()
                self.assertAlmostEqual(g, SIGNATURES[name][KEYS.index(k)], places=9,
                                       msg=f"{name} {k}")

    def test_empty_crystal(self):
        self.assertIsNone(classify(np.zeros((10, 10), dtype=int))["pattern"])

    def test_mixed_diagonal_looks_like_checker2(self):
        """\\ と / が半々だと、全体の判定は checker2 になる(局所判定では分かれる)。"""
        y, x = np.indices((64, 64))
        m = np.where(x < 32, ideal_pattern("dstripe2", 64), ideal_pattern("dstripe2r", 64))
        self.assertEqual(classify(m)["pattern"], "checker2")
        fractions, n = domain_fractions(m)
        self.assertGreater(n, 0)
        self.assertGreater(fractions["dstripe2"], 0.4)
        self.assertGreater(fractions["dstripe2r"], 0.4)


class TestDomains(unittest.TestCase):
    def test_ideal_patterns_are_pure(self):
        for name in SEED_PATTERNS:
            fractions, n = domain_fractions(ideal_pattern(name, 64))
            self.assertEqual(fractions, {name: 1.0}, msg=name)

    def test_sparse_crystal_has_no_windows(self):
        c = np.zeros((40, 40), dtype=int)
        c[::3, ::3] = 1
        self.assertEqual(domain_fractions(c), ({}, 0))


if __name__ == "__main__":
    unittest.main()
