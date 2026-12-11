---
title: "Experiments"
weight: 2
---

## Questions asked in these experiments

We added the Imesia action to the crystal growth calculation described in [Models]({{< relref "/applications/models" >}}) and examined whether the pattern of the growing crystal is biased toward the Imesia. Specifically, we asked the following three questions.

1. **Can the action select one of the degenerate candidates?** In the baseline setting T1 shared by all calculations ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})), two patterns with equal energy (the double diagonal stripes oriented \ and those oriented /) appear in roughly equal proportions. Can the Imesia action make one of them be selected without touching the energy?
2. **Can it create a pattern that the Tresia does not create by itself?** When a pattern that is unstable under the physics of T1 (horizontal stripes two rows wide) is set as the Imesia, does the crystal take that pattern?
3. **How do the results differ with the way the action is applied?** How do the results change depending on whether the same Imesia acts on the direction of diffusion, the attachment probability, or the detachment probability? And, compared with control actions that do not depend on the pattern (drawing particles toward places with more crystal, making them flow in a fixed direction, or specifying a random arrangement), can we say that the results change with the content of the Imesia?

During development, the candidate places within one step of the baseline model where an action can be inserted (action points) were numbered H1 to H9 in processing order. In the present calculations, only three of them were used: **H2** (direction of diffusion), **H6** (attachment probability), and **H8** (detachment probability). No calculations were run with the remaining candidates (the order of diffusion, attachment, and detachment; whether a move is allowed; adsorption; and where a detached particle goes) (see the list in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})). The Imesia was given in two forms: the **relation table R**, which states for each direction "what relation the neighbor should have," and the **absolute-coordinate pattern T**, which states for each coordinate "where on the board A or B should be" ([Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}})). Abbreviations and symbols are summarized in [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).

## Scope of the operations in the present calculations

The present calculations involved only the following operations.

- The calculations used the setting in which dissolved particles return to solution and can attach again. A setting that removes dissolved particles from the system is also available, but it was not calculated.
- The action on the attachment probability (H6) multiplied a factor only onto the attachment probability, and the action on the detachment probability (H8) only onto the detachment probability. There is no condition that acts on both the attachment and detachment probabilities at the same time.
- The action on the direction of diffusion (H2) changes only the weights of the directions in which particles move and does not touch the attachment or detachment probabilities.
- Every calculation was stopped at 10000 steps, and its final state was analyzed. Whether the system had reached equilibrium was not checked.

Calculations with other operations (acting on both attachment and detachment, removing dissolved particles, and so on) are left for future work ([Limitations and Future Work]({{< relref "/applications/simulations/limitations" >}})).

## Pages in this section

| Page | Content |
| --- | --- |
| [Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}}) | The baseline setting T1 shared by all calculations, and why it was chosen |
| [Experimental Design]({{< relref "/applications/experiments/experimental-design" >}}) | The list of conditions (action, Imesia, strength, random seeds), what was measured, and how to reproduce the results |

The results of the calculations are explained in [Simulations]({{< relref "/applications/simulations" >}}).
