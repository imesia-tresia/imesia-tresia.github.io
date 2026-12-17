---
title: "Resonance"
weight: 5
---

## The axiom of resonance

Ordinarily, strongly envisioning something does not by itself change a physical phenomenon in a distant place. Thought is one of the physical phenomena occurring in the brain, and will alone cannot directly change the state of distant matter. ITAT is the same on this point: it does not allow magic to rewrite physical laws or to generate energy directly from thought.

In this world, however, the magical phenomenon in which what the caster wished for occurs has been observed. ITAT therefore establishes the following as a new axiom of this world.

> **Between the Imesia built by a living being and the Tresia existing in a physical system, there exists a physical action capable of relating the two.** (axiom)

This action does not convert the caster's thoughts directly into reality. Imesia is formed in the brain as a physical information structure. The axiom states that, between this Imesia and the Tresia of a physical system, a relation different from ordinary physical interactions holds. The operator $O_{\mathrm{TI}}$ introduced in [Formalization]({{< relref "/theory/formalization" >}}) is the mathematical expression of this fictional physical law.

When this relation appears as a physical action, we consider that between Imesia and Tresia there arises not merely a correspondence, but an action depending on the strength of the correspondence. On this site, this action is provisionally called **resonance**.

## The tuning fork analogy

Intuitively, resonance can be likened to the resonance of tuning forks. Suppose there is a tuning fork A with a fixed natural frequency and a tuning fork B whose natural frequency can be changed. When B is brought close to A's frequency, under conditions where the two interact, resonance occurs and A's vibration can become stronger. Here, tuning fork A corresponds to the Tresia of the physical world, and tuning fork B to the caster's Imesia. Changing the structure of the Imesia the caster envisions corresponds to changing the frequency of tuning fork B.

Just as resonance does not create energy from nothing, the Imesia action does not create energy either. However, this tuning fork analogy is a **metaphor** for grasping the image; it does not apply the mechanism of tuning forks to ITAT as it is.

## From strength of correspondence to weight: the tuning fork model

$R_{\mathrm{e}}^{i}$ is a quantity expressing the structural correspondence between Imesia and a Tresia edge; it does not by itself mean a physical weight. The relation that converts the strength of correspondence into the weight of a Tresia edge is not uniquely determined by the concept of resonance alone. So, as one **model example**, we take the normalized correlation of the vibrations $x_1(t)$ and $x_2(t)$ of two tuning forks as a concrete quantity corresponding to $R_{\mathrm{e}}^{i}$.

$$w_i = \frac{\int x_1(t)\,x_2(t)\,\mathrm{d}t}{\sqrt{\int x_1(t)^2\,\mathrm{d}t \int x_2(t)^2\,\mathrm{d}t}}, \qquad -1 \le w_i \le 1$$

If $w_i$ is positive, it can be interpreted as reinforcing; if close to 0, as having little effect; and if negative, as working in the weakening direction. This is converted into the relative weight of the Tresia edge,

$$W_i = 1 + w_i, \qquad 0 \le W_i \le 2$$

When $w_i = 0$, $W_i = 1$, so the state with no correction from Imesia serves as the reference. That is, in the tuning fork model we consider the three-step correspondence

$$R_{\mathrm{e}}^{i} \rightarrow w_i \rightarrow W_i$$

Here, the range of $w_i$ and the relation $W_i = 1 + w_i$ are only a definition within the model and one example of the simplest functional form; they are not universal laws of the Imesia action. What this model shows is the structure of converting the structural correspondence $R_{\mathrm{e}}^{i}$ into a quantity expressing the strength of resonance and connecting it to the weight of a Tresia edge. How this weight actually changes how likely transitions are to be chosen is defined in [Imesia Action]({{< relref "/theory/imesia-action" >}}).
