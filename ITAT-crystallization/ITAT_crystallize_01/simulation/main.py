"""初期化: 設定から状態とシミュレーション本体を組み立てる。"""
import numpy as np

from simulation.actions import describe_actions
from simulation.config import InitConfig, PhysicsConfig
from simulation.core.engine import Simulation
from simulation.core.state import (
    empty_state,
    generate_particles_mix,
    generate_particles_sep,
    place_seed,
)
from simulation.interactions.cluster import describe_clusters
from simulation.interactions.energy import describe_interactions
from simulation.processes.growth import adsorb


def initialize_state(init: InitConfig, rng):
    state = empty_state(init.size)

    # seed を先に置き、粒子は seed と重ならない場所に置く
    place_seed(state, init.seed_size, init.seed_x, init.seed_y, init.seed_pattern, rng)

    if init.particle_layout == "mix":
        generate_particles_mix(state, init.mole_a, init.mole_b, rng)
    elif init.particle_layout == "separated":
        half = init.size // 2
        region_a = init.region_a or ((0, init.size), (half, init.size))   # 上半分
        region_b = init.region_b or ((0, init.size), (0, half))           # 下半分
        generate_particles_sep(state, init.mole_a, init.mole_b, region_a, region_b, rng)
    else:
        raise ValueError(f"未知の particle_layout: {init.particle_layout}")

    return state


def initialize(init: InitConfig, physics: PhysicsConfig, verbose=True) -> Simulation:
    # シード未指定でも、実際に使ったシードを残して後から再現できるようにする
    seed = init.rng_seed
    if seed is None:
        seed = int(np.random.SeedSequence().entropy)
    rng = np.random.default_rng(seed)
    state = initialize_state(init, rng)
    sim = Simulation(state, physics, rng)
    sim.init = init
    sim.rng_seed = seed

    # 初期配置で既に seed に接している粒子の状態を合わせておく
    if "adsorption" in physics.processes:
        adsorb(sim)

    state.check_consistency()

    if verbose:
        k = physics.kinetics
        print(f"kinetics: {k.model}", f"(kT={k.kT}, delta_mu={k.delta_mu})"
              if k.model == "metropolis" else "")
        print(describe_interactions(physics.interactions))
        print(describe_clusters(physics.clusters))
        if physics.perturbations:
            print("perturbations:", [type(p).__name__ for p in physics.perturbations])
        if physics.actions:
            print(describe_actions(physics.actions))
    return sim
