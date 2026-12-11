"""エネルギー・確率・再現性のテスト。"""
import unittest

import numpy as np

import helpers  # noqa: F401  (sys.path の設定)
from helpers import energy_per_site, ideal_pattern
from simulation.config import InitConfig, KineticsParams, PhysicsConfig, select_interactions
from simulation.core.state import SEED_PATTERNS
from simulation.interactions.cluster import ClusterTerm, cluster_energy, compile_clusters
from simulation.interactions.energy import compile_interactions, local_energy
from simulation.interactions.huckel import (
    HUCKEL_PRESETS,
    HuckelParams,
    huckel_interactions,
    huckel_preset,
    overlap_T,
)
from simulation.interactions.kinetics import attach_probability, detach_probability
from simulation.main import initialize


def _total_pair_energy(crystal, compiled):
    """結晶全体のペアエネルギー(各ペアを 1 回ずつ数える)。"""
    e = 0.0
    n_rows, n_cols = crystal.shape
    for r in range(n_rows):
        for c in range(n_cols):
            s = crystal[r, c]
            if s == 0:
                continue
            for dr, dc, aa, ab, bb in compiled:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n_rows and 0 <= nc < n_cols and crystal[nr, nc] != 0:
                    t = crystal[nr, nc]
                    e += ab if s != t else (aa if s > 0 else bb)
    return e / 2


def _total_cluster_energy(crystal, terms):
    e = 0.0
    n_rows, n_cols = crystal.shape
    for t in terms:
        for y0 in range(-3, n_rows + 3):
            for x0 in range(-3, n_cols + 3):
                pts = [(y0 + dy, x0 + dx) for dx, dy in t.sites()]
                if all(0 <= r < n_rows and 0 <= c < n_cols and crystal[r, c] != 0
                       for r, c in pts):
                    e -= t.K * np.prod([crystal[r, c] for r, c in pts])
    return e


class TestLocalEnergy(unittest.TestCase):
    """局所エネルギー = 1 マス足す前後の全エネルギーの差。"""

    def setUp(self):
        self.rng = np.random.default_rng(0)

    def _random_case(self):
        c = self.rng.choice([-1, 0, 1], size=(7, 7)).astype(np.int8)
        r, cc = (int(v) for v in self.rng.integers(0, 7, 2))
        s = int(self.rng.choice([-1, 1]))
        c[r, cc] = 0
        return c, r, cc, s

    def test_pair(self):
        table = huckel_interactions(huckel_preset("dstripe2"))
        compiled = compile_interactions(table)
        for _ in range(100):
            c, r, cc, s = self._random_case()
            e0 = _total_pair_energy(c, compiled)
            c[r, cc] = s
            e1 = _total_pair_energy(c, compiled)
            c[r, cc] = 0
            self.assertAlmostEqual(e1 - e0, local_energy(c, r, cc, s, compiled)[0], places=9)

    def test_cluster(self):
        terms = [ClusterTerm((2, 2), 3.0), ClusterTerm((3, 1), -1.3),
                 ClusterTerm(offsets=((0, 0), (1, 0), (0, 1)), K=0.7)]
        compiled = compile_clusters(terms)
        for _ in range(100):
            c, r, cc, s = self._random_case()
            e0 = _total_cluster_energy(c, terms)
            c[r, cc] = s
            e1 = _total_cluster_energy(c, terms)
            c[r, cc] = 0
            self.assertAlmostEqual(e1 - e0, cluster_energy(c, r, cc, s, compiled), places=9)

    def test_cluster_rejects_single_site(self):
        with self.assertRaises(ValueError):
            compile_clusters([ClusterTerm(offsets=((0, 0),))])


