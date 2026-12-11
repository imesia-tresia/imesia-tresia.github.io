---
title: "Initial Conditions"
weight: 1
---

## The baseline setting T1

All of the present calculations (1554 main calculations and 110 additional calculations) were run on the same baseline setting. We call this setting T1, the name given to it during development. Only the type and strength of the Imesia action and the random seed were changed from condition to condition.

### Initial configuration

| Item | Name in the code | Value |
| --- | --- | --- |
| Board size | `size` | 100 × 100 |
| Number of A, number of B | `mole_a`, `mole_b` | 500, 500 |
| Particle placement | `particle_layout` | `mix` (uniformly random over the sites other than the seed crystal) |
| Seed crystal size | `seed_size` | 4 × 4 |
| Seed crystal position (lower-left corner) | `seed_x`, `seed_y` | (48, 48) |
| Seed crystal arrangement | `seed_pattern` | `random` (A or B at each site decided by random numbers) |
| Random seed | `rng_seed` | 1 to 30 for each condition (1 to 12 for condition E0, which only recorded data, in the experiment on the action on detachment; see [Experimental Design]({{< relref "/applications/experiments/experimental-design" >}})) |

The total number of particles is 1016, including the 16 in the seed crystal. About 10% of the non-crystal sites hold a particle.

### Physics

| Item | Name in the code | Value |
| --- | --- | --- |
| Interactions | `interactions` | The checker2 (2 × 2 checkerboard) preset of the [Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}}), with the strength $C$ that selects the arrangement set to 5 |
| Many-body term | `clusters` | The term for 2 × 2 groups, with strength $K = -3$ (negative, so diagonal stripes are stable) |
| Rate law | `kinetics.model` | `metropolis` |
| Temperature $kT$ | `kT` | 3 |
| Chemical potential difference $\Delta\mu$ | `delta_mu` | 0 for both A and B |
| Trial frequency coefficients $\nu_{\mathrm{a}}$, $\nu_{\mathrm{d}}$ | `nu_attach`, `nu_detach` | 1, 1 |
| Order of processes | `processes` | Diffusion, adsorption, attachment, dissolution |
| Whether particles touching the crystal (ADSORBED) also move | `adsorbed_mobile` | They move |
| Where dissolved particles go | `return_to_solution` | They return to solution |
| Frequency of the dissolution process | `dissolution.every` | Every step |
| Number of steps | `steps` | 10000 |

The values of the interaction table and the ground states they determine are given in [Interactions and Patterns]({{< relref "/applications/models/interactions" >}}).

## Why T1 was chosen

T1 is a setting chosen to check that the Imesia action "selects a pattern without adding an energy difference."

- **There are two degenerate candidates**: the lowest-energy patterns of T1 are two, the double diagonal stripes oriented \ and those oriented /, with exactly the same energy. Without an action, both orientations should appear in roughly equal proportions. We ran 100 calculations with a version from the middle of development and confirmed that neither orientation is favored.
- **The effect of an action appears as an orientation bias**: if an action makes one orientation increase, this can be read as the result of the action and not of an energy difference in the baseline. The orientation bias can be expressed by a single number, $D = \mathrm{dd} - \mathrm{du}$, the correlation dd with the diagonal neighbor in the \ direction minus the correlation du with the diagonal neighbor in the / direction. If the whole crystal is \, $D = +2$; if it is /, $-2$; and with no bias, 0 ([Analysis Methods]({{< relref "/applications/models/analysis-methods" >}})).
- **There is also a pattern that the physics of T1 does not create**: horizontal stripes two rows wide (hstripe2) have an energy per particle of $-3.84$ in T1, much higher than the $-19.84$ of the double diagonal stripes, so they do not appear naturally. Setting them as the Imesia lets us examine how far a pattern that goes against the Tresia can be created.
- **The calculations are fast enough**: a single calculation takes from tens of seconds to a few minutes, so each condition can be repeated 30 times.

The lower the temperature, the harder it is for attached particles to leave, and the crystal becomes a branched, dendritic form; the higher the temperature, the more rearrangement occurs at the surface, and the crystal approaches a compact lump. $kT = 3$ is in the range where the crystal grows to a sufficient size within 10000 steps and its pattern can still be identified ([Pattern Formation]({{< relref "/applications/simulations/pattern-formation" >}})).

## Results of T1 without an action

When T1 without an action was calculated 30 times, the crystal had on average 786 particles, including the 16 in the seed crystal, so about 77% of the 1000 particles in solution became crystal. The average of $D$ was 0.11, with almost no orientation bias. The crystal was a mixture of \ and / regions, and in many runs the estimate $\xi_{50}$ of the size of the regions with shifted phase (the positions of the stripes) could be measured for both \ and / (23 of 30 runs for \, 25 for /; medians of 37 to 39). For details, see the baseline row in [Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}}).

## Differences from the defaults in the code

In the published code, default initial conditions are found in two places. Both differ from T1 in part, so take care when reproducing T1.

| Item | T1 | Setting in `run.py` | Defaults in `InitConfig` and elsewhere |
| --- | --- | --- | --- |
| Seed crystal | 4 × 4, (48, 48), random | Same as T1 | 3 × 3, (50, 50), checkerboard |
| Interactions | checker2, $C = 5$ | Same as T1 | A table with nearest neighbors only (the `first` preset) |
| Many-body term | 2 × 2, $K = -3$ | None (commented out) | None |
| $kT$ | 3 | 3.5 | 2 |
| Number of steps | 10000 | 10000 | 5000 |
| Random seed | 1 to 30 | Not specified (created anew each time) | Not specified |

The experimental conditions write T1 directly in each script in `experiments/candidates/`, so the setting in `run.py` does not affect the experimental results.
