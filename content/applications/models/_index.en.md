---
title: "Models"
weight: 1
---

## Crystal growth model

As the first subject into which ITAT is built, we choose crystal growth. The pattern of a crystal is determined by the accumulation of countless small transitions: particles diffuse and attach somewhere on the surface. Each attachment is a physically allowed transition, yet the final pattern changes greatly depending on which transitions are chosen. This makes it a subject extremely well suited to ITAT's definition of magic, which biases only how likely transitions are to be chosen.

As the model, we consider a stochastic model of diffusion and attachment, in which two kinds of particles, A and B, diffuse on a lattice and attach when they touch a growing crystal (cluster).

## Correspondence with the elements of the theory

The following table separates what ITAT defines from the concrete choices made for this model. The right column is not uniquely determined by the theory; it was chosen for this model.

| Element of ITAT | What ITAT defines | Choice in this model |
| --- | --- | --- |
| Tresia | A structure of states allowed by physical laws and the transition relations among them | The sites where particles can attach, and the relations of attachment and detachment as transitions |
| Tresia edge $i$ | A relation allowing a transition between states | Attachment to an individual candidate site |
| Intrinsic transition propensity $\kappa_i$ | A physical property attached to a Tresia edge (before modulation) | Attachment probability, including directional differences (anisotropy) and how easily A and B sit next to each other |
| Imesia | The structure of states and relations inside the caster | A fixed template representing the pattern the caster envisions |
| Degree of correspondence $R_i$ | Correspondence between Imesia and a Tresia edge (refers to the edge's destination) | Overlap between the local configuration after attachment and the template |
| Modulation of probability | $\kappa_{\mathrm{eff},i} = \kappa_i(1 + \Phi_i)$, $P_i = \kappa_{\mathrm{eff},i} / \sum_k \kappa_{\mathrm{eff},k}$ | The theory's form is used as is |
| Action factor $\Phi_i$ | The functional form is not uniquely determined | For example, $1 + \Phi_i = W_i^{\lambda}$, varying the strength of the action with $\lambda$ |

The intrinsic transition propensity of the Tresia edges (attachment probability) is given directional differences (anisotropy) and a tendency for A and B to sit next to each other. This prepares a "field" in which certain patterns (for example, six-fold symmetric dendrites, or arrays in which A and B alternate) grow easily. On the Imesia side, several kinds of templates are prepared, ranging from ones close to the pattern the field naturally grows to ones completely different from it.

The action is applied according to the form of probability modulation defined in [Imesia Action]({{< relref "/theory/imesia-action" >}}).

## Growth conditions and kinds of Imesia

To check the distinction in the direction of the action shown in [Extensions of the Action]({{< relref "/theory/extensions" >}}), we combine the following two.

- **Mode of growth**: **reversible growth**, in which attached particles detach with a certain probability, and **irreversible growth**, in which they do not detach.
- **Character of Imesia**: a **symmetric action**, which applies the same weight to attachment and detachment, and an **asymmetric action**, which boosts transitions approaching the template and suppresses transitions moving away from it. In the asymmetric action, the ratio of the weights of attachment and its reverse, detachment, is given as $g(s')/g(s)$, where $s$ and $s'$ are the configurations before and after the transition, and $g$ is a function determined from the overlap with the template.

Note that in this model, the caster's Imesia is given as a fixed template, and the reaction on the caster is not treated.
