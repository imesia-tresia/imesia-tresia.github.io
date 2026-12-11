"""H2 の作用候補(simulation/candidates/)のテスト。"""
import math
import unittest

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import cases, run_case
from simulation.actions import DIRECTION_VECTORS, DirectionContext
from simulation.candidates.direction import (
    CrystalAffinity, RelationGuide, RelationObserver, UniformDrift,
)
from simulation.candidates.relation import (
    relation_field, relation_from_pattern, relation_match,
)
from simulation.config import FREE
from simulation.main import initialize
from test_actions import assert_same_as_golden

RIGHT = DIRECTION_VECTORS.index((1, 0))
UP = DIRECTION_VECTORS.index((0, 1))


class FakeSim:
    """作用候補を単体で呼ぶための最小限の sim。"""
    def __init__(self, crystal, grid=None):
        from simulation.core.state import empty_state
        self.state = empty_state(crystal.shape[0])
        self.state.crystal[:] = crystal
        if grid is not None:
            self.state.grid[:] = grid
        self.step_count = 0
        self.action_logs = {}


class TestRelation(unittest.TestCase):
    def test_from_pattern(self):
        self.assertEqual(relation_from_pattern("dstripe2"),
                         {(1, 1): -1.0, (-1, -1): -1.0, (1, -1): 1.0, (-1, 1): 1.0})
        self.assertEqual(relation_from_pattern("checker"),
                         {(-1, 1): 1.0, (0, 1): -1.0, (1, 1): 1.0, (-1, 0): -1.0,
                          (1, 0): -1.0, (-1, -1): 1.0, (0, -1): -1.0, (1, -1): 1.0})

    def test_field_matches_pointwise(self):
        rng = np.random.default_rng(0)
        crystal = rng.choice([-1, 0, 1], size=(12, 12))
        rel = relation_from_pattern("dstripe2")
        field, norm = relation_field(crystal, rel)
        for r in range(12):
            for c in range(12):
                for s in (1, -1):
                    self.assertAlmostEqual(s * field[r, c] / norm, relation_match(crystal, r, c, s, rel))

    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            RelationGuide(1.0, relation={(1, 0): 0})
        with self.assertRaises(ValueError):
            RelationGuide(1.0)


class TestWeights(unittest.TestCase):
    def _weights(self, action, crystal, x, y, species, grid=None):
        sim = FakeSim(crystal, grid)
        ctx = DirectionContext(x=x, y=y, species=species, state=FREE, step=0)
        return action.diffusion_direction(np.ones(4), ctx, sim), sim

    def test_relation_guide_prefers_matching_landing(self):
        # A 粒子が (3, 3) にいる。右の移動先 (4, 3) の右上 (5, 4) に B の結晶。
        # R(1, 1) = -1(\ の縞を横切る向きは異種)なので、A にとって右への移動先は合う(q = +1/4)
        crystal = np.zeros((8, 8), dtype=int)
        crystal[4, 5] = -1
        guide = RelationGuide(2.0, target="dstripe2")
        w, sim = self._weights(guide, crystal, 3, 3, 1)
        self.assertAlmostEqual(w[RIGHT], math.exp(2.0 * 0.25))
        self.assertEqual(w[UP], 1.0)        # 上の移動先 (3, 4) から見て (5, 4) は (2, 0): R にない方向
        w_b, _ = self._weights(guide, crystal, 3, 3, -1)    # B 粒子なら逆に合わない
        self.assertAlmostEqual(w_b[RIGHT], math.exp(-2.0 * 0.25))
        self.assertEqual(sim.action_logs[guide.name()]["active"], 1)

    def test_far_from_crystal_is_inactive(self):
        crystal = np.zeros((10, 10), dtype=int)
        crystal[0, 0] = 1
        for action in (RelationGuide(3.0, target="dstripe2"), CrystalAffinity(3.0)):
            w, sim = self._weights(action, crystal, 6, 6, 1)
            np.testing.assert_array_equal(w, np.ones(4))
            log = sim.action_logs[action.name()]
            self.assertEqual((log["calls"], log["active"]), (1, 0))

    def test_blocked_destination_keeps_base_weight(self):
        crystal = np.zeros((8, 8), dtype=int)
        crystal[4, 5] = -1
        grid = np.zeros((8, 8), dtype=int)
        grid[3, 4] = 1                       # 右の移動先がふさがっている
        w, _ = self._weights(RelationGuide(2.0, target="dstripe2"), crystal, 3, 3, 1, grid)
        self.assertEqual(w[RIGHT], 1.0)

    def test_crystal_affinity_species_blind(self):
        crystal = np.zeros((8, 8), dtype=int)
        crystal[3, 5] = 1                    # 右の移動先 (4, 3) の右隣
        wa, _ = self._weights(CrystalAffinity(1.0), crystal, 3, 3, 1)
        wb, _ = self._weights(CrystalAffinity(1.0), crystal, 3, 3, -1)
        np.testing.assert_array_equal(wa, wb)
        self.assertAlmostEqual(wa[RIGHT], math.exp(1 / 8))

    def test_uniform_drift(self):
        drift = UniformDrift(1.0, angle_deg=0, species_sign={"A": 1, "B": -1})
        ctx_a = DirectionContext(x=3, y=3, species=1, state=FREE, step=0)
        ctx_b = DirectionContext(x=3, y=3, species=-1, state=FREE, step=0)
        wa = drift.diffusion_direction(np.ones(4), ctx_a, None)
        wb = drift.diffusion_direction(np.ones(4), ctx_b, None)
        self.assertAlmostEqual(wa[RIGHT], math.e)
        self.assertAlmostEqual(wb[RIGHT], 1 / math.e)
        self.assertAlmostEqual(wa[UP], 1.0)


class TestInSimulation(unittest.TestCase):
    def test_zero_strength_and_observer_match_golden(self):
        acts = [RelationGuide(0.0, target="dstripe2"), CrystalAffinity(0.0), UniformDrift(0.0),
                RelationObserver(target="dstripe2")]
        for name in cases():
            with self.subTest(name=name):
                assert_same_as_golden(self, name, run_case(name, actions=acts))

    def test_cache_equals_direct(self):
        # ステップごとの地図の使い回しが、毎回計算し直した場合と同じ結果になる
        class NoCache(RelationGuide):
            def _field_for(self, sim):
                return self.make_field(sim.state.crystal)

        a = run_case("t1_metropolis", actions=[RelationGuide(2.0, target="dstripe2")])
        b = run_case("t1_metropolis", actions=[NoCache(2.0, target="dstripe2")])
        np.testing.assert_array_equal(a.state.crystal, b.state.crystal)
        np.testing.assert_array_equal(a.state.grid, b.state.grid)

    def test_guide_acts_and_logs(self):
        guide = RelationGuide(2.0, target="dstripe2", label="C")
        obs = RelationObserver(target="dstripe2")
        init, make_physics = cases()["t1_metropolis"]
        sim = initialize(init, make_physics(actions=[guide, obs]), verbose=False)
        sim.run(200)
        log = sim.action_logs["C"]
        self.assertGreater(log["active"], 0)
        self.assertGreater(log["sum_bias"], 0)          # 合う向きへ偏っている
        self.assertGreater(sim.action_logs["observer"]["n"], 0)
        sim.state.check_consistency()


if __name__ == "__main__":
    unittest.main()
