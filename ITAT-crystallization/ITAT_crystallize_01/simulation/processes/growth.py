import numpy as np

from simulation.actions import AdsorptionContext
from simulation.config import ADSORBED, CRYSTAL, FREE
from simulation.interactions.contact import count_direct_neighbors, neighbor_count
from simulation.interactions.energy import (
    calc_crystallization_probability,
    contact_bonus,
)
from simulation.interactions.kinetics import attach_probability
from simulation.perturbations import Event


def adsorb(sim):
    """自由粒子の状態を更新する。

    結晶に第1近接で接していれば ADSORBED、離れていれば FREE。
    作用 "adsorption" があれば、ADSORBED になる確率をその作用で変える。
    """
    state = sim.state
    has_particle = state.grid != 0
    touching = neighbor_count(state.crystal != 0) > 0

    if sim.actions_at["adsorption"]:
        touching = _acted_adsorption(sim, has_particle, touching)

    state.particle_state[has_particle & touching] = ADSORBED
    state.particle_state[has_particle & ~touching] = FREE


def _acted_adsorption(sim, has_particle, touching):
    """作用後の確率から、ADSORBED にする場所を決める(0 < 確率 < 1 の場所だけ作用専用の乱数で判定)。"""
    ctx = AdsorptionContext(has_particle=has_particle, touching=touching, step=sim.step_count)
    prob = np.asarray(sim.apply_actions("adsorption", touching.astype(float), ctx), dtype=float)
    if prob.shape != touching.shape:
        raise ValueError(f"adsorption の確率の形が盤面と違う: {prob.shape}")
    result = prob >= 1.0
    partial = (prob > 0.0) & (prob < 1.0) & has_particle
    if partial.any():
        draw = sim.action_rng("adsorption").random(int(partial.sum()))
        result[partial] = draw < prob[partial]
    return result


def attach_base_probability(sim, energy, contact, particle):
    kinetics = sim.physics.kinetics
    if kinetics.model == "metropolis":
        return attach_probability(energy, particle, kinetics)

    params = sim.physics.growth
    probability = calc_crystallization_probability(energy, params.beta, params.e0)
    probability *= contact_bonus(contact, params.contact_alpha)
    return max(0, min(100, probability)) / 100


def crystallize(sim, r, c):
    state = sim.state
    if state.particle_state[r, c] != ADSORBED:
        return False
    particle = state.grid[r, c]
    if particle == 0:
        return False

    same, diff = count_direct_neighbors(state.crystal, r, c, particle)
    if same + diff == 0:
        return False

    energy, contact = sim.local_energy(r, c, particle)
    p = attach_base_probability(sim, energy, contact, particle)
    p = sim.perturb(p, Event("attach", int(particle), int(c), int(r),
                             energy, same, diff, sim.step_count))

    if sim.rng.random() < p:
        state.crystal[r, c] = particle
        state.grid[r, c] = 0
        state.particle_state[r, c] = CRYSTAL
        return True
    return False


def grow(sim):
    """ADSORBED の粒子すべてに、ランダムな順番で結晶化を試行させる。"""
    candidates = np.argwhere(sim.state.particle_state == ADSORBED)
    sim.rng.shuffle(candidates)

    for r, c in candidates:
        crystallize(sim, r, c)
