---
title: "Fiction-Science"
weight: 2
---

## What is Fiction Science?

On this site, the natural science specific to a world, derived from fictional phenomena and constraints, is called **Fiction Science** (**Fi-Sci**). The stage of going from fiction to science is written **Fi→Sci** (the stage of deriving a fictional natural science from fiction).

## The Fi→Sci procedure

Fi-Sci is derived by the following procedure.

1. **Considering the initial state**: Give a fictional phenomenon and constraints, and consider what physical laws hold in that world.
2. **Narrowing down additional settings**: Sort out what can be explained by the existing conditions and physical laws and what cannot. List and narrow down candidates for new actions or conditions required to make the unexplained parts possible.
3. **Choosing additional settings**: Choose one or more candidates, add them as new conditions, and consider the physical laws again.

"Derivation" here does not mean determining a unique natural law from a phenomenon. It means moving forward while narrowing down, comparing, and choosing among candidates. Also, settings added along the way are not free "settings"; they are required by the Fi-Sci derived so far, and the choices themselves are constrained by that Fi-Sci.

### Distinguishing introduction from derivation

Two kinds of things appear in this procedure. One is the definitions and axioms chosen from candidates and added, that is, what is **introduced**. The other is the consequences logically derived from them, that is, what is **derived**. What is introduced is the result of a choice, in the sense that choosing another candidate would make another world possible. What is derived is the result of the premises one has placed. In SCFSF, these two are written separately and not confused. Moreover, what is introduced is not free. Existing natural laws such as the conservation of energy may be adopted as constraints, or a system different from real laws may be considered; in either case, consistency is required with the starting phenomenon and its constraints, and with the Fi-Sci derived so far.

## Example: Fi→Sci of the floating island

Using the phenomenon placed in [Fiction World]({{< relref "/methodology/fiction-world" >}}), "an island is floating, and to people living on the ground it appears to stand still," we illustrate the procedure.

### 1. Comparison with existing physical laws

As a similar phenomenon, consider a geostationary orbit. For a geostationary satellite, gravity and centrifugal force balance when seen from a frame rotating with the Earth. However, an island in the sky is closer to the center of the planet than a geostationary satellite, so gravity is larger and centrifugal force is smaller. Moreover, at latitudes other than the equator, the centrifugal force has a component toward the equator. Therefore, gravity and the centrifugal force from rotation alone cannot explain an island standing still at an arbitrary latitude. Some additional action that holds the island in a fixed position is required.

### 2. Narrowing down candidates

In response to this requirement, we list the following eight candidates.

1. Buoyancy from the atmosphere or lift from wind
2. Special states due to electromagnetic fields and the like (e.g., magnetic levitation by superconductivity)
3. A substance with an antigravity effect
4. A substance whose response to gravity changes with its structure
5. A substance with a magical effect
6. A magical effect produced by biological activity
7. A metastable gravitational field
8. A singular effect such as a dimensional rift

These are not settings the author lined up intentionally; they are candidates in response to the demand from Fi→Sci, "what setting is needed to explain what?" Each candidate can be sorted by how far it can be broken down and explained by existing science, or whether it must be accepted as an axiom of the world.

### 3. Adopting the metastable gravitational field

Which candidate to choose is free. Here, as an example, we choose the **metastable gravitational field** and accept it as an axiom of this world without digging into why it exists. From the "false vacuum" of cosmology, we extract only the structure "a field with multiple states stays metastably in one of them" and introduce it into a fictional gravitational field (this does not identify the false vacuum with the gravitational field). In this world, the island is not pushed up by an upward force; rather, the region where the island exists is itself in a gravitational field state different from the usual one.

Under this axiom, to consider how floating islands form, we add the following property as an additional definition.

- **History dependence** (added definition): When a massive body exists for longer than a certain period, the surrounding gravitational field transitions stochastically into a metastable state, and it does not immediately return even if the massive body is lost. This definition was added to make another formation process possible, because a process in which the ground is lifted up would require assuming extremely strong gravity. Under this definition, a floating island did not rise from the ground, but was "left behind" after the terrain supporting it collapsed.

Furthermore, so that metastable gravitational fields do not form without limit around tiny pieces of matter, we place the following four conditions on the existence of floating islands.

| Condition | Content |
| --- | --- |
| Critical formation mass $M_{\mathrm{c}}$ | Mass threshold for a central body to form a metastable gravitational field |
| Critical binding mass $m_{\mathrm{c}}$ | Mass threshold for an object to be bound by the formed field |
| Formation rate constant $k_{\mathrm{form}}$ | How fast a metastable gravitational field forms |
| Decay rate constant $k_{\mathrm{decay}}$ | How fast a metastable gravitational field decays |

The ease of formation can be modeled, for example, by a Fermi-Dirac-type function.

$$S_{\mathrm{form}}(M) = \frac{1}{1 + \exp\left[ -(M - M_{\mathrm{c}})/\Delta M \right]}, \qquad k_{\mathrm{form}}(M) = k_0\, S_{\mathrm{form}}(M)$$

This functional form is not derived from real laws of gravity; it is one example of a model that expresses continuously the condition "formation becomes easier above the critical mass." These conditions may also be broken down further into process-specific parameters in the future.

What kinds of worlds are predicted from the laws and parameters derived in this way is explained in [Fiction-Science-Fiction]({{< relref "/methodology/fi-sci-fi" >}}).

## Relationship to ITAT

Imesia-Tresia Action Theory (ITAT), the main subject of this site, is a Fi-Sci derived by Fi→Sci from the fictional phenomenon "magic obedient to physical laws." It is not presented as an optimal or unique solution, but positioned as one model case of building a Fi-Sci. See [Theory]({{< relref "/theory" >}}) for details.
