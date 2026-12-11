---
title: "Lattice and States"
weight: 1
---

## Lattice and particles

**Implementation**

The calculation takes place on a square lattice with `size` sites on each side (100 in the baseline setting). Coordinates follow the mathematical convention: $x$ is horizontal (positive to the right), $y$ is vertical (positive upward), and the origin is at the lower left. The state on the lattice is represented by the following four arrays (`simulation/core/state.py`).

| Array | Values | Meaning |
| --- | --- | --- |
| `grid` | $+1$, $-1$, $0$ | Particles that are not part of the crystal (A, B, none) |
| `crystal` | $+1$, $-1$, $0$ | Crystal particles (A, B, none) |
| `seed` | true / false | Sites of the seed crystal (never dissolve) |
| `particle_state` | FREE, ADSORBED, CRYSTAL | Particle state |

Each site holds at most one particle, either a non-crystal particle or a crystal particle. The particle species is represented by $s = +1$ (A) and $s = -1$ (B). There are three particle states.

| State | Meaning |
| --- | --- |
| FREE | In solution, not touching the crystal above, below, left, or right |
| ADSORBED | Touching the crystal above, below, left, or right; a candidate for attachment |
| CRYSTAL | Part of the crystal |

ADSORBED is a mark meaning "this particle may try to attach," and it is reassigned every step. In the baseline setting, ADSORBED particles move in exactly the same way as FREE particles ([Random Walk]({{< relref "/applications/models/random-walk" >}})). Below, FREE and ADSORBED particles together are called "non-crystal particles."

**Interpretation**

Non-crystal particles represent solute in solution (or atoms in the gas phase), and crystal particles represent the growing crystal. One lattice site corresponds to the space of one particle, and non-crystal particles do not interact with each other except that two cannot occupy the same site.

## Initial configuration

**Implementation** (`initialize_state` in `simulation/main.py`; `place_seed` and `generate_particles_mix` in `state.py`)

The seed crystal is placed first, then the particles.

1. **Seed crystal**: a `seed_size` × `seed_size` block of sites, with (`seed_x`, `seed_y`) as its lower-left corner, is made crystal. The species at each site can follow a fixed pattern, or be chosen at random with A and B each having probability 1/2. Seed sites never dissolve.
2. **Particles**: from the sites other than the seed crystal, as many sites as the total number of A and B particles are chosen uniformly at random without duplication. The first half of the chosen sites get A and the second half get B. There is also a setting that places A and B in the upper and lower halves of the board separately.
3. **Adsorption check**: finally, the adsorption check (described below) is performed once, and particles touching the seed crystal are marked ADSORBED.

In the baseline setting T1 shared by all experiments ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})), the seed crystal is a 4 × 4 block near the center of the board (lower-left corner at (48, 48)), with random species at each site. There are 500 particles each of A and B, a density at which about 10% of the non-crystal sites hold a particle. The total number of particles, including the seed crystal, is 1016. The full setting is in [Experiments: Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}}).

Particles are never added during the calculation. The system is closed, and in the setting where dissolved particles return to solution (the baseline setting), the total number of particles is conserved. A setting that removes dissolved particles from the system is also available, but it is not used in the baseline setting.

**Interpretation**

This corresponds to a crystal growing from a single nucleus in a closed container holding a finite amount of solute. The formation of new nuclei (nucleation) is not treated. As the crystal grows, fewer particles remain in solution, so growth eventually slows down.

## Order of processing within one step

**Implementation** (`step` in `simulation/core/engine.py`)

In one step, the following four processes are performed once each, in this order.

| Order | Process | Targets and processing order | What happens |
| --- | --- | --- | --- |
| 1 | Diffusion | All non-crystal particles, in random order | Each tries to move one site |
| 2 | Adsorption | The whole board at once | Particles touching the crystal above, below, left, or right are marked ADSORBED; those not touching it are marked FREE. No probability is involved |
| 3 | Attachment | All ADSORBED particles, in random order | Each tries to attach once; a successful particle becomes crystal immediately |
| 4 | Dissolution | Crystal particles that were on the surface at the start of the process (excluding the seed), in random order | Each tries to detach once |

Attachment and dissolution are explained in detail in [Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}}).

### Effects of sequential updating

Every process handles its target particles one at a time and writes each result to the arrays immediately (sequential updating). Therefore, even within the same step, the results of particles processed earlier affect particles processed later. Concretely, the following happen.

- When the crystal grows during the attachment process, the local energy seen by particles that try to attach later changes.
- The adsorption check happens only once per step. A FREE particle that comes into contact with the crystal during the attachment process does not try to attach in that step.
- The targets of dissolution are fixed at the start of the process. An interior particle that becomes exposed because its neighbor dissolved does not try to detach in that step.
- A particle that has just attached in the attachment process of the same step is also a target of dissolution if it is on the surface.
- A detached particle stays at the same site and first moves in the diffusion process of the next step.

### Random numbers

All processes of the baseline model share a single random number stream. Once the random seed is fixed, the calculation is reproduced exactly. The Imesia action uses random number streams separate from the baseline model, so adding an action does not change how the baseline model uses its random numbers ([Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})).

**Interpretation**

One step is a unit of time, but it has no correspondence to real time. The scheme is neither updating all particles simultaneously nor the standard Monte Carlo method of picking particles one at a time at random; instead, "in each process, every target tries once, in random order." During one step, each non-crystal particle tries to move once, each attachment candidate tries to attach once, and each surface crystal particle tries to detach once.

## Boundaries

**Implementation**

The boundaries are not periodic. Particles cannot move outside the lattice and do not interact with anything outside it. In the dissolution check, the outside of the lattice counts as "not crystal."

**Interpretation**

The four edges of the board act as walls. In the baseline setting, the crystal grows from near the center of the board and the calculation ends before it reaches the edges, so the effect of the boundaries is mainly to limit the region over which the solution diffuses.
