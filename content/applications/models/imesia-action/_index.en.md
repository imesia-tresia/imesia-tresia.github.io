---
title: "Implementation of the Imesia Action"
weight: 6
---

## Rules of the implementation

**Implementation** (`simulation/actions.py`, `simulation/candidates/`)

The Imesia action was implemented as components inserted from outside at fixed places (action points) in the baseline crystal growth model. Every action obeys the following rules.

- It does not touch the physical quantities of the baseline model, such as the interaction energies, temperature, or chemical potential difference. It changes only the probabilities or weights passed to the action point.
- Actions use random number streams separate from the baseline model. A stream is created for each action point from the calculation's random seed in a fixed way (the spawn key of `numpy`'s `SeedSequence`). Therefore, adding an action does not change how the baseline model uses its random numbers.
- A calculation with the action strength set to 0 agrees with a calculation without any action down to every single particle. This is confirmed by tests.
- Observation components (observers) placed at an action point do not change the probabilities; they only keep records. That adding observers does not change the calculation was also confirmed within the experiments (condition E0, which only recorded data in the experiment on the action on detachment; see [Experimental Design]({{< relref "/applications/experiments/experimental-design" >}})).

## Action points

Before inserting the Imesia action, we identified the places within one step of the baseline model that govern how transitions occur, and numbered them H1 to H9 in processing order. Five of them were implemented as action points, and only **three of them, H2, H6, and H8,** were actually used in the present calculations.

| No. | Place | Behavior in the baseline model | What an action could target | Status |
| --- | --- | --- | --- | --- |
| H1 | Order of diffusion | Shuffles the order in which non-crystal particles are processed | Moving particular particles first, or removing them from the candidates | Set aside (not implemented) |
| H2 | Direction of diffusion | Chooses one of the four directions with equal probability | Weights of the four directions | Implemented and **used in the calculations** |
| H3 | Whether a move is allowed | Always moves if the destination is empty (no probabilistic decision) | Stopping a move with some probability | Set aside (not implemented) |
| H4 | Adsorption | Always becomes ADSORBED when touching the crystal above, below, left, or right (no probabilistic decision) | Probability of becoming ADSORBED | Implemented but not used (action point `adsorption`) |
| H5 | Order of attachment trials | Shuffles the order in which ADSORBED particles are processed | Trying particular particles first, or removing them from the candidates | Set aside (not implemented) |
| H6 | Attachment probability | Computes a probability from the local energy and decides | The probability | Implemented and **used in the calculations** |
| H7 | Order of detachment trials | Shuffles the order in which surface crystal particles are processed | Trying particular particles first, or removing them from the candidates | Set aside (not implemented) |
| H8 | Detachment probability | Computes a probability from the local energy and decides | The probability | Implemented and **used in the calculations** |
| H9 | Where a detached particle goes | Stays at the same site; ADSORBED if touching the crystal, otherwise FREE | Whether it becomes ADSORBED or FREE | Implemented but not used (action point `detach.destination`; used only for observer records) |

In the code, the five implemented action points are named `diffusion.direction` (H2), `adsorption` (H4), `attach.probability` (H6), `detach.probability` (H8), and `detach.destination` (H9).

The reasons for setting the others aside are as follows. Reordering (H1, H5, H7) is interesting as a research subject, but we judged that it need not be prioritized at the first stage. H3 and H4 are places where the baseline model has no probabilistic decision, so acting on them would itself extend the rules of the baseline model. For H4 and H9, only the insertion points were prepared, and no calculations with an action were run.

The actions on probabilities (H6, H8) are applied in the decision procedure of [Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}}), after the Metropolis probability is computed and before it is compared with a random number. The probability after the action is clipped to $[0, 1]$.

## Two forms of Imesia

The caster's Imesia (the content of "I want it to be like this") was represented in the computer in two forms. Both return the **match** $q$ obtained when a particle of species $s$ ($+1$ for A, $-1$ for B) is placed at a site (or for the particle at a site). $q$ corresponds to the degree of correspondence $R_i$ in ITAT.

### Relation table R

**Implementation** (`simulation/candidates/relation.py`)

The relation table $R$ states, as a value for each direction $\mathbf{e}$, "what relation the neighbor in direction $\mathbf{e}$ should have." A positive value means it should be of the same species, a negative value that it should be of the opposite species, and 0 that nothing is desired. The match for placing a particle of species $s$ at site $x$ is computed by the following formula.

