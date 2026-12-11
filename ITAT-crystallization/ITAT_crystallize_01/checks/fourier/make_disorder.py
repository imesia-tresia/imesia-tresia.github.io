r"""make_disorder.py: ver1.3.07.06 の検証用の人工の盤を作る関数(結晶成長の計算はしない)。

乱数はすべて numpy.random.default_rng(seed) で、呼び出し側が seed を渡す。シミュレーションの乱数とは無関係。

点の乱れ
    flip_independent  各サイトを独立に確率 p で反転(A ↔ B)。盤ごとに A と B の数が揺らぐ(主な条件)
    flip_exact        A と B の総数を厳密に保つ反転: A から m 個、B から m 個を選んで反転(2m ≈ p·n、確認の条件)
    vacancies         各サイトを独立に確率 v で空にする
領域(番号の配列 labels と、番号ごとの「交互の番号」parity を返す)
    stripe_labels     帯: "v"(縦の帯、境界が縦)、"h"(横の帯)、"d"(x + y が一定の斜めの帯)。幅 L
    tile_labels       一辺 L の正方形のタイル(盤の端は小さいタイル)。parity は市松
    voronoi_labels    ランダムな点 m = round(N²/L²) 個のボロノイ分割(周期的につながない)
位相の決め方(phase_shifts): 番号ごとの敷き詰めの位相 (ay, ax)
    alt_half / alt_quarter   parity で 0 と「半周期」/「1/4 周期」を交互に
    rand_half / rand_quarter 番号ごとに独立に 0 か「半周期」/「1/4 周期」
    rand_all                 番号ごとに独立に、セルのすべての位相から
    半周期 = 敷き詰めが −1 倍になる位相。1/4 周期 = 主な点で e^{2πi k·a} = i になる位相(ないセルでは使えない)
形(shape_masks): H8 L・T1 基準の実際の形(画像から読み戻す)、円板、正方形、細い枝、穴の多い形
"""
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "runs_1554"          # 計算結果(読むだけ)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools" / "audit") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools" / "audit"))

from simulation.analysis.fourier_features import _kgrid, ab_spectrum, expected_kset  # noqa: E402
from simulation.analysis.unitcell import phases, tile  # noqa: E402

REAL_SHAPES = {
    "H8": DATA / "h8_t1/L_scale_k4_seed1_final.png",
    "T1": DATA / "h2_t1/baseline_seed8_final.png",
}


# ---------- 点の乱れ ----------
def flip_independent(board, p, rng):
    flip = (rng.random(board.shape) < p) & (board != 0)
    return np.where(flip, -board, board).astype(np.int8)


def flip_exact(board, p, rng):
    out = board.copy()
    a = np.flatnonzero(board.ravel() == 1)
    b = np.flatnonzero(board.ravel() == -1)
    m = min(int(round(p * (a.size + b.size) / 2)), a.size, b.size)
    idx = np.concatenate([rng.choice(a, m, replace=False), rng.choice(b, m, replace=False)])
    out.ravel()[idx] *= -1
    return out


def vacancies(board, v, rng):
    return np.where(rng.random(board.shape) < v, 0, board).astype(np.int8)


