---
title: "Models"
weight: 1
---

## Position of this model

As the first subject for applying ITAT to a concrete physical system, we chose crystal growth. The pattern of a crystal is determined by the accumulation of countless small transitions: particles diffuse, and attach to or detach from the surface. Each of these is a physically allowed transition, yet the final pattern changes depending on which transitions are chosen. This makes crystal growth a good match for ITAT's definition of magic, which "biases only how likely transitions are to be chosen."

This section describes the model used in the calculations concretely enough that readers can reproduce its behavior in their heads. Each page separates **implementation** (what the code actually does) from **interpretation** (its physical and mathematical meaning). The descriptions of the implementation are kept consistent with the published code (`ITAT-crystallization/ITAT_crystallize_01`), and the relevant file names are given as evidence. The interpretations are our current view of how the model can be read; their correspondence with real materials has not been checked.

## Three layers of the model

The model is easiest to understand when divided into the following three layers.

1. **The baseline crystal growth model (the Tresia side)**: two kinds of particles, A and B, perform random walks on a square lattice, attach stochastically when they touch the crystal, and detach stochastically from the crystal surface. The probabilities of attachment and detachment are determined by the local energy at that site. Depending on how the interactions between particles are given, conditions can be created under which particular patterns, such as checkerboards, stripes, and diagonal stripes, grow easily. This layer, which does not include the Imesia action, corresponds to Tresia in this model.
2. **Trial implementation of the Imesia action**: mechanisms that change only the probabilities or directions of transitions, without touching the interaction energies, are inserted at fixed places (action points) in the baseline model. As the caster's Imesia, two forms were prepared: a **relation table R**, which states the "desired relations between particles" for each direction, and an **absolute-coordinate pattern T**, which states the "desired arrangement on the board" for each coordinate. These were applied at three action points: the direction of diffusion, the attachment probability, and the detachment probability. During development, we listed candidate places within one step where an action could be inserted and numbered them H1 to H9 in processing order. The three used here are **H2** (direction of diffusion), **H6** (attachment probability), and **H8** (detachment probability); only these three were used in the present calculations. The remaining candidates (orders, whether a move is allowed, adsorption, and where a detached particle goes) and the reasons they were set aside are given in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}). The numbers themselves carry no meaning.
3. **Analysis methods**: methods for measuring the pattern and order of the grown crystal numerically. We developed methods that distinguish not only the orientation of a pattern but also whether its phase (the positions of the stripes) is aligned, and how large the regions with shifted phase are.

The calculation conditions are explained in [Experiments]({{< relref "/applications/experiments" >}}), and the results in [Simulations]({{< relref "/applications/simulations" >}}).

## Pages in this section

| Page | Content |
| --- | --- |
| [Lattice and States]({{< relref "/applications/models/lattice-model" >}}) | The lattice, particle states, initial configuration, the order of processing within one step, sequential updating, and boundaries |
| [Random Walk]({{< relref "/applications/models/random-walk" >}}) | The rules of particle movement: which particles move, how, and what happens when they cannot move |
| [Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}}) | The adsorption check, the probabilities of attachment and detachment (Metropolis rule), the procedure for deciding them, and concrete numerical examples |
| [Interactions and Patterns]({{< relref "/applications/models/interactions" >}}) | The local energy, the many-body term, which terms stabilize which patterns, and why the two diagonal stripes have the same energy in the baseline setting T1 shared by all experiments |
| [Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}}) | The rule that builds direction-dependent interactions from a small number of parameters, and its presets |
| [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}) | Action points, the two forms of Imesia (relation table R and absolute-coordinate pattern T), and the equations for the actions on the direction of diffusion, the attachment probability, and the detachment probability (H2, H6, H8) |
| [Analysis Methods]({{< relref "/applications/models/analysis-methods" >}}) | The six indicators for classifying patterns, unit-cell matching, two-dimensional Fourier analysis, the shape-cancelled phase alignment $\Gamma_{\mathrm{raw}}(r)$, the domain-size estimate $\xi_{50}$ and its measurement floor $L_{\min}$; what each captures and what it cannot |

Abbreviations and symbols are also collected in [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).

## Correspondence with the elements of ITAT

The following table separates what ITAT defines from the concrete choices made for this model. The right column is not uniquely determined by the theory; it was chosen for this model.

| Element of ITAT | What ITAT defines | Choice in this model |
| --- | --- | --- |
| Tresia | A structure of states allowed by physical laws and the transition relations among them | A structure consisting of the transitions of diffusion, attachment, and detachment on the lattice |
| Tresia edge $i$ | A relation allowing a transition between states | An individual direction of diffusion, an attachment, or a detachment |
| Intrinsic transition propensity $\kappa_i$ | A physical property attached to a Tresia edge (before modulation) | The attachment and detachment probabilities $p$ determined from the local energy by the Metropolis rule ([Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}})); the four directions of diffusion are equally likely |
| Imesia | The structure of states and relations inside the caster | Relation table R, or absolute-coordinate pattern T |
| Degree of correspondence $R_i$ | Correspondence between Imesia and a Tresia edge | The match $q$: a number from $-1$ to $+1$ expressing how well a particle at a site fits the relation table R or the pattern T |
| Action factor $\Phi_i$ | The functional form is not uniquely determined | $1 + \Phi_i = \exp(\lambda (a + b\,q))$. $\lambda$ is the strength of the action (0 means no action), and $a$ and $b$ are constants set for each type of action (suppressing, scaling, and so on). This corresponds to $1 + \Phi_i = W_i^{\lambda}$ with $W_i = \exp(a + b\,q)$, a different choice from $W_i = 1 + w_i$ in the tuning fork model of [Resonance]({{< relref "/theory/resonance" >}}) |
| Probability of being chosen $P_i$ | Normalized among competing Tresia edges | Only the action on the direction of diffusion (H2) normalizes the weights of the four directions so that they sum to 1. The actions on the attachment probability (H6) and the detachment probability (H8) change the attachment or detachment probability for each trial, and any part outside the range 0 to 1 is clipped |

As the last row shows, the actions on attachment and detachment (H6 and H8) are not a direct implementation of ITAT's equation for $P_i$ (normalization among competing Tresia edges). Each individual trial of attachment or detachment is a binary choice between "happens" and "does not happen," and a factor is multiplied onto its probability $p$. This difference, and how it affects the reading of the results, are explained in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}).

## How the model was developed

The model was developed by first fixing the baseline crystal growth model without the Imesia action, and then inserting the Imesia action. The baseline model was fixed only after confirming that calculations without any action agree with the previous version down to every single particle. The mechanism for inserting actions is also guaranteed by tests to give exactly the same calculation as the baseline model when no action is applied. The history of development is in `docs/history/` of the published code.
