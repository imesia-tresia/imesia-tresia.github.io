"""H6 の作用候補(simulation/candidates/attach.py)のテスト。"""
import math
import unittest

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import cases, run_case
from simulation.candidates.attach import ContactAttach, RelationAttach
from simulation.candidates.direction import RelationObserver
from simulation.main import initialize
from simulation.perturbations import Event
from test_actions import assert_same_as_golden
from test_candidates_direction import FakeSim


def _event(x, y, species):
    return Event("attach", species, x, y, 0.0, 1, 0, 0)


class TestValues(unittest.TestCase):
    def setUp(self):
        # A 粒子を (3, 3) に置く。右上 (4, 4) に B の結晶: R(1, 1) = -1 なので合う(q = +1/4)
        self.crystal = np.zeros((8, 8), dtype=int)
        self.crystal[4, 4] = -1
        self.sim = FakeSim(self.crystal)

    def test_relation_suppress(self):
        act = RelationAttach(2.0, "suppress", target="dstripe2")
        p = act.attach_probability(0.5, _event(3, 3, 1), self.sim)
        self.assertAlmostEqual(p, 0.5 * math.exp(2.0 * (0.25 - 1)))
        p_b = act.attach_probability(0.5, _event(3, 3, -1), self.sim)    # B 粒子なら合わない
        self.assertAlmostEqual(p_b, 0.5 * math.exp(2.0 * (-0.25 - 1)))
        log = self.sim.action_logs[act.name()]
        self.assertEqual((log["n"], log["active"], log["clip_hi"]), (2, 2, 0))
        self.assertAlmostEqual(log["sum_mod"], 2.0 * (0.25 - 1) + 2.0 * (-0.25 - 1))
        self.assertAlmostEqual(log["sum_q"], 0.0)

    def test_suppress_never_increases(self):
        rng = np.random.default_rng(1)
        crystal = rng.choice([-1, 0, 1], size=(10, 10))
        sim = FakeSim(crystal)
        for act in (RelationAttach(3.0, "suppress", target="dstripe2"), ContactAttach(3.0, "suppress")):
            for _ in range(200):
                x, y, s, p = rng.integers(10), rng.integers(10), rng.choice([1, -1]), rng.random()
                self.assertLessEqual(act.attach_probability(p, _event(int(x), int(y), int(s)), sim), p)
            self.assertEqual(sim.action_logs[act.name()]["clip_hi"], 0)

    def test_scale_clip_and_p0(self):
        act = RelationAttach(4.0, "scale", target="dstripe2")
        p = act.attach_probability(0.9, _event(3, 3, 1), self.sim)     # 0.9 e^1 > 1
        self.assertGreater(p, 1.0)                                       # 切るのは engine
        act.attach_probability(0.0, _event(3, 3, 1), self.sim)
        log = self.sim.action_logs[act.name()]
        self.assertEqual((log["clip_hi"], log["n_p0"]), (1, 1))
        self.assertAlmostEqual(log["sum_mod"], 4.0 * 0.25)              # p = 0 の試行は入れない
        self.assertAlmostEqual(log["sum_dp"], 1.0 - 0.9)                 # 切った後の実際の変化

    def test_contact_species_blind(self):
        act = ContactAttach(1.0, "scale")
        pa = act.attach_probability(0.3, _event(3, 3, 1), self.sim)
        pb = act.attach_probability(0.3, _event(3, 3, -1), self.sim)
        self.assertEqual(pa, pb)
        self.assertAlmostEqual(pa, 0.3 * math.exp(1 / 8))

    def test_rejects(self):
        with self.assertRaises(ValueError):
            RelationAttach(1.0, "other", target="dstripe2")
        with self.assertRaises(ValueError):
            RelationAttach(1.0)

    def test_observer_clips(self):
        obs = RelationObserver(target="dstripe2")
        obs.attach_probability(1.7, _event(3, 3, 1), self.sim)
        self.assertEqual(self.sim.action_logs["observer"]["sum_p"], 1.0)


class TestInSimulation(unittest.TestCase):
    def test_zero_strength_matches_golden(self):
        acts = [RelationObserver(target="dstripe2", label="obs_base"),
                RelationAttach(0.0, "suppress", target="dstripe2"), RelationAttach(0.0, "scale", target="dstripe2"),
                ContactAttach(0.0, "suppress"), RelationObserver(target="dstripe2")]
        for name in cases():
            with self.subTest(name=name):
                assert_same_as_golden(self, name, run_case(name, actions=acts))

    def test_acts_and_logs(self):
        act = RelationAttach(2.0, "suppress", target="dstripe2", label="C6")
        init, make_physics = cases()["t1_metropolis"]
        sim = initialize(init, make_physics(actions=[RelationObserver(target="dstripe2", label="obs_base"), act,
                                                     RelationObserver(target="dstripe2")]), verbose=False)
        sim.run(200)
        log, base, obs = sim.action_logs["C6"], sim.action_logs["obs_base"], sim.action_logs["observer"]
        self.assertEqual(log["n"], obs["n"])
        self.assertEqual(log["n"], base["n"])
        self.assertLess(log["sum_dp"], 0)
        self.assertLess(obs["sum_p"], base["sum_p"])
        # 抑制は合わない試行ほど強いので、実際に使われる確率での合い具合は上がる
        self.assertGreater(obs["sum_pq"] / obs["sum_p"], base["sum_pq"] / base["sum_p"])
        sim.state.check_consistency()


if __name__ == "__main__":
    unittest.main()
