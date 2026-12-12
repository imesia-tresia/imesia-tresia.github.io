---
title: "Extensions of the Action"
weight: 7
---

## Position of this page

The basic action defined in [Imesia Action]({{< relref "/theory/imesia-action" >}}) requires questions that cannot be answered by the definitions alone. This page treats two of them: "the direction of transitions" and "the reaction on the caster."

What is described here is not established theory in the same sense as the basic action. It is one more round of the SCFSF procedure inside ITAT: listing candidates in response to a question, choosing and adding one, and deriving consequences from it. For this reason, each item states its stage (added definition or axiom, concrete model, hypothesis, consequence, under consideration, open problem). For each consequence, we note the definitions, assumptions, or model under which it was derived.

## Direction of transitions

### Direction of the action and direction of transitions

We distinguish two kinds of "direction."

- **Direction of the action**: the Imesia action is always a one-way action from Imesia to Tresia.
- **Direction of transitions**: Tresia edges have a direction; the Tresia edge from state $A$ to $B$ and the one from $B$ to $A$ are different.

### Rule for computing the degree of correspondence (added definition)

For the same Imesia, does the degree of correspondence differ between $A \rightarrow B$ and $B \rightarrow A$? This is not decided by the basic definitions. There are two candidates.

- (a) The degree of correspondence evaluates a Tresia edge as an undirected "connection between two states."
- (b) The degree of correspondence refers to the destination (final state) of a Tresia edge and includes in its evaluation how much that destination overlaps with Imesia.

ITAT adopts (b), because an Imesia path is the course of change the caster envisions, and Imesia is by nature a structure that has a destination. A world that adopts (a) is also possible; in that case, the asymmetric action below does not appear.

### Symmetric and asymmetric actions (consequence under (b))

Under (b), the Imesia action splits into the following two kinds.

- **Symmetric action**: an action from an Imesia with no destination (such as "I want it to go back and forth quickly between two states"). The same weight applies in the forward and reverse directions.
- **Asymmetric action**: an action from an Imesia with a destination (such as "I want it to become state $B$"). Different weights apply in the forward and reverse directions.

### Effect on equilibrium (consequence under (b) and the assumed form of the action)

In [Imesia Action]({{< relref "/theory/imesia-action" >}}), the form in which the action works as a multiplication of the rate constants of transitions is placed as an assumption. Under this form, the following follows from the condition of detailed balance in statistical mechanics.

- **Symmetric action**: the ratio of the forward and reverse weights does not change, so the change becomes faster, but the distribution it finally settles into does not change. It works the same way as a catalyst.
- **Asymmetric action**: the ratio of the forward and reverse weights changes, so the distribution it settles into itself changes. This effect can sometimes be expressed as adding a virtual potential (**Imesia potential**) to the energy landscape of the system.

If a different form of the action were placed, this conclusion could also change.

### Processes without reverse transitions and processes with them

From this distinction, the following can be said.

- **Processes without reverse transitions** (processes in which reverse transitions hardly occur, such as crystal growth, precipitation, and morphogenesis): which transition occurs first is fixed directly as the outcome. So as long as Imesia pushes particular Tresia edges, the outcome bears traces of the action, whether the action is symmetric or asymmetric. The driving force that advances the process is on the system's side from the start, and the lower bound on the thermodynamic cost that is needed to shift the equilibrium in processes with reverse transitions ("The cost of magic" below) does not apply as it is. The bias in the outcome may therefore not be limited by that lower bound on the thermodynamic cost (under consideration). This does not, however, mean that the action itself becomes stronger, or that any outcome can be achieved, nor that the Imesia action is free of cost.
- **Processes with reverse transitions** (processes that settle into equilibrium by repeatedly going back and forth): an asymmetric action shifts the equilibrium distribution (consequence: under the same premises as "Effect on equilibrium" above). On the other hand, in a system without external driving or energy supply, keeping a state shifted from equilibrium is thought to be subject to thermodynamic constraints (under consideration). However, in systems with exchange of heat or matter, a non-equilibrium state can be maintained without doing work from outside, and some states, such as metastable states, persist for a long time. The form of this constraint changes depending on what kind of system is assumed.

