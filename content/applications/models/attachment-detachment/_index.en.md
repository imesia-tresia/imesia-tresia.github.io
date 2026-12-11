---
title: "Attachment and Detachment"
weight: 3
---

## Local energy

**Implementation** (`simulation/interactions/energy.py`, `cluster.py`)

The probabilities of attachment and detachment are both determined by the same local energy $E$. $E$ is the sum of the interactions with the surrounding **crystal** particles when a particle of species $s$ ($+1$ for A, $-1$ for B) is placed at site $x$.

$$
E(x, s) = \sum_{\mathbf{d}} \varepsilon_{s,\, c(x+\mathbf{d})}(\mathbf{d}) + E_{\mathrm{cluster}}(x, s)
$$

Here $c(x+\mathbf{d})$ is the species of the crystal particle in direction $\mathbf{d}$; directions without crystal are left out of the sum. There is no interaction with non-crystal particles. $\varepsilon$ is the interaction table and $E_{\mathrm{cluster}}$ is the many-body term ([Interactions and Patterns]({{< relref "/applications/models/interactions" >}})). More negative $E$ is more stable.

## Probability formulas

**Implementation** (`simulation/interactions/kinetics.py`)

The baseline model uses Metropolis-type rate formulas.

$$
P_{\mathrm{attach}} = \nu_{\mathrm{a}} \min\left(1,\ e^{-(E - \Delta\mu)/kT}\right), \qquad
P_{\mathrm{detach}} = \nu_{\mathrm{d}} \min\left(1,\ e^{-(\Delta\mu - E)/kT}\right)
$$

The right column gives the values in the baseline setting T1 shared by all experiments ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})).

| Symbol | Meaning | Value in T1 |
| --- | --- | --- |
| $E$ | Local energy (equation above) | Depends on site and species |
| $\Delta\mu$ | Chemical potential difference (can be set separately for A and B) | 0 |
| $kT$ | Temperature | 3 |
| $\nu_{\mathrm{a}}$, $\nu_{\mathrm{d}}$ | Factors on the trial frequency | 1, 1 |

The code computes $\min(1, e^{-\Delta G/kT})$ with $\Delta G = E - \Delta\mu$ for attachment and $\Delta G = \Delta\mu - E$ for detachment.

## Decision procedure

**Adsorption** (`adsorb` in `simulation/processes/growth.py`)

Before the attachment process, the adsorption check is performed once over the whole board. Among the non-crystal particles, those with crystal above, below, left, or right are marked ADSORBED, and the rest are marked FREE. No probability is involved in this check. Only ADSORBED particles try to attach in the attachment process of that step.

**Attachment** (`simulation/processes/growth.py`)

In the attachment process, the ADSORBED particles (those found to be touching the crystal in the adsorption check) are processed one at a time, in random order, as follows.

1. Check, on the board at that moment, whether there is crystal above, below, left, or right of the particle. If not, do nothing.
2. Compute the local energy $E$ and obtain $P_{\mathrm{attach}}$ from the formula above.
3. Apply perturbations (not used in the present experiments) and the Imesia action (the action on the attachment probability), in this order, and clip the result to $[0, 1]$.
4. Draw one baseline random number $u \in [0, 1)$; if $u < p$, the particle attaches. It becomes crystal at that site.

**Detachment** (`simulation/processes/dissolution.py`)

In the dissolution process, the candidates are fixed at the start of the process as "crystal particles that are not part of the seed and have at least one direction above, below, left, or right that is not crystal (including the outside of the board)." They are processed in random order as follows.

1. Compute the local energy $E$ and obtain $P_{\mathrm{detach}}$ from the formula above.
2. Apply perturbations and the Imesia action (the action on the detachment probability), in this order, and clip the result to $[0, 1]$.
3. Draw one baseline random number $u$; if $u < p$, the particle detaches.
4. A detached particle remains at **the same site** as a non-crystal particle. If crystal remains above, below, left, or right, it becomes ADSORBED; otherwise it becomes FREE.

## Numerical examples in T1

With the interactions of T1 ([Interactions and Patterns]({{< relref "/applications/models/interactions" >}})), the surface of a crystal with double diagonal stripes oriented \ gives the following. The components of $E$ are the nearest-neighbor bond $-2.5$, the second-shell (two sites away) bond $-5.92$ for unlike pairs and $+4.08$ for like pairs, and $\mp 3$ for a completed 2 × 2 group.

| Site | Particle | Components of $E$ | $E$ | $P_{\mathrm{attach}}$ | $P_{\mathrm{detach}}$ |
| --- | --- | --- | --- | --- | --- |
| Touching one nearest neighbor and one second-shell neighbor | Fits the pattern | $-2.5 - 5.92$ | $-8.42$ | 1 | 0.060 |
| Same | Does not fit | $-2.5 + 4.08$ | $+1.58$ | 0.591 | 1 |
| Kink (two nearest neighbors, one second-shell neighbor, one 2 × 2 group) | Fits the pattern | $-5 - 5.92 - 3$ | $-13.92$ | 1 | 0.010 |
| Same | Does not fit | $-5 + 4.08 + 3$ | $+2.08$ | 0.50 | 1 |

These examples show the following about attachment and detachment in T1.

- Since $\Delta\mu = 0$, the attachment probability is always 1 at sites with $E \le 0$. Because of the nearest-neighbor bond of $-2.5$, a particle that fits the pattern attaches for certain at almost every site.
- A particle that does not fit also attaches with probability 0.5 to 0.6, even though $E > 0$. Pattern selection is loose at the attachment stage and happens mainly at the detachment stage. A particle that does not fit dissolves almost certainly (with probability 1) in the next dissolution process, while a particle that fits dissolves with a probability of only a few percent or less.
- Particles buried inside the crystal are not dissolution candidates. A surrounded particle does not dissolve until a neighbor dissolves first and exposes it.

## Properties and caveats

**What follows from the implementation**

- For a single site, the ratio of the attachment and detachment probabilities is $P_{\mathrm{attach}}/P_{\mathrm{detach}} = (\nu_{\mathrm{a}}/\nu_{\mathrm{d}})\, e^{-(E-\Delta\mu)/kT}$. This has the form of detailed balance at that site. However, detailed balance for the system as a whole has not been shown. Attachment requires contact above, below, left, or right, while detachment only requires exposure; the rate at which diffusion brings particles differs from site to site; and the order of sequential updates matters. For these reasons, the system as a whole does not necessarily approach an equilibrium distribution.
- The conditions for attachment and for detachment are asymmetric. Attachment requires a nearest-neighbor crystal particle, while being exposed is enough to be a detachment candidate. For example, a particle whose nearest-neighbor crystal particles have all dissolved and that is connected only through diagonal partners is still a detachment candidate.
- Even after the Imesia action changes a probability, the probability is clipped to $[0, 1]$. When the part above 1 is cut off, the action does not work exactly as the formula says. Each action records how many times clipping occurred.

**Interpretation**

This corresponds to the attachment and detachment of atoms at a crystal surface. The smaller $kT$ is, the more strongly energy differences turn into probability differences, and the stricter pattern selection becomes. $\Delta\mu > 0$ corresponds to a supersaturated solution in which the crystal grows easily, and $\Delta\mu < 0$ to an undersaturated one in which it dissolves easily. In T1, $\Delta\mu = 0$, but since particles are not replenished, the solution becomes more dilute as the crystal grows.
