import numpy as np

from simulation.actions import DestinationContext
from simulation.config import ADSORBED, FREE
from simulation.interactions.contact import (
    count_direct_neighbors,
    count_surface_particles,
    exposed_map,
)
from simulation.interactions.energy import (
    calc_dissolution_probability,
    contact_penalty,
    exposed_bonus,
)
from simulation.interactions.kinetics import detach_probability
from simulation.perturbations import Event


def _remove(sim, r, c, particle, direct_contact):
    state = sim.state
    state.crystal[r, c] = 0
    if sim.physics.dissolution.return_to_solution:
        # 溶けた粒子は溶液に戻る。まだ結晶に接していれば ADSORBED
        state.grid[r, c] = particle
        new_state = ADSORBED if direct_contact > 0 else FREE
        if sim.actions_at["detach.destination"]:        # 作用 "detach.destination"
            ctx = DestinationContext(x=int(c), y=int(r), species=int(particle),
                                     direct_contact=int(direct_contact), step=sim.step_count)
            new_state = sim.apply_actions("detach.destination", new_state, ctx)
            if new_state not in (ADSORBED, FREE):
                raise ValueError(f"detach.destination の状態が不正: {new_state}")
        state.particle_state[r, c] = new_state
    else:
        state.particle_state[r, c] = FREE


def _try_detach(sim, r, c, base_p_func):
    state = sim.state
    particle = state.crystal[r, c]
    if particle == 0 or state.seed[r, c]:
        return False

    same, diff = count_direct_neighbors(state.crystal, r, c, particle)
    energy, contact = sim.local_energy(r, c, particle)
    p = base_p_func(energy, contact, particle, same + diff)
    p = sim.perturb(p, Event("detach", int(particle), int(c), int(r),
                             energy, same, diff, sim.step_count))

    if sim.rng.random() < p:
        _remove(sim, r, c, particle, same + diff)
        return True
    return False


# ---------------------------------------------------------------------------
# metropolis: 露出した結晶粒子すべてが毎回 1 度ずつ脱離を試行する
#   (付着側も ADSORBED 粒子すべてが毎ステップ 1 度試行するので、試行頻度がそろう)
# ---------------------------------------------------------------------------
def _dissolve_metropolis(sim):
    state = sim.state
    kinetics = sim.physics.kinetics
    exposed = exposed_map(state.crystal)
    candidates = np.argwhere((state.crystal != 0) & ~state.seed & (exposed > 0))
    sim.rng.shuffle(candidates)

    def base_p(energy, contact, particle, direct_contact):
        return detach_probability(energy, particle, kinetics)

    for r, c in candidates:
        _try_detach(sim, r, c, base_p)


# ---------------------------------------------------------------------------
# legacy: 表面粒子を露出面の数で重み付けして選び、attempts 回試行
# ---------------------------------------------------------------------------
def _dissolve_legacy_once(sim):
    state = sim.state
    params = sim.physics.dissolution
    exposed = exposed_map(state.crystal)

    rs, cs = np.nonzero((state.crystal != 0) & ~state.seed & (exposed > 0))
    if len(rs) == 0:
        return False

    weights = exposed[rs, cs].astype(float)
    index = sim.rng.choice(len(rs), p=weights / weights.sum())
    r, c = rs[index], cs[index]
    chosen_exposed = exposed[r, c]

    def base_p(energy, contact, particle, direct_contact):
        if direct_contact == 0:
            return 1.0
        probability = calc_dissolution_probability(energy, params.beta, params.e0)
        probability *= exposed_bonus(chosen_exposed, params.exposed_gamma)
        probability *= contact_penalty(contact, params.contact_alpha)
        return max(0, min(100, probability)) / 100

    return _try_detach(sim, r, c, base_p)


def _dissolve_legacy(sim):
    params = sim.physics.dissolution
    if params.per_surface:
        attempts = count_surface_particles(sim.state.crystal, sim.state.seed) // params.per_surface
    else:
        attempts = params.attempts_per_step
    for _ in range(attempts):
        _dissolve_legacy_once(sim)


def dissolve(sim):
    if sim.step_count % sim.physics.dissolution.every != 0:
        return
    if sim.physics.kinetics.model == "metropolis":
        _dissolve_metropolis(sim)
    else:
        _dissolve_legacy(sim)
