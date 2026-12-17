---
title: "Formalization"
weight: 4
---

## Approach

In ITAT, Imesia and Tresia are each treated as a single mathematical object, and the correspondence between them is expressed in equations. This expression is called the **abstract equation** for describing the Imesia action in general. This page explains how to express Imesia, Tresia, and the degree of their correspondence (degree of correspondence). The equation for how the degree of correspondence changes how likely transitions are to be chosen is explained in [Imesia Action]({{< relref "/theory/imesia-action" >}}).

To treat a whole structure as one object and to express the overlap of two structures concisely, we borrow the bra-ket notation of quantum mechanics. This is, however, an analogical expression that borrows the notation; it does not mean treating Imesia or Tresia as quantum-mechanical states. What space and inner product to define is decided for each phenomenon under consideration.

## Representing Imesia and Tresia

The Imesia built by the caster is represented as a ket, and the Tresia of the physical system as a bra.

$$|\mathrm{I}\rangle \ \text{(Imesia)}, \qquad \langle \mathrm{T}| \ \text{(Tresia)}$$

$\mathrm{I}$ stands for Imesia and $\mathrm{T}$ for Tresia.

## Operator and degree of correspondence

Because Imesia and Tresia are structures of different kinds, they cannot be compared by a simple inner product. A simple inner product assumes that the two vectors lie in the same space and are expressed with the same dimension and the same basis. But the caster's internal information structure and the transition structure of the whole physical system do not necessarily have the same dimension or the same basis.

We therefore introduce an operator $O_{\mathrm{TI}}$ that maps Imesia into a form comparable with Tresia. The subscript $\mathrm{TI}$ indicates the correspondence going from Imesia (I) to Tresia (T). $O_{\mathrm{TI}}|\mathrm{I}\rangle$ is Imesia carried into the space on the Tresia side, which puts it in a form whose correspondence with Tresia can be evaluated. $O_{\mathrm{TI}}$ can be thought of as a map from the space of Imesia to the space of Tresia; written as a matrix, it may be a rectangular matrix whose numbers of rows and columns differ. That this operator is not merely a mathematical map but represents a physical action of this world is established as an axiom in [Resonance]({{< relref "/theory/resonance" >}}).

The correspondence between Imesia and Tresia as a whole (the degree of correspondence) is expressed by the following quantity.

$$R = \langle \mathrm{T}|O_{\mathrm{TI}}|\mathrm{I}\rangle$$

## Decomposition into nodes and edges

Since Tresia and Imesia are defined as graph structures, each can be written as a component made of nodes and a component made of edges.

$$|\mathrm{T}\rangle = |\phi_{\mathrm{T,n}}\rangle + |\phi_{\mathrm{T,e}}\rangle, \qquad |\mathrm{I}\rangle = |\phi_{\mathrm{I,n}}\rangle + |\phi_{\mathrm{I,e}}\rangle$$

The subscript $\mathrm{n}$ stands for node and $\mathrm{e}$ for edge. Further, as linear combinations of the components corresponding to individual nodes and edges, we write

$$|\phi_{\mathrm{T,n}}\rangle = \sum_i d_{\mathrm{n}}^{i}\,|\phi_{\mathrm{T,n},i}\rangle, \qquad |\phi_{\mathrm{T,e}}\rangle = \sum_i d_{\mathrm{e}}^{i}\,|\phi_{\mathrm{T,e},i}\rangle$$

$$|\phi_{\mathrm{I,n}}\rangle = \sum_j c_{\mathrm{n}}^{j}\,|\phi_{\mathrm{I,n},j}\rangle, \qquad |\phi_{\mathrm{I,e}}\rangle = \sum_j c_{\mathrm{e}}^{j}\,|\phi_{\mathrm{I,e},j}\rangle$$

$i$ numbers the components on the Tresia side and $j$ those on the Imesia side, numbered independently for nodes and for edges. $d$ and $c$ are expansion coefficients expressing with what weight each component is included.

> [!NOTE]
> Writing a linear combination does not mean that each component can be cut out as an independent entity. A Tresia edge exists as a relation between Tresia nodes, and multiple nodes and edges are related to one another within the state of the whole system. Also, expanding as a linear combination is itself a matter of notation, not an approximation. The approximation is cutting the state into a finite set of components at the granularity the discussion needs. The essential assumption made here is that $O_{\mathrm{TI}}$ is linear, that is, the linearity of the response, under which the effects of the components add up.

