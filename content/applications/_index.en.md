---
title: "Applications"
description: "ITAT applied to a crystal-growth simulation: how an action that changes which transitions tend to be chosen changes the patterns a crystal forms."
toc: false
---

## Overview

In this section, Imesia-Tresia Action Theory (ITAT), defined in [Theory]({{< relref "/theory" >}}), is built into a concrete physical system to examine what the theory actually predicts. As long as it remains an abstract equation, what the theory predicts cannot be seen. The value of a natural science lies not only in being able to describe phenomena, but in being able to predict results not yet observed.

The calculations here do not demonstrate magic in the real world. They check what phenomena occur in a world that adopts the ideas of ITAT.

As the first subject, we chose a model of crystal growth in which two kinds of particles diffuse on a square lattice and repeatedly attach and detach, forming a patterned crystal. On top of this model, we built in the Imesia action and examined by calculation whether the pattern of the growing crystal is biased toward Imesia when only the likelihood of transitions being chosen is changed, without touching the energies.

This section consists of the following three parts.

| Section | Content |
| --- | --- |
| [Models]({{< relref "/applications/models" >}}) | The crystal growth model used in the calculations, the implementation of the Imesia action, and the analysis methods. Implementation (what the code does) and interpretation (how to read it) are explained separately, and the correspondence with each element of ITAT is shown |
| [Experiments]({{< relref "/applications/experiments" >}}) | What questions were asked and under which conditions the calculations were run: the baseline setting T1 shared by all calculations, and the list of conditions for the 1554 runs |
| [Simulations]({{< relref "/applications/simulations" >}}) | The results: pattern formation in the baseline model, the results of the Imesia action, a summary across conditions with the current interpretation (hypothesis), and limitations and future work |

If you are reading this for the first time, it is easiest to get an overall picture from the overview in [Models]({{< relref "/applications/models" >}}) and then follow the sequence of checks in [Simulations]({{< relref "/applications/simulations" >}}). Links to the code and data are at the end of [Simulations]({{< relref "/applications/simulations" >}}).
