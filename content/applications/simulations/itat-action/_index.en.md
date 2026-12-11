---
title: "Results of the Imesia Action"
weight: 2
---

## How to read this page

This page summarizes, for each condition in [Experimental Design]({{< relref "/applications/experiments/experimental-design" >}}), the averages over 30 calculations (12 for condition E0, which only recorded data, in the experiment on the action on detachment).

The abbreviations used in the condition names are as follows. Details are in [Experimental Design]({{< relref "/applications/experiments/experimental-design" >}}) and [Abbreviations and Symbols]({{< relref "/applications/glossary" >}}).

| Abbreviation | Meaning |
| --- | --- |
| T1 | The baseline setting shared by all calculations. Diagonal stripes oriented \ and / with equal energy grow mixed together |
| H2, H6, H8 | Places where the action was inserted (action points). H2 is the direction of diffusion, H6 the attachment probability, and H8 the detachment probability. Of the numbers H1 to H9 given to the candidate action points in the processing order of one step, only these three were used in the present calculations |
| Relation table R | An Imesia that states for each direction "what relation the neighbor should have." Here, the relations of the double diagonal stripes oriented \ |
| Absolute-coordinate pattern T | An Imesia that states for each coordinate "where on the board A or B should be." Three of them: L (horizontal stripes two rows wide), D_abs (the double diagonal stripes oriented \ fixed down to the phase), and N (a random array, a control) |
| $\lambda$ | Strength of the action. 0 means no action |
| $q$ | The match, expressing whether a particle fits the Imesia. $+1$ means it fits, $-1$ that it does not |
| C, B (H2) | C is the action that draws particles toward directions fitting the relation table R, and B the control that draws them toward directions with more crystal |
| Cs, Cx, Bs (H6) | Actions on attachment that refer to the relation table R (s is the suppressing type, x the scaling type), and the control that suppresses attachment according to the number of surrounding crystal sites |
| Suppressing, scaling, and protecting types | Forms of the action on probabilities. The suppressing type suppresses non-fitting attachments, the scaling type increases fitting ones and decreases non-fitting ones, and the protecting type suppresses the detachment of fitting particles |
| E0, E1 (H8) | E0 is a condition that does not act on detachment and only records data; E1 are the conditions that act on the detachment probability |

The columns of the tables are as follows.

| Column | Meaning |
| --- | --- |
| Crystal | Average number of crystal particles (including the 16 in the seed crystal; 1016 particles in total) |
| $D$ | Average of the orientation bias of diagonal stripes, $\mathrm{dd} - \mathrm{du}$. dd is the degree to which the diagonal neighbor in the \ direction is of the same species, and du the same for the / direction (average product of species). $+2$ when the whole crystal is \, $-2$ when it is /, 0 with no bias |
| G0 (\), G5 (\) | Averages of $\Gamma_{\mathrm{raw}}(0)$ and $\Gamma_{\mathrm{raw}}(5)$ for the double diagonal stripes oriented \. $\Gamma_{\mathrm{raw}}(r)$ is the ratio of pattern intensity compared with a crystal of the same shape filled with a perfect pattern (summed over points within radius $r$ of the peaks in Fourier space). The effect of the crystal shape is cancelled |
| aligned (\) | Fraction of runs in which the whole crystal follows a single \ phase (runs with G0 of 0.5 or more and no regions with shifted phase found) |
| full4 | Average fraction of particles surrounded by crystal in all four directions. The smaller, the more branched the shape and the more gaps it has |

G0 expresses "how well the assignment of particle species follows a single \ phase," and G5 "how much \ pattern intensity there is, including the surroundings of the peaks (radius 5 points)." When G0 is low and G5 is high, the \ pattern is present but divided into regions with shifted phase ([Analysis Methods]({{< relref "/applications/models/analysis-methods" >}})).

Every number was obtained from the final state after 10000 steps. Even among the 30 runs of a single condition, the results vary.

![Representative crystals for four conditions](crystal_examples.png)

*Figure: representative examples for four conditions. For each condition, the run whose crystal size was closest to the median was chosen. From left: no action; H2 with the relation table R ($\lambda = 4$); H6 with the relation table R (suppressing type, $\lambda = 2$); H6 with the absolute-coordinate pattern T (diagonal stripes oriented \, scaling type, $\lambda = 4$). Red is A and blue is B in the crystal; particles in solution are omitted. Every panel shows the same 60 × 60-site region of the board. The four conditions differ in where the action was applied, its strength, and its form, so this is not a comparison that changes only one factor. Source: ITAT_crystallize_01 (CC BY 4.0).*