## Four kinds of components of the degree of correspondence

Using this decomposition, the overall degree of correspondence splits into four kinds, one for each combination of a Tresia component (node or edge) and an Imesia component (node or edge).

$$R = R_{\mathrm{n,n}} + R_{\mathrm{n,e}} + R_{\mathrm{e,n}} + R_{\mathrm{e,e}}$$

For example, $R_{\mathrm{e,n}} = \langle \phi_{\mathrm{T,e}}|O_{\mathrm{TI}}|\phi_{\mathrm{I,n}}\rangle$. In the subscript, the left index refers to the Tresia component and the right index to the Imesia component. The degree of correspondence between individual components can be written in the same way, for example

$$R_{\mathrm{e,n}}^{i,j} = \langle \phi_{\mathrm{T,e},i}|O_{\mathrm{TI}}|\phi_{\mathrm{I,n},j}\rangle$$

These can be thought of as the degrees of correspondence between a Tresia node and an Imesia node, a Tresia node and an Imesia edge, a Tresia edge and an Imesia node, and a Tresia edge and an Imesia edge. However, what physical or mathematical relation nodes and edges have to each other (for example, whether components of different kinds are orthogonal) is not decided at present. What is shown here is only that Tresia and Imesia can be described by splitting them into nodes and edges, and that the relations between them can be considered separately.

## Degree of correspondence for each Tresia edge

Magic is considered not as something that creates a state that did not exist, but as something that biases the choice among Tresia edges that already exist in the physical system. We therefore take the Tresia-edge side as the object of the action, and express the correspondence between an individual Tresia edge $i$ and the whole Imesia by combining the two of the four kinds that involve Tresia edges:

$$R_{\mathrm{e}}^{i} = \langle \phi_{\mathrm{T,e},i}|O_{\mathrm{TI}}|\mathrm{I}\rangle = R_{\mathrm{e,n}}^{i} + R_{\mathrm{e,e}}^{i}$$

where

$$R_{\mathrm{e,n}}^{i} = \sum_j c_{\mathrm{n}}^{j} R_{\mathrm{e,n}}^{i,j}, \qquad R_{\mathrm{e,e}}^{i} = \sum_j c_{\mathrm{e}}^{j} R_{\mathrm{e,e}}^{i,j}$$

Using $R_{\mathrm{e}}^{i}$ makes it possible to describe not only the correspondence between Imesia and Tresia as a whole, but also **on which Tresia edges the correspondence is concentrated**. $R_{\mathrm{e}}^{i}$ is the central quantity of [Resonance]({{< relref "/theory/resonance" >}}) and [Imesia Action]({{< relref "/theory/imesia-action" >}}).

Note that $R_{\mathrm{e}}^{i}$ includes not only the correspondence with Imesia edges but also the correspondence with Imesia nodes. What $R_{\mathrm{e,n}}^{i}$ and $R_{\mathrm{e,e}}^{i}$ each mean in the fictional world is not yet decided. How the correspondence with components other than Tresia edges, such as Tresia nodes, contributes to how likely transitions are is also not yet decided.

## Position as an abstract equation

In the equations above, $|\mathrm{I}\rangle$ represents the Imesia built by the caster, $|\mathrm{T}\rangle$ the Tresia of the physical world, $O_{\mathrm{TI}}$ the physical action that relates the two, $R$ the whole correspondence, and $R_{\mathrm{e}}^{i}$ the local correspondence for a particular Tresia edge. This mathematical description is thus an abstract equation for describing, generally and abstractly, the structure of the magical action:

**Imesia → correspondence through $O_{\mathrm{TI}}$ → Tresia → correspondence for each Tresia edge → effect on physical phenomena**

$R$ and $R_{\mathrm{e}}^{i}$ do not by themselves mean physical quantities such as probability or energy. Which observable, such as probability, reaction rate or change of state, they connect to is decided for each phenomenon under consideration. The tuning-fork model in [Resonance]({{< relref "/theory/resonance" >}}) is one example of connecting this abstract correspondence quantity to a concrete model.
