---
title: "Limitations and Future Work"
weight: 4
---

## Limitations of the model

- **It is a lattice model**: particles exist only on the sites of a square lattice, and crystal strain and differences in lattice type are not handled. The interactions were chosen to create patterns and are not matched to the values of real materials ([Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}})).
- **Time does not correspond to real time**: one step is a unit in which "diffusion, attachment, and detachment are each tried once," with no correspondence to real time. The ratio between the speed of diffusion and the speed of reactions at the surface is also fixed ([Random Walk]({{< relref "/applications/models/random-walk" >}})).
- **Detailed balance for the whole system is not shown**: the ratio of the attachment and detachment probabilities at a single site has the form of detailed balance, but because of the asymmetry between the conditions for attachment and detachment and the sequential updating, the whole system does not necessarily approach an equilibrium distribution ([Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}})).
- **It is a closed system and does not handle nucleation**: particles are not replenished, and the crystal grows only from a single seed crystal.
- **The implementation of the action covers only part of ITAT's equations**: the actions on the attachment and detachment probabilities (H6 and H8) are not a direct implementation of ITAT's equation for $P_i$, which normalizes among competing Tresia edges; they multiply the probability of a single trial by a factor and clip any part above 1 ([Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})). The functional form of the action factor, $\exp(\lambda(a + bq))$ ($\lambda$ is the strength of the action, $q$ the match with the Imesia, and $a$ and $b$ constants for each form of the action), is also just one chosen form.
- **The energy balance associated with the action is not handled**: ITAT does not specify the energy balance of the Imesia action ([Extensions of the Action]({{< relref "/theory/extensions" >}})). Accordingly, the action in the model only changes probabilities or weights as a rule given from outside, and the work or energy balance at that time is not calculated. Effects on the caster's side are also not evaluated in this model.

## Limitations of the analysis

- **Only the final state is examined**: only the state after 10000 steps was analyzed, and the time evolution along the way was not recorded. When and where the regions formed, and whether the final state is close to equilibrium, are not known.
- **The indicators were checked on artificial boards, but real crystals are disordered differently**: the properties of $\Gamma_{\mathrm{raw}}$, which measures phase alignment, of $\xi_{50}$, the estimate of region size, and of $L_{\min}$, the estimate of its measurement floor, were checked on artificial boards with known answers, but their behavior on real crystals combining regions with shifted phase, substituted particles, and dendritic shapes has not been fully checked ([Analysis Methods]({{< relref "/applications/models/analysis-methods" >}})).
- **$\xi_{50}$ is a conditional estimate**: the coefficient for converting $\xi_{50}$ to region size varies in the range 0.21 to 0.49 depending on the morphology of the regions. $L_{\min}$ is also not a strict detection limit.
- **aligned does not look at shape**: aligned (the category of runs in which the whole crystal follows a single phase of a pattern) only indicates that the assignment of particles follows a single phase; it does not mean that stripes or layers are visible. As in the conditions referring to the horizontal stripes with the action on detachment (H8), a pattern may not be visible even when aligned. The shape needs to be checked with the fraction of particles surrounded by crystal in all four directions (full4) and with images.
- **The classification thresholds are provisional**: the aligned threshold $\Gamma_{\mathrm{raw}}(0) \ge 0.5$ is a provisional value.

## Limitations of the experimental design

- **Confounding remains**: the actions compared differ simultaneously in action point, form of the action, and strength $\lambda$. Even at the same $\lambda$, how much the action actually changes the probabilities differs from action to action. For example, the reading that "the relation table R aligns the phase less easily and the absolute-coordinate pattern T more easily" has not been checked by a comparison with the strength and crystal size matched.
- **Only one baseline setting, T1**: all calculations are on the baseline setting T1 (temperature $kT = 3$, arrangement-selecting strength $C = 5$, many-body term strength $K = -3$, a 100 × 100 board, 1016 particles). Whether the same results hold when the temperature, interactions, board size, or particle density are changed is not known.
- **30 runs per condition**: the condition averages carry uncertainty from run-to-run variation. In particular, the additional calculations (action A) had 10 runs each, and the averages of $D$ varied greatly.
- **Some cases have not been examined**: no calculations were run for conditions acting on both the attachment and detachment probabilities at the same time, the setting that removes dissolved particles from the system, conditions in which the relation table R acts on detachment, actions on adsorption (H4) and on where detached particles go (H9), or actions on ordering and on whether a move is allowed (H1, H3, H5, H7).
- **The Imesia was made mechanically from patterns**: the relation table R was made from the correlations of the target pattern, and T by placing the pattern directly on the board. Other choices concerning what forms a caster's Imesia could take have not been tried.

## Scope of the claims

This simulation neither demonstrates the mechanism of the action in ITAT nor establishes a classification of actions. It is a record of exploring what happens when the definition of the Imesia action, "biasing only how readily transitions are selected, without rewriting the laws of physics," is applied to one crystal growth model in a computer. It also does not show that magic exists in the real world.

What can be said is within the following scope.

- Under this model and the T1 setting, when the above actions were added at the above strengths, the numbers in [Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}}) were obtained.
- Those numbers can be reproduced from the published code and data.

The interpretations in [Summary and Interpretation]({{< relref "/applications/simulations/results" >}}) are current hypotheses about how these numbers can be read.

## Future work

- Record the time evolution along the way and investigate when and where the regions with shifted phase form.
- Compare the relation table R and the absolute-coordinate pattern T with the size of the probability changes actually produced by the action, and the crystal size, matched.
- Calculate conditions that multiply the same factor onto both the attachment and detachment probabilities, and the setting that removes dissolved particles from the system, and compare them with the present results, which acted only on attachment or only on detachment.
- Try actions that multiply factors depending on the match onto both the attachment and detachment probabilities at the same time, and examine whether a pattern can be selected without stopping the rearrangement through repeated attachment and dissolution.
- Check how far the results remain unchanged in settings other than T1 (temperature, interactions, board size).
- Consider other ways of representing the Imesia.
