---
title: "Theory"
toc: false
---

## Overview of Imesia-Tresia Action Theory (ITAT)

**Imesia-Tresia Action Theory** (**ITAT**; Japanese: 象造遷造作用論) is a theory for describing the action of magic, derived from the fictional phenomenon "magic obedient to physical laws." Below, we use "ITAT" as the name of the theory, and "**Imesia action**" (象造作用) for the action that ITAT describes.

ITAT defines magic not as a power that can realize anything, but as one action working within the range of physical laws, and aims to describe it in equations and make it predictable by calculation.

## Definition of magic

The magic treated in ITAT is defined as having the following properties.

- It breaks the laws of real physics as little as possible.
- The magic itself does not create or supply energy or matter.
- Among the multiple states and transition paths allowed by physics, it biases how likely particular transitions are to be chosen.

Therefore, this magic can neither move objects directly, rewrite physical laws, nor make physically forbidden transitions possible. For example, even if you will a glass of room-temperature water to "become 100 °C," that transition does not occur. On the other hand, among multiple outcomes that are physically possible to begin with, such as how the liquid surface sways or how a crystal grows, it can make particular ones more likely. We also aim to describe this with a unified principle, rather than setting separate rules for each particle or substance.

## Two information structures

To describe this magic, ITAT defines two information structures.

- **Tresia** (遷造, senzō): a structure consisting of the states allowed by physical laws and the transition relations among them. It belongs to the physical system and is independent of the caster's wishes.
- **Imesia** (象造, shōzō): a structure of states and their relations, built inside the caster. It represents the phenomenon the caster envisions as "I want this to happen."

Both are defined in correspondence with the structures of graph theory.

| Graph theory | Tresia side (physical system) | Imesia side (caster) |
| --- | --- | --- |
| Node | Tresia node (遷節) | Imesia node (象節) |
| Edge | Tresia edge (遷枝) | Imesia edge (象枝) |
| Path | Tresia path (遷路) | Imesia path (象路) |
| Whole graph | Tresia (遷造) | Imesia (象造) |

## How the theory is built

ITAT is built in the following order, and the pages are arranged in this order.

1. [Tresia]({{< relref "/theory/tresia" >}}): define the structure on the physical system's side (Tresia nodes, Tresia edges, Tresia paths, Tresia).
2. [Imesia]({{< relref "/theory/imesia" >}}): define the structure on the caster's side (Imesia nodes, Imesia edges, Imesia paths, Imesia).
3. [Correspondence between Imesia and Tresia]({{< relref "/theory/correspondence" >}}): consider how the two structures correspond, and define magic as "an action that biases the Tresia paths corresponding to Imesia."
4. [Formalization]({{< relref "/theory/formalization" >}}): express Imesia, Tresia, and their correspondence (degree of correspondence) in equations.
5. [Resonance]({{< relref "/theory/resonance" >}}): establish, as an axiom of this world, that the correspondence between Imesia and Tresia holds as a physical action.
6. [Imesia Action]({{< relref "/theory/imesia-action" >}}): define the mechanism by which the degree of correspondence changes how likely transitions are to be chosen (modulation of probability).
7. [Extensions of the Action]({{< relref "/theory/extensions" >}}): the questions required by the basic action (direction of transitions, reaction on the caster), the definitions, axioms, and hypotheses added there, and their consequences.

## Stages of content

ITAT is still under construction. Each page indicates the stage of its content using the following categories.

| Category | Meaning | Examples |
| --- | --- | --- |
| Definition | Laid down as the foundation of the theory | Tresia and Imesia, the definition of magic, the degree of correspondence, the form of probability modulation |
| Axiom | Accepted as a premise of this world without digging into its explanation | Resonance (existence of a physical action that relates Imesia and Tresia) |
| Added definition or axiom | Chosen from candidates and added in response to a question the theory required. A world that chose another candidate is also possible | The degree of correspondence refers to the destination of a transition; the axiom of reaction |
| Concrete model | A definition or axiom made concrete as a particular mathematical rule. Other rules could also be placed | The concrete rule of reaction (each time a Tresia edge is chosen, the weight of the corresponding Imesia is strengthened) |
| Hypothesis | An assumption placed to derive consequences | Implementation of Imesia in the brain |
| Consequence | Derived from definitions, axioms, hypotheses, and concrete models, noting the premises under which it was derived | Symmetric and asymmetric actions (under the definition that the degree of correspondence refers to the destination of a transition); the effect on equilibrium (under that definition and the assumed form of the action); skill development and entrenchment (under the concrete rule of reaction) |
| Under consideration | Examined by applying existing science, but not yet established as a consequence of the theory | The lower bound of the cost estimated from information thermodynamics; the thermodynamic constraint on keeping a state shifted from equilibrium in a system without external driving; the possibility that, in processes without reverse transitions, the bias in the outcome is not limited by that lower bound |
| Open problem | Not yet decided | The mechanism of the cost and who pays it; the concrete form of the reaction |

The symbols and notation used in [Formalization]({{< relref "/theory/formalization" >}}) are also still being organized.
