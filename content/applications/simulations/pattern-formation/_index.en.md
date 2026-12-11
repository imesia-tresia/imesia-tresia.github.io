---
title: "Pattern Formation"
weight: 1
---

## Position of this page

Before reading the results of the Imesia action, we check that the baseline model without any action can create the intended patterns depending on how the interactions are given. What is shown here are examples calculated once for each pattern preset. The Imesia action experiments were all run 1554 times on the same baseline setting. This baseline setting is called T1 ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})). The examples here differ from T1 in part of their setting.

The symbols used on this page are as follows.

| Symbol | Meaning |
| --- | --- |
| $kT$ | Temperature. The lower it is, the harder it is for attached particles to leave |
| $C$ | The part of the interaction that selects the arrangement (whether like or unlike species are adjacent) ([Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}})) |
| $K$ | Strength of the many-body term on 2 × 2 groups of four sites. Positive stabilizes the 2 × 2 checkerboard, negative the diagonal stripes ([Interactions and Patterns]({{< relref "/applications/models/interactions" >}})) |
| \, / | Orientations of the double diagonal stripes. With \, the stripes run down to the right; with /, up to the right |

## Final states for each preset

![Final states of the crystal for each preset](patterns.png)

*Figure: final states (after 10000 steps) for each preset of the [Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}}). The top row is $kT = 4$ and the bottom row is $kT = 3$. From left: checkerboard (checker), vertical stripes (vstripe), horizontal stripes (hstripe), double vertical stripes (vstripe2), double horizontal stripes (hstripe2), 2 × 2 checkerboard (checker2), double diagonal stripes oriented \ (dstripe2), oriented / (dstripe2r), and mixed diagonal stripes (mixed). Red is A and blue is B; the sparse pale dots are particles in solution. Each panel shows the central 60% of the board, reduced with nearest-neighbor pixels. Source: ITAT_crystallize_01 (CC BY 4.0).*

The settings of this figure differ from T1 in the following points.

- Every preset uses the default strength of the ionic-like term of the Hückel rule, $C = 7.5$ (T1 uses $C = 5$).
- The "checker2" panel selects the 2 × 2 checkerboard by setting the 2 × 2 many-body term to $K = +3$.
- The "mixed" panel adds the many-body term $K = -3$ to the checker2 preset. This is the same combination as T1, but it differs from T1 in that $C$ is 7.5.
- Only one run with random seed 1 was made. With other seeds, the shapes and detailed numbers change.

Everything else (board size, number of particles, seed crystal, number of steps, and so on) is the same as in T1.

## Classification results

These are the results of the overall classification (the closest pattern by the six indicators, and the distance from its ideal values) and of the local classification (per 8 × 8 window). The number of crystal particles includes the 16 in the seed crystal.

| Pattern | $kT = 4$: overall | Local | Crystal | $kT = 3$: overall | Local | Crystal |
| --- | --- | --- | --- | --- | --- | --- |
| Checkerboard | checker, 0.04 | checker 100% (23 windows) | 723 | checker, 0.06 | checker 100% (17 windows) | 892 |
| Vertical stripes | vstripe, 0.06 | vstripe 100% (24 windows) | 715 | vstripe, 0.05 | vstripe 100% (15 windows) | 915 |
| Horizontal stripes | hstripe, 0.08 | hstripe 95% (22 windows) | 780 | hstripe, 0.06 | hstripe 100% (6 windows) | 934 |
| Double vertical stripes | vstripe2, 0.13 | vstripe2 96% (27 windows) | 776 | vstripe2, 0.11 | vstripe2 80% (5 windows) | 904 |
| Double horizontal stripes | hstripe2, 0.15 | hstripe2 96% (23 windows) | 741 | hstripe2, 0.10 | hstripe2 86% (7 windows) | 926 |
| 2 × 2 checkerboard | checker2, 0.04 | checker2 100% (27 windows) | 779 | checker2, 0.07 | checker2 100% (17 windows) | 868 |
| Diagonal stripes \ | dstripe2, 0.05 | dstripe2 100% (11 windows) | 946 | dstripe2, 0.07 | dstripe2 100% (2 windows) | 980 |
| Diagonal stripes / | dstripe2r, 0.04 | dstripe2r 100% (16 windows) | 912 | dstripe2r, 0.07 | dstripe2r 100% (2 windows) | 968 |
| Mixed diagonal stripes | checker2 (*), 0.11 | / 53%, \ 44%, checker2 3% (32 windows) | 721 | checker2 (*), 0.13 | / 53%, \ 35%, checker2 12% (17 windows) | 868 |

(*) For the mixed diagonal stripes, the indicators of the \ and / regions cancel each other out, so the overall classification is the 2 × 2 checkerboard. Looking at the local classification and the images, it is a mixture of \ and / regions. The few percent of checker2 in the local classification are mainly windows straddling the boundaries between \ and / ([Analysis Methods]({{< relref "/applications/models/analysis-methods" >}})).

The intended pattern grew for every preset. The double stripes have a somewhat larger distance from the ideal values (0.10 to 0.15) than the single stripes, which is thought to be due to surface disorder and boundaries of regions shifted by one row or column.

## Effect of temperature

In this range, the intended patterns grew at both $kT = 3$ and $kT = 4$, and the differences appeared mainly in shape and amount.

| | $kT = 4$ | $kT = 3$ |
| --- | --- | --- |
| Shape | Relatively compact lumps | Branched shapes (dendritic) |
| Amount of crystal | Smaller (720 to 950) | Larger (870 to 980) |
| Windows usable for local classification | Many | Few (sometimes only a handful) |

The lower the temperature, the harder it is for attached particles to leave, and the next particle attaches before the arrangement is rearranged at the surface, so growth proceeds by particles carried by diffusion attaching to the tips and extending branches. Diagonal stripes have a lower energy per particle (stronger bonds) than the other patterns, so they grow well even at the same temperature.

## Baseline results of T1

When T1 (checker2, $C = 5$, $K = -3$, $kT = 3$) was calculated 30 times without an action, crystals with mixed \ and / regions grew, as in the "mixed diagonal stripes" above. The average of the orientation bias $D = \mathrm{dd} - \mathrm{du}$ (the correlation dd with the diagonal neighbor in the \ direction minus the correlation du with the diagonal neighbor in the / direction; $+2$ when the whole crystal is \, $-2$ when it is /) was 0.11, with almost no orientation bias. Regions with shifted phase also remained within regions of the same orientation. $\Gamma_{\mathrm{raw}}(0)$, which measures phase alignment with the effect of crystal shape cancelled (1 when the whole crystal follows a single phase of the pattern; [Analysis Methods]({{< relref "/applications/models/analysis-methods" >}})), averaged 0.21 for \ and 0.16 for /, and the runs in which the whole crystal followed a single phase of one of the patterns (aligned) were 2 of 30 for \ and 0 for /.

This "state in which two orientations and multiple phases are mixed" is the baseline for comparing Imesia actions. The results of the actions are explained in [Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}}).

**Interpretation**

The T1 crystal can be read as follows: while growing outward from the seed crystal, the orientation (\ or /) and the phase were decided by chance at each place, and the resulting regions grew until they met. However, since only the final state was analyzed, when and where the regions formed has not been checked.
