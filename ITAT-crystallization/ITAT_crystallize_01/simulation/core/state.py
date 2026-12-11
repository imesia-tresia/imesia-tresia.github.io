"""シミュレーションの状態(配列)と、それを作る低レベル関数。

配列は arr[r, c] = arr[y, x](行 r = y: 上が +, 列 c = x: 右が +)。
"""
from dataclasses import dataclass

import numpy as np

from simulation.config import ADSORBED, CRYSTAL, FREE, SPECIES_A, SPECIES_B


@dataclass
class SimulationState:
    grid: np.ndarray            # 自由粒子 (A=+1, B=-1, 空=0)
    crystal: np.ndarray         # 結晶   (A=+1, B=-1, 空=0)
    seed: np.ndarray            # 溶けない核 (bool)
    particle_state: np.ndarray  # FREE / ADSORBED / CRYSTAL

    @property
    def size(self):
        return self.grid.shape[0]

    def display(self):
        """表示・保存用の値: 結晶 ±2, 自由粒子 ±1, 空 0"""
        return self.grid + 2 * self.crystal

    def counts(self):
        return {
            "free_A": int(np.sum(self.grid == SPECIES_A)),
            "free_B": int(np.sum(self.grid == SPECIES_B)),
            "crystal_A": int(np.sum(self.crystal == SPECIES_A)),
            "crystal_B": int(np.sum(self.crystal == SPECIES_B)),
        }

    def check_consistency(self):
        """配列同士の整合性を確認する(デバッグ・テスト用)。"""
        g, c, ps = self.grid, self.crystal, self.particle_state
        assert not np.any((g != 0) & (c != 0)), "自由粒子と結晶が重なっている"
        assert np.all(ps[c != 0] == CRYSTAL), "結晶サイトの状態が CRYSTAL でない"
        assert np.all(np.isin(ps[g != 0], (FREE, ADSORBED))), "自由粒子の状態が不正"
        assert np.all(ps[(g == 0) & (c == 0)] == FREE), "空きサイトに状態が残っている"
        assert np.all(c[self.seed] != 0), "seed が消えている"


# ---------------------------------------------------------------------------
# seed
# ---------------------------------------------------------------------------
# i = 種の中での x(横, 右が +), j = y(縦, 上が +)。True のとき A
SEED_PATTERNS = {
    "checker": lambda i, j: (i + j) % 2 == 0,
    "vstripe": lambda i, j: i % 2 == 0,        # 縦縞(1列ごと)
    "hstripe": lambda i, j: j % 2 == 0,        # 横縞(1行ごと)
    "vstripe2": lambda i, j: i % 4 < 2,        # 二列縦縞
    "hstripe2": lambda i, j: j % 4 < 2,        # 二行横縞
    "checker2": lambda i, j: (i // 2 + j // 2) % 2 == 0,   # 2×2 市松
    "checker3": lambda i, j: (i // 3 + j // 3) % 2 == 0,   # 3×3 市松
    "dstripe2": lambda i, j: (i + j) % 4 < 2,              # 斜め二列縞 \ 向き(x+y 一定の線)
    "dstripe2r": lambda i, j: (i - j) % 4 < 2,             # 斜め二列縞 / 向き(x-y 一定の線)
}
SEED_ALIASES = {"layer": "hstripe2", "aabb": "vstripe2"}


def place_seed(state, seed_size, seed_x, seed_y, pattern, rng=None):
    """(seed_x, seed_y) を左下の角として seed_size × seed_size の種を置く。"""
    pattern = SEED_ALIASES.get(pattern, pattern)
    if pattern != "random" and pattern not in SEED_PATTERNS:
        raise ValueError(
            f"未知の seed_pattern: {pattern}。選べるのは {list(SEED_PATTERNS) + ['random']}"
        )

    for i in range(seed_size):          # x 方向
        for j in range(seed_size):      # y 方向
            r = seed_y + j              # 行 = y
            c = seed_x + i              # 列 = x
            if pattern == "random":
                is_a = rng.random() < 0.5
            else:
                is_a = SEED_PATTERNS[pattern](i, j)
            state.crystal[r, c] = SPECIES_A if is_a else SPECIES_B
            state.seed[r, c] = True
            state.particle_state[r, c] = CRYSTAL


# ---------------------------------------------------------------------------
# 自由粒子
# ---------------------------------------------------------------------------
def free_positions(state, region=None):
    """粒子を置ける場所(結晶と重ならない)の (r, c) 一覧。region=((x0,x1),(y0,y1))"""
    mask = state.crystal == 0
    if region is not None:
        (x0, x1), (y0, y1) = region
        limit = np.zeros_like(mask)
        limit[y0:y1, x0:x1] = True      # 行 = y, 列 = x
        mask &= limit
    # 穴(生成禁止領域)を入れたい場合: mask[y0:y1, x0:x1] = False
    mask &= state.grid == 0
    return np.argwhere(mask)


def _place(state, positions, n, value, rng, label):
    if n > len(positions):
        raise ValueError(f"{label} を {n} 個置く場所がない(空き {len(positions)})")
    selected = rng.choice(len(positions), n, replace=False)
    for r, c in positions[selected]:
        state.grid[r, c] = value
        state.particle_state[r, c] = FREE


def generate_particles_mix(state, mole_a, mole_b, rng):
    positions = free_positions(state)
    if mole_a + mole_b > len(positions):
        raise ValueError("粒子数が空きサイト数を超えている")
    selected = rng.choice(len(positions), mole_a + mole_b, replace=False)
    for k, (r, c) in enumerate(positions[selected]):
        state.grid[r, c] = SPECIES_A if k < mole_a else SPECIES_B
        state.particle_state[r, c] = FREE


def generate_particles_sep(state, mole_a, mole_b, region_a, region_b, rng):
    _place(state, free_positions(state, region_a), mole_a, SPECIES_A, rng, "A")
    _place(state, free_positions(state, region_b), mole_b, SPECIES_B, rng, "B")


def empty_state(size):
    return SimulationState(
        grid=np.zeros((size, size), dtype=int),
        crystal=np.zeros((size, size), dtype=int),
        seed=np.zeros((size, size), dtype=bool),
        particle_state=np.zeros((size, size), dtype=int),
    )