class TestHuckel(unittest.TestCase):
    def test_ordering_comes_from_ionic_term(self):
        """J = (AA + BB - 2AB) / 4 = C·T(共有結合的な項は並び方に効かない)。"""
        for name, p in HUCKEL_PRESETS.items():
            table = huckel_interactions(p)
            for shell in p.shells:
                for d in table[shell].values():
                    J = (d["AA"] + d["BB"] - 2 * d["AB"]) / 4
                    self.assertAlmostEqual(J, p.C * overlap_T(d["vector"], shell, p),
                                           places=9, msg=name)

    def test_presets_select_their_pattern(self):
        patterns = {k: ideal_pattern(k) for k in SEED_PATTERNS}
        for name, p in HUCKEL_PRESETS.items():
            table = huckel_interactions(p)
            es = {k: energy_per_site(v, table) for k, v in patterns.items()}
            low = min(es.values())
            lowest = {k for k, v in es.items() if abs(v - low) < 1e-9}
            if name == "checker2":
                # ペアだけでは 2×2 市松と斜め縞 2 種が縮退する
                self.assertEqual(lowest, {"checker2", "dstripe2", "dstripe2r"})
            else:
                self.assertEqual(lowest, {name})

    def test_checker2_is_average_of_diagonal_stripes(self):
        """どんなペア相互作用でも e(checker2) = (e(dstripe2) + e(dstripe2r)) / 2。"""
        for name, p in HUCKEL_PRESETS.items():
            table = huckel_interactions(p)
            e = {k: energy_per_site(ideal_pattern(k), table)
                 for k in ("checker2", "dstripe2", "dstripe2r")}
            self.assertAlmostEqual(e["checker2"], (e["dstripe2"] + e["dstripe2r"]) / 2,
                                   places=9, msg=name)

    def test_45_degrees_is_isotropic_without_diagonal(self):
        p = huckel_preset("vstripe", angle_deg=45)
        values = {d["AB"] for d in huckel_interactions(p)["first"].values()}
        self.assertEqual(len(values), 1)

    def test_axis_deg_is_rejected(self):
        with self.assertRaises(ValueError):
            huckel_preset("vstripe", axis_deg=45)
        with self.assertRaises(TypeError):
            HuckelParams(axis_deg=0)

    def test_dict_override_replaces_whole_dict(self):
        p = huckel_preset("vstripe2", sigma={"first": -0.5})
        self.assertEqual(p.sigma, {"first": -0.5})


class TestKinetics(unittest.TestCase):
    def test_metropolis_ratio(self):
        k = KineticsParams(kT=2.0, delta_mu={"A": 0.5, "B": -0.3})
        for E in (-8.0, -1.0, 0.0, 0.4, 3.0):
            for s, name in ((1, "A"), (-1, "B")):
                ratio = attach_probability(E, s, k) / detach_probability(E, s, k)
                self.assertAlmostEqual(ratio, np.exp(-(E - k.delta_mu[name]) / k.kT), places=9)


class TestSimulation(unittest.TestCase):
    def _final(self, seed, physics=None, steps=100):
        sim = initialize(InitConfig(rng_seed=seed), physics or PhysicsConfig(), verbose=False)
        sim.run(steps)
        sim.state.check_consistency()
        return sim

    def test_reproducible_with_seed(self):
        a = self._final(1).state.display()
        b = self._final(1).state.display()
        self.assertTrue(np.array_equal(a, b))

    def test_auto_seed_is_recorded_and_reproduces(self):
        sim = initialize(InitConfig(), PhysicsConfig(), verbose=False)
        sim.run(50)
        again = self._final(sim.rng_seed, steps=50)
        self.assertTrue(np.array_equal(sim.state.display(), again.state.display()))

    def test_particles_conserved(self):
        sim = self._final(2, steps=200)
        c = sim.state.counts()
        total = sum(c.values())
        seed_sites = int(sim.state.seed.sum())
        self.assertEqual(total, 500 + 500 + seed_sites)

    def test_all_options_run(self):
        from simulation.config import DissolutionParams
        from simulation.perturbations import PeriodicModulation, ProbabilityNoise
        physics = PhysicsConfig(
            interactions=select_interactions(["first", "second", "diagonal"]),
            clusters=[ClusterTerm((2, 2), 3.0)],
            perturbations=[ProbabilityNoise(0.5, 0.5), PeriodicModulation(0.5, 50)],
        )
        self._final(3, physics, steps=30)
        legacy = PhysicsConfig(kinetics=KineticsParams(model="legacy"),
                               dissolution=DissolutionParams(per_surface=3))
        self._final(3, legacy, steps=30)

    def test_growth_requires_adsorption(self):
        with self.assertRaises(ValueError):
            initialize(InitConfig(rng_seed=0),
                       PhysicsConfig(processes=["diffusion", "growth"]), verbose=False)


if __name__ == "__main__":
    unittest.main()
