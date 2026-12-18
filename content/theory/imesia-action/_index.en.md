---
title: "Imesia Action"
weight: 6
---

## What is the Imesia action?

The **Imesia action** (象造作用) is the action that ITAT describes. As defined in [Correspondence between Imesia and Tresia]({{< relref "/theory/correspondence" >}}), it is **an action that, among the Tresia paths already existing in Tresia, biases those corresponding to the caster's Imesia**. This page defines how the degree of correspondence changes how likely transitions are to be chosen (modulation of probability).

## Modulation of probability

Let $\kappa_i$ be the ease of transition (transition rate constant) that Tresia edge $i$ intrinsically has by physical laws. $\kappa_i$ is a property attached to the Tresia edge, determined by ordinary physical laws such as the activation barrier and temperature (see [Tresia]({{< relref "/theory/tresia" >}})). On the other hand, let the correction derived from the degree of correspondence $R_{\mathrm{e}}^{i}$ with Imesia be the **action factor** $\Phi_i$, and define the effective ease of transition under the Imesia action as

$$\kappa_{\mathrm{eff},i} = \kappa_i(1 + \Phi_i)$$

When a transition goes from a state to one of several Tresia edges, the probability that Tresia edge $i$ is chosen is

$$P_i = \frac{\kappa_{\mathrm{eff},i}}{\sum_k \kappa_{\mathrm{eff},k}}$$

In this form, the intrinsic transition propensity $\kappa_i$ determined by physical laws is left untouched, and only the correction from the correspondence with Imesia is layered on top. This expresses in an equation the definition of magic: "it does not rewrite physical laws, but only biases how likely transitions are to be chosen." The pre-modulation $\kappa_i$ and the post-modulation $\kappa_{\mathrm{eff},i}$ and $P_i$ are always treated as distinct.

A note on the position of resonance: $\kappa_i$ is a quantity that comes from an existing physical model, while $\Phi_i$ is an evaluation obtained from the correspondence between Imesia and Tresia. [Resonance]({{< relref "/theory/resonance" >}}) is placed not as something that directly manipulates existing physical quantities, but as a principle specific to this world that acts on the mechanism deciding how likely transitions are. The multiplicative correction is one model adopted to express that principle in an equation, and it is not identical to the principle of resonance itself.

In other words, the Imesia action is described by the following hierarchy.

$$R_{\mathrm{e}}^{i} \rightarrow \Phi_i \rightarrow \text{phenomenon-specific physical quantity}$$

## Functional form of the action factor

The functional form of $\Phi_i$ is not uniquely determined. Here, starting from the weight $W_i = 1 + w_i$ obtained in the tuning fork model of [Resonance]({{< relref "/theory/resonance" >}}), and introducing a parameter $\lambda$ representing the strength of the action, we set

$$1 + \Phi_i = W_i^{\lambda}$$

$\lambda = 0$ corresponds to casting no magic ($\Phi_i = 0$), $\lambda = 1$ to the tuning fork model itself (a weight of at most 2 times for a perfectly matching Tresia edge), and larger $\lambda$ represents a caster with a stronger action.

Here, both giving the correction in multiplicative form and the functional form $W_i^{\lambda}$ are assumptions. Also, when $w_i = -1$, $W_i = 0$, which completely stops a physically allowed transition. Whether this is compatible with being "obedient to physical laws" is open to debate.

## Scope of the basic action

The above is the basic action of ITAT. What has been defined so far is only the action from Imesia to Tresia: evaluating the Tresia edges on the Tresia side with reference to Imesia, and changing how likely they are to be chosen. Once this basic action is defined, the theory itself requires a question that cannot be answered by the definitions alone: when the action takes place on the Tresia side, does anything come back to the Imesia side? Toward this question, [Formulating the Reverse Direction]({{< relref "/theory/reverse" >}}) expresses the correspondence mathematically from the Tresia side.
