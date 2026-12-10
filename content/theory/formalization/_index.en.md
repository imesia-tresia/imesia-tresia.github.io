---
title: "Formalization"
weight: 4
---

## Approach

In ITAT, Imesia and Tresia are each treated as a single mathematical object, and the correspondence between them is expressed in equations. This expression is called the **abstract equation** for describing the Imesia action in general. This page explains how to express Imesia, Tresia, and the degree of their correspondence (degree of correspondence). The equation for how the degree of correspondence changes how likely transitions are to be chosen is explained in [Imesia Action]({{< relref "/theory/imesia-action" >}}).

To treat a whole structure as one object and to express the overlap of two structures concisely, we borrow the bra-ket notation of quantum mechanics. This is, however, an analogical expression that borrows the notation; it does not mean treating Imesia or Tresia as quantum-mechanical states. What space and inner product to define is decided for each phenomenon under consideration.

> [!NOTE]
> The symbols and notation below are still being organized. In particular, at which unit (node, edge, or path) to write the degree of correspondence will be organized in line with the correspondence to the graph structure.

## Representing Imesia and Tresia

The Imesia built by the caster is represented as a ket, as the object being evaluated, and the Tresia of the physical system as a bra, as the object of comparison.

$$|A_{\mathrm{I}}\rangle \ \text{(Imesia)}, \qquad \langle A_{\mathrm{T}}| \ \text{(Tresia)}$$

The subscript $\mathrm{I}$ stands for Imesia and $\mathrm{T}$ for Tresia.

## Operator and degree of correspondence

Because Imesia and Tresia are structures of different kinds, they cannot be compared by a simple inner product. We therefore introduce an operator $O_{\mathrm{TI}}$ that maps Imesia into a form comparable with Tresia. The subscript $\mathrm{TI}$ indicates the correspondence going from Imesia (I) to Tresia (T). That this operator is not merely a mathematical map but represents a physical action of this world is established as an axiom in [Resonance]({{< relref "/theory/resonance" >}}).

The correspondence between Imesia and Tresia as a whole is expressed by the following quantity.

$$R = \langle A_{\mathrm{T}}|O_{\mathrm{TI}}|A_{\mathrm{I}}\rangle$$

Furthermore, writing the component corresponding to each Tresia edge $i$ composing Tresia as $|\phi_{\mathrm{T},i}\rangle$, the correspondence for each Tresia edge is defined as follows.

$$R_i = \langle \phi_{\mathrm{T},i}|O_{\mathrm{TI}}|A_{\mathrm{I}}\rangle$$

Expanding Imesia and Tresia into their components,

$$|A_{\mathrm{T}}\rangle = \sum_i d_i\,|\phi_{\mathrm{T},i}\rangle, \qquad |A_{\mathrm{I}}\rangle = \sum_j c_j\,|\phi_{\mathrm{I},j}\rangle$$

$$R_i = \sum_j c_j \langle \phi_{\mathrm{T},i}|O_{\mathrm{TI}}|\phi_{\mathrm{I},j}\rangle$$

Here, $\langle \phi_{\mathrm{T},i}|O_{\mathrm{TI}}|\phi_{\mathrm{I},j}\rangle$ is the local correspondence between component $i$ on the Tresia side and component $j$ on the Imesia side. Introducing $R_i$ makes it possible to describe on which Tresia edges the correspondence is concentrated.

$R$ and $R_i$ do not by themselves mean physical quantities such as probability or energy. Which observable they connect to is decided for each phenomenon under consideration.
