r"""verify_disorder.py: ver1.3.07.06 第 1 段階 —— 乱れ・有限の大きさ・領域・形が、フーリエの指標にどう出るかを人工の盤で調べる。

結晶成長の計算はしない。盤の乱れの乱数は numpy.random.default_rng(SEED0 + ...) で、シミュレーションの乱数とは無関係。
基準の構造は \(dstripe2)、盤 100×100、前処理なし。hstripe・checker2 は確認用。

グループ(--groups で選ぶ。既定は voronoi 以外の全部)
    point    点の乱れ: 独立な反転 p(主)、総数を保つ反転 p(確認)、空孔 v。20 seed
    finite   有限の大きさ: (a) 盤の大きさ N(全面)、(b) N = 100 の中の L×L の結晶、(c) L = 32 の結晶を N = 64・100・128 に
    domains  位相の違う領域(1-3a): 帯(縦・横・斜め)とタイル × 大きさ L × 位相の決め方(alt_half など)。全面
    mixture  異方向・異種の混在: 帯とタイル × L × 割合 a。全体の Γ と、\・/ の局所スペクトル(窓 8・16・32)
    shape    形: 実際の形(H8・T1)と人工の形 × 並び(完全・反転・タイルの領域)、形ごとのランダムな並び 200 枚(偶然の水準)
    indep    独立性: 反転 p × 結晶 L、反転 p × タイル L、空孔 v × 反転 p、W がほぼ同じになる 3 枚
    voronoi  ボロノイの領域(1-3b)。domains を確かめてから実行する

盤ごとに、基準の構造(と混在ではもう 1 つの構造)について:
    Γ_raw(r)、Γ_corrected(r)(b_far の除く範囲 r_ex = 2・4・8 ごと)、分子・分母、valid と理由   → {group}_gamma.csv
    強度の配分表(r ごと、重なりのない 4 領域)                                                     → {group}_budget.csv
    既存の指標(W、W2、ピークの数・位置、σ_k・center_frac、Q2・Q4、W\・W/・B)、b_far(A/B と占有)、
    位相の打ち消しの予測、領域の統計                                                                → {group}_boards.csv
    Γ_corrected の背景は中央値(正式)。比較用に、平均で引いたもの(_mean_)と中央値 / ln 2 で引いたもの(_mln2_)も記録する。
    valid は従来の基準(valid_raw・valid_corr、f_ref = frac_ref_in_K ≥ 1%)と、偶然の水準の基準
    (valid_chance・valid_chance_corr、Γ_chance = |K_r| / I_ref ≤ 0.1、暫定)を独立に記録する。
出力: checks/fourier/output/verify_disorder/stage1_r2/
    (stage1/ は最初の実行。比較用の列と偶然の水準の列を足して作り直したものが stage1_r2/。共通の列は同じ値であることを確かめた)
実行: python checks/fourier/verify_disorder.py [--groups point,finite,...] [--seeds N](既定 20)
図: python checks/fourier/plot_disorder.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import csv
import time
import zlib

import numpy as np

import make_disorder as md
from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_disorder import (
    far_background, gamma_profile, phase_prediction, power_budget, reference_spectra,
)
from simulation.analysis.fourier_features import (
    _kgrid, angular_profile, balance, dilate_kset, expected_kset, find_peaks, local_spectra, peak_width, spectral_weights,
)
from simulation.analysis.unitcell import CELLS_IMAGE, tile

OUT_DIR = Path(__file__).resolve().parent / "output" / "verify_disorder" / "stage1_r2"
LN2 = float(np.log(2))
SEED0 = 20261127
RADII = (0, 1, 2, 3, 5, 8, 12)
REX = (2, 4, 8)
CELLS8 = list(CELLS_IMAGE)
GROUPS = ("point", "finite", "domains", "mixture", "shape", "indep", "voronoi")
N0 = 100
L_DOM = (4, 6, 8, 12, 16, 25, 50)
RULES = ("alt_half", "alt_quarter", "rand_half", "rand_quarter", "rand_all")


def cli(flag, default):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == flag and i + 1 < len(argv):
            return argv[i + 1]
    return default


def rnd(v, n=6):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return "" if v != v else round(float(v), n)
    return v


# ---------- 使い回す計算 ----------
_KSET, _REF = {}, {}


def kset(cell, shape):
    eps = 1e-6 if all(s % 4 == 0 for s in shape) else 0.05
    key = (cell, shape)
    if key not in _KSET:
        _KSET[key] = (expected_kset(cell, shape, eps=eps)[0], eps)
    return _KSET[key]


def reference(mask, cell):
    key = (cell, mask.shape, mask.tobytes())
    if key not in _REF:
        if len(_REF) > 64:
            _REF.clear()
        _REF[key] = reference_spectra(mask, cell)
    return _REF[key]


def rng_for(*parts):
    """盤の乱れの乱数。条件の名前と数値から決まる(文字列は crc32 で数にする: 実行ごとに変わらない)。"""
    return np.random.default_rng([SEED0, *[zlib.crc32(p.encode()) if isinstance(p, str) else int(round(p)) for p in parts]])


# ---------- 1 枚の解析 ----------
def analyse(board, meta, structs, labels=None, shifts=None, local_wins=()):
    """戻り値 (boards の行, gamma の行, budget の行)。"""
    board = np.asarray(board, np.int8)
    mask = board != 0
    shape = board.shape
    fa = fourier_analysis(board)
    S, ky, kx = fa["ab"]["S"], fa["ab"]["ky"], fa["ab"]["kx"]
    So = fa["occ"]["S"]
    n_sites = int(mask.sum())
    excl = [kset(c, shape)[0] for c in CELLS8]
    peaks, t = find_peaks(S, ky, kx, 1.0)
    ang = angular_profile(S, ky, kx)
    wd = {c: spectral_weights(S, ky, kx, {c: kset(c, shape)[0]})[c]["W"] for c in ("dstripe2", "dstripe2r")}
    common = {**meta, "N": shape[0], "n_sites": n_sites, "fill": n_sites / board.size,
              "n_A": int((board == 1).sum()), "n_B": int((board == -1).sum()),
              "n_peaks": len(peaks), "threshold": t,
              "top_kx_c": peaks[0]["kx_c"] if peaks else float("nan"), "top_ky_c": peaks[0]["ky_c"] if peaks else float("nan"),
              "top_lambda": peaks[0]["lambda"] if peaks else float("nan"),
              "Q2": ang["Q2"], "Q4": ang["Q4"], "W_dstripe2": wd["dstripe2"], "W_dstripe2r": wd["dstripe2r"],
              "B": balance(wd["dstripe2"], wd["dstripe2r"])}
    bobs, bocc, bobs_mean = {}, {}, {}
    for rex in REX:
        fb = far_background(S, ky, kx, excl, rex)
        fo = far_background(So, ky, kx, excl, rex)
        bobs[rex] = fb["median"]
        bobs_mean[rex] = fb["mean"]
        common[f"bfar_ab_ex{rex}"] = fb["median"]
        common[f"bfar_ab_mean_ex{rex}"] = fb["mean"]
        common[f"bfar_occ_ex{rex}"] = fo["median"]
        common[f"bfar_occ_mean_ex{rex}"] = fo["mean"]
        common[f"bfar_npts_ex{rex}"] = fb["n_points"]
        bocc[rex] = fo["median"]
    if labels is not None:
        common.update(md.domain_stats(labels, mask))
    if local_wins:
        for w in local_wins:
            loc = local_spectra(board, win=w, step=max(1, w // 2))
            common[f"loc{w}_n_windows"] = loc["n_windows"]
            common[f"loc{w}_n_used"] = loc["n_used"]
            common[f"loc{w}_one_sided"] = loc["frac_one_sided"]
            common[f"loc{w}_balanced"] = loc["frac_balanced"]
            common[f"loc{w}_B_mean_abs"] = loc["B_mean_abs"]
    brows, grows, urows = [], [], []
    for X in structs:
        ks, eps = kset(X, shape)
        ref = reference(mask, X)
        Sr = ref["S_mean"]
        KY, KX = _kgrid(ky, kx)
        s0 = np.where(ks, Sr, -1)
        iy, ix = np.unravel_index(np.argmax(s0), s0.shape)
        pw = peak_width(S, ky, kx, {"ky": ky[iy], "kx": kx[ix]}, r=3)
        w = spectral_weights(S, ky, kx, {"W": ks, "W2": dilate_kset(ks, 2)})
        fr = {rex: far_background(Sr, ky, kx, excl, rex) for rex in REX}
        bref = {rex: fr[rex]["median"] for rex in REX}
        g = {rex: gamma_profile(S, ref, ks, RADII, b_obs=bobs[rex], b_ref=bref[rex]) for rex in REX}
        g_mean = {rex: gamma_profile(S, ref, ks, RADII, b_obs=bobs_mean[rex], b_ref=fr[rex]["mean"]) for rex in REX}
        g_mln2 = {rex: gamma_profile(S, ref, ks, RADII, b_obs=bobs[rex] / LN2, b_ref=bref[rex] / LN2) for rex in REX}
        row = {**common, "struct": X, "eps": eps, "W": w["W"]["W"], "W2": w["W2"]["W"],
               "main_ky": float(ky[iy]), "main_kx": float(kx[ix]), "sigma_k_r3": pw["sigma_k"], "center_frac_r3": pw["center_frac"],
               "gamma_raw_r0": g[4][0]["gamma_raw"], "gamma_corr_ex4_r0": g[4][0]["gamma_corr"],
               "gamma_raw_r12": g[4][-1]["gamma_raw"], "gamma_corr_ex4_r12": g[4][-1]["gamma_corr"]}
        for rex in REX:
            row[f"bfar_ref_ex{rex}"] = bref[rex]
            row[f"bfar_ref_mean_ex{rex}"] = fr[rex]["mean"]
        row["gamma_chance_r0"] = g[4][0]["gamma_chance"]
        row["gamma_chance_r12"] = g[4][-1]["gamma_chance"]
        if labels is not None and shifts is not None and X == structs[0]:
            row["pred_r0"] = phase_prediction(labels, shifts, ks, ky, kx, Sr)["weighted"]
        brows.append(row)
        for i, r in enumerate(RADII):
            gr = {**meta, "struct": X, "r": r}
            base = g[4][i]
            for k in ("n_points", "I_obs", "I_ref", "gamma_raw", "valid_raw", "why_raw",
                      "gamma_raw_phase_min", "gamma_raw_phase_max", "frac_ref_in_K",
                      "gamma_chance", "valid_chance", "why_chance"):
                gr[k] = base[k]
            for rex in REX:
                b = g[rex][i]
                for k in ("bg_obs", "bg_ref", "num_corr", "den_corr", "gamma_corr", "valid_corr", "why_corr"):
                    gr[f"{k}_ex{rex}"] = b[k]
                for k in ("valid_chance_corr", "why_chance_corr"):
                    gr[f"{k}_ex{rex}"] = b[k]
                for tag, gv in (("mean", g_mean), ("mln2", g_mln2)):
                    b2 = gv[rex][i]
                    for k in ("den_corr", "gamma_corr", "valid_corr", "why_corr", "valid_chance_corr", "why_chance_corr"):
                        gr[f"{k}_{tag}_ex{rex}"] = b2[k]
            grows.append(gr)
            urows.append({**meta, "struct": X, "r": r, **power_budget(S, ky, kx, ks, r)})
    return brows, grows, urows


# ---------- グループ ----------
def g_point(seeds):
    full = tile("dstripe2", (N0, N0))
    for p in (0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
        for s in range(seeds):
            yield md.flip_independent(full, p, rng_for("pi", p * 1000, s)), {"kind": "flip_indep", "p": p, "seed": s}, ["dstripe2"], {}
            yield md.flip_exact(full, p, rng_for("pe", p * 1000, s)), {"kind": "flip_exact", "p": p, "seed": s}, ["dstripe2"], {}
    for v in (0, 0.05, 0.1, 0.2, 0.4, 0.6):
        for s in range(seeds):
            yield md.vacancies(full, v, rng_for("v", v * 1000, s)), {"kind": "vacancy", "v": v, "seed": s}, ["dstripe2"], {}
    for c in ("hstripe", "checker2"):
        b = tile(c, (N0, N0))
        for s in range(seeds):
            for p in (0.1, 0.3):
                yield md.flip_independent(b, p, rng_for(c, p * 1000, s)), {"kind": "flip_indep", "p": p, "seed": s, "cell": c}, [c], {}
            yield md.vacancies(b, 0.2, rng_for(c, "v", s)), {"kind": "vacancy", "v": 0.2, "seed": s, "cell": c}, [c], {}


def g_finite(seeds):
    for n in (32, 48, 64, 100, 128, 62, 66, 98):
        yield tile("dstripe2", (n, n)), {"kind": "board_N", "L": n}, ["dstripe2"], {}
    for L in (8, 12, 16, 24, 32, 50, 64, 100):
        yield np.where(md.square(N0, L), tile("dstripe2", (N0, N0)), 0), {"kind": "crystal_L", "L": L}, ["dstripe2"], {}
    for n in (64, 100, 128):
        yield np.where(md.square(n, 32), tile("dstripe2", (n, n)), 0), {"kind": "crystal32_N", "L": 32}, ["dstripe2"], {}


def _domains(cell, model, L, rule, s, orient=""):
    rng = rng_for("dom", cell, model, orient, L, rule, s)
    if model == "stripe":
        lab, par = md.stripe_labels(N0, L, orient)
    elif model == "tile":
        lab, par = md.tile_labels(N0, L)
    else:
        lab, par = md.voronoi_labels(N0, L, rng)
    sh = md.phase_shifts(cell, par, rule, rng)
    return md.build_domains(cell, lab, sh), lab, sh


def g_domains(seeds):
    for model, orients in (("stripe", ("v", "h", "d")), ("tile", ("",))):
        for o in orients:
            for L in L_DOM:
                for rule in RULES:
                    for s in range(1 if rule.startswith("alt") else seeds):
                        b, lab, sh = _domains("dstripe2", model, L, rule, s, o)
                        yield b, {"kind": "domain", "model": model, "orient": o, "L": L, "rule": rule, "seed": s}, ["dstripe2"], \
                            {"labels": lab, "shifts": sh}
    for c, rules in (("hstripe", ("rand_half",)), ("checker2", ("rand_half", "rand_all"))):
        for L in (8, 16, 32):
            for rule in rules:
                for s in range(seeds):
                    b, lab, sh = _domains(c, "tile", L, rule, s)
                    yield b, {"kind": "domain", "model": "tile", "L": L, "rule": rule, "seed": s, "cell": c}, [c], \
                        {"labels": lab, "shifts": sh}


def g_voronoi(seeds):
    for L in (8, 12, 16, 25, 50):
        for rule in ("rand_half", "rand_quarter", "rand_all"):
            for s in range(seeds):
                b, lab, sh = _domains("dstripe2", "voronoi", L, rule, s)
                yield b, {"kind": "domain", "model": "voronoi", "L": L, "rule": rule, "seed": s}, ["dstripe2"], \
                    {"labels": lab, "shifts": sh}


PAIRS = (("dstripe2", "dstripe2r"), ("vstripe", "hstripe"), ("vstripe2", "hstripe2"), ("hstripe", "hstripe2"))


def g_mixture(seeds):
    for a_cell, b_cell in PAIRS:
        wins = (8, 16, 32) if a_cell == "dstripe2" else ()
        for L in (4, 8, 16, 25, 50):
            lab, _ = md.stripe_labels(N0, L, "v")
            chosen = [i for i in np.unique(lab) if i % 2 == 1]
            yield md.build_mixture(a_cell, b_cell, lab, chosen), \
                {"kind": "mixture", "model": "stripe", "orient": "v", "L": L, "a": 0.5, "pair": f"{a_cell}|{b_cell}"}, \
                [a_cell, b_cell], {"local_wins": wins}
            for a in (0.5, 0.25, 0.1):
                for s in range(min(seeds, 5)):
                    lab, _ = md.tile_labels(N0, L)
                    ids = np.unique(lab)
                    rng = rng_for("mix", a_cell, b_cell, L, a * 100, s)
                    chosen = rng.choice(ids, max(1, int(round(a * ids.size))), replace=False)
                    yield md.build_mixture(a_cell, b_cell, lab, chosen), \
                        {"kind": "mixture", "model": "tile", "L": L, "a": a, "seed": s, "pair": f"{a_cell}|{b_cell}"}, \
                        [a_cell, b_cell], {"local_wins": wins}
    yield tile("checker2", (N0, N0)), {"kind": "mixture", "model": "checker2", "pair": "checker2"}, \
        ["dstripe2", "dstripe2r", "checker2"], {"local_wins": (8, 16, 32)}


def g_shape(seeds):
    masks = md.shape_masks(rng_for("porous"))
    for name, m in masks.items():
        full = tile("dstripe2", (N0, N0))
        yield np.where(m, full, 0), {"kind": "perfect", "shape": name}, ["dstripe2"], {}
        for s in range(seeds):
            for p in (0.1, 0.3):
                yield np.where(m, md.flip_independent(full, p, rng_for("sp", name, p * 1000, s)), 0), \
                    {"kind": "flip_indep", "shape": name, "p": p, "seed": s}, ["dstripe2"], {}
            for L in (8, 16, 32):
                b, lab, sh = _domains("dstripe2", "tile", L, "rand_all", s)
                lab_m = np.where(m, lab, -1)
                yield np.where(m, b, 0), {"kind": "domain", "shape": name, "model": "tile", "L": L, "rule": "rand_all", "seed": s}, \
                    ["dstripe2"], {"labels": lab_m, "shifts": sh}


def null_shape(n_null):
    """形ごとのランダムな ±1 の並び(偶然の水準)。Γ_raw(0)・Γ_raw(3)・b_far(ex4) だけ。"""
    masks = md.shape_masks(rng_for("porous"))
    masks["full"] = np.ones((N0, N0), bool)
    rows = []
    ks, _ = kset("dstripe2", (N0, N0))
    excl = [kset(c, (N0, N0))[0] for c in CELLS8]
    for name, m in masks.items():
        ref = reference(m, "dstripe2")
        rng = rng_for("null", name)
        for i in range(n_null):
            b = np.where(m, rng.choice(np.array([-1, 1], np.int8), m.shape), 0)
            fa = fourier_analysis(b)["ab"]
            g = gamma_profile(fa["S"], ref, ks, (0, 3))
            rows.append({"shape": name, "i": i, "n_sites": int(m.sum()), "gamma_raw_r0": g[0]["gamma_raw"],
                         "gamma_raw_r3": g[1]["gamma_raw"],
                         "bfar_ab_ex4": far_background(fa["S"], fa["ky"], fa["kx"], excl, 4)["median"]})
    return rows


def g_indep(seeds):
    s_n = min(seeds, 10)
    full = tile("dstripe2", (N0, N0))
    for p in (0, 0.1, 0.3):
        for L in (16, 32, 50, 100):
            for s in range(s_n):
                b = np.where(md.square(N0, L), md.flip_independent(full, p, rng_for("pL", p * 1000, L, s)), 0)
                yield b, {"kind": "flip_x_crystal", "p": p, "L": L, "seed": s}, ["dstripe2"], {}
        for L in (8, 16, 32):
            for s in range(s_n):
                d, lab, sh = _domains("dstripe2", "tile", L, "rand_all", s)
                yield md.flip_independent(d, p, rng_for("pD", p * 1000, L, s)), \
                    {"kind": "flip_x_domain", "p": p, "L": L, "rule": "rand_all", "seed": s}, ["dstripe2"], \
                    {"labels": lab, "shifts": sh}
    for v in (0, 0.2, 0.4):
        for p in (0, 0.1, 0.3):
            for s in range(s_n):
                b = md.vacancies(md.flip_independent(full, p, rng_for("vp1", v * 1000, p * 1000, s)), v,
                                 rng_for("vp2", v * 1000, p * 1000, s))
                yield b, {"kind": "vac_x_flip", "v": v, "p": p, "seed": s}, ["dstripe2"], {}
    # W がほぼ同じ(約 0.25)になる 3 種類
    yield np.where(md.square(N0, 50), full, 0), {"kind": "triplet", "triplet": "crystal_L50"}, ["dstripe2"], {}
    for s in range(seeds):
        yield md.flip_independent(full, 0.25, rng_for("tp", s)), {"kind": "triplet", "triplet": "flip_p0.25", "seed": s}, \
            ["dstripe2"], {}
        d, lab, sh = _domains("dstripe2", "tile", 50, "rand_all", 1000 + s)
        yield d, {"kind": "triplet", "triplet": "domain_tile_L50", "seed": s}, ["dstripe2"], {"labels": lab, "shifts": sh}


GEN = {"point": g_point, "finite": g_finite, "domains": g_domains, "mixture": g_mixture, "shape": g_shape,
       "indep": g_indep, "voronoi": g_voronoi}


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: rnd(r.get(k, "")) for k in keys})


def run_group(name, seeds):
    t0 = time.perf_counter()
    B, G, U = [], [], []
    for board, meta, structs, extra in GEN[name](seeds):
        meta = {"group": name, **meta}
        meta.setdefault("cell", structs[0])
        b, g, u = analyse(board, meta, structs, extra.get("labels"), extra.get("shifts"), extra.get("local_wins", ()))
        B += b
        G += g
        U += u
    write(OUT_DIR / f"{name}_boards.csv", B)
    write(OUT_DIR / f"{name}_gamma.csv", G)
    write(OUT_DIR / f"{name}_budget.csv", U)
    if name == "shape":
        write(OUT_DIR / "shape_null.csv", null_shape(200))
    print(f"{name}: 行 {len(B)}、{time.perf_counter() - t0:.1f} 秒")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    groups = cli("--groups", ",".join(g for g in GROUPS if g != "voronoi")).split(",")
    seeds = int(cli("--seeds", 20))
    for g in groups:
        run_group(g, seeds)
