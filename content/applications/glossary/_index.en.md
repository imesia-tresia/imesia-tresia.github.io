---
title: "Abbreviations and Symbols"
weight: 4
---

This page summarizes the abbreviations and symbols used in the Applications section ([Models]({{< relref "/applications/models" >}}), [Experiments]({{< relref "/applications/experiments" >}}), [Simulations]({{< relref "/applications/simulations" >}})). Each page also explains them where they first appear, but use this page as a reference when reading across pages.

## Setting and particles

| Abbreviation or symbol | Meaning | Details |
| --- | --- | --- |
| A, B | The two species of particles | [Lattice and States]({{< relref "/applications/models/lattice-model" >}}) |
| $s$ | A number representing the species of a particle. $+1$ for A, $-1$ for B | Same as above |
| $c(x)$ | The species of the crystal particle at site $x$. $+1$ for A, $-1$ for B, 0 if there is no crystal | [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}) |
| FREE, ADSORBED, CRYSTAL | States of a particle. In solution and not touching the crystal; in solution and touching the crystal above, below, left, or right (a candidate for attachment); part of the crystal | [Lattice and States]({{< relref "/applications/models/lattice-model" >}}) |
| T1 | The baseline setting shared by all experiments. The name given during development to the test Tresia (the setting of the baseline model). \ and / diagonal stripes of equal energy grow mixed together | [Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}}) |
| \ , / | Orientations of the double diagonal stripes. With \, the stripes run down to the right; with /, up to the right | [Interactions and Patterns]({{< relref "/applications/models/interactions" >}}) |
| checker, vstripe, hstripe, vstripe2, hstripe2, checker2, dstripe2, dstripe2r | Names of patterns: checkerboard, vertical stripes, horizontal stripes, double vertical stripes, double horizontal stripes, 2 × 2 checkerboard, double diagonal stripes oriented \, double diagonal stripes oriented / | Same as above |

## Physical parameters

| Abbreviation or symbol | Meaning | Details |
| --- | --- | --- |
| $E$ | Local energy. The sum of the interactions with the surrounding crystal when a particle is placed at a site (the more negative, the more stable) | [Attachment and Detachment]({{< relref "/applications/models/attachment-detachment" >}}) |
| $kT$ | Temperature (multiplied by the Boltzmann constant). Same units as energy | Same as above |
| $\Delta\mu$ | Chemical potential difference. If positive, crystal forms more easily | Same as above |
| $\nu_{\mathrm{a}}$, $\nu_{\mathrm{d}}$ | Coefficients on the trial frequencies of attachment and detachment | Same as above |
| $\varepsilon_{\mathrm{AA}}$, $\varepsilon_{\mathrm{AB}}$, $\varepsilon_{\mathrm{BB}}$ | Energies of AA, AB, and BB pairs for each direction | [Interactions and Patterns]({{< relref "/applications/models/interactions" >}}) |
| $J$ | The part of the pair energy that determines the arrangement. $J > 0$ favors unlike neighbors | Same as above |
| $K$ | Strength of the 2 × 2 many-body term. $K < 0$ stabilizes diagonal stripes, $K > 0$ the 2 × 2 checkerboard | Same as above |
| $C$ | Strength of the ionic-like term of the Hückel rule. The strength that selects the arrangement | [Pseudo-Extended Hückel Rule]({{< relref "/applications/models/huckel-model" >}}) |
| $\alpha$, $K_{\mathrm{H}}$, $z$, $\tau$, $\sigma$, $\pi$ | Parameters of the Hückel rule (site energy, coefficient of the covalent-like term, charge, directional weights) | Same as above |

## Imesia action

