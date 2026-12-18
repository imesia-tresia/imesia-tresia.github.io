---
title: "Tresia"
weight: 1
---

## What is Tresia?

**Tresia** (/treʒia/; 遷造, senzō; Transitional Embedded Structural Information Architecture) is **a structure consisting of the states allowed by physical laws and the transition relations that exist among them**. It is a structure on the side of the physical system, and it exists independently of what the caster wishes.

Tresia consists of Tresia nodes, Tresia edges, and Tresia paths, which correspond to the nodes, edges, and paths of graph theory. Below, we explain them using water in a glass as an example.

## Tresia node

A **Tresia node** (遷節, sensetsu) is **an individual state, among the states a physical system can take, that natural laws allow it to reach**.

The state of the water in a glass is described not only by its position and tilt, but by various physical quantities such as temperature, the shape of the surface, the internal flow, and the distribution of bubbles. Even when the glass is lifted in the same way, it can reach different states, such as "the surface stays calm," "waves reach the rim of the glass," or "droplets fly out." Each of these is a state actually reachable under the natural laws of that world, and each is a Tresia node.

## Tresia edge

A **Tresia edge** (遷枝, senshi) is **a relation that allows a transition from one Tresia node to another**.

For example, there is a Tresia edge from "the surface is calm" to "waves have formed on the surface." Tresia edges have a direction: the Tresia edge from state $A$ to $B$ and the one from $B$ to $A$ are treated as different.

There is no Tresia edge to a state that natural laws do not allow the system to reach. For example, a transition in which room-temperature water suddenly becomes 100 °C without energy supplied from outside is not accepted as a Tresia edge.

## Tresia path

A **Tresia path** (遷路, senro) is **a path of state transitions formed by following several Tresia edges in succession**. Dividing a Tresia path gives Tresia edges.

A Tresia path is not a single line connecting the first and last states. Even from the same initial state, several Tresia paths branch off by following different Tresia edges. When considering what outcome a physical phenomenon leads to, we must consider the multiple Tresia paths branching from it.

## Tresia as a whole

The whole network of Tresia nodes, Tresia edges, and Tresia paths is Tresia. Tresia includes structures that branch from one state into several states, as well as structures in which different Tresia paths converge into one state. What Tresia represents is which transitions are allowed by natural laws, that is, the structure of which transitions are possible.

## Transition propensity

Tresia paths within Tresia are not all equally likely. Some occur frequently under ordinary conditions; others are extremely unlikely, occurring only when microscopic fluctuations happen to coincide.

In ITAT, this propensity is not defined as a component of Tresia itself, but is treated as **a physical property attached to each Tresia edge** (such as a transition probability or rate). We then distinguish the following two.

- **Intrinsic transition propensity**: the property of a Tresia edge before it receives the Imesia action, determined by physical laws, such as the activation barrier and temperature. In [Imesia Action]({{< relref "/theory/imesia-action" >}}), it is expressed as the transition rate constant $\kappa_i$.
- **Modulated transition propensity**: how likely a transition is to be chosen after receiving the Imesia action, expressed as $\kappa_{\mathrm{eff},i}$ and the selection probability $P_i$ (see [Imesia Action]({{< relref "/theory/imesia-action" >}})).

The Imesia action modulates the transition propensity of Tresia edges that already exist in Tresia; it cannot create new Tresia edges that do not exist in Tresia.