### The cost of magic (under consideration)

> [!NOTE]
> The following is under consideration. That using magic always involves a cost has not been established as a consequence of ITAT.

For the case of shifting the equilibrium in a process with reverse transitions, applying the theory of manipulating systems using information (information thermodynamics) suggests that keeping a system whose equilibrium distribution is $\pi$ at another distribution $p$ requires a cost corresponding to at least the following free energy difference.

$$\Delta F = kT\,D(p\|\pi)$$

$D(p\|\pi)$ is the relative entropy, which expresses the divergence between two distributions. If this estimate is correct, phenomena that shift the equilibrium by a larger amount effectively stop occurring.

**Open problem**: What thermodynamic balance accompanies the Imesia action itself (the mechanism that refers to the local state and changes the weights of transitions)? If a cost arises, by what mechanism does it arise, and who pays it, and where? Also, when discussing the constraint on maintaining a state shifted from equilibrium, should we assume an isolated system, allow exchange of heat or matter, or include metastable states? These are not yet decided.

## Reaction on the caster

### The axiom of reaction (added axiom)

What the basic action defines is only the action from Imesia to Tresia. Whether something returns to the Imesia side when the action takes place on the Tresia side cannot be answered from the definitions. There are two candidates.

- (a) The action goes only one way, from Imesia to Tresia, and nothing returns to the Imesia side.
- (b) When the action takes place on the Tresia side, an action also returns to the corresponding Imesia side.

ITAT adopts (b) and makes it the **axiom of reaction**. A world that adopts (a) is also possible; in that case, the consequences below do not appear.

### A concrete rule for the reaction (one concrete model)

The axiom of reaction only states that there is a reaction; it does not state what rule the reaction follows. Here, as one model that makes the axiom concrete, we place the simplest rule: each time Tresia edge $i$ is chosen, the weight $c_j$ of the Imesia component $j$ that corresponded to it is strengthened in proportion to the strength of the correspondence.

$$\Delta c_j = \eta \langle \phi_{\mathrm{T},i}|O_{\mathrm{TI}}|\phi_{\mathrm{I},j}\rangle$$

$\eta$ is a parameter representing the strength of the reaction. This is not a necessary rule of ITAT, and other rules could be placed. Skill development and entrenchment below are consequences under this rule. Note that the tuning fork in [Resonance]({{< relref "/theory/resonance" >}}) is only a metaphor, so one cannot say "there is a reaction because it is resonance." The reaction is an axiom added separately from resonance.

### Implementation of Imesia in the brain (hypothesis)

To consider what the reaction means for the caster, we place the following hypotheses.

- Imesia is formed and maintained by the neural activity of the caster's brain.
- There is a limit to the size of Imesia a caster can hold at once (Imesia is normalized: $\sum_j |c_j|^2 = 1$).

The rule of reaction resembles in form Hebb's rule, by which connections between neurons that are active at the same time are strengthened, but this is an analogy; the rule of ITAT was not derived from neuroscience.

### Skill development and entrenchment (consequences under the concrete rule of reaction)

From the concrete rule and the hypotheses above, the following two are predicted.

- **Skill development** (consequence under the concrete rule): the more the same Imesia path is used repeatedly, the more the corresponding Imesia edges are strengthened, and the greater the degree of correspondence with the target Tresia edge becomes. The caster becomes able to produce the same action faster and more accurately.
- **Entrenchment** (consequence under the concrete rule and the assumption of normalization): if normalization is kept, when some components strengthen, the others weaken relatively. The strengthened Imesia edges take up a large share, and other Imesia become harder to form. The caster's ideas become harder to break out of a fixed pattern. Entrenchment here means that particular structures become settled within Imesia; it does not refer to psychological obsession or compulsion.

Skill development and entrenchment are not strengths and weaknesses set separately; they are derived from the same rule. Entrenchment, however, adds the assumption of normalization.

**Open problem**: What other rules of reaction are possible besides the one above. How to define the step of renormalizing after the weights are strengthened. Whether the reaction can sometimes weaken Imesia edges, whether unused Imesia edges recover over time, and how $\eta$ differs among casters. The relation between who pays the cost and the reaction is also an open problem that must be derived separately.
