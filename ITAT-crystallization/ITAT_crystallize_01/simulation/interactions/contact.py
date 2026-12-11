import numpy as np

from simulation.config import DIRECTIONS


def count_direct_neighbors(crystal, r, c, particle):
    """(r, c) の第1近接にある同種・異種の結晶粒子数。"""
    same = 0
    diff = 0
    n_rows, n_cols = crystal.shape

    for dr, dc in DIRECTIONS:
        nr = r + dr
        nc = c + dc

        if nr < 0 or nr >= n_rows or nc < 0 or nc >= n_cols:
            continue

        if crystal[nr, nc] == particle:
            same += 1
        elif crystal[nr, nc] == -particle:
            diff += 1

    return same, diff


def neighbor_count(mask):
    """各サイトの第1近接にある True の数(境界の外は False 扱い)。"""
    m = mask.astype(np.int8)
    count = np.zeros(mask.shape, dtype=np.int8)
    count[1:, :] += m[:-1, :]
    count[:-1, :] += m[1:, :]
    count[:, 1:] += m[:, :-1]
    count[:, :-1] += m[:, 1:]
    return count


def exposed_map(crystal):
    """各サイトの露出面の数(第1近接のうち結晶でない方向。境界の外も露出扱い)。"""
    return len(DIRECTIONS) - neighbor_count(crystal != 0)


def count_exposed(crystal, r, c):
    return int(exposed_map(crystal)[r, c])


def surface_mask(crystal, seed):
    """seed を除く、露出面を持つ結晶サイト。"""
    return (crystal != 0) & ~seed & (exposed_map(crystal) > 0)


def count_surface_particles(crystal, seed):
    return int(np.sum(surface_mask(crystal, seed)))


# 今後の候補:
# count_second_neighbors()
# count_kink()
# count_step()
# surface_curvature()
