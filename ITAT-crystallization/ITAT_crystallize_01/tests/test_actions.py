"""作用点(simulation/actions.py)のテスト。

1. golden: 作用なしで、基準 Tresia(ver1.3.01 = ver1.1.05 の物理)と完全に同じ結果
2. no-op: 何もしない作用を全作用点に入れても、基準と完全に同じ結果
3. 乱数の分離: 作用専用の乱数をいくら使っても、基準の乱数の流れは変わらない
4. 呼び出し回数: 各作用点が想定どおりの回数だけ呼ばれる
5. 作用が実際に効くこと(各作用点の最小限の確認)
"""
import unittest
from pathlib import Path

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from golden_cases import STEPS, cases, run_case
from simulation.actions import DIRECTION_VECTORS, HOOKS, Action
from simulation.config import ADSORBED, FREE
from simulation.main import initialize
from simulation.perturbations import Perturbation

GOLDEN = Path(__file__).resolve().parent / "golden"


def assert_same_as_golden(test, name, sim):
    ref = np.load(GOLDEN / f"{name}.npz")
    s = sim.state
    for key in ("crystal", "grid", "particle_state", "seed"):
        np.testing.assert_array_equal(getattr(s, key), ref[key], err_msg=f"{name}: {key}")


class NoOp(Action):
    """全作用点で値をそのまま返す。"""
    hooks = HOOKS

    def diffusion_direction(self, w, ctx, sim):
        return w

    def adsorption(self, prob, ctx, sim):
        return prob

    def attach_probability(self, p, event, sim):
        return p

    def detach_probability(self, p, event, sim):
        return p

    def detach_destination(self, state, ctx, sim):
        return state


class Counting(NoOp):
    def __init__(self):
        self.calls = {h: 0 for h in HOOKS}

    def diffusion_direction(self, w, ctx, sim):
        self.calls["diffusion.direction"] += 1
        return w

    def adsorption(self, prob, ctx, sim):
        self.calls["adsorption"] += 1
        return prob

    def attach_probability(self, p, event, sim):
        self.calls["attach.probability"] += 1
        return p

    def detach_probability(self, p, event, sim):
        self.calls["detach.probability"] += 1
        return p

    def detach_destination(self, state, ctx, sim):
        self.calls["detach.destination"] += 1
        return state


class CountingPerturbation(Perturbation):
    def __init__(self):
        self.calls = {"attach": 0, "detach": 0}

    def __call__(self, p, event, sim):
        self.calls[event.kind] += 1
        return p


class RandomNoOp(NoOp):
    """作用専用の乱数を大量に使うが、値は変えない。"""
    def attach_probability(self, p, event, sim):
        sim.action_rng("attach.probability").random(5)
        return p

    def detach_probability(self, p, event, sim):
        sim.action_rng("detach.probability").random(3)
        return p


class TestGolden(unittest.TestCase):
    def test_no_actions_matches_golden(self):
        for name in cases():
            with self.subTest(name=name):
                assert_same_as_golden(self, name, run_case(name))

    def test_noop_on_all_hooks_matches_golden(self):
        for name in cases():
            with self.subTest(name=name):
                assert_same_as_golden(self, name, run_case(name, actions=[NoOp(), NoOp()]))

    def test_action_rng_does_not_touch_base_rng(self):
        for name in cases():
            with self.subTest(name=name):
                assert_same_as_golden(self, name, run_case(name, actions=[RandomNoOp()]))


