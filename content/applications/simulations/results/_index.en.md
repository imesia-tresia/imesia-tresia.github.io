---
title: "Summary and Interpretation"
weight: 3
---

## What can be said across conditions

From the numbers in [Results of the Imesia Action]({{< relref "/applications/simulations/itat-action" >}}), the following can be said across conditions. All are observations from 30 calculations each on the baseline setting T1. H2, H6, and H8 are the numbers of the places where the action was inserted (the direction of diffusion, the attachment probability, and the detachment probability). Of the candidate action points H1 to H9, only these three were calculated (see the list in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})). Abbreviations and symbols are summarized in [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).

1. **The action made one of the degenerate orientations be selected without touching the energy**: an action whose Imesia was the \ pattern made \ be selected over / whether applied to the direction of diffusion (H2) or to the attachment probability (H6) (the orientation bias $D = \mathrm{dd} - \mathrm{du}$ was almost 2; $+2$ when the whole crystal is \, 0 with no bias). Control actions that do not depend on the pattern (attraction to the crystal, suppression according to the number of surrounding crystal sites, a random array) did not select an orientation.
2. **The selection of orientation and the selection of phase occurred separately**: with actions using the relation table R (which specifies only the orientation), even when the orientation was almost completely selected, regions with shifted phase remained, and the runs in which the whole crystal followed a single phase were 3 to 37% under most conditions (70% only for the suppressing-type H6, which suppresses the attachment probability more for non-fitting particles, at strength $\lambda = 2$). With the absolute-coordinate pattern fixing the diagonal stripes oriented \ to the board down to the phase (D_abs), 97 to 100% of runs followed a single phase at sufficient strength.
3. **A pattern that T1 does not create by itself did not grow under the action on attachment, and under the action on detachment only the assignment of particles was transferred**: when a pattern fixing horizontal stripes two rows wide to the board (L) acted on the attachment probability, the crystal became smaller and the horizontal stripes did not grow. When it acted on the detachment probability, the assignment of particle species followed the horizontal stripes, but the crystal was dendritic and did not form continuous horizontal layers.
4. **The selection of the pattern and the amount and shape of the crystal changed independently**: the suppressing type on attachment made the crystal smaller, the action on detachment increased the crystal and made it branched, and the action on the direction of diffusion increased the crystal slightly. Even among actions that select the same pattern, the effects on the amount and shape of the crystal differed with the action point and the form.
5. **Increasing the strength of the action does not always improve the result**: with the action that aligns the direction of diffusion with the relation table R (C of H2), increasing $\lambda$ beyond 1 did not increase phase alignment. With the suppressing type of H6, the crystal hardly grew at $\lambda = 4$.

## Current interpretations (hypotheses)

> [!NOTE]
> The following are current interpretations of the observed facts, not confirmed conclusions. The actions compared differ simultaneously in action point, form, and strength, so confounding remains.

**The form of the information referred to may determine the level of order that is selected**

The relation table R is position-independent information that states only "what relation the neighbor should have." Therefore, what R can select is at most the orientation of the pattern, and which phase's regions grow is left to chance at each place. \ regions that grew separately at several places all fit R well even if their phases are shifted relative to one another, so regions with shifted phase remain. On the other hand, the absolute-coordinate pattern T specifies the phase as well, so shifted regions do not fit T and grow less easily. This reading agrees with result 2. However, under one condition with the relation table R (the suppressing type of H6 at $\lambda = 2$), the phase was also aligned in 70% of runs, so the results do not split cleanly into two. Under this condition the crystal was small (457 particles on average), and it is possible that a small crystal, which can be covered by a single region, played a role.

**When an action stops the rearrangement of the Tresia, the shape may break down**

Under the conditions in which the action on detachment transferred the horizontal-stripe assignment, fitting particles almost stopped dissolving. A crystal becomes compact through the process of searching for stable arrangements by repeatedly attaching and dissolving (rearrangement). When this process stops, growth by particles carried by diffusion attaching to the tips becomes dominant, which is thought to produce a branched shape. This can be read as: even if the Imesia determines "what is made," without rearrangement on the Tresia side, "how it grows" does not become orderly.

**The difference between acting on attachment and acting on detachment**

In T1, the attachment probability of particles fitting the pattern is already 1, and the pattern is selected mainly through detachment ([Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}})). That horizontal stripes are unstable under the physics of T1 and dissolve easily even after attaching was confirmed with the condition that does not act on detachment and only records data (E0). Therefore, it can be read that even when attachment was biased, the attached horizontal-stripe particles dissolved back and the crystal did not grow. When detachment was biased, fitting particles remained, so the assignment was transferred, but as described above, the shape broke down.

## Remaining questions

- With actions that select the orientation, when and where during growth do the regions with shifted phase form? Records of the time evolution along the way are needed.
- If the relation table R and the absolute-coordinate pattern T are compared with the action strength (how much the probabilities actually changed) and the crystal size matched, does the difference in result 2 remain?
- When the same factor depending on the same match $q$ is multiplied onto both the attachment and detachment probabilities (the ratio of the attachment and detachment probabilities at a site does not change), how do the crystal pattern and the growth rate change?
- When factors depending on the match $q$ are multiplied onto both the attachment probability and the detachment probability at the same time (for example, applying the horizontal stripes two rows wide L to both the action on the attachment probability (H6) and the action on the detachment probability (H8) at the same time), does a compact horizontally striped crystal grow without stopping the rearrangement through repeated attachment and dissolution?
- How do the results change with the setting that removes dissolved particles from the system?
- When the calculation runs longer than 10000 steps, does the final state change further?
