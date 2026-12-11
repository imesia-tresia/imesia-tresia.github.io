---
title: "Analysis Methods"
weight: 7
---

## What we want to measure

For a grown crystal, we want to know three things.

1. **Which pattern it is**: diagonal stripes, a checkerboard, or horizontal stripes. For diagonal stripes, whether they are oriented \ or /.
2. **Whether the phase is aligned**: even within the same pattern, regions (domains) whose stripes are shifted by one site may be connected together. We want to distinguish whether the whole crystal follows a single phase or is a patchwork of regions with shifted phases.
3. **Shape**: whether the crystal is a compact lump or a branched, dendritic form.

No single indicator measures all three at once, so methods with different properties are combined. All methods use only the crystal array at the end of the run (`crystal`). The analysis code is in `simulation/analysis/` of the published code, and detailed definitions are in `docs/analysis.md`.

## Six indicators and pattern classification

**Implementation** (`simulation/analysis/order.py`)

With A in the crystal as $s = +1$ and B as $s = -1$, the average product of species is taken over pairs of crystal sites separated by a vector $\mathbf{d}$.

$$
\Gamma(\mathbf{d}) = \frac{1}{N_{\mathbf{d}}} \sum_{\mathbf{r}} s(\mathbf{r})\, s(\mathbf{r} + \mathbf{d})
$$

$N_{\mathbf{d}}$ is the number of pairs whose two ends are both crystal. $+1$ means like species always line up in that direction, $-1$ that unlike species always do, and 0 that it is half and half. This is computed for the following six vectors.

| Indicator | h1 | v1 | h2 | v2 | du | dd |
| --- | --- | --- | --- | --- | --- | --- |
| $(dx, dy)$ | $(1, 0)$ | $(0, 1)$ | $(2, 0)$ | $(0, 2)$ | $(1, 1)$ (/) | $(1, -1)$ (\) |

Each pattern has fixed ideal values of the six indicators, so the pattern closest to the computed values (with the smallest Euclidean distance) is taken as the crystal's pattern. There are 11 candidates: checkerboard, vertical stripes, horizontal stripes, double vertical stripes, double horizontal stripes, 2 × 2 checkerboard, 3 × 3 checkerboard, double diagonal stripes oriented \ and /, a state in which A and B separate into clumps, and a state without arrangement.

For the double diagonal stripes oriented \, du $= -1$ and dd $= +1$; for those oriented /, du $= +1$ and dd $= -1$. The orientation bias of diagonal stripes is therefore expressed by

$$
D = \mathrm{dd} - \mathrm{du}
$$

$D = +2$ means the whole crystal is oriented \, $D = -2$ that it is oriented /, and $D \approx 0$ that there is no orientation bias.

**Local classification**: the crystal is divided into 8 × 8 windows (overlapping, shifted by four sites), the pattern is classified for each window that is at least 75% filled with crystal, and the fraction of windows for each pattern is reported.

**What it captures and what it cannot**

- It is fast to compute, and the type of pattern and the orientation bias of diagonal stripes can each be expressed as a single number.
- When \ and / are mixed half and half, du and dd cancel out and the overall classification becomes 2 × 2 checkerboard. This must be checked with the local classification and images. Even in the local classification, windows straddling a \ / boundary are classified as 2 × 2 checkerboard.
- Regions of the same pattern with shifted phase change the values only through the pairs at their boundaries, so they can hardly be distinguished.
- Since only distances up to 2 (and diagonal neighbors) are looked at, differences in longer periods cannot be distinguished. A pattern not among the candidates is also classified under the name of the closest candidate.

## Unit-cell matching

**Implementation** (`simulation/analysis/unitcell.py`)

The smallest repeating unit of a pattern (the unit cell) is registered, and we check how much of it is found in the crystal. There are two methods.

- **Local-window method**: a window the same size as the cell is placed at every position on the board, and we record with which phase of the cell (shifted by how much) the arrangement in the window matches exactly. From the fraction of neighboring windows that also match in the same phase (continuity), we see how far regions of the same phase extend.
- **Whole-board method**: the cell is tiled over the whole board in one phase, and the matching fraction $M[k]$ is computed only where there is crystal. If the largest $M$ over the phases $k$ is close to 1, the whole crystal follows that single phase.

**What it captures and what it cannot**

- The whole-board method directly measures agreement with an absolute-coordinate pattern T (whose phase is fixed).
- Small cells also match parts of other structures. For example, even in a \ crystal, half of each vertically adjacent pair is unlike, so about half of the windows for a 1 × 2 horizontal-stripe cell match. A pattern cannot be decided from cell matching alone.
- In the whole-board method, if there are two regions with A and B swapped, each covering half, $M$ is 0.5 for every phase, which cannot be distinguished from a random arrangement.

## Two-dimensional Fourier analysis

**Implementation** (`simulation/analysis/fourier.py`, `fourier_features.py`)

The crystal image (A $= +1$, B $= -1$, empty $= 0$) is Fourier-transformed in two dimensions, and the intensity

$$
S(\mathbf{k}) = \frac{|F(\mathbf{k})|^2}{n_{\mathrm{sites}}}
$$

is computed. $n_{\mathrm{sites}}$ is the number of crystal particles, and $\mathbf{k}$ is the number of periods per site (from $-0.5$ to $0.5$). A periodic pattern produces sharp peaks at fixed positions. For example, the double diagonal stripes oriented \ have peaks at $(k_x, k_y) = (1/4, 1/4)$ and $(-1/4, -1/4)$ (perpendicular to the stripes), those oriented / at $(1/4, -1/4)$ and $(-1/4, 1/4)$, and the 2 × 2 checkerboard at all four.

