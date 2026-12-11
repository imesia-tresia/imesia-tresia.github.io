---
title: "Models"
weight: 1
---

## Position of this model

As the first subject for applying ITAT to a concrete physical system, we chose crystal growth. The pattern of a crystal is determined by the accumulation of countless small transitions: particles diffuse, and attach to or detach from the surface. Each of these is a physically allowed transition, yet the final pattern changes depending on which transitions are chosen. This makes crystal growth a good match for ITAT's definition of magic, which "biases only how likely transitions are to be chosen."

The model was developed in the following two stages.

1. **Building the baseline crystal growth model**: build a crystal growth model without the Imesia action, and prepare conditions under which particular crystal patterns form easily. This corresponds to Tresia in this model.
2. **Trial implementation of the Imesia action**: without changing the interaction energies, add mechanisms that change only the probabilities or directions of transitions, and try where and how the action can be applied.

The results of the calculations are explained in [Simulations]({{< relref "/applications/simulations" >}}).

## Baseline crystal growth model

### Lattice and transitions

Two kinds of particles, A and B, diffuse on a 100 × 100 square lattice. A particle touching the crystal above, below, left, or right becomes a candidate for attachment and attaches stochastically. Particles on the surface of the crystal detach stochastically. Within one step, diffusion, adsorption, attachment, and detachment are processed in this order.

The probabilities of attachment and detachment are determined from the local energy $E$ at that site by the Metropolis rule.

$$P_{\mathrm{attach}} = \nu_{\mathrm{attach}} \min\left(1,\ e^{-(E - \Delta\mu_s)/kT}\right), \qquad P_{\mathrm{detach}} = \nu_{\mathrm{detach}} \min\left(1,\ e^{-(\Delta\mu_s - E)/kT}\right)$$

$\Delta\mu_s$ is the chemical potential difference between solution and crystal for particle species $s$, $kT$ is the temperature, and $\nu$ is a factor for the trial frequency.

### Interactions and patterns

The interactions between particles are given by a "pseudo-extended Hückel rule," which builds direction-dependent interactions from a small number of parameters. A many-body term (four-body term) acting on 2 × 2 groups of sites can be added to this. By changing the combination of interactions, conditions can be created under which particular patterns, such as checkerboards, stripes, and diagonal stripes, grow easily.

### Baseline setting T1

The following setting (T1) is used as the baseline for the calculations.

- An interaction aiming at a 2 × 2 checkerboard (checker2), with a four-body term $K = -3$ added.
- Temperature $kT = 3$.

In this setting, the two diagonal stripes, oriented \ and /, have the same energy, so neither is preferred. Without any action, regions of both orientations coexist in the crystal. This makes it easy to observe whether the Imesia action causes one of the orientations to be chosen.

### Limitations of the model

- Whether detailed balance holds for the system as a whole has not been checked (because of sequential updating, the asymmetry between the conditions for attachment and detachment, and so on).
- Diffusion is a pure random walk, and free particles do not interact with each other.
- The boundaries are not periodic. There is only one seed crystal, and the formation of new nuclei is not treated.
- Steps have no correspondence to real time.

## Trial implementation of the Imesia action

### Rule of the implementation

The Imesia action does not change the interaction energies; it changes only the probabilities or directions of transitions. Tests confirm that without any action, the calculation is exactly the same as the baseline model.

### Two forms of Imesia

As the caster's Imesia, the following two forms were tried.

- **Relation table R**: the "desired relations" between particles, that is, whether the neighbor in a given direction should be of the same or the opposite species. This information does not depend on position and specifies the orientation of the pattern.
- **Absolute coordinates T**: "what should be where" on the board. This information is attached to space itself and specifies not only the orientation of the pattern but also its phase (the positions of the stripes).

For comparison, actions that do not depend on the pattern or the particle species (controls) were also prepared.

### Where the action is applied

| Label | Where the action is applied | Content |
| --- | --- | --- |
| H2 | Direction of diffusion | Changes how likely each of the four directions of movement is to be chosen, according to the match at the destination |
| H6 | Attachment probability | Changes the probability of attachment according to the match of the attaching particle at that site |
| H8 | Detachment probability | Changes the probability of detachment according to the match of a crystal particle at its current site |

The labels are the names used during development. H2, H6, and H8 differ in where and how the Imesia action was tentatively built in; they are not a classification of kinds of action.

### How the probabilities are changed

How well a particle matches Imesia when placed at a site is expressed by the match $q$ (from $-1$ to $1$, or from $0$ to $1$). In H6 and H8, the baseline probability $p$ is multiplied by the following factor.

$$p' = p \cdot \exp\left(\lambda (a + b\,q)\right)$$

$\lambda$ is the strength of the action, and $(a, b)$ are constants determined by the type of action (a type that suppresses non-matching transitions, a type that increases matching transitions and decreases non-matching ones, and so on). In H2, the weights of the four directions are set to $\exp(\lambda q)$, and the direction is chosen after normalizing over the four directions.

> [!NOTE]
> In the published code, the strength of the action $\lambda$ is written as a variable named `kappa`. It is different from $\kappa_i$, which denotes the intrinsic transition rate constant of a Tresia edge in [Theory]({{< relref "/theory" >}}).

## Correspondence with the elements of ITAT

The following table separates what ITAT defines from the concrete choices made for this model. The right column is not uniquely determined by the theory; it was chosen for this model.

| Element of ITAT | What ITAT defines | Choice in this model |
| --- | --- | --- |
| Tresia | A structure of states allowed by physical laws and the transition relations among them | A structure consisting of the transitions of diffusion, attachment, and detachment on the lattice |
| Tresia edge $i$ | A relation allowing a transition between states | An individual direction of diffusion, an attachment, or a detachment |
| Intrinsic transition propensity $\kappa_i$ | A physical property attached to a Tresia edge (before modulation) | The attachment and detachment probabilities $p$ determined by the Metropolis rule; the four directions of diffusion are equally likely |
| Imesia | The structure of states and relations inside the caster | Relation table R, or absolute coordinates T |
| Degree of correspondence $R_i$ | Correspondence between Imesia and a Tresia edge | The match $q$ |
| Action factor $\Phi_i$ | The functional form is not uniquely determined | $1 + \Phi_i = \exp(\lambda (a + b\,q))$. This corresponds to $1 + \Phi_i = W_i^{\lambda}$ with $W_i = \exp(a + b\,q)$, a different choice from $W_i = 1 + w_i$ in the tuning fork model of [Resonance]({{< relref "/theory/resonance" >}}) |
| Probability of being chosen $P_i$ | Normalized among competing Tresia edges | Only H2 normalizes over the four directions. H6 and H8 change the attachment and detachment probabilities one at a time, and any part outside 0 to 1 is clipped |
