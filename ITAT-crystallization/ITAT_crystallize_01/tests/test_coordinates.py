"""座標の約束(x 右, y 上, arr[y, x], 画像は上下反転)のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401
from helpers import ideal_pattern
from simulation.config import InitConfig, PhysicsConfig
from simulation.core.state import empty_state, place_seed
from simulation.interactions.cluster import ClusterTerm, compile_clusters
from simulation.interactions.energy import compile_interactions
from simulation.main import initialize, initialize_state
from simulation.perturbations import Perturbation
from simulation.visualization.render import to_raw, to_rgb


class TestVectors(unittest.TestCase):
    def test_table_vector_becomes_row_col(self):
        table = {"s": {"up": {"vector": (0, 1), "AA": 1, "AB": 2, "BB": 3},
                       "right": {"vector": (1, 0), "AA": 1, "AB": 2, "BB": 3}}}
        compiled = compile_interactions(table)
        self.assertEqual(compiled[0][:2], (1, 0))   # 上 = 行 +1
        self.assertEqual(compiled[1][:2], (0, 1))   # 右 = 列 +1

    def test_cluster_shape_is_width_height(self):
        # (3, 1) = 横に 3 つ → 内部では列方向に並ぶ
        (_, placements), = compile_clusters([ClusterTerm((3, 1), 1.0)])
        self.assertIn(((0, 1), (0, 2)), placements)


class TestSeedAndLayout(unittest.TestCase):
    def test_seed_lower_left_corner(self):
        st = empty_state(20)
        place_seed(st, 3, seed_x=5, seed_y=10, pattern="checker")
        rows, cols = np.nonzero(st.seed)
        self.assertEqual((rows.min(), cols.min()), (10, 5))   # 行 = y, 列 = x

    def test_seed_pattern_orientation(self):
        v = ideal_pattern("vstripe")
        self.assertTrue(np.all(v[1:] == v[:-1]))              # 縦縞: y 方向に一定
        d = ideal_pattern("dstripe2r")
        self.assertTrue(np.all(d[1:, 1:] == d[:-1, :-1]))     # '/': (1, 1) 方向に一定
        d = ideal_pattern("dstripe2")
        self.assertTrue(np.all(d[:-1, 1:] == d[1:, :-1]))     # '\': (1, -1) 方向に一定

    def test_separated_default_a_above_b(self):
        st = initialize_state(InitConfig(particle_layout="separated", rng_seed=0),
                              np.random.default_rng(0))
        a_rows = np.nonzero(st.grid == 1)[0]
        b_rows = np.nonzero(st.grid == -1)[0]
        self.assertGreaterEqual(a_rows.min(), 50)
        self.assertLess(b_rows.max(), 50)

    def test_region_is_x_then_y(self):
        init = InitConfig(particle_layout="separated", mole_a=10, mole_b=10,
                          region_a=((0, 10), (90, 100)), region_b=((90, 100), (0, 10)))
        st = initialize_state(init, np.random.default_rng(0))
        ra, ca = np.nonzero(st.grid == 1)
        rb, cb = np.nonzero(st.grid == -1)
        self.assertTrue(ra.min() >= 90 and ca.max() < 10)     # A: 左上
        self.assertTrue(rb.max() < 10 and cb.min() >= 90)     # B: 右下


class TestEventAndImages(unittest.TestCase):
    def test_event_xy(self):
        class Check(Perturbation):
            bad = 0
            n = 0

            def __call__(self, p, e, sim):
                arr = sim.state.grid if e.kind == "attach" else sim.state.crystal
                Check.n += 1
                Check.bad += int(arr[e.y, e.x] != e.species)
                return p

        sim = initialize(InitConfig(rng_seed=0), PhysicsConfig(perturbations=[Check()]),
                         verbose=False)
        sim.run(30)
        self.assertGreater(Check.n, 0)
        self.assertEqual(Check.bad, 0)

    def test_images_are_flipped(self):
        display = np.zeros((4, 4), dtype=int)
        display[3, 0] = 2          # y = 3(上端), x = 0
        self.assertEqual(to_raw(display)[0, 0], 4)                 # 画像の 1 行目 = 上
        rgb = to_rgb(display)
        self.assertFalse(np.array_equal(rgb[0, 0], rgb[3, 0]))     # 色付き画像も反転


if __name__ == "__main__":
    unittest.main()
