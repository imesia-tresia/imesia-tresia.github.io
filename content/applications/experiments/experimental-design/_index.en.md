---
title: "Experimental Design"
weight: 2
---

## Overall structure

All calculations were run on the baseline setting T1 of [Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}}). What was changed from condition to condition was the type of Imesia action (at which action point, with which Imesia, and in which form) and its strength $\lambda$ (0 means no action). Each condition was calculated 30 times (12 times for some) with different random seeds.

The abbreviations used on this page are as follows. The equations and detailed definitions are in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}), and the full list is in [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).

| Abbreviation | Meaning |
| --- | --- |
| H2, H6, H8 | Places where an action is inserted (action points). H2 is the direction of diffusion, H6 the attachment probability, and H8 the detachment probability. Of the numbers H1 to H9 given to the candidate action points in the processing order of one step, only these three were used in the present calculations (see the list in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})) |
| Relation table R | An Imesia that states for each direction "what relation (same or opposite species) the neighbor should have." Here, the relations of the double diagonal stripes oriented \ were used |
| Absolute-coordinate pattern T | An Imesia that states for each coordinate "where on the board A or B should be" |
| L, D_abs, N | Specific examples of T. L is horizontal stripes two rows wide, D_abs is the double diagonal stripes oriented \ fixed down to the phase (abs stands for absolute, meaning absolute coordinates), and N is a random array (a control) |
| Control | An action that carries no information about the pattern. Used to separate the effect of the content of the Imesia from the effect of adding an action at all |
| Suppressing, scaling, and protecting types | Forms of the action on probabilities. The suppressing type suppresses non-fitting attachments (the probability only decreases), the scaling type increases fitting transitions and decreases non-fitting ones, and the protecting type suppresses the detachment of fitting particles |

| Group | Action point | Imesia | Number of conditions | Runs | Data folder |
| --- | --- | --- | --- | --- | --- |
| H2 | Direction of diffusion | Relation table R (\), controls | 9 | 270 | `data/runs_1554/h2_t1` |
| H6 | Attachment probability | Relation table R (\), controls | 13 | 390 | `data/runs_1554/h6_t1` |
| H6 + T | Attachment probability | Absolute-coordinate pattern T (L, D_abs, N) | 18 | 540 | `data/runs_1554/h6_field_t1` |
| H8 | Detachment probability | Absolute-coordinate pattern T (L, N) | 13 | 354 | `data/runs_1554/h8_t1` |
| Total | | | 53 | 1554 | |

In addition, there are 110 additional calculations that tried the control action A (a uniform bias in a fixed direction) on the direction of diffusion (H2) (described below). The additional calculations are treated separately from the 1554 main calculations.

> [!NOTE]
> The baseline (no action) of H2 and the baseline of H6 are calculations with the same setting and the same random seeds, and their results agree down to every single particle. Therefore, of the 1554 runs, 1524 are mutually distinct calculations. In the table, they are counted separately as the baseline of each group.

The equations and symbols of the actions are in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}). The "development name" in the tables below is the name used in the file names of the published data. The suffix `_k*` of a name gives the value of the strength $\lambda$ (for example, `Cs_k2` means $\lambda = 2$).

## H2: direction of diffusion

| Development name | Action | Strength $\lambda$ | Random seeds |
| --- | --- | --- | --- |
| `baseline` | None | | 1 to 30 |
| `C_k*` | C: drifts toward landing sites that fit the relation table R (\) | 0.5, 1, 2, 4 | 1 to 30 |
| `B_k*` | B: drifts toward landing sites with more crystal (a control independent of the pattern) | 0.5, 1, 2, 4 | 1 to 30 |

A, B, and C are labels given during development to the candidate actions on the direction of diffusion. C is the action that refers to the relation table R, and B is a control independent of the pattern (A is another control, used in the additional calculations described below). Comparing C with B separates the effect of "particles gathering near the crystal" from the effect of "landing at places that fit the relation table."

## H6: attachment probability (relation table R)

| Development name | Action | Form | Strength $\lambda$ | Random seeds |
| --- | --- | --- | --- | --- |
| `baseline` | None | | | 1 to 30 |
| `Cs_k*` | Match with the relation table R (\) | Suppressing | 0.5, 1, 2, 4 | 1 to 30 |
| `Cx_k*` | Match with the relation table R (\) | Scaling | 0.5, 1, 2, 4 | 1 to 30 |
| `Bs_k*` | Number of surrounding crystal sites (a control independent of the pattern) | Suppressing | 0.5, 1, 2, 4 | 1 to 30 |

In the names, C denotes the action that refers to the relation table R and B the control that refers to the number of surrounding crystal sites; the final s denotes the suppressing type (suppress) and x the scaling type (scale). Cs is the main experiment, and Cx is a side experiment to look at the difference in form. Bs is a control to see the effect of simply lowering the attachment probability overall.

## H6 + T: attachment probability (absolute-coordinate pattern)

| Development name | Imesia T | Form | Strength $\lambda$ | Random seeds |
| --- | --- | --- | --- | --- |
| `Lx_k*` | L: horizontal stripes two rows wide | Scaling | 0.5, 1, 2, 4 | 1 to 30 |
| `Ls_k*` | L: horizontal stripes two rows wide | Suppressing | 0.5, 1, 2 | 1 to 30 |
| `D_absx_k*` | D_abs: double diagonal stripes oriented \ (fixed down to the phase) | Scaling | 0.5, 1, 2, 4 | 1 to 30 |
| `D_abss_k*` | D_abs: double diagonal stripes oriented \ (fixed down to the phase) | Suppressing | 0.5, 1, 2 | 1 to 30 |
| `Nx_k*` | N: a fixed random array | Scaling | 0.5, 1, 2, 4 | 1 to 30 |

