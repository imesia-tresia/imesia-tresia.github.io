r"""analyse_runs.py: ver1.3.03〜1.3.06 の 1554 回の最終画像を読み戻し、模様・フーリエ・Γ・ξ_50 を 1 枚ごとの表にする(ver1.3.07.08)。

過去の版のフォルダは読むだけで、何も書かない。計算本体・解析の関数は変えていない(使うだけ)。
    読み戻し: tools/audit の load_display(5 色の 4×4 ピクセルの画像 → 盤面。上下反転を戻す)。結晶 = |値| = 2、種類 = 符号。
    確認: 読み戻した結晶の数と D(order.classify の dd − du)を summary.csv と照合する(向きの確認を兼ねる)。
1 枚ごとの列
    条件: version、action、summary.csv の列(s_ を付ける)、tools/audit/results/audit_rows.csv の形の指標(full4 など)
    大きさ: n_sites、sqrt_n、bbox_h・bbox_w(外接長方形)
    模様の判定(order.classify): pattern、dist、6 指標
    ユニットセル: 盤全体方式 global_phase_match の M_max・M_spread、局所窓の summary_row(8 模様)
    フーリエ: ピークの数、最も強いピークの λ・向き、Q2・Q4、模様ごとの W、\ と / のバランス B
    模様ごとの Γ と ξ_50(基本の 8 模様すべて。読むときは dstripe2・dstripe2r・hstripe2 を中心にする):
        Γ_raw(0)・Γ_raw(2)・Γ_raw(5)
        ξ_50(raw と corr_mean、終端 B を主、終端 A を参照)、判定、原因の区分 cause_B、rec_ref、r_q80
        r_c(Γ_chance が 0.1 を超える直前の距離)、r_cap
        L_min = c · k · N / r_c(測れる領域の大きさの下限の目安。下記)
測定下限の目安 L_min(条件つきの推定。厳密な検出限界でも、実際の領域の大きさでもない)
    N   = 盤の一辺(100)
    r_c = その盤の結晶マスクと模様だけで決まる、偶然の水準の半径(点の単位。fourier_xi.chance_radius)
    c   = 0.44(ver1.3.07.07: 等方的な領域で c = L / ξ_50 ≈ 0.44 ± 15%。位相ランダムの帯などでは 0.21〜0.35 で、当てはまらない)
    k   = r_q80 / r_50 の中央値。ver1.3.07.07 の verify_xi の boards.csv(raw、全面の領域、タイル・ボロノイ、
          終端 A の判定 ok、L = 4〜25)から求める。値と元のファイルは出力の meta.json に書く
    導き方: r_50 ≈ c·N / L、回復の 8 割に届く距離 r_q80 ≈ k·r_50。r_q80 > r_c(chance_limit)になるのは L < c·k·N / r_c。
出力: studies/runs_1554/output/runs.csv(1 行 = 1 回)、checks.csv(summary との照合、同じ seed の基準の一致)、meta.json
実行: python studies/runs_1554/analyse_runs.py [--workers N](既定 12)
"""
import csv
import json
import math
import statistics as st
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data"                                 # 計算結果と参照する表(読むだけ)
for p in (str(ROOT), str(ROOT / "checks" / "fourier")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

from simulation.analysis.fourier import fourier_analysis  # noqa: E402
from simulation.analysis.fourier_breadth import gamma_curve, value_at  # noqa: E402
from simulation.analysis.fourier_disorder import far_background, reference_spectra  # noqa: E402
from simulation.analysis.fourier_features import (  # noqa: E402
    angular_profile, balance, expected_kset, find_peaks, spectral_weights,
)
from simulation.analysis.fourier_xi import chance_radius, endpoint_cap, xi_endpoints  # noqa: E402
from simulation.analysis.order import KEYS, classify  # noqa: E402
from simulation.analysis.unitcell import CELLS_IMAGE, global_phase_match, match_all, summary_row  # noqa: E402

OUT = HERE / "output"
EXPS = {   # version: (action, フォルダ)
    "1.3.03": ("H2", DATA / "runs_1554/h2_t1"),
    "1.3.04": ("H6", DATA / "runs_1554/h6_t1"),
    "1.3.05": ("H6+T", DATA / "runs_1554/h6_field_t1"),
    "1.3.06": ("H8", DATA / "runs_1554/h8_t1"),
}
AUDIT = ROOT / "tools" / "audit" / "results" / "audit_rows.csv"
AUDIT_EXP = {"1.3.03": "1.3.03 H2", "1.3.04": "1.3.04 H6", "1.3.05": "1.3.05 T", "1.3.06": "1.3.06 H8"}
XI07 = DATA / "reference/verify_xi_boards.csv"     # ver1.3.07.07 の checks/fourier/output/verify_xi/boards.csv の写し
CELLS = list(CELLS_IMAGE)
MAIN = ("dstripe2", "dstripe2r", "hstripe2")
C_ISO = 0.44
REX = 4


_LOADER = []


def _load_display():
    """tools/audit の load_display を使う(読み込んだあと、足したパスは外す)。"""
    if not _LOADER:
        p = str(ROOT / "tools" / "audit")
        sys.path.insert(0, p)
        from audit import load_display
        for q in [q for q in sys.path if q == p]:
            sys.path.remove(q)
        _LOADER.append(load_display)
    return _LOADER[0]


def read_crystal(path):
    """最終画像 → 結晶の配列(+1 = A、−1 = B、0 = 結晶なし)。"""
    disp = _load_display()(path)
    return np.where(np.abs(disp) == 2, np.sign(disp), 0).astype(np.int8)


def load_runs():
    """1554 回の一覧(summary.csv の行に version・action・画像のパスを足したもの)。"""
    runs = []
    for ver, (action, d) in EXPS.items():
        for r in csv.DictReader(open(d / "summary.csv", encoding="utf-8-sig")):
            runs.append({"version": ver, "action": action, "condition": r["condition"], "seed": int(r["seed"]),
                         "path": str(d / f"{r['condition']}_seed{r['seed']}_final.png"),
                         **{f"s_{k}": v for k, v in r.items() if k not in ("condition", "seed")}})
    return runs


def k_from_07():
    """k = r_q80 / r_50 の中央値(ver1.3.07.07 の表から)。"""
    v = []
    for r in csv.DictReader(open(XI07, encoding="utf-8-sig")):
        if (r["curve"] == "raw" and r["group"] == "domains" and r["model"] in ("tile", "voronoi") and r["A_why"] == "ok"
                and r["L_dom"] in ("4", "6", "8", "12", "16", "25") and r["r_q80"] and r["A_r_50"]):
            v.append(float(r["r_q80"]) / float(r["A_r_50"]))
    return {"k": st.median(v), "k_q25": float(np.percentile(v, 25)), "k_q75": float(np.percentile(v, 75)), "n": len(v),
            "source": XI07.relative_to(ROOT).as_posix(), "c": C_ISO}


_KS, _CAP = {}, {}


def analyse(run, k):
    cr = read_crystal(run["path"])
    mask = cr != 0
    N = cr.shape[0]
    n = int(mask.sum())
    ys, xs = np.nonzero(mask)
    o = classify(cr)
    row = {k_: v for k_, v in run.items() if k_ != "path"}
    row.update({"n_sites": n, "sqrt_n": math.sqrt(n), "bbox_h": int(np.ptp(ys) + 1) if n else 0, "bbox_w": int(np.ptp(xs) + 1) if n else 0,
                "D_img": round(o["dd"] - o["du"], 3), "pattern": o["pattern"] or "", "dist": o["distance"] if o["distance"] is not None else ""})
    for key in KEYS:
        row[f"o_{key}"] = o[key]
    for c in CELLS:
        g = global_phase_match(cr, c)
        row[f"gm_{c}_Mmax"] = g["M_max"]
        row[f"gm_{c}_Mspread"] = g["M_spread"]
    row.update(summary_row(match_all(cr)))
    fa = fourier_analysis(cr)
    S, ky, kx = fa["ab"]["S"], fa["ab"]["ky"], fa["ab"]["kx"]
    for c in CELLS:
        if c not in _KS:
            _KS[c] = expected_kset(c, cr.shape, eps=1e-6)[0]
            _CAP[c] = endpoint_cap(_KS[c], ky, kx)
    peaks, _ = find_peaks(S, ky, kx, 1.0)
    ang = angular_profile(S, ky, kx)
    W = {c: spectral_weights(S, ky, kx, {c: _KS[c]})[c]["W"] for c in CELLS}
    row.update({"n_peaks": len(peaks), "top_lambda": peaks[0]["lambda"] if peaks else "",
                "top_ky": peaks[0]["ky_c"] if peaks else "", "top_kx": peaks[0]["kx_c"] if peaks else "",
                "Q2": ang["Q2"], "Q4": ang["Q4"], "B_diag": balance(W["dstripe2"], W["dstripe2r"])})
    excl = [_KS[c] for c in CELLS]
    fo = far_background(S, ky, kx, excl, REX)
    for c in CELLS:
        row[f"W_{c}"] = W[c]
        ref = reference_spectra(mask, c)
        fr = far_background(ref["S_mean"], ky, kx, excl, REX)
        rmax = max(0.25 * N, _CAP[c])
        cur = {"raw": gamma_curve(S, ref, _KS[c], rmax), "corr_mean": gamma_curve(S, ref, _KS[c], rmax, fo["mean"], fr["mean"])}
        raw = cur["raw"]
        for r in (0, 2, 5):
            row[f"{c}_G{r}"] = value_at(raw["rho"], raw["gamma_raw"], r)
        r_c = chance_radius(raw["rho"], raw["gamma_chance"])
        row[f"{c}_r_c"] = r_c
        row[f"{c}_r_cap"] = _CAP[c]
        row[f"{c}_L_min"] = C_ISO * k * N / r_c if r_c > 0 else float("inf")
        for name, cu in cur.items():
            gam = cu["gamma_raw"] if name == "raw" else cu["gamma_corr"]
            res = xi_endpoints({"rho": cu["rho"], "gamma": gam, "chance": cu["gamma_chance"]}, N, _CAP[c], kappas=())
            t = "" if name == "raw" else "cm_"
            for e in ("B", "A"):
                row[f"{c}_{t}xi_{e}"] = res.get(f"{e}_xi_50", float("nan"))
                row[f"{c}_{t}why_{e}"] = res.get(f"{e}_why", "")
            row[f"{c}_{t}cause_B"] = res["cause_B"]
            row[f"{c}_{t}dgamma_B"] = res.get("B_dgamma", float("nan"))
            if name == "raw":
                row[f"{c}_rec_ref"] = res["rec_ref"]
                row[f"{c}_r_q80"] = res["r_q80"]
                row[f"{c}_chance_B"] = res.get("B_chance", float("nan"))
    return row


def _work(args):
    return analyse(*args)


def rnd(v, n=6):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return "" if v != v else (round(float(v), n) if math.isfinite(v) else str(v))
    return v


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: rnd(r.get(k, "")) for k in keys})


