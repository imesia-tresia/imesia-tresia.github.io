r"""verify_xi.py: ver1.3.07.07 —— ξ_50 の終端(A・B・C)の比較と、模様・形態による違い・係数 c の適用範囲。

結晶成長の計算はしない。盤は make_disorder.py と verify_disorder._domains で作る(乱数の名前は第 1 段階と同じ。
dstripe2 の領域の盤は ver1.3.07.06 の第 1・第 3 段階と同じ盤)。定義は simulation/analysis/fourier_xi.py。
曲線は raw(主の指標)と corr_mean(b_far の平均で背景を引いたもの。補助)の 2 つ。どちらにも A・B・C2・C3・C4 の終端を当てる。

模様(セル): dstripe2、dstripe2r(dstripe2 の鏡像。対称性の確認)、checker2、hstripe(位相 2 つ)、vstripe2
グループ
    domains  全面の領域(N = 100、L = 4〜50): タイル・ボロノイ(位相ランダム、seeds 枚)、帯 v・h(半周期の交互 1 枚と、位相ランダム seeds/2 枚)
    perfect  完全な並び: 全面と 4 つの形(H8・T1・円板・細い枝 w2)
    shape    4 つの形 × タイル L = 8・16・32(位相ランダム、seeds/2 枚)
    point    全面に反転 p = 0.1・0.3、タイル L = 8・16 に(なし・反転 p = 0.1・0.3・空孔 v = 0.2)(seeds/2 枚)
係数 c = L / ξ_50 = (r_50 / N)·L。帯の境界の向きと模様の向きの関係: normal_dot_k = |境界の法線 · k̂_0|(1: 境界が模様の縞に平行)。
出力: checks/fourier/output/verify_xi/boards.csv(1 行 = 1 枚 × 曲線)、consistency.csv(ver1.3.07.06 第 3 段階との一致)
実行: python checks/fourier/verify_xi.py [--seeds N]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import csv
import math
import time

import numpy as np

import make_disorder as md
import verify_disorder as vd
from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_breadth import gamma_curve
from simulation.analysis.fourier_disorder import far_background
from simulation.analysis.fourier_xi import endpoint_cap, xi_endpoints
from simulation.analysis.unitcell import tile

OUT_DIR = HERE / "output" / "verify_xi"
CELLS = ("dstripe2", "dstripe2r", "checker2", "hstripe", "vstripe2")
SHAPES = ("H8", "T1", "disk30", "dendrite_w2")
REX = 4
OLD = HERE.parents[2] / "data" / "reference" / "stage3_boards.csv"   # ver1.3.07.06 第 3 段階の boards.csv の写し
_CAP = {}


def measure(board, meta, bid):
    board = np.asarray(board, np.int8)
    cell = meta["cell"]
    mask = board != 0
    N = board.shape[0]
    fa = fourier_analysis(board)
    S, ky, kx = fa["ab"]["S"], fa["ab"]["ky"], fa["ab"]["kx"]
    ks, _ = vd.kset(cell, board.shape)
    ref = vd.reference(mask, cell)
    if (cell, N) not in _CAP:
        _CAP[(cell, N)] = endpoint_cap(ks, ky, kx)
    cap = _CAP[(cell, N)]
    iy, ix = np.unravel_index(np.argmax(np.where(ks, ref["S_mean"], -1)), ks.shape)
    k0 = np.array([ky[iy], kx[ix]])
    excl = [vd.kset(c, board.shape)[0] for c in vd.CELLS8]
    fo = far_background(S, ky, kx, excl, REX)
    fr = far_background(ref["S_mean"], ky, kx, excl, REX)
    rmax = max(0.25 * N, cap)
    curves = {"raw": gamma_curve(S, ref, ks, rmax), "corr_mean": gamma_curve(S, ref, ks, rmax, fo["mean"], fr["mean"])}
    nd = ""
    model = meta.get("model", "")
    if model.startswith("stripe_"):
        n = np.array([0.0, 1.0]) if model.endswith("v") else np.array([1.0, 0.0])
        nd = abs(float(n @ k0)) / float(np.hypot(*k0))
    base = {"id": bid, **meta, "N": N, "n_sites": int(mask.sum()), "k0y": float(k0[0]), "k0x": float(k0[1]),
            "normal_dot_k": nd, "bfar_obs_mean": fo["mean"], "bfar_ref_mean": fr["mean"]}
    rows = []
    for name, cur in curves.items():
        g = cur["gamma_raw"] if name == "raw" else cur["gamma_corr"]
        res = xi_endpoints({"rho": cur["rho"], "gamma": g, "chance": cur["gamma_chance"]}, N, cap)
        rows.append({**base, "curve": name, **res})
    return rows


# ---------- 盤 ----------
def g_domains(cell, seeds):
    for L in vd.L_DOM:
        for s in range(seeds):
            for model in ("tile", "voronoi"):
                yield vd._domains(cell, model, L, "rand_all", s)[0], {"model": model, "L_dom": L, "rule": "rand_all", "seed": s}
        for o in ("v", "h"):
            yield vd._domains(cell, "stripe", L, "alt_half", 0, o)[0], {"model": f"stripe_{o}", "L_dom": L, "rule": "alt_half"}
            for s in range(max(1, seeds // 2)):
                yield vd._domains(cell, "stripe", L, "rand_all", s, o)[0], \
                    {"model": f"stripe_{o}", "L_dom": L, "rule": "rand_all", "seed": s}


_MASKS = {}


def masks():
    if not _MASKS:
        m = md.shape_masks(vd.rng_for("porous"))
        _MASKS.update({k: m[k] for k in SHAPES})
    return _MASKS


def g_perfect(cell, seeds):
    full = tile(cell, (100, 100))
    yield full, {"model": "perfect", "shape": "full"}
    for name, m in masks().items():
        yield np.where(m, full, 0), {"model": "perfect", "shape": name}


def g_shape(cell, seeds):
    for name, m in masks().items():
        for Ld in (8, 16, 32):
            for s in range(max(1, seeds // 2)):
                yield np.where(m, vd._domains(cell, "tile", Ld, "rand_all", s)[0], 0), \
                    {"model": "tile", "shape": name, "L_dom": Ld, "rule": "rand_all", "seed": s}


def g_point(cell, seeds):
    full = tile(cell, (100, 100))
    for s in range(max(1, seeds // 2)):
        for p in (0.1, 0.3):
            yield md.flip_independent(full, p, vd.rng_for("xi_f", cell, 0, p * 1000, s)), {"model": "flip_full", "p": p, "seed": s}
        for Ld in (8, 16):
            b = vd._domains(cell, "tile", Ld, "rand_all", s)[0]
            yield b, {"model": "tile", "L_dom": Ld, "point": "none", "seed": s}
            for p in (0.1, 0.3):
                yield md.flip_independent(b, p, vd.rng_for("xi_f", cell, Ld, p * 1000, s)), \
                    {"model": "tile", "L_dom": Ld, "point": "flip", "p": p, "seed": s}
            yield md.vacancies(b, 0.2, vd.rng_for("xi_v", cell, Ld, 200, s)), \
                {"model": "tile", "L_dom": Ld, "point": "vac", "v": 0.2, "seed": s}


GEN = {"domains": g_domains, "perfect": g_perfect, "shape": g_shape, "point": g_point}


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: vd.rnd(r.get(k, ""), 7) for k in keys})


def consistency(rows):
    """dstripe2 の領域の盤で、終端 A の ξ_50(raw・corr_mean)を ver1.3.07.06 第 3 段階の表と比べる。"""
    if not OLD.exists():
        return [{"note": "ver1.3.07.06 stage3 の表がない"}]
    old = {}
    for r in csv.DictReader(open(OLD, encoding="utf-8-sig")):
        if r["group"] in ("domains", "dir") and r["N"] == "100" and r.get("model"):
            old[(r["model"], r["L_dom"], r["rule"], r.get("seed", ""))] = r
    out = []
    for curve, col in (("raw", "raw_o25"), ("corr_mean", "corr_mean_o25")):
        n, dmax, why_diff = 0, 0.0, 0
        for r in rows:
            if r["group"] != "domains" or r["cell"] != "dstripe2" or r["curve"] != curve:
                continue
            key = (r["model"], str(r["L_dom"]), r["rule"], str(r.get("seed", "")))
            if key not in old:
                continue
            o = old[key]
            n += 1
            a, b = r.get("A_xi_50", float("nan")), float(o[f"{col}_xi_50"]) if o[f"{col}_xi_50"] else float("nan")
            if (a == a) != (b == b):
                why_diff += 1
            elif a == a:
                dmax = max(dmax, abs(a - b) / b)
            if r.get("A_why") != o[f"{col}_why"]:
                why_diff += 1
        out.append({"curve": curve, "compared": n, "max_rel_diff_xi": dmax, "why_or_nan_mismatch": why_diff})
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seeds = int(vd.cli("--seeds", 20))
    t0 = time.perf_counter()
    rows, nb = [], 0
    for cell in CELLS:
        for g, fn in GEN.items():
            for board, meta in fn(cell, seeds):
                rows += measure(board, {"group": g, "cell": cell, **meta}, nb)
                nb += 1
        print(f"{cell}: 盤 {nb}、{time.perf_counter() - t0:.0f} 秒", flush=True)
    for r in rows:
        L = r.get("L_dom", "")
        for e in ("A", "B", "C2", "C3", "C4"):
            x = r.get(f"{e}_xi_50", float("nan"))
            r[f"{e}_c"] = L / x if L != "" and x == x and x > 0 else float("nan")
    write(OUT_DIR / "boards.csv", rows)
    chk = consistency(rows)
    write(OUT_DIR / "consistency.csv", chk)
    print(f"盤 {nb}、行 {len(rows)}、{time.perf_counter() - t0:.1f} 秒")
    for c in chk:
        print(c)
