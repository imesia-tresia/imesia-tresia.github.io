"""絶対座標型の作用候補(simulation/candidates/field.py)のテスト。"""
import math
import unittest

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import cases, run_case
from simulation.candidates.field import (
    FieldAttach, FieldObserver, field_match, pattern_field, random_field,
)
from simulation.core.state import SEED_PATTERNS
from simulation.main import initialize
from simulation.perturbations import Event
from test_actions import assert_same_as_golden
from test_candidates_direction import FakeSim


def _event(x, y, species):
    return Event("attach", species, x, y, 0.0, 1, 0, 0)


class TestFields(unittest.TestCase):
    def test_pattern_field_absolute(self):
        t = pattern_field("hstripe2", (8, 8))
        # hstripe2: y % 4 < 2 が A。配列は [y, x]
        for y in range(8):
            for x in range(8):
                self.assertEqual(t[y, x], 1 if y % 4 < 2 else -1)
        np.testing.assert_array_equal(pattern_field("layer", (8, 8)), t)
        d = pattern_field("dstripe2", (8, 8))
        self.assertEqual(d[0, 0], 1)
        self.assertEqual(d[1, 1], -1)       # x + y = 2
        self.assertEqual(d[3, 0], -1)       # x = 0, y = 3

    def test_random_field_balanced_and_fixed(self):
        a, b = random_field((10, 10)), random_field((10, 10))
        np.testing.assert_array_equal(a, b)
        self.assertEqual(int(a.sum()), 0)
        self.assertFalse(np.array_equal(a, random_field((10, 10), seed=1)))

    def test_field_match(self):
        t = pattern_field("hstripe2", (6, 6))
        crystal = np.zeros((6, 6), dtype=int)
        crystal[0:2, 0:3] = t[0:2, 0:3]
        crystal[2, 0] = 1                    # 合わない(T = -1)
        self.assertAlmostEqual(field_match(crystal, t), (6 - 1) / 7)
        exclude = np.zeros((6, 6), dtype=bool)
        exclude[2, 0] = True
        self.assertEqual(field_match(crystal, t, exclude), 1.0)


class TestFieldAttach(unittest.TestCase):
    def setUp(self):
        self.sim = FakeSim(np.zeros((8, 8), dtype=int))

    def test_scale_and_suppress(self):
        scale = FieldAttach(1.0, "scale", target="hstripe2")
        self.assertAlmostEqual(scale.attach_probability(0.3, _event(5, 1, 1), self.sim), 0.3 * math.e)
        self.assertAlmostEqual(scale.attach_probability(0.3, _event(5, 2, 1), self.sim), 0.3 / math.e)
        self.assertAlmostEqual(scale.attach_probability(0.3, _event(5, 2, -1), self.sim), 0.3 * math.e)
        sup = FieldAttach(1.0, "suppress", target="hstripe2")
        self.assertEqual(sup.attach_probability(0.3, _event(5, 1, 1), self.sim), 0.3)
        self.assertAlmostEqual(sup.attach_probability(0.3, _event(5, 2, 1), self.sim), 0.3 * math.exp(-2))

    def test_array_equals_pattern(self):
        by_name = FieldAttach(1.5, "scale", target="dstripe2", label="a")
        by_array = FieldAttach(1.5, "scale", field=pattern_field("dstripe2", (8, 8)), label="b")
        rng = np.random.default_rng(0)
        for _ in range(50):
            ev = _event(int(rng.integers(8)), int(rng.integers(8)), int(rng.choice([1, -1])))
            self.assertEqual(by_name.attach_probability(0.4, ev, self.sim),
                             by_array.attach_probability(0.4, ev, self.sim))

    def test_callable_target(self):
        act = FieldAttach(1.0, "scale", target=SEED_PATTERNS["hstripe2"])
        np.testing.assert_array_equal(act.field_for((8, 8)), pattern_field("hstripe2", (8, 8)))

    def test_rejects(self):
        with self.assertRaises(ValueError):
            FieldAttach(1.0)
        with self.assertRaises(ValueError):
            FieldAttach(1.0, field=np.zeros((4, 4)))
        with self.assertRaises(ValueError):
            FieldAttach(1.0, field=np.full((4, 4), 2))
        act = FieldAttach(1.0, field=random_field((4, 4)))
        with self.assertRaises(ValueError):
            act.attach_probability(0.5, _event(1, 1, 1), self.sim)     # 盤面 8×8 と大きさが違う


class TestInSimulation(unittest.TestCase):
    def test_zero_strength_matches_golden(self):
        for name in cases():
            with self.subTest(name=name):
                init, make_physics = cases()[name]
                shape = (init.size, init.size)
                acts = [FieldObserver(target="hstripe2", label="o1"),
                        FieldAttach(0.0, "scale", target="hstripe2"),
                        FieldAttach(0.0, "suppress", field=random_field(shape)),
                        FieldObserver(field=random_field(shape), label="o2")]
                assert_same_as_golden(self, name, run_case(name, actions=acts))

    def test_acts_and_logs(self):
        init, make_physics = cases()["t1_metropolis"]
        act = FieldAttach(2.0, "scale", target="hstripe2", label="L")
        base, obs = FieldObserver(target="hstripe2", label="base"), FieldObserver(target="hstripe2")
        sim = initialize(init, make_physics(actions=[base, act, obs]), verbose=False)
        sim.run(300)
        lb, lo = sim.action_logs["base"], sim.action_logs["field_observer"]
        self.assertEqual(sim.action_logs["L"]["n_q0"], 0)          # 絶対座標型では q = 0 にならない
        self.assertGreater(lo["sum_pq"] / lo["sum_p"], lb["sum_pq"] / lb["sum_p"])
        sim.state.check_consistency()


if __name__ == "__main__":
    unittest.main()
