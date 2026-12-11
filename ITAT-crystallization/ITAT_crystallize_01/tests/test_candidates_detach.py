"""H8 の作用候補と脱離の観察(simulation/candidates/detach.py)のテスト。"""
import math
import unittest

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import cases, run_case
from simulation.candidates.attach import RelationQ
from simulation.candidates.detach import DetachObserver, FieldDetach, RelationDetach
from simulation.candidates.field import FieldAttach, FieldQ
from simulation.main import initialize
from simulation.perturbations import Event
from test_actions import assert_same_as_golden
from test_candidates_direction import FakeSim


def _event(x, y, species):
    return Event("detach", species, x, y, 0.0, 1, 0, 0)


class TestValues(unittest.TestCase):
    def setUp(self):
        self.sim = FakeSim(np.zeros((8, 8), dtype=int))

    def test_field_protect_and_scale(self):
        # hstripe2: y = 1 は A(T = +1)、y = 2 は B(T = -1)
        prot = FieldDetach(1.0, "protect", target="hstripe2")
        self.assertAlmostEqual(prot.detach_probability(0.4, _event(5, 1, 1), self.sim), 0.4 * math.exp(-2))
        self.assertEqual(prot.detach_probability(0.4, _event(5, 2, 1), self.sim), 0.4)       # q = -1 は基準のまま
        scale = FieldDetach(1.0, "scale", target="hstripe2")
        self.assertAlmostEqual(scale.detach_probability(0.4, _event(5, 1, 1), self.sim), 0.4 / math.e)
        self.assertAlmostEqual(scale.detach_probability(0.4, _event(5, 2, 1), self.sim), 0.4 * math.e)

    def test_relation_q_sign(self):
        crystal = np.zeros((8, 8), dtype=int)
        crystal[4, 4] = -1          # A 粒子 (3, 3) の右上に B: R(1,1) = -1 なので合う(q = +1/4)
        sim = FakeSim(crystal)
        act = RelationDetach(2.0, "protect", target="dstripe2")
        self.assertAlmostEqual(act.detach_probability(0.5, _event(3, 3, 1), sim), 0.5 * math.exp(-2.0 * 1.25))
        self.assertAlmostEqual(act.detach_probability(0.5, _event(3, 3, -1), sim), 0.5 * math.exp(-2.0 * 0.75))
        self.assertAlmostEqual(sim.action_logs[act.name()]["sum_q"], 0.0)

    def test_protect_never_increases(self):
        rng = np.random.default_rng(2)
        sim = FakeSim(rng.choice([-1, 0, 1], size=(10, 10)))
        for act in (RelationDetach(3.0, target="dstripe2"), FieldDetach(3.0, target="hstripe2")):
            for _ in range(200):
                ev = _event(int(rng.integers(10)), int(rng.integers(10)), int(rng.choice([1, -1])))
                p = rng.random()
                self.assertLessEqual(act.detach_probability(p, ev, sim), p)
            self.assertEqual(sim.action_logs[act.name()]["clip_hi"], 0)

    def test_scale_clip_recorded(self):
        act = FieldDetach(2.0, "scale", target="hstripe2")
        p = act.detach_probability(0.5, _event(0, 2, 1), self.sim)          # q = -1: 0.5 e^2 > 1
        self.assertGreater(p, 1.0)
        log = self.sim.action_logs[act.name()]
        self.assertEqual(log["clip_hi"], 1)
        self.assertAlmostEqual(log["sum_dp"], 0.5)
        self.assertAlmostEqual(log["sum_mod"], 2.0)

    def test_rejects_attach_forms(self):
        with self.assertRaises(ValueError):
            FieldDetach(1.0, "suppress", target="hstripe2")
        with self.assertRaises(ValueError):
            RelationDetach(1.0)

    def test_observer_passes_through(self):
        obs = DetachObserver(FieldQ(target="hstripe2"))
        self.assertEqual(obs.detach_probability(1.3, _event(0, 1, 1), self.sim), 1.3)
        self.assertEqual(obs.detach_destination("S", type("C", (), {"x": 0, "y": 1, "species": 1})(), self.sim), "S")
        log = self.sim.action_logs["det_observer"]
        self.assertEqual(log["sum_p"], 1.0)                                 # [0, 1] に切って記録
        self.assertEqual(log["hist"], {1.0: [1, 1.0, 1]})
        self.assertEqual(DetachObserver(RelationQ(target="dstripe2"), count_outcome=False).hooks,
                         ("detach.probability",))


class TestInSimulation(unittest.TestCase):
    def test_zero_strength_and_observers_match_golden(self):
        for name in cases():
            with self.subTest(name=name):
                acts = [DetachObserver(FieldQ(target="hstripe2"), label="pre"),
                        FieldDetach(0.0, "protect", target="hstripe2"),
                        RelationDetach(0.0, "scale", target="dstripe2"),
                        DetachObserver(RelationQ(target="dstripe2"), label="post")]
                assert_same_as_golden(self, name, run_case(name, actions=acts))

    def test_protect_in_simulation(self):
        init, make_physics = cases()["t1_metropolis"]
        kappa = 1.5
        acts = [DetachObserver(FieldQ(target="hstripe2"), label="pre", count_outcome=False),
                FieldDetach(kappa, "protect", target="hstripe2", label="act"),
                DetachObserver(FieldQ(target="hstripe2"), label="post")]
        sim = initialize(init, make_physics(actions=acts), verbose=False)
        sim.run(300)
        pre, post = sim.action_logs["pre"], sim.action_logs["post"]
        self.assertEqual(pre["n"], post["n"])
        self.assertEqual(pre["n_detached"], None)
        # q = +1 の粒子の確率は e^{-2κ} 倍、q = -1 はそのまま
        self.assertAlmostEqual(post["hist"][1.0][1], pre["hist"][1.0][1] * math.exp(-2 * kappa))
        self.assertAlmostEqual(post["hist"][-1.0][1], pre["hist"][-1.0][1])
        # 実際に脱離した数: 各 q の合計 = 全体、期待値 Σp' から大きく外れない
        self.assertEqual(sum(h[2] for h in post["hist"].values()), post["n_detached"])
        self.assertLess(abs(post["n_detached"] - post["sum_p"]), 5 * math.sqrt(post["sum_p"]) + 5)
        sim.state.check_consistency()

    def test_h6_and_h8_together(self):
        init, make_physics = cases()["t1_metropolis"]
        acts = [FieldAttach(1.0, "scale", target="hstripe2"), FieldDetach(1.0, "scale", target="hstripe2"),
                DetachObserver(FieldQ(target="hstripe2"))]
        sim = initialize(init, make_physics(actions=acts), verbose=False)
        sim.run(200)
        sim.state.check_consistency()
        self.assertGreater(sim.action_logs["det_observer"]["n_detached"], 0)


if __name__ == "__main__":
    unittest.main()
