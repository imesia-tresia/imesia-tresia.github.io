---
title: "Formulating the Reverse Direction"
weight: 7
aliases: ["/theory/extensions/"]
---

## Position of this page

What has been defined up to [Imesia Action]({{< relref "/theory/imesia-action" >}}) is only the action from Imesia to Tresia: evaluating the Tresia edges on the Tresia side with reference to Imesia, and changing how likely they are to be chosen. Then, when the action actually takes place on the Tresia side, does nothing happen on the Imesia side? Or does some influence come back? This question is required by having defined the basic action, and it cannot be answered from the definitions so far.

In [Resonance]({{< relref "/theory/resonance" >}}), the existence of a physical action that relates Imesia and Tresia was placed as an axiom of this world. What was defined there, however, is only the action going from Imesia to Tresia. The name "resonance" and the tuning-fork analogy suggest an action in both directions, but a reverse action does not follow from them. Whether resonance works in both directions has to be chosen separately, as a principle of this world.

This page therefore considers the mathematical expression and the action that works in the world separately. It shows what mathematical structure appears when the correspondence of [Formalization]({{< relref "/theory/formalization" >}}) is expressed from the Tresia side. What is shown here is only a mathematical map, and it does not mean that this is a reverse action actually working in the world. What this mathematical structure means in the fictional world is not yet decided.

## The reverse map given by the adjoint operator

The operator $O_{\mathrm{TI}}$ represented the correspondence going from the Imesia side to the Tresia side. As a map going the other way, from the Tresia side to the Imesia side, one can consider the adjoint operator $O_{\mathrm{TI}}^{\dagger}$ of $O_{\mathrm{TI}}$. The adjoint is related to the original operator by

$$\langle \mathrm{I}'|O_{\mathrm{TI}}^{\dagger}|\mathrm{T}'\rangle = \langle \mathrm{T}'|O_{\mathrm{TI}}|\mathrm{I}'\rangle^{*}$$

where $|\mathrm{I}'\rangle$ and $|\mathrm{T}'\rangle$ are arbitrary vectors on the Imesia side and on the Tresia side respectively, and $^{*}$ denotes the complex conjugate. In other words, $O_{\mathrm{TI}}^{\dagger}$ is the correspondence that $O_{\mathrm{TI}}$ represented, seen from the Tresia side. The adjoint can always be considered mathematically, but whether it actually exerts any action in the fictional world is not asked here.

Using the adjoint, two things of different character appear. One is the reverse bracket as a number:

$$\langle \mathrm{I}|O_{\mathrm{TI}}^{\dagger}|\mathrm{T}\rangle = R^{*}$$

This is the complex conjugate of the degree of correspondence $R$, and it adds no new information. It is merely the same correspondence read from the other side.

The other is $O_{\mathrm{TI}}^{\dagger}|\mathrm{T}\rangle$, obtained by applying the adjoint to Tresia. This is not a number but a vector belonging to the space on the Imesia side. Just as $O_{\mathrm{TI}}|\mathrm{I}\rangle$ was Imesia carried into the space on the Tresia side, $O_{\mathrm{TI}}^{\dagger}|\mathrm{T}\rangle$ is Tresia carried into the space on the Imesia side. What this vector means for the caster, however, is not defined.

## Reverse overlaps for each component

Next, as in [Formalization]({{< relref "/theory/formalization" >}}), consider this for the components. Taking first an individual Tresia edge $|\phi_{\mathrm{T,e},i}\rangle$ as the input on the Tresia side, the overlaps of $O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,e},i}\rangle$ with each component of Imesia are

$$\langle \phi_{\mathrm{I,n},j}|O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,e},i}\rangle = \left(R_{\mathrm{e,n}}^{i,j}\right)^{*}, \qquad \langle \phi_{\mathrm{I,e},j}|O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,e},i}\rangle = \left(R_{\mathrm{e,e}}^{i,j}\right)^{*}$$

Likewise, taking an individual Tresia node $|\phi_{\mathrm{T,n},i}\rangle$ as the input,

$$\langle \phi_{\mathrm{I,n},j}|O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,n},i}\rangle = \left(R_{\mathrm{n,n}}^{i,j}\right)^{*}, \qquad \langle \phi_{\mathrm{I,e},j}|O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,n},i}\rangle = \left(R_{\mathrm{n,e}}^{i,j}\right)^{*}$$

In either case, what appears in the reverse expression is the same quantities (their complex conjugates) as the component-wise degrees of correspondence introduced in [Formalization]({{< relref "/theory/formalization" >}}), and no new quantity needs to be introduced to write the reverse direction.

> [!NOTE]
> What is shown here is the overlap with each component of Imesia, which in general does not coincide with the coefficients obtained when $O_{\mathrm{TI}}^{\dagger}|\phi_{\mathrm{T,e},i}\rangle$ is expressed as a linear combination of the Imesia components. The two coincide when the components of Imesia are orthonormal. Since the mathematical relations between components are not decided, they are shown here only as overlaps.

## A map existing is not an action coming back

The above is the mathematical structure that appears when the formalization of ITAT is written in the reverse direction. That a reverse map is obtained through the adjoint operator is not the same as an action actually coming back from the Tresia side to the Imesia side in the fictional world.

What this structure means in the fictional world, and whether a reverse action exists in this world at all, is not yet decided. Deciding it requires choosing, apart from what mathematics can say, what to adopt as a principle of the world.