def checks(rows):
    out = []
    bad = [r for r in rows if r["n_sites"] != int(r["s_crystal"]) or abs(r["D_img"] - float(r["s_D"])) > 1e-6]
    out.append({"check": "summary の結晶の数と D が画像と一致", "n": len(rows), "mismatch": len(bad)})
    a = {r["seed"]: r for r in rows if r["version"] == "1.3.03" and r["condition"] == "baseline"}
    b = {r["seed"]: r for r in rows if r["version"] == "1.3.04" and r["condition"] == "baseline"}
    skip = {"version", "action"}
    diff, n = 0, 0
    for s in sorted(set(a) & set(b)):
        n += 1
        for key in a[s]:
            if key in skip or key.startswith("s_"):
                continue
            va, vb = a[s][key], b[s].get(key)
            if va != vb and not (isinstance(va, float) and isinstance(vb, float) and va != va and vb != vb):
                diff += 1
    out.append({"check": "1.3.03 と 1.3.04 の基準(同じ seed)で、画像から出したすべての列が一致", "n": n, "mismatch": diff})
    audit = {(r["exp"], r["condition"], r["seed"]) for r in csv.DictReader(open(AUDIT, encoding="utf-8"))}
    miss = sum((AUDIT_EXP[r["version"]], r["condition"], str(r["seed"])) not in audit for r in rows)
    out.append({"check": "audit_rows.csv(形の指標)と対応がつく", "n": len(rows), "mismatch": miss})
    return out