**What it captures and what it cannot**

- The period and orientation of a pattern can be seen without being limited by a window size.
- The image is the product of "where the crystal is (its shape)" and "the arrangement," so the spectrum is the arrangement's peaks blurred by the spectrum of the shape. Irregular shape, regions with shifted phase, and substituted particles all weaken and broaden the peaks. Intensity alone cannot distinguish these three.

## Γ_raw(r): shape-cancelled phase alignment

**Implementation** (`simulation/analysis/fourier_disorder.py`)

To cancel the effect of shape, a **board in which the same crystal shape is filled with a perfect pattern** is created as a reference, and its spectrum $S_{\mathrm{ref}}$ is compared with the actual spectrum $S_{\mathrm{obs}}$. With $K_r$ the set of points within radius $r$ around the pattern's peak positions $\mathbf{K}$, we define

$$
\Gamma_{\mathrm{raw}}(r) = \frac{\sum_{K_r} S_{\mathrm{obs}}}{\sum_{K_r} \langle S_{\mathrm{ref}} \rangle}
$$

$\langle S_{\mathrm{ref}} \rangle$ is the average over all phases of the perfect pattern.

- Whatever the shape, if the arrangement is perfect, $\Gamma_{\mathrm{raw}}(r) = 1$. Vacancies are also included in the reference, so it stays at 1.
- If each particle is independently replaced by the opposite species with probability $p$, then $\Gamma_{\mathrm{raw}}(0) = (1 - 2p)^2$.
- If there are regions with shifted phase, the intensity at the center of the peak cancels out and $\Gamma_{\mathrm{raw}}(0)$ drops, while the intensity moves to the surroundings of the peak. As the radius $r$ is widened, $\Gamma_{\mathrm{raw}}(r)$ recovers; the smaller the regions, the farther it must be widened before it recovers.

In the present summaries, $\Gamma_{\mathrm{raw}}(0)$ (G0) and $\Gamma_{\mathrm{raw}}(5)$ (G5) are mainly used.

## ξ_50: an estimate of the size of phase-aligned regions

**Implementation** (`simulation/analysis/fourier_xi.py`)

With $r_{50}$ the radius at which $\Gamma_{\mathrm{raw}}(r)$ reaches half of its recovery from the value at $r = 0$ to the value at the endpoint, we define

$$
\xi_{50} = \frac{N}{r_{50}}
$$

($N = 100$ is the side of the board). The larger the regions, the larger $\xi_{50}$. The endpoint is taken as "the radius just before the chance level (the value obtained even for a random arrangement) exceeds 0.1" (endpoint B). Tests on artificial boards showed that the ratio $c = L/\xi_{50}$ between the region size $L$ and $\xi_{50}$ is 0.38 to 0.49 for tiled, Voronoi, and alternating-band regions, and 0.21 to 0.35 for bands with random phases. Since the ratio depends on the morphology, $\xi_{50}$ is recorded as is and converted to $L$ only when the morphology is known.

**Estimate of the measurement floor**: if the regions are too small, the recovery is buried in the chance level and cannot be measured. An estimate of this boundary is $L_{\min} = c\, k\, N / r_c$. Here $c = 0.44$ is a typical value of the ratio $L/\xi_{50}$ above, $k = 1.80$ is a typical ratio of the radius reaching 80% of the recovery to the radius reaching half (obtained on artificial boards), and $r_c$ is, for each board, the radius just before the chance level exceeds 0.1. In the present calculations, it was about 7 for compact crystals and 8 to 10 for the dendritic crystals grown under the action on the detachment probability (H8). This is not a strict detection limit, but an estimate of whether each board can be analyzed.

## Categories used in the summaries

When summarizing results by condition, each run was assigned, for each pattern, to one of the following categories. The categories are aids for reading the results, not new indicators.

| Category | Condition | Meaning |
| --- | --- | --- |
| aligned | $\Gamma_{\mathrm{raw}}(0) \ge 0.5$ (provisional) and no recovery up to endpoint B | The assignment of particle species follows a single phase of that pattern |
| domains | $\xi_{50}$ was measured without problems | There are regions with shifted phase, and an estimate of their size was measured |
| chance | The recovery was buried in the chance level | The pattern is absent, or its regions are smaller than $L_{\min}$ |
| weak | Anything else | The pattern is weak or absent |

> [!NOTE]
> Because $\Gamma_{\mathrm{raw}}$ cancels the shape, aligned does not mean that "continuous stripes or layers are visible." Even if the assignment of particles follows a phase, the stripes appear only in fragments when the crystal is branched. The shape is checked with the fraction of particles surrounded by crystal in all four directions (full4) and other measures, together with images.

## Indicators not adopted

Some indicators were examined but not used for the present conclusions.

- **Peak width σ**: its value changed greatly with the integration range, and for small regions it saturated and did not respond to the region size.
- **Integral breadth β**: it became the product of the recovery of $\Gamma_{\mathrm{raw}}(r)$ and the shape, and carried no independent information.
- **Other endpoint definitions for ξ_50**: in some cases the solution was not unique or depended on the initial value.

## Validation on artificial boards and its limits

Each method was checked on artificial boards with known answers (perfect patterns, boards with only the shape changed, boards with substituted particles, boards with vacancies, and boards with arrays of regions with shifted phase). The validation code is in `checks/` of the published code. However, artificial boards are disordered differently from the crystals in the actual calculations. In particular, the behavior when the shapes of regions with shifted phase, the clustering of substituted particles, and dendritic shapes are combined has not been fully checked on artificial boards. The policy is to revise the methods when a concrete problem is found in applying them to the actual calculations.
