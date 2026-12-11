"""テスト共通の小道具。"""
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simulation.core.state import SEED_PATTERNS  # noqa: E402
from simulation.interactions.energy import compile_interactions  # noqa: E402


def ideal_pattern(name, size=36):
    """SEED_PATTERNS の模様を size × size の配列 arr[y, x](A=+1, B=-1)で作る。"""
    y, x = np.indices((size, size))
    return np.where(SEED_PATTERNS[name](x, y), 1, -1).astype(np.int8)


def energy_per_site(pattern, table):
    """周期的に並べた理想的な模様の、1 マスあたりのペアエネルギー。"""
    e = 0.0
    for dr, dc, aa, ab, bb in compile_interactions(table):
        q = np.roll(pattern, (-dr, -dc), (0, 1))
        e += np.where(pattern != q, ab, np.where(pattern > 0, aa, bb)).mean()
    return e / 2
