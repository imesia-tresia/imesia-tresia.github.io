---
title: "Random Walk"
weight: 2
---

## Rules of diffusion

**Implementation** (the diffusion process in `simulation/core/engine.py`)

In the diffusion process, every non-crystal particle (FREE particles, which do not touch the crystal, and ADSORBED particles, which touch the crystal above, below, left, or right; see [Lattice and States]({{< relref "/applications/models/lattice-model" >}})) tries once to move one site. The procedure is as follows.

1. A list of non-crystal particles is made and shuffled into a random processing order.
2. For each particle, one of the four directions (up, down, left, right) is chosen with equal probability (1/4 each). The directions for all particles are drawn together at the start of the process.
3. In the shuffled order, each particle tries to move to the neighboring site in its chosen direction. If that site is outside the board, holds another particle, or is a crystal site, the particle does not move and stays where it is.
4. A particle that could not move does not choose another direction. Particles never swap places.

No particle moves twice in one step. A site vacated by a particle that moved earlier can be entered by a particle processed later. Conversely, a site entered by a particle that moved earlier cannot be entered by later particles.

In the baseline setting (`adsorbed_mobile=True`), ADSORBED particles touching the crystal move by the same rule as FREE particles. Touching the crystal does not affect the probability of moving, and the particle is equally likely to move away from the crystal. A setting that keeps ADSORBED particles from moving is also available, but it is not used in the baseline setting.

The Imesia action on the direction of diffusion (called H2 by its action-point number) changes only the probabilities of choosing a direction in step 2 of this procedure ([Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})).

## Properties

**What follows from the implementation**

- A particle surrounded by empty sites performs a symmetric random walk, moving in the four directions with equal probability.
- If the chosen direction is blocked, the particle does not move that time. As a result, the distribution of directions actually moved becomes biased in crowded places, near the crystal surface, and at the edges of the board. This bias comes from unavailable destinations; there is no rule that prefers any direction.
- Diffusion itself does not look at energy. Non-crystal particles do not interact with each other except that two cannot occupy the same site, and A and B are not distinguished.
- The particle density in the baseline setting is about 10%, so particles are rarely blocked by each other.

**Interpretation**

This corresponds to diffusion of solute by thermal motion in solution. Since A and B move by the same rule, A and B do not separate in solution, and compositional variations in solution arise only from chance fluctuations. The ratio between the speed of diffusion (one site per step) and the speed of attachment and detachment (one trial each per step) is fixed. Changing this ratio to switch between diffusion-limited growth and surface-reaction-limited growth was not done in the present experiments.

## Boundaries and time

The boundaries are walls, and particles cannot leave the board ([Lattice and States]({{< relref "/applications/models/lattice-model" >}})). One step of diffusion corresponds to the same unit of time as one step of attachment and detachment, but it has no correspondence to real time.