## Baseline (no action)

| Condition | Crystal | $D$ | G0 (\) | G5 (\) | aligned (\) | full4 |
| --- | --- | --- | --- | --- | --- | --- |
| No action | 786 | 0.11 | 0.21 | 0.50 | 0.07 | 0.54 |

\ and / regions are mixed, and there are also regions with shifted phase. For /, G0 is 0.16 and G5 is 0.45, almost the same as for \. The estimate $\xi_{50}$ of the size of the regions with shifted phase (obtained from the Fourier analysis; the larger it is, the larger the regions) could be measured in 23 of 30 runs for \ and 25 for /, with medians of 37 to 39.

## H2: direction of diffusion

| Condition | $\lambda$ | Crystal | $D$ | G0 (\) | G5 (\) | aligned (\) | full4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C (relation table R) | 0.5 | 806 | 1.51 | 0.37 | 0.85 | 0.03 | 0.55 |
| | 1 | 833 | 1.91 | 0.58 | 0.95 | 0.23 | 0.55 |
| | 2 | 880 | 1.96 | 0.43 | 0.97 | 0.10 | 0.54 |
| | 4 | 934 | 1.96 | 0.38 | 0.97 | 0.07 | 0.49 |
| B (attraction to the crystal) | 0.5 | 829 | $-0.07$ | 0.17 | 0.46 | 0.00 | 0.57 |
| | 1 | 863 | 0.23 | 0.25 | 0.53 | 0.00 | 0.59 |
| | 2 | 898 | $-0.08$ | 0.17 | 0.45 | 0.00 | 0.62 |
| | 4 | 945 | 0.41 | 0.22 | 0.58 | 0.00 | 0.62 |

- **The orientation was selected**: with C, which refers to the relation table R, $D$ became strongly positive from $\lambda = 0.5$ and almost 2 for $\lambda \ge 1$. The / regions almost disappeared, and G5 (\) reached 0.95 or more.
- **The phase was not aligned**: G0 (\) stayed at 0.4 to 0.6, and the runs in which the whole crystal followed a single phase were 3 to 23%. Regions with shifted phase remain within the \ regions. Increasing $\lambda$ did not increase aligned.
- **The control B did not select an orientation**: with B, which draws particles toward places with more crystal, $D$ stayed near 0. The crystal increased just as with C, so the selection of orientation by C can be read as due to the content of the relation table R and not to particles gathering near the crystal.
- The amount of crystal increased with $\lambda$ for both C and B. This is thought to be because particles were drawn near the crystal and had more chances to attach.

## H6: attachment probability (relation table R)

| Condition | $\lambda$ | Crystal | $D$ | G0 (\) | G5 (\) | aligned (\) | full4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cs (suppressing) | 0.5 | 716 | 1.37 | 0.47 | 0.82 | 0.13 | 0.61 |
| | 1 | 665 | 1.92 | 0.58 | 0.95 | 0.37 | 0.67 |
| | 2 | 457 | 1.84 | 0.78 | 0.90 | 0.70 | 0.72 |
| | 4 | 17 | 0.23 | 0.18 | 0.19 | 0.00 | 0.28 |
| Cx (scaling) | 0.5 | 784 | 0.84 | 0.28 | 0.67 | 0.03 | 0.54 |
| | 1 | 785 | 1.50 | 0.44 | 0.84 | 0.10 | 0.54 |
| | 2 | 786 | 1.94 | 0.42 | 0.95 | 0.03 | 0.55 |
| | 4 | 793 | 1.95 | 0.62 | 0.96 | 0.33 | 0.54 |
| Bs (control, suppressing) | 0.5 | 727 | 0.06 | 0.21 | 0.49 | 0.03 | 0.61 |
| | 1 | 677 | 0.34 | 0.28 | 0.55 | 0.03 | 0.66 |
| | 2 | 522 | 0.09 | 0.26 | 0.48 | 0.03 | 0.75 |
| | 4 | 27 | 0.12 | 0.19 | 0.20 | 0.00 | 0.31 |

