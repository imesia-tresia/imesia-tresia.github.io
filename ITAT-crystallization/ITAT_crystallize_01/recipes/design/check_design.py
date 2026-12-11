"""check_design.py: 設計した相互作用で、目的の模様が最も低いエネルギーになるかを、走らせる前に確かめる。

実行: python recipes/design/check_design.py(どのフォルダからでもよい)
書き換えるのは TARGET と make_interactions() の 2 か所(design.md を参照)。

表示するもの:
  1. 目的の模様の相関 Γ(方向ごと)。|Γ| = 1 の方向は、その模様が必ず満たす条件
  2. 候補の模様(縞・市松・斜め縞のブロック幅 1〜4 など)との、1 マスあたりのエネルギーの比較
  3. 周期 4 以下のすべての並び(2^16 通り)の中で最も低いエネルギー
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from simulation.interactions.energy import compile_interactions

# ---- 目的の模様: (x, y) で True のマスが A ----------------------------------
TARGET_NAME = "checker3"


def TARGET(x, y):
    return (x // 3 + y // 3) % 2 == 0


# ---- 設計した相互作用 ------------------------------------------------------
def make_interactions():
    """相互作用表を返す。ここでは J(同種 −、異種 +)と凝集の強さから表を作る。"""
    a = 3.0     # 隣 (1, 0), (0, 1): 同種を好む強さ
    b = 6.0     # 3 つ先 (3, 0), (0, 3): 異種を好む強さ
    c = 1.0     # 斜めの隣 (1, ±1): 異種を好む強さ(3 幅の斜め縞を不利にする)
    cohesion = -2.5   # 隣との結合の強さ(並び方によらない)

    def shell(vectors, J, c0=0.0):
        # ε(s, s') = c0 + J s s'  →  AA = BB = c0 + J、AB = c0 − J
        return {str(v): {"vector": v, "AA": c0 + J, "AB": c0 - J, "BB": c0 + J} for v in vectors}

    return {
        "first": shell([(1, 0), (-1, 0), (0, 1), (0, -1)], -a, cohesion),
        "third": shell([(3, 0), (-3, 0), (0, 3), (0, -3)], b),
        "diagonal": shell([(1, 1), (-1, -1), (1, -1), (-1, 1)], c),
    }


# ---- ここから下は書き換えなくてよい ----------------------------------------
SIZE = 48           # 理想的な模様を作る大きさ(周期 1〜4, 6, 8, 12 で割り切れる)


def pattern(func, size=SIZE):
    y, x = np.indices((size, size))
    return np.where(func(x, y), 1, -1).astype(np.int8)


def correlation(p, dx, dy):
    return float((p * np.roll(p, (-dy, -dx), (0, 1))).mean())


def energy_per_site(p, compiled):
    """周期的に並べた模様 p(配列 [y, x])の 1 マスあたりのエネルギー。p は 2 次元か、その束(3 次元)。"""
    e = 0.0
    axes = (-2, -1)
    for dr, dc, aa, ab, bb in compiled:
        q = np.roll(p, (-dr, -dc), axes)
        e = e + np.where(p != q, ab, np.where(p > 0, aa, bb)).mean(axis=axes)
    return e / 2


def candidates():
    c = {}
    for b in (1, 2, 3, 4):
        c[f"checker{b}"] = lambda x, y, b=b: (x // b + y // b) % 2 == 0
        c[f"vstripe{b}"] = lambda x, y, b=b: (x // b) % 2 == 0
        c[f"hstripe{b}"] = lambda x, y, b=b: (y // b) % 2 == 0
        c[f"dstripe{b}"] = lambda x, y, b=b: ((x + y) // b) % 2 == 0       # \ 向き
        c[f"dstripe{b}r"] = lambda x, y, b=b: ((x - y) // b) % 2 == 0      # / 向き
    c["segregated"] = lambda x, y: x >= 0
    return c


def main():
    table = make_interactions()
    compiled = compile_interactions(table)
    target = pattern(TARGET)

    print(f"[1] 目的の模様 {TARGET_NAME} の相関 Γ(+1 同種、−1 異種)")
    for dy in range(3, -4, -1):
        cells = []
        for dx in range(-3, 4):
            cells.append("   ・ " if (dx, dy) == (0, 0) else f"{correlation(target, dx, dy):+5.2f}")
        print(f"  dy={dy:+d} " + " ".join(cells))
    print("        " + " ".join(f"dx={dx:+d}" for dx in range(-3, 4)))

    print("\n[2] 候補の模様との比較(1 マスあたりのエネルギー、低い順)")
    cands = {TARGET_NAME: TARGET, **{k: v for k, v in candidates().items() if k != TARGET_NAME}}
    energies = sorted((energy_per_site(pattern(f), compiled), name) for name, f in cands.items())
    e_target = energy_per_site(target, compiled)
    for e, name in energies[:8]:
        mark = " ← 目的" if name == TARGET_NAME else ""
        print(f"  {name:12} {e:8.3f}{mark}")
    others = [e for e, name in energies if name != TARGET_NAME]
    margin = min(others) - e_target
    if margin > 1e-9:
        print(f"  → 目的の模様が最も低い(次との差 {margin:.3f})")
    elif margin > -1e-9:
        print("  → 目的の模様と同じエネルギーの候補がある(縮退)。多体項や別の方向で差を付ける")
    else:
        print(f"  → 目的の模様より低い候補がある(差 {margin:.3f})。設計を見直す")

    print("\n[3] 周期 4 以下のすべての並び(2^16 通り)との比較")
    bits = (np.arange(2 ** 16)[:, None] >> np.arange(16)) & 1
    tiles = (bits.reshape(-1, 4, 4) * 2 - 1).astype(np.int8)
    e_all = energy_per_site(tiles, compiled)
    best = tiles[int(np.argmin(e_all))]
    print(f"  最も低い並び {e_all.min():.3f}(目的の模様 {e_target:.3f})")
    print("  その並び(上が y の大きい側、■ = A):")
    for row in np.flipud(best):
        print("    " + "".join("■" if v > 0 else "□" for v in row) * 2)
    if e_all.min() < e_target - 1e-9:
        print("  → 目的の模様より低い並びがある。設計を見直す")


if __name__ == "__main__":
    main()
