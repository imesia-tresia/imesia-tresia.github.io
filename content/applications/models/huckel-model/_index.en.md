---
title: "Pseudo-Extended Hückel Rule"
weight: 5
---

## Position of this rule

The interaction table can be written by hand, but it needs as many values as there are directions and shells, and its relation to the patterns is hard to see. We therefore prepared a rule that generates the interaction table from a small number of parameters. It borrows only the form of the extended Hückel method in molecular orbital theory (a bonding term proportional to overlap) and of the dependence of bond strength on the orientation of p orbitals (the Slater–Koster-type division into $\sigma$ and $\pi$). Since no quantum-chemical calculation is performed, we call it "pseudo."

## Formula

**Implementation** (`simulation/interactions/huckel.py`)

The energy of a pair of species $i$ and $j$ separated by direction $\mathbf{d}$ (of length $r$) is given by the following formula.

$$
\varepsilon_{ij}(\mathbf{d}) = R(r)\, K_{\mathrm{H}}\, \frac{\alpha_i + \alpha_j}{2} + C\, z_i z_j\, \tau(\mathbf{d})
$$

$$
R(r) = e^{-(r-1)/r_0}, \qquad
\tau(\mathbf{d}) = \cos^2\theta\ \sigma_{\mathrm{shell}} + \sin^2\theta\ \pi_{\mathrm{shell}}
$$

| Symbol | Name in code | Meaning | Default |
| --- | --- | --- | --- |
| $\alpha_i$ | `alpha` | Site energy for each species (negative means bonding) | $-2.5$ for both A and B |
| $K_{\mathrm{H}}$ | `K` | Coefficient of the covalent-like term | 1 |
| $r_0$ | `decay` | Length over which the overlap decays with distance (decay length) | 1 |
| $z_i$ | `charge` | Charge of each species | A $= +1$, B $= -1$ |
| $C$ | `C` | Strength of the ionic-like term | 7.5 |
| $\theta$ | (computed from `angle_deg`) | Angle between direction $\mathbf{d}$ and the orbital axis | |
| `angle_deg` | `angle_deg` | Orientation of the orbital axis (counterclockwise from $+x$; 0 = horizontal, 90 = vertical, 45 = /, $-45$ = \) | 0 |
| $\sigma$, $\pi$ | `sigma`, `pi` | Weights for each shell along the axis and perpendicular to it | |

$K_{\mathrm{H}}$ is different from the $K$ of the many-body term.

### Roles of the two terms

In the first term (the covalent-like term), the AB value is always the average of the AA and BB values. If A and B have the same site energy, it does not depend on the partner's species. Therefore it does not contribute to $J$ in the [decomposition of the pair interaction]({{< relref "/applications/models/interactions" >}}); it only sets the overall binding strength of the crystal and which of A and B attaches more easily.

The second term (the ionic-like term) decides the arrangement. When the charges are $\pm 1$,

$$
J = \frac{\varepsilon_{\mathrm{AA}} + \varepsilon_{\mathrm{BB}} - 2\varepsilon_{\mathrm{AB}}}{4} = \frac{C\,\tau\,(z_{\mathrm{A}} - z_{\mathrm{B}})^2}{4} = C\,\tau
$$

In directions with $\tau > 0$, unlike species prefer to be neighbors; in directions with $\tau < 0$, like species prefer to line up; and in directions with $\tau = 0$, the arrangement does not matter (for the sign convention, see the NOTE in [Interactions and Patterns]({{< relref "/applications/models/interactions" >}})).

### How the parameters act

- Changing the signs of $\sigma$ and $\pi$ changes which relation is preferred along the axis and perpendicular to it. For example, with $\sigma = -1$ and $\pi = +1$ in the nearest-neighbor shell and a vertical axis, like species line up vertically and unlike species alternate horizontally, giving vertical stripes.
- Even if the axis is set to $\pm 45^\circ$, the nearest-neighbor and second shells have only vertical and horizontal directions, so $\cos^2\theta = \sin^2\theta = 1/2$ and the distinction between directions disappears. Only the diagonal shell can distinguish the orientations of diagonal patterns (\ and /).
- $C$ is the strength with which the arrangement is selected. Increasing $C$ or lowering the temperature $kT$ makes pattern selection stricter.

## Presets

A set of parameters is prepared as a preset for each pattern. All of them use the default values of $\alpha$, $K_{\mathrm{H}}$, and the charges.

| Preset | Shells | Axis | $\sigma$ | $\pi$ | Resulting pattern |
| --- | --- | --- | --- | --- | --- |
| checker | first | 0 | first: 1 | first: 1 | Checkerboard |
| vstripe | first | 90 | first: $-1$ | first: 1 | Vertical stripes |
| hstripe | first | 0 | first: $-1$ | first: 1 | Horizontal stripes |
| vstripe2 | first, second | 90 | first: $-1$, second: 0 | first: 0, second: 1 | Double vertical stripes |
| hstripe2 | first, second | 0 | first: $-1$, second: 0 | first: 0, second: 1 | Double horizontal stripes |
| checker2 | first, second | 0 | first: 0, second: 1 | first: 0, second: 1 | 2 × 2 checkerboard (requires the many-body term) |
| dstripe2 | first, second, diagonal | $-45$ | first: 0, second: 1, diagonal: $-1$ | first: 0, second: 1, diagonal: 1 | Double diagonal stripes oriented \ |
| dstripe2r | first, second, diagonal | 45 | Same as above | Same as above | Double diagonal stripes oriented / |

With pair interactions alone, the checker2 preset gives the 2 × 2 checkerboard and the double diagonal stripes the same energy ([Interactions and Patterns]({{< relref "/applications/models/interactions" >}})). To select the 2 × 2 checkerboard, a 2 × 2 many-body term with $K > 0$ is added; to select the double diagonal stripes, one with $K < 0$.

> [!NOTE]
> The default $C$ is 7.5, but the baseline setting T1 shared by all experiments ([Initial Conditions]({{< relref "/applications/experiments/initial-conditions" >}})) uses the checker2 preset with $C$ changed to 5. Some numerical examples in the development documentation (`docs/model.md`) use $C = 7.5$, so take care when comparing them with the values for T1.

## Computing the values for T1

In T1 (checker2, $C = 5$), the nearest-neighbor shell has $\sigma = \pi = 0$, so $\tau = 0$ and only the covalent-like term remains: $\varepsilon = R(1) \cdot 1 \cdot (-2.5) = -2.5$. In the second shell (distance 2), $R(2) = e^{-1} \approx 0.368$, so the covalent-like term is $-0.92$. Since $\tau = 1$, the ionic-like term is $+5$ for like pairs and $-5$ for unlike pairs. Together, AA and BB are $+4.08$ and AB is $-5.92$.

**Interpretation**

The physical meaning given to the parameters is only a way of picturing how the patterns are made. The values of $\alpha$ and $C$ are not matched to those of real materials.
