---
title: "Simulations"
weight: 2
---

## Purpose

We compute the [crystal growth model]({{< relref "/applications/models" >}}) numerically in Python and examine how crystal patterns change in a "world with magic." Rather than moving particles directly to target positions, we act only on how likely physically allowed transitions (diffusion, attachment, detachment) are to be chosen, and see how the final crystal structure changes as a result.

## What this simulation can confirm

This simulation checks whether, inside a model that adopts ITAT, the behavior predicted from the theory appears. It does not demonstrate that magic exists in the real world, nor that ITAT itself is correct.

If the results match the predictions, what can be said is: "under the definitions of ITAT and the concrete choices made for this model (the template, how the degree of correspondence is measured, the functional form of the action factor, and so on), the behavior derived from the theory actually appears." If they do not match, this gives a clue for re-examining either the process of deriving predictions from the theory or some choice made in the model.

## Predictions before calculation

The value of a theory lies in whether it can predict results before calculating. We therefore record here, before running the calculations, the predictions derived from ITAT. As a premise, the degree of correspondence is evaluated with reference to the destination of the Tresia edge (the definition added in [Extensions of the Action]({{< relref "/theory/extensions" >}})).

| | Imesia without a destination (symmetric action) | Imesia with a destination (asymmetric action) |
| --- | --- | --- |
| **Reversible growth** | Equilibrium is only reached faster; the pattern finally settled into does not change | The settled pattern itself shifts toward the template |
| **Irreversible growth** | As long as Imesia boosts particular attachments, the chosen attachments are fixed as they are, leaving traces in the pattern | The pattern is biased toward the envisioned shape. Thermodynamics does not forbid this bias |

From these predictions follows the character that magic obedient to physical laws easily biases outcomes in processes without reverse transitions, where an outcome once decided stays fixed, while in processes that settle into equilibrium, a symmetric action leaves no trace. This is a property of the world, not anticipated at first, derived from the initial constraints through ITAT and thermodynamics.

> [!NOTE]
> When an asymmetric action is applied to reversible growth, whether shifting the equilibrium involves a thermodynamic cost is under consideration (see [Extensions of the Action]({{< relref "/theory/extensions" >}})). This simulation does not presuppose whether there is a cost.

## Quantities evaluated

The generated patterns are evaluated by the following quantities.

- Similarity to the template
- Similarity to the pattern the field naturally grows
- An order parameter representing the symmetry of the pattern
- Correlation of the arrangement of A and B
- Fractal dimension representing the dendritic spread

In addition, when an asymmetric action is applied to reversible growth, we compute the relative entropy between the distribution of the obtained configurations and the distribution without magic. This quantity is for examining numerically the estimate of the lower bound of the cost, which is under consideration (see [Extensions of the Action]({{< relref "/theory/extensions" >}})).

## Phase diagram

Taking the mismatch between Imesia and Tresia (how much the template differs from the pattern the field prefers) on the horizontal axis and the strength of the action $\lambda$ on the vertical axis, we summarize which patterns appear as a phase diagram. In the region of small mismatch, magic is expected to work in the direction of reinforcing the pattern the field naturally grows. In the region of large mismatch, on the other hand, intermediate structures that become neither pattern, or a transition in which the pattern switches abruptly at some $\lambda$, may appear.

## Results

> [!NOTE]
> The simulation results (pattern images, phase diagram) and their comparison with the predictions above are in preparation.