$$
q_R(x, s) = \frac{s \sum_{\mathbf{e}} R(\mathbf{e})\, c(x + \mathbf{e})}{\sum_{\mathbf{e}} |R(\mathbf{e})|}
$$

$c$ is the species of the crystal particle (A $= +1$, B $= -1$, none $= 0$). $q_R$ takes values from $-1$ to $+1$, and is 0 if there is no crystal in the directions where a relation is specified. The site itself is not included.

The relation table is generated automatically from the target pattern. For each of the eight surrounding directions $\mathbf{e}$, the average product of the species at two sites separated by $\mathbf{e}$ in the target pattern (the correlation $\Gamma(\mathbf{e})$) is computed, and $R(\mathbf{e}) = \Gamma(\mathbf{e})$ is set. The relation table for the double diagonal stripes oriented \ (dstripe2) used in the present experiments is as follows.

| Direction $(dx, dy)$ | $R$ | Meaning |
| --- | --- | --- |
| $(-1, 1)$, $(1, -1)$ (along \) | $+1$ | Should be the same species |
| $(1, 1)$, $(-1, -1)$ (along /) | $-1$ | Should be the opposite species |
| Up, down, left, right | 0 | Nothing desired |

The correlation is 0 for up, down, left, and right because in the double diagonal stripes, half of those neighbors are of the same species and half of the opposite species. This relation table distinguishes the \ and / orientations, but it does not specify the positions of the stripes (the phase).

### Absolute-coordinate pattern T

**Implementation** (`simulation/candidates/field.py`)

The absolute-coordinate pattern $T(x, y)$ states, fixed to the coordinates of the board, an arrangement such as "here there should be A ($+1$), and there B ($-1$)." The match is $q_T = s\, T(x, y)$, which takes the values $\pm 1$. Unlike the relation table, it specifies not only the orientation of the pattern but also its phase, and it does not depend on whether there is crystal nearby.

| Name | Content | Role |
| --- | --- | --- |
| D_abs | dstripe2 (double diagonal stripes oriented \) fixed to the board's coordinates | The same pattern as the relation table, but with the phase specified |
| L | hstripe2 (horizontal stripes two rows wide) | A pattern that T1 does not form by itself |
| N | A fixed random array with half $+1$ and half $-1$ (random seed 20261126) | A control without periodic order |

> [!NOTE]
> Both R and T are information describing "desired relations" or a "desired arrangement"; they are not energies of the real side (Tresia). They are set independently of the energy table.

## H2: direction of diffusion

**Implementation** (`simulation/candidates/direction.py`)

H2 changes the weights of the directions a particle chooses during diffusion. For each of the four destinations $d$, a value $q_d$ is computed, the weight is set to $w_d = \exp(\lambda q_d)$ ($\lambda$ is the strength of the action; 0 means no action), and a direction is chosen with probability proportional to its weight.

| Action | $q_d$ | Meaning |
| --- | --- | --- |
| C (guidance by the relation table) | $q_R$ at the destination (relation table from dstripe2) | Drifts toward landing sites that fit the relation table |
| B (attraction to the crystal) | Number of crystal sites among the eight around the destination / 8 | Drifts toward places with more crystal. A control independent of pattern and species |
| A (uniform bias) | Weight $\exp(\epsilon\, \mathrm{sign}_s\, \mathbf{d}\cdot\mathbf{u})$ | Flows in a fixed direction $\mathbf{u}$. $\epsilon$ is the strength of the bias, $\mathbf{d}$ the direction of the move, and $\mathrm{sign}_s$ a sign for each species ($+1$ or $-1$; A and B can be made to flow in opposite directions) |

A, B, and C are labels given during development to the candidate actions on the direction of diffusion.

The detailed rules are as follows.

- A direction whose destination is blocked (outside the board, a particle, or crystal) gets $q_d = 0$ (weight 1). This keeps the probability of being unable to move unchanged from the baseline model.
- When all four weights are equal (for example, when there is no crystal nearby), the direction drawn with the baseline random number is used as is, and the action's random numbers are not used. For that particle, the movement is exactly the same as in the baseline model.
- Only H2 normalizes the four weights so that they sum to 1. This is exactly the form of ITAT's $P_i = \kappa_{\mathrm{eff},i} / \sum_k \kappa_{\mathrm{eff},k}$.

