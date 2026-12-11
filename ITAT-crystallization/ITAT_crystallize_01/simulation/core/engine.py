"""物理処理の本体。描画には一切依存しない。"""
import numpy as np

from simulation.actions import HOOKS, build_hook_table, method_name
from simulation.interactions.cluster import cluster_energy, compile_clusters
from simulation.interactions.energy import compile_interactions, local_energy
from simulation.processes.diffusion import diffuse
from simulation.processes.dissolution import dissolve
from simulation.processes.growth import adsorb, grow

# run.py の processes に書ける名前と実体。各プロセスは f(sim) の形をとる
PROCESS_REGISTRY = {
    "diffusion": diffuse,
    "adsorption": adsorb,
    "growth": grow,
    "dissolution": dissolve,
}

# あるプロセスが前提とするプロセス
REQUIRES = {
    "growth": ["adsorption"],   # growth は ADSORBED の粒子だけを結晶化候補にする
}

KINETIC_MODELS = ("metropolis", "legacy")


class Simulation:
    def __init__(self, state, physics, rng):
        self._validate(physics)
        self.state = state
        self.physics = physics
        self.rng = rng
        self.init = None        # 初期状態の設定(initialize() が入れる。記録用)
        self.rng_seed = None    # 実際に使った乱数シード(同上)
        self.step_count = 0
        self.energy_table = compile_interactions(physics.interactions)
        self.cluster_table = compile_clusters(physics.clusters)
        self.actions_at = build_hook_table(physics.actions)   # 作用点 → 作用のリスト
        self.action_logs = {}       # 作用が書く補助的な記録
        self._action_rngs = {}

    @staticmethod
    def _validate(physics):
        processes = physics.processes
        unknown = [p for p in processes if p not in PROCESS_REGISTRY]
        if unknown:
            raise ValueError(
                f"未知のプロセス {unknown}。選べるのは {list(PROCESS_REGISTRY)}"
            )
        for proc, deps in REQUIRES.items():
            if proc in processes:
                missing = [d for d in deps if d not in processes]
                if missing:
                    raise ValueError(f"'{proc}' を使うには {missing} も必要")
        if physics.kinetics.model not in KINETIC_MODELS:
            raise ValueError(
                f"未知の kinetics.model '{physics.kinetics.model}'。選べるのは {KINETIC_MODELS}"
            )

    def local_energy(self, r, c, particle):
        """配列の (r, c) = (y, x) に particle を置いたときのエネルギー(ペア + 多体)と、結晶との接触数。"""
        energy, contact = local_energy(self.state.crystal, r, c, particle, self.energy_table)
        if self.cluster_table:
            energy += cluster_energy(self.state.crystal, r, c, particle, self.cluster_table)
        return energy, contact

    def perturb(self, p, event):
        """確率 p に摂動、作用("attach.probability" / "detach.probability")の順に適用し、[0, 1] に収める。"""
        for perturbation in self.physics.perturbations:
            p = perturbation(p, event, self)
        for action in self.actions_at[f"{event.kind}.probability"]:
            p = getattr(action, method_name(f"{event.kind}.probability"))(p, event, self)
        return min(1.0, max(0.0, p))

    def apply_actions(self, hook, value, ctx):
        """作用点 hook の作用を順に適用する(作用がなければ value のまま)。"""
        for action in self.actions_at[hook]:
            value = getattr(action, method_name(hook))(value, ctx, self)
        return value

    def action_rng(self, hook):
        """作用点ごとの作用専用の乱数(基準の sim.rng とは別。同じ seed から決まる)。"""
        if hook not in self._action_rngs:
            seed = self.rng_seed if self.rng_seed is not None else 0
            ss = np.random.SeedSequence(seed, spawn_key=(1, HOOKS.index(hook)))
            self._action_rngs[hook] = np.random.default_rng(ss)
        return self._action_rngs[hook]

    def step(self):
        for name in self.physics.processes:
            PROCESS_REGISTRY[name](self)
        self.step_count += 1

    def run(self, n_steps, callback=None):
        """描画なしで n_steps 進める。callback(sim) は毎ステップ後に呼ばれる。"""
        for _ in range(n_steps):
            self.step()
            if callback is not None:
                callback(self)