def join_audit(rows):
    audit = {(r["exp"], r["condition"], r["seed"]): r for r in csv.DictReader(open(AUDIT, encoding="utf-8"))}
    for r in rows:
        a = audit.get((AUDIT_EXP[r["version"]], r["condition"], str(r["seed"])), {})
        for key in ("full4", "nb_mean", "hrun", "vrun", "bbox_fill", "w_loose"):
            r[f"m_{key}"] = float(a[key]) if key in a else float("nan")


if __name__ == "__main__":
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 12
    OUT.mkdir(parents=True, exist_ok=True)
    runs = load_runs()
    assert len(runs) == 1554, len(runs)
    assert len({(r["version"], r["condition"], r["seed"]) for r in runs}) == 1554
    meta = k_from_07()
    t0 = time.perf_counter()
    with ProcessPoolExecutor(workers) as ex:
        rows = list(ex.map(_work, [(r, meta["k"]) for r in runs], chunksize=8))
    join_audit(rows)
    write(OUT / "runs.csv", rows)
    chk = checks(rows)
    write(OUT / "checks.csv", chk)
    meta.update({"n_runs": len(rows), "workers": workers, "seconds": round(time.perf_counter() - t0, 1), "main_cells": MAIN,
                 "L_min": "c * k * N / r_c (条件つきの推定の目安。厳密な検出限界ではない)"})
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} 回、{meta['seconds']} 秒、k = {meta['k']:.3f}")
    for c in chk:
        print(c)
