r"""verify_breadth.py: ver1.3.07.06 第 3 段階 —— 積分幅 β と、Γ_raw(r) の回復の距離を同じ盤で比べる。向きごとの幅は帯の盤で必要かだけ確かめる。

結晶成長の計算はしない。盤は第 1・第 2 段階と同じ作り方(make_disorder.py、乱数の名前も同じ。N = 100 の領域の盤は第 1 段階と同じ盤)。
定義は simulation/analysis/fourier_breadth.py。既存の σ・Γ の定義は変えていない。

1 枚ごとに
    Γ の曲線(すべての距離 ρ ≤ 0.25·N): raw、corr(b_far の中央値、r_ex = 4。第 1 段階の正式)、corr_mean(b_far の平均)
    回復の距離: 3 つの曲線 × 外側の半径 r_out = 0.15・0.20・0.25 × N で、r_25・r_50・r_75 と ξ_50 = N / r_50、判定
    β(整数の r): A/B のちょうどの点(分母 = 中心の値 / 窓の中の最大)、比べる相手 ⟨S_ref⟩ の β、占有の k = 0 の β
    向きごとの β_x・β_y(正方形の窓): A/B のちょうどの点(分母 = 中心 / 最大)と占有の k = 0
グループ
    finite    完全な L×L の結晶(N = 100 で L = 8〜100、L = 16・32 を N = 64・128 に)
    domains   全面の領域: タイル・ボロノイ(4 位相ランダム、seeds 枚)、帯 v・h(半周期の交互)、タイル L = 16 を N = 64・128 に
    incrystal L = 64 の結晶(N = 100)の中のタイル L = 8・16・32
    shape     7 つの形 × 並び(完全、反転 p = 0.3、タイル L = 8・16・32)
    point     全面に反転 p = 0.1・0.3、空孔 v = 0.1・0.3。タイル L = 8・16 に反転 p = 0.1・0.3 と空孔 v = 0.2 を重ねたもの
    dir       帯 v・h(半周期の交互と 4 位相ランダム)とタイル(対照)の L = 4・8・16・25、完全な長方形の結晶 16×64・64×16・32×32
出力: checks/fourier/output/verify_disorder/stage3/boards.csv(1 行 = 1 枚)、curves.csv(1 行 = 1 枚 × 整数の r)、
      stage1_check.csv(第 1 段階の表との一致の確認)
実行: python checks/fourier/verify_breadth.py [--seeds N]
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
from verify_width import domains
from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_breadth import (
    directional_breadth, gamma_curve, integral_breadth, recovery_distance, value_at,
)
from simulation.analysis.fourier_disorder import far_background
from simulation.analysis.unitcell import tile

OUT_DIR = HERE / "output" / "verify_disorder" / "stage3"
CELL = "dstripe2"
REX = 4
ROUT_K = (0.15, 0.20, 0.25)
CURVES = ("raw", "corr", "corr_mean")
RMAX_K = 0.25


def measure(board, meta, bid):
    board = np.asarray(board, np.int8)
    mask = board != 0
    N = board.shape[0]
    fa = fourier_analysis(board)
    S, So, ky, kx = fa["ab"]["S"], fa["occ"]["S"], fa["ab"]["ky"], fa["ab"]["kx"]
    ks, _ = vd.kset(CELL, board.shape)
    ref = vd.reference(mask, CELL)
    Sr = ref["S_mean"]
    c = np.unravel_index(np.argmax(np.where(ks, Sr, -1)), Sr.shape)
    c0 = (int(np.argmin(np.abs(ky))), int(np.argmin(np.abs(kx))))
    excl = [vd.kset(x, board.shape)[0] for x in vd.CELLS8]
    fo, fr = far_background(S, ky, kx, excl, REX), far_background(Sr, ky, kx, excl, REX)
    rmax = int(round(RMAX_K * N))
    cur = {"raw": gamma_curve(S, ref, ks, rmax),
           "corr": gamma_curve(S, ref, ks, rmax, fo["median"], fr["median"]),
           "corr_mean": gamma_curve(S, ref, ks, rmax, fo["mean"], fr["mean"])}
    row = {"id": bid, **meta, "N": N, "n_sites": int(mask.sum()), "fill": float(mask.mean()),
           "bfar_obs": fo["median"], "bfar_obs_mean": fo["mean"], "bfar_ref": fr["median"]}
    rho = cur["raw"]["rho"]
    for rk in ROUT_K:
        ro = int(round(rk * N))
        t = f"o{int(rk * 100)}"
        row[f"chance_{t}"] = value_at(rho, cur["raw"]["gamma_chance"], ro)
        for name in CURVES:
            rd = recovery_distance(cur[name]["rho"], cur[name]["gamma_corr" if name != "raw" else "gamma_raw"], N, ro)
            for k in ("g0", "gout", "dgamma", "r_25", "r_50", "r_75", "xi_50", "why"):
                row[f"{name}_{t}_{k}"] = rd[k]
    crows = []
    for r in range(0, rmax + 1):
        bp = integral_breadth(S, ky, kx, c, r)
        bm = integral_breadth(S, ky, kx, c, r, denom="max")
        br = integral_breadth(Sr, ky, kx, c, r)
        bo = integral_breadth(So, ky, kx, c0, r)
        dp = directional_breadth(S, ky, kx, c, r)
        dm = directional_breadth(S, ky, kx, c, r, denom="max")
        do = directional_breadth(So, ky, kx, c0, r)
        crows.append({"id": bid, **meta, "N": N, "r": r, "r_k": r / N,
                      "gamma_raw": value_at(rho, cur["raw"]["gamma_raw"], r),
                      "gamma_corr": value_at(rho, cur["corr"]["gamma_corr"], r),
                      "gamma_corr_mean": value_at(rho, cur["corr_mean"]["gamma_corr"], r),
                      "gamma_chance": value_at(rho, cur["raw"]["gamma_chance"], r),
                      "beta_peak": bp["beta"], "beta_peak_max": bm["beta"], "beta_ref": br["beta"], "beta_occ": bo["beta"],
                      "betax_peak": dp["beta_x"], "betay_peak": dp["beta_y"],
                      "betax_peak_max": dm["beta_x"], "betay_peak_max": dm["beta_y"], "betax_occ": do["beta_x"], "betay_occ": do["beta_y"]})
    return row, crows


# ---------- グループ ----------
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
        for o in ("v", "h"):
            yield domains(100, "stripe", L, "alt_half", 0, o)[0], \
                {"kind": "domain", "model": f"stripe_{o}", "L_dom": L, "rule": "alt_half"}
    for n in (64, 128):
        for s in range(seeds):
            yield domains(n, "tile", 16, "rand_all", s)[0], {"kind": "domain", "model": "tile", "L_dom": 16, "rule": "rand_all", "seed": s}


def g_incrystal(seeds):
    m = md.square(100, 64)
    yield np.where(m, tile(CELL, (100, 100)), 0), {"kind": "incrystal", "L": 64, "L_dom": ""}
    for Ld in (8, 16, 32):
        for s in range(seeds):
            yield np.where(m, domains(100, "tile", Ld, "rand_all", s)[0], 0), \
                {"kind": "incrystal", "L": 64, "L_dom": Ld, "rule": "rand_all", "seed": s}


def g_shape(seeds):
    masks = md.shape_masks(vd.rng_for("porous"))
    full = tile(CELL, (100, 100))
    for name, m in masks.items():
        yield np.where(m, full, 0), {"kind": "shape_perfect", "shape": name}
        for s in range(seeds):
            yield np.where(m, md.flip_independent(full, 0.3, vd.rng_for("sp", name, 300, s)), 0), \
                {"kind": "shape_flip", "shape": name, "p": 0.3, "seed": s}
            for Ld in (8, 16, 32):
                yield np.where(m, domains(100, "tile", Ld, "rand_all", s)[0], 0), \
                    {"kind": "shape_domain", "shape": name, "L_dom": Ld, "rule": "rand_all", "seed": s}


def g_point(seeds):
    full = tile(CELL, (100, 100))
    s2 = max(1, seeds // 2)
    for s in range(s2):
        for p in (0.1, 0.3):
            yield md.flip_independent(full, p, vd.rng_for("pi", p * 1000, s)), {"kind": "flip_full", "p": p, "seed": s}
        for v in (0.1, 0.3):
            yield md.vacancies(full, v, vd.rng_for("st3v", v * 1000, s)), {"kind": "vac_full", "v": v, "seed": s}
        for Ld in (8, 16):
            b = domains(100, "tile", Ld, "rand_all", s)[0]
            yield b, {"kind": "dom_clean", "L_dom": Ld, "seed": s}
            for p in (0.1, 0.3):
                yield md.flip_independent(b, p, vd.rng_for("st3f", Ld, p * 1000, s)), {"kind": "dom_flip", "L_dom": Ld, "p": p, "seed": s}
            yield md.vacancies(b, 0.2, vd.rng_for("st3v", Ld, 200, s)), {"kind": "dom_vac", "L_dom": Ld, "v": 0.2, "seed": s}


def g_dir(seeds):
    s2 = max(1, seeds // 2)
    for L in (4, 8, 16, 25):
        for o in ("v", "h"):
            yield domains(100, "stripe", L, "alt_half", 0, o)[0], {"kind": "dir_stripe", "model": f"stripe_{o}", "L_dom": L, "rule": "alt_half"}
            for s in range(s2):
                yield domains(100, "stripe", L, "rand_all", s, o)[0], \
                    {"kind": "dir_stripe", "model": f"stripe_{o}", "L_dom": L, "rule": "rand_all", "seed": s}
        for s in range(s2):
            yield domains(100, "tile", L, "rand_all", s)[0], {"kind": "dir_tile", "model": "tile", "L_dom": L, "rule": "rand_all", "seed": s}
    for ly, lx in ((16, 64), (64, 16), (32, 32)):
        m = np.zeros((100, 100), bool)
        m[50 - ly // 2:50 - ly // 2 + ly, 50 - lx // 2:50 - lx // 2 + lx] = True
        yield np.where(m, tile(CELL, (100, 100)), 0), {"kind": "dir_rect", "Ly": ly, "Lx": lx}


GEN = {"finite": g_finite, "domains": g_domains, "incrystal": g_incrystal, "shape": g_shape, "point": g_point, "dir": g_dir}


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: vd.rnd(r.get(k, ""), 7) for k in keys})


def stage1_check(curves):
    """N = 100 の領域の盤の Γ_raw・Γ_corr(r_ex = 4)を、第 1 段階の表(stage1_r2)と比べる。"""
    d1 = HERE / "output" / "verify_disorder" / "stage1_r2"
    old = {}
    for f in ("domains_gamma.csv", "voronoi_gamma.csv"):
        for r in csv.DictReader(open(d1 / f, encoding="utf-8-sig")):
            if r["struct"] != CELL or r.get("cell", CELL) not in ("", CELL):
                continue
            model = r["model"] if r["model"] != "stripe" else f"stripe_{r['orient']}"
            old[(model, r["L"], r["rule"], r["seed"], r["r"])] = (float(r["gamma_raw"]), float(r["gamma_corr_ex4"]))
    out, n, dmax = [], 0, 0.0
    for c in curves:
        if c.get("group") != "domains" or c["N"] != 100 or c["r"] not in vd.RADII:
            continue
        key = (c["model"], str(c["L_dom"]), c["rule"], str(c.get("seed", 0)), str(c["r"]))
        if key not in old:
            continue
        d = max(abs(old[key][0] - c["gamma_raw"]), abs(old[key][1] - c["gamma_corr"]))
        n += 1
        dmax = max(dmax, d)
    out.append({"compared_rows": n, "max_abs_diff": dmax})
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seeds = int(vd.cli("--seeds", 20))
    t0 = time.perf_counter()
    rows, curves = [], []
    for g, fn in GEN.items():
        for board, meta in fn(seeds):
            r, c = measure(board, {"group": g, **meta}, len(rows))
            rows.append(r)
            curves += c
    write(OUT_DIR / "boards.csv", rows)
    write(OUT_DIR / "curves.csv", curves)
    chk = stage1_check(curves)
    write(OUT_DIR / "stage1_check.csv", chk)
    print(f"盤 {len(rows)}、曲線の行 {len(curves)}、{time.perf_counter() - t0:.1f} 秒、第 1 段階との一致: {chk[0]}")