- **The orientation was selected**: for both Cs and Cx, there were conditions in which $D$ became almost 2.
- **With the suppressing type, the stronger the action, the more the phase was also aligned, but the smaller the crystal became**: with Cs, aligned increased with $\lambda$ to 13%, 37%, and 70%. On the other hand, since it lowers the attachment probability overall, the crystal decreased to 716, 665, and 457 particles, and at $\lambda = 4$ it hardly grew from the seed crystal (17 particles).
- **With the scaling type, the amount of crystal did not change**: in T1, the attachment probability of particles fitting the pattern is already 1, so the scaling type acts mainly on the side of reducing non-fitting attachments. The amount of crystal was almost the same as without an action. aligned was 33% at $\lambda = 4$.
- **The control Bs did not select an orientation**: with Bs, which suppresses attachment according to the number of surrounding crystal sites, $D$ stayed near 0, and the crystal decreased just as with Cs. Whether the phase alignment with Cs was due only to the crystal becoming smaller cannot be separated by this comparison alone ([Limitations and Future Work]({{< relref "/applications/simulations/limitations" >}})).

## H6 + T: attachment probability (absolute-coordinate pattern)

| Condition | $\lambda$ | Crystal | $D$ | G0 (\) | G5 (\) | aligned (\) | full4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D_abs (\, scaling) | 0.5 | 758 | 0.41 | 0.32 | 0.57 | 0.07 | 0.56 |
| | 1 | 762 | 1.48 | 0.64 | 0.82 | 0.23 | 0.54 |
| | 2 | 773 | 1.92 | 0.95 | 0.95 | 0.97 | 0.52 |
| | 4 | 775 | 1.94 | 0.96 | 0.96 | 1.00 | 0.54 |
| D_abs (\, suppressing) | 0.5 | 756 | 1.27 | 0.63 | 0.78 | 0.37 | 0.55 |
| | 1 | 777 | 1.93 | 0.95 | 0.95 | 0.97 | 0.53 |
| | 2 | 779 | 1.94 | 0.96 | 0.96 | 1.00 | 0.54 |

- **Both the orientation and the phase were selected**: with D_abs, which specifies the phase as well, for $\lambda \ge 2$ with the scaling type and $\lambda \ge 1$ with the suppressing type, the whole crystal followed a single \ phase in 97 to 100% of runs (G0 0.95 to 0.96). The amount of crystal was almost the same as without an action.
- In this respect, the result clearly differs from H2 and H6 with the relation table R (which specifies only the orientation and not the phase).

**Horizontal stripes L and random array N**

| Condition | $\lambda$ | Crystal | $D$ | $\Gamma_{\mathrm{raw}}(0)$ for horizontal stripes | full4 |
| --- | --- | --- | --- | --- | --- |
| L (scaling) | 0.5 | 755 | $-0.10$ | 0.00 | 0.57 |
| | 1 | 694 | 0.16 | 0.00 | 0.59 |
| | 2 | 534 | $-0.09$ | 0.02 | 0.59 |
| | 4 | 126 | $-0.02$ | 0.20 | 0.45 |
| L (suppressing) | 0.5 | 690 | $-0.24$ | 0.00 | 0.60 |
| | 1 | 547 | 0.05 | 0.02 | 0.58 |
| | 2 | 134 | 0.05 | 0.19 | 0.47 |
| N (scaling) | 0.5 | 747 | 0.35 | 0.01 or less | 0.58 |
| | 1 | 698 | 0.19 | 0.01 or less | 0.59 |
| | 2 | 553 | 0.42 | 0.01 or less | 0.58 |
| | 4 | 150 | 0.52 | 0.01 or less | 0.40 |

- **The horizontal stripes did not grow**: when the horizontal stripes L, which T1 does not create by itself, acted on the attachment probability, the stronger the action, the smaller the crystal became (126 particles with the scaling type at $\lambda = 4$), and it did not take the horizontal-stripe pattern. The $\Gamma_{\mathrm{raw}}(0)$ for horizontal stripes was at most about 0.2, and even that was under conditions where the crystal was very small.
- With N too, the stronger the action, the smaller the crystal became.
- The actions of L and N did not select between the \ and / orientations ($D$ roughly 0 to 0.5).

## H8: detachment probability (absolute-coordinate pattern)

**E0 (observation only)**

L of H6 + T (scaling type, $\lambda = 1, 2$) was reproduced, and detachments were recorded. Particles fitting L ($q = +1$) dissolved at 2.5 to 6 times the rate of non-fitting particles ($q = -1$) (1.10% vs. 0.43% at $\lambda = 1$, and 2.18% vs. 0.35% at $\lambda = 2$; number of detachments / number of detachment trials). Since there is no action on detachment, this is a difference in the physics of T1 itself. Arrangements fitting the horizontal stripes are unstable under the interactions of T1, and can be read as dissolving back even after attaching.

**E1 (action on detachment only)**

