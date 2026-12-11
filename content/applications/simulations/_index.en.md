---
title: "Simulations"
weight: 3
---

## Purpose and position

This section explains the results of calculations that built the Imesia action into the [Models]({{< relref "/applications/models" >}}) and were run under the conditions defined in [Experiments]({{< relref "/applications/experiments" >}}).

These calculations neither demonstrate the mechanism of the action in ITAT nor establish a classification of actions. They are a record of the stage at which a computational environment for trying the Imesia action was prepared, and exploration began of which actions change the order of crystals and how. They also do not show that magic exists in the real world.

## Course of the investigation

The calculations and analyses proceeded in the following order. The pages are arranged so that they can be read in this order.

1. **Check that the baseline model can create patterns** ([Pattern Formation]({{< relref "/applications/simulations/pattern-formation" >}})): with the baseline model without any action, we checked that the intended patterns, such as checkerboards, stripes, and diagonal stripes, grow depending on how the interactions are given. We then chose, as the baseline for comparing actions, a setting in which two diagonal stripes of equal energy (oriented \ and oriented /) grow mixed together. This baseline setting is called T1 ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})).
2. **Add actions and see whether the pattern becomes biased** ([Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}})): on T1, actions were added at three action points, the direction of diffusion, the attachment probability, and the detachment probability (H2, H6, and H8 of the numbers H1 to H9 given to the candidate action points in processing order; only these three were calculated), for a total of 1554 calculations. The Imesia referred to by the actions took two forms: the relation table R, which states for each direction "what relation the neighbor should have," and the absolute-coordinate pattern T, which states for each coordinate "where on the board A or B should be." Comparing with control actions that do not depend on the pattern, we looked at how the orientation of the pattern, the phase (the positions of the stripes), and the amount and shape of the crystal change. Abbreviations and symbols are summarized in [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).
3. **Organize and interpret across conditions** ([Summary and Interpretation]({{< relref "/applications/simulations/results" >}})): the observed facts and the current interpretations (hypotheses) are written separately.
4. **Clarify what can and cannot be said** ([Limitations and Future Work]({{< relref "/applications/simulations/limitations" >}})): the limitations of the model, the analysis, and the experimental design, the scope of the claims, and future work are summarized.

In the analysis, we measured separately not only the orientation of the pattern but also whether the phase (the positions of the stripes) is aligned, how large the regions with shifted phase are, and what shape the crystal has. The methods are described in [Analysis Methods]({{< relref "/applications/models/analysis-methods" >}}). These methods were used after checking, on artificial boards with known answers, how accurately they measure.

## Main observations

Detailed numbers and conditions are on each page. Only the main observations are listed here.

- In T1 without an action, diagonal stripes oriented \ and / coexist, and there are also regions with shifted phase.
- With actions referring to the relation table R (the relations of \) (H2, H6), under conditions where the action strength $\lambda$ (0 means no action) was 1 or more, the / orientation almost disappeared and the \ orientation became dominant. However, \ regions with shifted phase often remained, and the fraction of runs in which the phase was aligned over the whole crystal was 3 to 37% under most conditions (70% under one H6 condition).
- When an absolute-coordinate pattern specified down to the phase (diagonal stripes oriented \) acted on attachment, under sufficiently strong conditions ($\lambda \ge 1$ or $\lambda \ge 2$ depending on the form of the action), the whole crystal followed a single \ phase in 97 to 100% of runs.
- When horizontal stripes, which T1 does not create by itself, acted on attachment, the crystal became smaller and the horizontal stripes did not grow. When they acted on detachment, the assignment of particle species followed the horizontal stripes, but the crystal became dendritic and no continuous horizontal stripes were visible.
- Control actions that do not depend on the pattern did not select an orientation.
- How the orientation and phase of the pattern were selected, and the amount and shape of the crystal, changed independently.

## Simulation program and data

The source code, run conditions, and analysis data of the crystal growth simulation used in this study are published in the `ITAT-crystallization` folder of this site's GitHub repository. The calculations described in this section are in `ITAT_crystallize_01` within it. The code is under the MIT License, and the data, figures, and documents are under CC BY 4.0.

[View on GitHub (ITAT-crystallization)](https://github.com/imesia-tresia/imesia-tresia.github.io/tree/main/ITAT-crystallization)
