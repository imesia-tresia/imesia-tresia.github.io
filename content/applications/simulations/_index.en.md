---
title: "Simulations"
weight: 2
---

## Purpose and position

This page explains the results of calculations that built the Imesia action into the [model]({{< relref "/applications/models" >}}) and explored what changes it produces in crystal growth.

These calculations neither demonstrate the mechanism of the action in ITAT nor establish a classification of actions. They are a record of the stage at which a computational environment for trying the Imesia action was prepared, and exploration began of which actions change the order of crystals and how. They also do not show that magic exists in the real world.

## Calculation conditions

On the baseline setting T1 (a 100 × 100 lattice, 500 particles each of A and B, 10,000 steps), a total of 1,554 calculations were run, combining action conditions with random seeds. The strength of the action was varied in the range $\lambda = 0.5$ to $4$.

| Where the action was applied | Imesia | Runs |
| --- | --- | --- |
| H2 (direction of diffusion) | Relation table R, control | 270 |
| H6 (attachment probability) | Relation table R, control | 390 |
| H6 (attachment probability) | Absolute coordinates T | 540 |
| H8 (detachment probability) | Absolute coordinates T | 354 |

For the relation table R, all conditions gave an Imesia that desires diagonal stripes oriented \; for the absolute coordinates T, some conditions did. The absolute coordinates T also include conditions that desire horizontal stripes or a random arrangement.

## Analysis methods

From the images of the final crystals, the patterns and order were measured mainly by the following quantities.

- **$\Gamma_{\mathrm{raw}}(r)$**: a quantity that looks, for each distance $r$, at how well the species of particles in the crystal follow a given pattern. A high $\Gamma_{\mathrm{raw}}(0)$ means that the species of particles throughout the crystal follow a single phase of that pattern. The influence of the crystal's shape is cancelled out.
- **$\xi_{50}$**: an estimate of the size of regions whose phase is shifted (a conditional estimate).
- Two-dimensional Fourier analysis and unit-cell matching.

These analysis methods were used only after checking, on artificial boards with known answers, the limits of how accurately they can measure. In addition, the analysis tables for the 1,554 runs have been confirmed to be reproducible from the published data, identical down to the byte.

## Observed facts

![Representative crystals for four conditions](crystal_examples.png)

*Figure: Representative examples for four conditions. For each condition, the run whose crystal size is closest to the median was chosen. From left: no action; H2 with relation table R ($\lambda = 4$); H6 with relation table R (suppressing type, $\lambda = 2$); H6 with absolute coordinates T (diagonal stripes oriented \, $\lambda = 4$). Red is A and blue is B in the crystal; particles in solution are omitted. Each panel shows the same 60 × 60 region of the board. Because the four conditions differ in where the action is applied, its strength, and its type, this is not a comparison in which only one factor is changed under otherwise identical conditions. Source: ITAT_crystallize_01 (CC BY 4.0).*

- Without any action, diagonal stripes oriented \ and / coexist, and there are also regions with shifted phase.
- With actions referring to the relation table R (H2, H6), the / orientation nearly disappeared under conditions with strength $\lambda \ge 1$, and the \ orientation became dominant. However, regions oriented \ but with shifted phase often remained, and the fraction of runs in which the phase was aligned across the whole crystal was 3 to 37% in most conditions (70% in one H6 condition).
- With actions referring to the absolute coordinates T (H6), in conditions desiring the \ orientation with a sufficiently strong action ($\lambda \ge 1$ or $\lambda \ge 2$, depending on the type of action), the whole crystal became a single region oriented \ in 97 to 100% of runs.
- With actions on the detachment probability (H8), the shape of the crystal changed greatly and became dendritic, and within it the order of the diagonal stripes nearly disappeared.
- The selection of the orientation and phase of the pattern, and the size of regions and shape of the crystal, changed independently of each other.

## Current interpretation (hypothesis)

> [!NOTE]
> The following is the current interpretation of the observed facts, not a confirmed conclusion.

The form of the information the action refers to (relations between particles, or positions on the board) may influence the level of order that is selected (orientation only, or phase as well). However, the results do not split cleanly into two (even with the relation table R, the phase was aligned in 70% of runs in one condition). Moreover, the actions compared also differ in strength, where they are applied, and the number of actions, so confounding remains.

## Remaining questions

- For actions that select orientation, when and where during growth do regions with shifted phase form?
- Comparing the relation table R and the absolute coordinates T after aligning the strength of the action and other factors.

## Simulation program and data

The source code, run conditions, and analysis data of the crystal growth simulation used in this study are published in the `ITAT-crystallization` folder of this site's GitHub repository. The calculations described on this page are in `ITAT_crystallize_01` within that folder. The code is under the MIT License, and the data, figures, and documents are under CC BY 4.0.

[View on GitHub (ITAT-crystallization)](https://github.com/imesia-tresia/imesia-tresia.github.io/tree/main/ITAT-crystallization)
