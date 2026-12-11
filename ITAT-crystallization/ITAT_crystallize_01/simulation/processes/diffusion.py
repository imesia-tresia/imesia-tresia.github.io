import numpy as np

from simulation.actions import DirectionContext
from simulation.config import ADSORBED, DIRECTIONS, FREE


def diffuse(sim):
    """全自由粒子をランダムに1マス動かす(移動先が空いていれば)。

    particle_state も粒子と一緒に移動させる。
    """
    state = sim.state
    grid = state.grid
    crystal = state.crystal
    particle_state = state.particle_state
    adsorbed_mobile = sim.physics.diffusion.adsorbed_mobile
    n_rows, n_cols = grid.shape

    positions = [tuple(p) for p in zip(*grid.nonzero())]
    sim.rng.shuffle(positions)
    choices = sim.rng.integers(len(DIRECTIONS), size=len(positions))
    acting = bool(sim.actions_at["diffusion.direction"])   # 作用 "diffusion.direction"

    for (r, c), d in zip(positions, choices):
        if not adsorbed_mobile and particle_state[r, c] == ADSORBED:
            continue

        if acting:
            d = _directed_choice(sim, r, c, d)
        dr, dc = DIRECTIONS[d]
        nr = r + dr
        nc = c + dc

        if nr < 0 or nr >= n_rows or nc < 0 or nc >= n_cols:
            continue

        if grid[nr, nc] == 0 and crystal[nr, nc] == 0:
            grid[nr, nc] = grid[r, c]
            grid[r, c] = 0
            particle_state[nr, nc] = particle_state[r, c]
            particle_state[r, c] = FREE


def _directed_choice(sim, r, c, d):
    """作用で向きの重みを変える。重みが等しいままなら、基準の乱数で引いた向き d をそのまま使う。"""
    ctx = DirectionContext(x=int(c), y=int(r), species=int(sim.state.grid[r, c]),
                           state=int(sim.state.particle_state[r, c]), step=sim.step_count)
    weights = np.asarray(sim.apply_actions("diffusion.direction", np.ones(len(DIRECTIONS)), ctx), dtype=float)
    if weights.shape != (len(DIRECTIONS),) or np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError(f"diffusion.direction の重みが不正: {weights}")
    if np.all(weights == weights[0]):
        return d
    return int(sim.action_rng("diffusion.direction").choice(len(DIRECTIONS), p=weights / weights.sum()))
