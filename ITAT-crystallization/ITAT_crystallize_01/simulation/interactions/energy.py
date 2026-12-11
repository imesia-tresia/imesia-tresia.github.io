import numpy as np

from simulation.config import SPECIES_A, SPECIES_B


def compile_interactions(table):
    """相互作用表を (dr, dc, AA, AB, BB) のタプル列に変換する(計算の高速化用)。

    表の vector は数学の (dx, dy)。内部の配列は arr[r, c] = arr[y, x] なので (dr, dc) = (dy, dx)。
    """
    compiled = []
    for shell in table.values():
        for direction in shell.values():
            dx, dy = direction["vector"]
            compiled.append((dy, dx, direction["AA"], direction["AB"], direction["BB"]))
    return compiled


def local_energy(crystal, r, c, particle, compiled):
    """配列の (r, c) に particle を置いたときの、周囲の結晶との相互作用エネルギーの和。"""
    energy = 0.0
    contact = 0
    n_rows, n_cols = crystal.shape

    for dr, dc, aa, ab, bb in compiled:
        nr = r + dr
        nc = c + dc

        if nr < 0 or nr >= n_rows or nc < 0 or nc >= n_cols:
            continue

        neighbor = crystal[nr, nc]
        if neighbor == 0:
            continue

        if neighbor != particle:
            energy += ab
        elif particle == SPECIES_A:
            energy += aa
        else:
            energy += bb
        contact += 1

    return energy, contact


def describe_interactions(table):
    """相互作用表を見やすい文字列にする。"""
    lines = [f"{'shell':<9}{'direction':<11}{'(dx, dy)':<10}{'AA':>8}{'AB':>8}{'BB':>8}"]
    for shell_name, shell in table.items():
        for name, d in shell.items():
            lines.append(
                f"{shell_name:<9}{name:<11}{str(d['vector']):<10}"
                f"{d['AA']:>8.2f}{d['AB']:>8.2f}{d['BB']:>8.2f}"
            )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# legacy モデル(ver1.1.02 まで)の確率関数。戻り値は [0, 100] の百分率
# ---------------------------------------------------------------------------
def calc_crystallization_probability(energy, beta, e0):
    return 100 / (1 + np.exp(beta * (energy - e0)))


def calc_dissolution_probability(energy, beta, e0):
    return 100 / (1 + np.exp(-beta * (energy - e0)))


def contact_bonus(contact, alpha):
    return 1 + alpha * contact


def exposed_bonus(exposed, gamma):
    return exposed ** gamma


def contact_penalty(contact, alpha):
    return 1 / (1 + alpha * contact)
