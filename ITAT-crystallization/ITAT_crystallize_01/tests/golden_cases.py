"""golden テストの設定(基準 Tresia = ver1.3.01 の結果と、作用なしでの一致を確かめる)。

tests/golden/*.npz は ver1.3.01(= ver1.1.05 と同じ物理)のコードで作った最終状態。
作り直すときは、基準にしたいバージョンのフォルダで
    python tests/golden_cases.py <出力先フォルダ>
を実行する(作り直すと「基準」が変わるので、通常は作り直さない)。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.config import (  # noqa: E402
    DiffusionParams, DissolutionParams, InitConfig, KineticsParams, PhysicsConfig,
)
from simulation.interactions.cluster import ClusterTerm  # noqa: E402
from simulation.interactions.huckel import huckel_interactions, huckel_preset  # noqa: E402
from simulation.perturbations import PeriodicModulation, ProbabilityNoise  # noqa: E402

STEPS = 300


def _init(**kw):
    base = dict(size=40, mole_a=150, mole_b=150, seed_size=4, seed_x=18, seed_y=18,
                seed_pattern="random", rng_seed=3)
    base.update(kw)
    return InitConfig(**base)


def cases():
    """{名前: (InitConfig, PhysicsConfig を作る関数)}。PhysicsConfig は actions を差し込めるように関数にする。"""
    t1 = huckel_interactions(huckel_preset("checker2", C=5.0))
    return {
        "t1_metropolis": (_init(), lambda **kw: PhysicsConfig(
            interactions=t1, clusters=[ClusterTerm(shape=(2, 2), K=-3.0)],
            kinetics=KineticsParams(kT=3.0), **kw)),
        "separated_legacy": (_init(particle_layout="separated", seed_pattern="checker", rng_seed=5),
                             lambda **kw: PhysicsConfig(kinetics=KineticsParams(model="legacy"), **kw)),
        "perturbed": (_init(rng_seed=7), lambda **kw: PhysicsConfig(
            interactions=huckel_interactions(huckel_preset("vstripe")), kinetics=KineticsParams(kT=4.0),
            perturbations=[ProbabilityNoise(0.5, 0.5), PeriodicModulation(0.5, 50)], **kw)),
        "immobile_erosion": (_init(rng_seed=9), lambda **kw: PhysicsConfig(
            interactions=t1, kinetics=KineticsParams(kT=3.0),
            diffusion=DiffusionParams(adsorbed_mobile=False),
            dissolution=DissolutionParams(every=2, return_to_solution=False), **kw)),
    }


def run_case(name, **physics_kw):
    from simulation.main import initialize
    init, make_physics = cases()[name]
    sim = initialize(init, make_physics(**physics_kw), verbose=False)
    sim.run(STEPS)
    return sim


if __name__ == "__main__":
    import numpy as np
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in cases():
        s = run_case(name).state
        np.savez(out / f"{name}.npz", crystal=s.crystal, grid=s.grid,
                 particle_state=s.particle_state, seed=s.seed)
        print(name, s.counts())