# ---------- 領域 ----------
def stripe_labels(n, L, orient):
    y, x = np.indices((n, n))
    idx = {"v": x // L, "h": y // L, "d": (x + y) // L}[orient]
    return idx, {int(i): int(i) % 2 for i in np.unique(idx)}


def tile_labels(n, L):
    y, x = np.indices((n, n))
    nx = math.ceil(n / L)
    lab = (y // L) * nx + x // L
    return lab, {int(i): (int(i) // nx + int(i) % nx) % 2 for i in np.unique(lab)}


def voronoi_labels(n, L, rng):
    m = max(2, int(round(n * n / (L * L))))
    pts = rng.random((m, 2)) * n
    y, x = np.indices((n, n))
    d = (y[..., None] + 0.5 - pts[:, 0]) ** 2 + (x[..., None] + 0.5 - pts[:, 1]) ** 2
    lab = d.argmin(-1)
    return lab, {int(i): int(i) % 2 for i in np.unique(lab)}


def main_point(cell, shape=(100, 100)):
    """比べる相手の強度が最大のちょうどの点 (ky, kx)。"""
    S, ky, kx, _ = ab_spectrum(tile(cell, shape))
    KY, KX = _kgrid(ky, kx)
    s = np.where((KY == 0) & (KX == 0), 0, S)
    iy, ix = np.unravel_index(np.argmax(s), s.shape)
    return float(ky[iy]), float(kx[ix])


def half_shift(cell):
    t0 = tile(cell, (16, 16))
    for ph in phases(cell):
        if np.array_equal(tile(cell, (16, 16), ph), -t0):
            return ph
    return None


def quarter_shift(cell):
    ky, kx = main_point(cell)
    for ph in phases(cell):
        z = np.exp(2j * math.pi * (ky * ph[0] + kx * ph[1]))
        if abs(z - 1j) < 1e-9:
            return ph
    return None


def phase_shifts(cell, parity, rule, rng):
    zero = (0, 0)
    ids = sorted(parity)
    if rule in ("alt_half", "rand_half"):
        other = half_shift(cell)
    elif rule in ("alt_quarter", "rand_quarter"):
        other = quarter_shift(cell)
    else:
        other = None
    if rule.startswith("alt"):
        return {i: (other if parity[i] else zero) for i in ids}
    if rule in ("rand_half", "rand_quarter"):
        return {i: (other if rng.random() < 0.5 else zero) for i in ids}
    if rule == "rand_all":
        ph = phases(cell)
        return {i: ph[rng.integers(len(ph))] for i in ids}
    raise ValueError(rule)


def build_domains(cell, labels, shifts):
    n = labels.shape
    out = np.zeros(n, np.int8)
    for i, ph in shifts.items():
        m = labels == i
        out[m] = tile(cell, n, ph)[m]
    return out


def build_mixture(cell_a, cell_b, labels, chosen):
    """番号が chosen に入る領域を cell_b、それ以外を cell_a(どちらも位相 0)で埋める。"""
    return np.where(np.isin(labels, list(chosen)), tile(cell_b, labels.shape), tile(cell_a, labels.shape)).astype(np.int8)


def domain_stats(labels, mask=None):
    """領域の数、面積の平均・変動係数・最小・最大、境界の長さ(違う領域どうしの上下左右の隣の組の数 ÷ サイト数)。"""
    labels = np.asarray(labels)
    mask = np.ones(labels.shape, bool) if mask is None else np.asarray(mask, bool)
    lab = np.where(mask, labels, -1)
    _, areas = np.unique(lab[lab >= 0], return_counts=True)
    pairs = 0
    for a, b in ((lab[:, 1:], lab[:, :-1]), (lab[1:, :], lab[:-1, :])):
        pairs += int(((a >= 0) & (b >= 0) & (a != b)).sum())
    n = int(mask.sum())
    return {"n_domains": int(areas.size), "area_mean": float(areas.mean()), "area_cv": float(areas.std() / areas.mean()),
            "area_min": int(areas.min()), "area_max": int(areas.max()), "boundary_per_site": pairs / n if n else float("nan")}


# ---------- 形 ----------
def disk(n, rad):
    y, x = np.indices((n, n))
    return np.hypot(y - (n - 1) / 2, x - (n - 1) / 2) <= rad


def square(n, L):
    m = np.zeros((n, n), bool)
    o = (n - L) // 2
    m[o:o + L, o:o + L] = True
    return m


def dendrite(n, w, spacing=10, arm=0.4, side=12):
    """細い枝の形: 中心で交わる縦横の幹(幅 w、長さ 2·arm·n)と、幹から spacing ごとに出る長さ side の枝。"""
    m = np.zeros((n, n), bool)
    c = n // 2
    a = int(arm * n)
    m[c - w // 2:c - w // 2 + w, c - a:c + a] = True
    m[c - a:c + a, c - w // 2:c - w // 2 + w] = True
    for t in range(c - a + spacing // 2, c + a, spacing):
        if abs(t - c) < w + 2:
            continue
        m[max(0, c - side):c + side, t:t + w] = True        # 横の幹から縦に出る枝
        m[t:t + w, max(0, c - side):c + side] = True        # 縦の幹から横に出る枝
    return m


def porous(n, L, hole_frac, rng, rad=3):
    """一辺 L の正方形から、半径 rad の円の穴を、空く割合が hole_frac に届くまで開ける。"""
    m = square(n, L)
    target = (1 - hole_frac) * m.sum()
    y, x = np.indices((n, n))
    o = (n - L) // 2
    while m.sum() > target:
        cy, cx = rng.uniform(o, o + L, 2)
        m &= np.hypot(y - cy, x - cx) > rad
    return m


def real_shapes():
    from audit import load_display
    return {k: np.abs(load_display(p)) == 2 for k, p in REAL_SHAPES.items()}


def shape_masks(rng):
    out = dict(real_shapes())
    out["disk30"] = disk(100, 30)
    out["square60"] = square(100, 60)
    out["dendrite_w2"] = dendrite(100, 2)
    out["dendrite_w4"] = dendrite(100, 4)
    out["porous30"] = porous(100, 80, 0.3, rng)
    return out
