r"""verify_width.py: ver1.3.07.06 第 2 段階 —— ピークの幅(既存の peak_width)が、有限の大きさ・領域・形に対して使えるかを確かめる。

結晶成長の計算はしない。盤は第 1 段階と同じ作り方(make_disorder.py、乱数の名前も同じ。N = 100 の盤は第 1 段階と同じ盤になる)。
新しい指標は作らず、既存の peak_width(ピークの周り半径 r 点の中の、S で重み付けした k のずれの二乗平均の平方根 σ と、中心の点の割合)を
    σ_peak(r): A/B 画像のスペクトルの、基準の構造のちょうどの点(比べる相手の強度が最大の点)
    σ_occ(r):  占有画像のスペクトルの k = 0
に当て、比 ρ(r) = σ_peak / σ_occ を記録する(σ_occ ≤ 1e-9 のときは空欄)。r = 2・3・5・8。
完全な並びなら、ちょうどの点の周りの A/B のスペクトルは、占有のスペクトルの k = 0 の周りとほぼ同じ形になる(ρ ≈ 1 の見込み)。
比べるために、同じ盤の Γ_raw(r)(第 1 段階の定義)も記録する。ρ を領域の大きさの推定に使うかは、この結果を見てから決める。

グループ
    finite   完全な L×L の結晶: N = 100 の中の L = 8〜100、L = 16・32 を N = 64・100・128 に
    domains  全面の領域(σ_occ = 0): タイル(4 位相ランダム、20 seed)、縦の帯(半周期の交互)、ボロノイ(4 位相ランダム、20 seed)、
             タイル L = 16 を N = 64・100・128 に
    incrystal 有限の結晶(L = 64、N = 100)の中の領域: タイル L = 8・16・32(4 位相ランダム、20 seed)と、領域なし
    shape    形(H8・T1・円板・正方形・細い枝 2 種・穴の多い形)× 並び(完全、独立な反転 p = 0.3、タイル L = 8・16・32)
    point    点の乱れ: 全面と L = 32 の結晶に、独立な反転 p = 0.1・0.3(20 seed)
出力: checks/fourier/output/verify_disorder/stage2/widths.csv(1 行 = 盤 × r)、図は plot_width.py
実行: python checks/fourier/verify_width.py [--seeds N]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import csv
import time

import numpy as np

import make_disorder as md
import verify_disorder as vd
from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_disorder import gamma_profile
from simulation.analysis.fourier_features import peak_width
from simulation.analysis.unitcell import tile

OUT_DIR = HERE / "output" / "verify_disorder" / "stage2"
RW = (2, 3, 5, 8)
SIGMA_ZERO = 1e-9          # 全面の盤の σ_occ は数値の丸めで ~1e-18 になることがあるので、これ以下は 0 とみなす(ρ は空欄)
CELL = "dstripe2"


def domains(n, model, L, rule, s, orient=""):
    """第 1 段階の _domains と同じ乱数の名前で、盤の一辺 n を選べるようにしたもの。"""
    rng = vd.rng_for("dom", CELL, model, orient, L, rule, s)
    if model == "stripe":
        lab, par = md.stripe_labels(n, L, orient)
    elif model == "tile":
        lab, par = md.tile_labels(n, L)
    else:
        lab, par = md.voronoi_labels(n, L, rng)
    sh = md.phase_shifts(CELL, par, rule, rng)
    return md.build_domains(CELL, lab, sh), lab


def widths(board, meta):
    board = np.asarray(board, np.int8)
    mask = board != 0
    fa = fourier_analysis(board)
    S, So, ky, kx = fa["ab"]["S"], fa["occ"]["S"], fa["ab"]["ky"], fa["ab"]["kx"]
    ks, _ = vd.kset(CELL, board.shape)
    ref = vd.reference(mask, CELL)
    s0 = np.where(ks, ref["S_mean"], -1)
    iy, ix = np.unravel_index(np.argmax(s0), s0.shape)
    g = {row["r"]: row for row in gamma_profile(S, ref, ks, RW)}
    rows = []
    for r in RW:
        wp = peak_width(S, ky, kx, {"ky": ky[iy], "kx": kx[ix]}, r=r)
        wo = peak_width(So, ky, kx, {"ky": 0.0, "kx": 0.0}, r=r)
        rows.append({**meta, "N": board.shape[0], "n_sites": int(mask.sum()), "fill": float(mask.mean()), "r": r,
                     "r_k": r / board.shape[0], "sigma_peak": wp["sigma_k"], "sigma_occ": wo["sigma_k"],
                     "rho": wp["sigma_k"] / wo["sigma_k"] if wo["sigma_k"] > SIGMA_ZERO else float("nan"),
                     "center_frac_peak": wp["center_frac"], "center_frac_occ": wo["center_frac"],
                     "gamma_raw": g[r]["gamma_raw"], "gamma_chance": g[r]["gamma_chance"]})
    return rows


def g_finite(seeds):
    for L in (8, 12, 16, 24, 32, 50, 64, 100):
        yield np.where(md.square(100, L), tile(CELL, (100, 100)), 0), {"kind": "crystal", "L": L}
    for L in (16, 32):
        for n in (64, 128):
            yield np.where(md.square(n, L), tile(CELL, (n, n)), 0), {"kind": "crystal", "L": L}


def g_domains(seeds):
    for L in vd.L_DOM:
        for s in range(seeds):
            yield domains(100, "tile", L, "rand_all", s)[0], {"kind": "domain", "model": "tile", "L_dom": L, "rule": "rand_all", "seed": s}
            yield domains(100, "voronoi", L, "rand_all", s)[0], \
                {"kind": "domain", "model": "voronoi", "L_dom": L, "rule": "rand_all", "seed": s}
        yield domains(100, "stripe", L, "alt_half", 0, "v")[0], {"kind": "domain", "model": "stripe_v", "L_dom": L, "rule": "alt_half"}
    for n in (64, 128):
        for s in range(seeds):
            yield domains(n, "tile", 16, "rand_all", s)[0], {"kind": "domain", "model": "tile", "L_dom": 16, "rule": "rand_all", "seed": s}


def g_incrystal(seeds):
    m = md.square(100, 64)
    yield np.where(m, tile(CELL, (100, 100)), 0), {"kind": "incrystal", "L": 64, "L_dom": ""}
    for Ld in (8, 16, 32):
        for s in range(seeds):
            b = domains(100, "tile", Ld, "rand_all", s)[0]
            yield np.where(m, b, 0), {"kind": "incrystal", "L": 64, "L_dom": Ld, "rule": "rand_all", "seed": s}


def g_shape(seeds):
    masks = md.shape_masks(vd.rng_for("porous"))
    full = tile(CELL, (100, 100))
    for name, m in masks.items():
        yield np.where(m, full, 0), {"kind": "shape_perfect", "shape": name}
        for s in range(seeds):
            yield np.where(m, md.flip_independent(full, 0.3, vd.rng_for("sp", name, 300, s)), 0), \
                {"kind": "shape_flip", "shape": name, "p": 0.3, "seed": s}
            for Ld in (8, 16, 32):
                b = domains(100, "tile", Ld, "rand_all", s)[0]
                yield np.where(m, b, 0), {"kind": "shape_domain", "shape": name, "L_dom": Ld, "rule": "rand_all", "seed": s}


def g_point(seeds):
    full = tile(CELL, (100, 100))
    for p in (0.1, 0.3):
        for s in range(seeds):
            yield md.flip_independent(full, p, vd.rng_for("pi", p * 1000, s)), {"kind": "flip_full", "p": p, "seed": s}
            yield np.where(md.square(100, 32), md.flip_independent(full, p, vd.rng_for("pL", p * 1000, 32, s)), 0), \
                {"kind": "flip_crystal", "L": 32, "p": p, "seed": s}


GEN = {"finite": g_finite, "domains": g_domains, "incrystal": g_incrystal, "shape": g_shape, "point": g_point}


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seeds = int(vd.cli("--seeds", 20))
    t0 = time.perf_counter()
    rows = []
    for g, fn in GEN.items():
        for board, meta in fn(seeds):
            rows += widths(board, {"group": g, **meta})
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT_DIR / "widths.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: vd.rnd(r.get(k, "")) for k in keys})
    print(f"行 {len(rows)}、{time.perf_counter() - t0:.1f} 秒")