| Condition | $\lambda$ | Crystal | $D$ | $\Gamma_{\mathrm{raw}}(0)$ for horizontal stripes | Whole-board match for horizontal stripes | full4 |
| --- | --- | --- | --- | --- | --- | --- |
| L (protecting) | 0.5 | 858 | 0.01 | 0.01 | 0.54 | 0.45 |
| | 1 | 923 | $-0.03$ | 0.04 | 0.60 | 0.35 |
| | 2 | 986 | $-0.02$ | 0.38 | 0.81 | 0.18 |
| L (scaling) | 0.5 | 791 | 0.02 | 0.00 | 0.53 | 0.54 |
| | 1 | 802 | $-0.11$ | 0.02 | 0.57 | 0.50 |
| | 2 | 845 | 0.03 | 0.21 | 0.73 | 0.39 |
| | 4 | 970 | $-0.01$ | 0.90 | 0.97 | 0.07 |
| N (scaling) | 0.5 | 788 | 0.03 | 0.00 | 0.51 | 0.53 |
| | 1 | 794 | 0.33 | 0.00 | 0.51 | 0.50 |
| | 2 | 863 | $-0.09$ | 0.00 | 0.51 | 0.34 |
| | 4 | 974 | 0.02 | 0.00 | 0.51 | 0.12 |

"Whole-board match for horizontal stripes" is the maximum fraction of agreement, at the sites where there is crystal, when the horizontal-stripe cell is tiled over the whole board in one phase (about 0.5 if random).

- **The assignment of particles followed the horizontal stripes**: with the scaling type of L at $\lambda = 4$, the $\Gamma_{\mathrm{raw}}(0)$ for horizontal stripes was 0.90 and the whole-board match 0.97, and in all 30 runs the whole crystal followed a single phase of the horizontal stripes (aligned). The horizontal-stripe assignment that did not grow under the action on attachment (H6 + T) was realized under the action on detachment.
- **However, the horizontal-stripe pattern is not visible**: the crystals under the same condition were dendritic, with branches 1 to 2 sites wide extending diagonally or splitting in V shapes (full4 0.07). The species of each crystal particle almost matches the species assigned to its row, but because the branches are fragmented, no continuous horizontal layers formed. It cannot be said that "a horizontally striped crystal formed."
- **The crystal increased and its shape became branched**: since the action reduces detachment, the crystal increased with $\lambda$ (under some conditions almost all of the solution became crystal), and full4 became smaller. This is thought to be because fitting particles almost stopped dissolving, and the process of rearranging the arrangement through repeated attachment and dissolution stopped.
- **With N, too, the assignment is transferred, but there is no order**: with the scaling type of N at $\lambda = 4$, the species of the crystal particles also almost followed the assignment of N (the average product of the particle species $s$ and the value of T at that site was 0.98, according to the development records). The crystal increased and became branched, but since N has no periodic order, no order of any pattern appeared. The orientational order of \ and / also almost disappeared (G0 (\) 0.01, G5 (\) 0.16).

## Additional calculations: action A (uniform bias) on H2

| Condition | Bias strength $\epsilon$ | Crystal | Mean $x$ of A in solution | Mean $x$ of B in solution | Fraction of A in the crystal |
| --- | --- | --- | --- | --- | --- |
| No action | | 779 | 49.5 | 47.7 | 0.50 |
| same (both A and B to the right) | 0.5, 1 | 16 to 17 | 94 to 95 | 94 | 0.49 |
| opposite (A to the right, B to the left) | 0.5, 1 | 16 | 97 | 2 | 0.49 |
| same | 0.005 | 791 | 60.2 | 59.5 | 0.50 |
| | 0.01 | 749 | 67.9 | 67.4 | 0.50 |
| | 0.02 | 647 | 78.7 | 78.1 | 0.51 |
| opposite | 0.005 | 780 | 62.2 | 37.5 | 0.50 |
| | 0.01 | 721 | 71.1 | 29.2 | 0.50 |
| | 0.02 | 590 | 79.7 | 19.6 | 0.50 |

Each value is the average of 10 runs per condition.

- $\epsilon = 0.5, 1$ were too strong. The solution was swept against the wall within a few hundred steps, and the crystal hardly grew from the seed crystal (16 particles).
- With weak $\epsilon$, the stronger the flow, the less crystal there was. With opposite, A and B separated to the left and right in the solution, but the fraction of A in the crystal remained 0.50.
- A flow carrying no information about the pattern did not select a crystal pattern. The 10-run average of $D$ varied between $-0.6$ and $+0.7$, with no consistent trend.