| Abbreviation or symbol | Meaning | Details |
| --- | --- | --- |
| Action point | A place in the baseline model where an Imesia action can be inserted | [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}) |
| H numbers | Numbers (H1 to H9) given, in processing order, to the candidate places within one step of the baseline model where an action can be inserted. The list is in [Implementation of the Imesia Action]({{< relref "/applications/models/imesia-action" >}}). Only three of them, H2, H6, and H8, were used in the present calculations | Same as above |
| H2 | Action on the direction of diffusion. Changes the weights of which of the four directions a particle moves in | Same as above |
| H6 | Action on the attachment probability | Same as above |
| H8 | Action on the detachment probability | Same as above |
| R | Relation table. An Imesia that states for each direction "what relation (same or opposite species) the neighbor should have" | Same as above |
| T | Absolute-coordinate pattern. An Imesia that states "where on the board A or B should be" | Same as above |
| L | One instance of T. Horizontal stripes two rows wide (hstripe2) fixed to the board | Same as above |
| D_abs | One instance of T. The double diagonal stripes oriented \, fixed to the board down to the phase | Same as above |
| N | One instance of T. A fixed array in which A and B are arranged randomly, half each (a control) | Same as above |
| $q$ | The match. A number ($-1$ to $+1$) expressing how well a particle fits the Imesia (R or T). Corresponds to the degree of correspondence in ITAT | Same as above |
| $\lambda$ | Strength of the action. 0 means no action. Written `kappa` in the published code | Same as above |
| $a$, $b$ | Constants that determine the form of the action on probabilities. The factor is $\exp(\lambda(a + bq))$ | Same as above |
| Suppressing, scaling, and protecting types | Forms of the action on probabilities. The suppressing type only reduces attachment, the scaling type both increases and decreases, and the protecting type reduces the detachment of fitting particles | Same as above |
| $\epsilon$ | Strength of the control action A (uniform bias) on H2 | Same as above |

### Names of experimental conditions

| Name | Meaning |
| --- | --- |
| C, B, A (H2) | C is the action that draws particles toward directions fitting the relation table R, B the control that draws them toward directions with more crystal, and A the control that makes them flow in a fixed direction |
| Cs, Cx (H6) | Actions on attachment that refer to the relation table R. s is the suppressing type (suppress), x the scaling type (scale) |
| Bs (H6) | A control that suppresses attachment according to the number of surrounding crystal sites (suppressing type) |
| Lx, Ls, D_absx, D_abss, Nx (H6) | Actions on attachment that refer to the absolute-coordinate patterns L, D_abs, and N. x is the scaling type, s the suppressing type |
| E0 (H8) | A condition that does not act on detachment and only records detachments |
| L_protect, L_scale, N_scale (H8) | Actions on detachment that refer to the absolute-coordinate patterns L and N. protect is the protecting type, scale the scaling type |
| `_k*` | Suffix of a condition name. The value of the strength $\lambda$ (for example, `Cs_k2` means $\lambda = 2$) |

## Analysis

| Abbreviation or symbol | Meaning | Details |
| --- | --- | --- |
| h1, v1, h2, v2, du, dd | The six indicators. The average product of species with the horizontal neighbor, the vertical neighbor, the site two steps away horizontally, the site two steps away vertically, the diagonal neighbor in the / direction, and the diagonal neighbor in the \ direction | [Analysis Methods]({{< relref "/applications/models/analysis-methods" >}}) |
| $D$ | Orientation bias of diagonal stripes, $\mathrm{dd} - \mathrm{du}$. $+2$ when the whole crystal is \, $-2$ when it is /, 0 with no bias | Same as above |
| $\Gamma_{\mathrm{raw}}(r)$ | The ratio of pattern intensity compared with a crystal of the same shape filled with a perfect pattern. Summed over points within radius $r$ of the peaks | Same as above |
| G0, G5 | $\Gamma_{\mathrm{raw}}(0)$ and $\Gamma_{\mathrm{raw}}(5)$. G0 indicates phase alignment, and G5 the strength of the pattern including regions with shifted phase | Same as above |
| $\xi_{50}$ | Estimate of the size of phase-aligned regions | Same as above |
| $L_{\min}$ | Estimate of the smallest region size at which $\xi_{50}$ can be measured | Same as above |
| $M$ | The fraction of agreement when the unit cell is tiled over the whole board | Same as above |
| aligned | A run in which the whole crystal follows a single phase of a pattern | Same as above |
| full4 | The fraction of particles surrounded by crystal in all four directions. The smaller, the more branched the shape | Same as above |