class TestCalls(unittest.TestCase):
    def test_call_counts(self):
        counter = Counting()
        pert = CountingPerturbation()
        init, make_physics = cases()["t1_metropolis"]
        physics = make_physics(actions=[counter])
        physics.perturbations = [pert]
        sim = initialize(init, physics, verbose=False)
        n_particles = [int(np.count_nonzero(sim.state.grid))]      # 各ステップの拡散の直前の粒子数
        sim.run(STEPS, callback=lambda s: n_particles.append(int(np.count_nonzero(s.state.grid))))
        c = counter.calls
        self.assertEqual(c["attach.probability"], pert.calls["attach"])
        self.assertEqual(c["detach.probability"], pert.calls["detach"])
        self.assertEqual(c["diffusion.direction"], sum(n_particles[:-1]))   # adsorbed_mobile=True: 全粒子
        self.assertEqual(c["adsorption"], STEPS + 1)                       # 毎ステップ + initialize の 1 回
        self.assertGreater(c["detach.destination"], 0)
        self.assertLessEqual(c["detach.destination"], c["detach.probability"])

    def test_invalid_actions(self):
        class Bad(Action):
            hooks = ("diffusion.speed",)

        class Missing(Action):
            hooks = ("adsorption",)

        init, make_physics = cases()["t1_metropolis"]
        for bad in (Bad(), Missing()):
            with self.assertRaises(ValueError):
                initialize(init, make_physics(actions=[bad]), verbose=False)

    def test_action_rng_streams(self):
        init, make_physics = cases()["t1_metropolis"]
        a = initialize(init, make_physics(), verbose=False)
        b = initialize(init, make_physics(), verbose=False)
        x = a.action_rng("adsorption").random(4)
        np.testing.assert_array_equal(x, b.action_rng("adsorption").random(4))   # 同じ seed → 同じ列
        self.assertFalse(np.array_equal(x, a.action_rng("attach.probability").random(4)))  # 作用点ごとに別


class TestEffects(unittest.TestCase):
    """各作用点が実際に効くことの最小限の確認(作用候補そのものの検証ではない)。"""

    def test_direction_drift(self):
        class Right(Action):
            hooks = ("diffusion.direction",)

            def diffusion_direction(self, w, ctx, sim):
                return np.array([10.0 if v == (1, 0) else 1.0 for v in DIRECTION_VECTORS])

        def mean_x(sim):
            ys, xs = np.nonzero(sim.state.grid)
            return xs.mean()

        base = run_case("t1_metropolis")
        acted = run_case("t1_metropolis", actions=[Right()])
        self.assertGreater(mean_x(acted), mean_x(base) + 5)

    def test_no_adsorption_means_no_growth(self):
        class Never(Action):
            hooks = ("adsorption",)

            def adsorption(self, prob, ctx, sim):
                return np.zeros_like(prob)

        sim = run_case("t1_metropolis", actions=[Never()])
        np.testing.assert_array_equal(sim.state.crystal != 0, sim.state.seed)
        self.assertFalse(np.any(sim.state.particle_state[sim.state.grid != 0] == ADSORBED))

    def test_partial_adsorption_uses_action_rng(self):
        class Half(Action):
            hooks = ("adsorption",)

            def adsorption(self, prob, ctx, sim):
                return prob * 0.5

        a = run_case("t1_metropolis", actions=[Half()])
        b = run_case("t1_metropolis", actions=[Half()])
        np.testing.assert_array_equal(a.state.crystal, b.state.crystal)     # 再現できる
        a.state.check_consistency()

    def test_attach_probability_zero(self):
        class Zero(Action):
            hooks = ("attach.probability",)

            def attach_probability(self, p, event, sim):
                return 0.0

        sim = run_case("t1_metropolis", actions=[Zero()])
        np.testing.assert_array_equal(sim.state.crystal != 0, sim.state.seed)

    def test_detach_destination_free(self):
        class ToFree(Action):
            hooks = ("detach.destination",)

            def __init__(self):
                self.n = 0

            def detach_destination(self, state, ctx, sim):
                self.n += 1
                return FREE

        act = ToFree()
        init, make_physics = cases()["t1_metropolis"]
        sim = initialize(init, make_physics(actions=[act]), verbose=False)
        sim.run(50)
        self.assertGreater(act.n, 0)
        sim.state.check_consistency()

    def test_invalid_values_raise(self):
        class BadWeights(Action):
            hooks = ("diffusion.direction",)

            def diffusion_direction(self, w, ctx, sim):
                return np.zeros(4)

        with self.assertRaises(ValueError):
            run_case("t1_metropolis", actions=[BadWeights()])


if __name__ == "__main__":
    unittest.main()