Even with the same $\lambda$, B and C differ in the range and distribution of $q_d$, so their action strengths are not the same. To compare them, the records of how often the action took effect and of the bias in arrivals are used.

## H6: attachment probability

**Implementation** (`simulation/candidates/attach.py`, `field.py`)

H6 multiplies the attachment probability $p$ by a factor that depends on the match $q$ of the particle trying to attach, at the site where it is trying to attach.

In the names, C denotes an action referring to the relation table R and B a control independent of the pattern; the final s denotes the suppressing type (suppress) and x the scaling type (scale). The types are defined in "Form of the actions on probabilities" below.

| Action | $q$ | Type |
| --- | --- | --- |
| Cs | $q_R$ (dstripe2) | Suppressing |
| Cx | $q_R$ (dstripe2) | Scaling |
| Bs | Number of crystal sites among the eight around / 8 | Suppressing. A control independent of the pattern |
| L, D_abs, N | $q_T$ | Scaling and suppressing (N: scaling only) |

## H8: detachment probability

**Implementation** (`simulation/candidates/detach.py`)

H8 multiplies the detachment probability by a factor that depends on the match $q$ of the crystal particle trying to detach, at its current site. In the present experiments, the absolute-coordinate patterns L and N were used (a component using the relation table also exists, but it was not used in the experiments).

## Form of the actions on probabilities

The factors of H6 and H8 can all be written in a single form.

$$
p' = p \cdot \exp\bigl(\lambda (a + b\, q)\bigr)
$$

| Action point | Type | $(a, b)$ | Factor | Properties |
| --- | --- | --- | --- | --- |
| H6 attachment | Suppressing (suppress) | $(-1, 1)$ | $e^{\lambda(q-1)}$ | $p' \le p$. Suppresses non-fitting attachments more. $q = 0$ is also suppressed by a factor of $e^{-\lambda}$ |
| H6 attachment | Scaling (scale) | $(0, 1)$ | $e^{\lambda q}$ | Increases fitting attachments and decreases non-fitting ones. Any part above 1 is clipped |
| H8 detachment | Protecting (protect) | $(-1, -1)$ | $e^{-\lambda(1+q)}$ | $p' \le p$. The better a particle fits, the harder it is to dissolve. $q = -1$ stays at the baseline |
| H8 detachment | Scaling (scale) | $(0, -1)$ | $e^{-\lambda q}$ | Fitting particles become harder to dissolve and non-fitting ones easier. Any part above 1 is clipped |

In terms of ITAT's equations, $1 + \Phi_i = \exp(\lambda (a + b q))$. This corresponds to setting $W_i = \exp(a + b q)$ in $1 + \Phi_i = W_i^{\lambda}$ (see [Imesia Action]({{< relref "/theory/imesia-action" >}})).

In T1, the attachment probability of a particle that fits the pattern is already 1 ([Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}})). Therefore, the increase that the scaling type of attachment gives to fitting attachments is almost entirely clipped at 1 and has little effect. What the scaling-type H6 actually changes is mainly the reduction of non-fitting attachments.

> [!NOTE]
> On this site, the strength of the action is written $\lambda$. In the published code, the same quantity is named `kappa` ($\kappa$). The code's `kappa` is different from ITAT's transition rate constant $\kappa_i$.

### Difference from ITAT's equation for $P_i$

H6 and H8 only multiply the probability $p$ of a single trial of attachment or detachment by a factor; they do not normalize among competing Tresia edges. An attachment trial is a binary choice between "attaches" and "does not attach (stays and continues to diffuse)," and no factor is applied to the "does not attach" side, so this differs from ITAT's equation for $P_i$. In addition, because any part above 1 is clipped, there are situations in which the factor does not act as the formula says. Each action records how many times its factor was not 1, the modulation before clipping, the actual change in probability, and how many times clipping occurred.

## Where the actions were applied

**Implementation**

- H6 multiplies a factor only onto the attachment probability, and H8 only onto the detachment probability. An action that multiplies factors onto both the attachment and detachment probabilities at the same time was neither implemented nor calculated this time.
- H2 changes only the weights of the directions of movement during diffusion and does not touch the attachment or detachment probabilities. By changing where particles land, it changes which attachments are tried.
- All present calculations used the setting in which dissolved particles return to solution. No calculations were run with the setting that removes dissolved particles from the system.