The final x of a name denotes the scaling type and s the suppressing type. The baseline (no action) is the same calculation as the H6 baseline, so it was not recalculated in this group. L is a pattern that T1 does not create by itself, D_abs is the same pattern as the relation table R with the phase specified as well, and N is a control without periodic order. The same N array was used in all calculations.

## H8: detachment probability (absolute-coordinate pattern)

| Development name | Content | Form | Strength $\lambda$ | Random seeds |
| --- | --- | --- | --- | --- |
| `E0_Lx_k*` | Observation only. Reproduces `Lx_k1` and `Lx_k2` of H6 + T with detachment records added | (H6 scaling type) | 1, 2 | 1 to 12 |
| `L_protect_k*` | L: horizontal stripes two rows wide | Protecting | 0.5, 1, 2 | 1 to 30 |
| `L_scale_k*` | L: horizontal stripes two rows wide | Scaling | 0.5, 1, 2, 4 | 1 to 30 |
| `N_scale_k*` | N: a fixed random array | Scaling | 0.5, 1, 2, 4 | 1 to 30 |

In the names, protect denotes the protecting type and scale the scaling type. E0 is a condition that does not act on detachment and only records "which particles dissolved and how much" with observers (components that keep records without changing the probabilities). The remaining conditions that act on detachment were called E1 during development. In all 24 E0 runs, the number of crystal particles and $D$ agreed with the H6 + T calculations with the same conditions and the same random seeds. This also serves as a check that the observers do not change the calculation.

## Additional calculations: action A (uniform bias) on the direction of diffusion (H2)

| Condition | Content | Strength $\epsilon$ | Random seeds | Data folder |
| --- | --- | --- | --- | --- |
| `baseline` | None | | 1 to 10 | `data/runs_1554/h2_drift` |
| `same` | Both A and B flow to the right | 0.5, 1 | 1 to 10 | `data/runs_1554/h2_drift` |
| `opposite` | A flows to the right, B to the left | 0.5, 1 | 1 to 10 | `data/runs_1554/h2_drift` |
| `same`, `opposite` (weak) | Same as above | 0.005, 0.01, 0.02 | 1 to 10 | `data/runs_1554/h2_drift_weak` |

Action A sets the weights of the directions of diffusion to $\exp(\epsilon\,\mathrm{sign}_s\,\mathbf{d}\cdot\mathbf{u})$. $\epsilon$ is the strength of the bias, $\mathbf{d}$ the direction of the move, $\mathbf{u}$ the direction of the flow (here, to the right), and $\mathrm{sign}_s$ a sign for each species (in opposite, $+1$ for A and $-1$ for B). It is a control to see whether a "flow" carrying no information about the pattern changes the pattern or composition of the crystal. The initial values $\epsilon = 0.5, 1$ were too strong, so weaker values of $\epsilon$ were added ([Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}})).

## What was measured

**Recorded during the calculations** (written to `summary.csv` by each experiment's script)

- The number of crystal particles (including the seed crystal)
- The six indicators for pattern classification (the correlations with the horizontal and vertical neighbors, with the sites two steps away horizontally and vertically, and with the diagonal neighbors in the / and \ directions: h1, v1, h2, v2, du, dd), and the orientation bias of diagonal stripes $D = \mathrm{dd} - \mathrm{du}$ ($+2$ when the whole crystal is \, $-2$ when it is /)
- The fraction of each pattern in the local classification (the crystal divided into 8 × 8 windows, with the pattern classified for each window)
- Records of the action: the fraction of times the action took effect, the size of the change in probability, the number of times the probability was clipped at 1, and so on
- Records of the observers: the expected match of attaching particles with the relation table R or the pattern T (weighted by the probabilities before and after the action); for H8, the number of detachment trials and of actual detachments for fitting and non-fitting particles separately
- Images of the final state

**Computed after the calculations from the images of the final state** (`studies/runs_1554/`)

- The phase alignment of the pattern with the effect of the crystal shape cancelled, $\Gamma_{\mathrm{raw}}(0)$; the strength of the pattern including regions with shifted phase, $\Gamma_{\mathrm{raw}}(5)$; the estimate $\xi_{50}$ of the size of phase-aligned regions; and the estimate $L_{\min}$ of the floor below which it cannot be measured (for each pattern, such as \, /, and horizontal stripes two rows wide)
- The maximum fraction of agreement with the crystal when the smallest repeating unit of the pattern (the unit cell) is tiled over the whole board
- Shape indicators (such as full4, the fraction of particles surrounded by crystal in all four directions)
- Categories that classify each run, such as "the whole crystal follows a single phase of a pattern (aligned)" and "there are regions with shifted phase (domains)"

The analysis methods are described in [Analysis Methods]({{< relref "/applications/models/analysis-methods" >}}). Every calculation was analyzed only in its final state (after 10000 steps). The time evolution along the way was not recorded.

## How to reproduce

The calculations and analyses can be reproduced with the published code.

- The calculations of each group are run with the scripts in `experiments/candidates/` (`h2_t1.py`, `h6_t1.py`, `h6_field_t1.py`, `h8_t1.py`, `h2_drift.py`). The scripts contain T1 and the list of conditions, and the random seeds are fixed, so they give the same results. The number of parallel workers can be set with `--workers`.
- The results of the 1554 calculations are stored as they are in `data/runs_1554/`. The analysis scripts only read this data and do not modify it.
- The analysis from the images can be produced with `studies/runs_1554/analyse_runs.py`, and the per-condition summaries and figures with `studies/runs_1554/plot_runs.py`. We have confirmed that redoing the analysis reproduces the per-run table `runs.csv` and the check table `checks.csv` identically, byte for byte, to the published ones.
