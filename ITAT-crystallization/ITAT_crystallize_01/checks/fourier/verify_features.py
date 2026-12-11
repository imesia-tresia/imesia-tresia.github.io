r"""verify_features.py: ver1.3.07.05 —— フーリエ空間の特徴の指標を、人工の盤で確かめる。結晶成長の計算はしない。

    basic   基本 8 模様。盤の一辺 60・64・100(周期 4 の倍数)と 62(倍数でない: 漏れを見る)
    overlap 2×2 市松と \・/ の混在: checker2 / 左右で \ と / / \ と / の小さな領域の市松並べ(領域の一辺 8・16・32)。盤 64
    multi   複数の周期: 格子状(4 の倍数の行と列が A)/ 2×2 横しま | 2×2 縦しま / 横しま | 2×2 横しま。盤 64
    ring    同心円(λ = 4・6・8)、同心四角(λ = 4・6・8)、中心をずらした同心円(λ = 6)。盤 100
    shape   形の対照 M(ver1.3.07.04 と同じ: 実際の結晶の形 + 理想構造の A/B)
    preproc 前処理の比較(なし / 平均 / Hann / 2 倍ゼロ埋め): \ 60・\ 62・同心円 λ6・M(H8 + 2×2 横しま)
    fpr     偶然の検出率: ランダムな ±1 の盤 200 枚(60、100、60 + Hann、60 + ゼロ埋め)、形 + ランダムな A/B 200 枚(H8・T1)

構造ごとの重みは、期待される点ちょうど(W_)と、周り半径 2 点まで広げたもの(W2_)の両方を出す。
期待される k の集合の eps: 前処理なし・平均のみ → 1e-6、Hann・ゼロ埋め → 0.05。一辺 62 は両方の eps で行を作る。
出力: checks/fourier/output/verify_features/
    boards.csv(盤 × 条件ごとの指標)、peaks.csv(ピークの一覧)、fpr.csv、profiles.npz(A(θ)、R(|k|)、局所の B)、
    sheet_basic.png、sheet_overlap.png(局所の B の地図と分布)、sheet_multi_ring.png、sheet_shape.png
実行: python checks/fourier/verify_features.py [--fpr N](偶然の検出率の盤の枚数、既定 200)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

import csv
import json
import math
import time

import numpy as np

from simulation.analysis.fourier_features import (
    ab_spectrum, angular_profile, balance, dilate_kset, expected_kset, find_peaks, local_spectra, peak_width, radial_profile,
    spectral_weights,
)
from simulation.analysis.unitcell import CELLS_IMAGE, tile

OUT_DIR = Path(__file__).resolve().parent / "output" / "verify_features"
CELLS = list(CELLS_IMAGE)
DATA = ROOT / "data" / "runs_1554"          # 計算結果(読むだけ)
SHAPES_M = {
    "H8": DATA / "h8_t1/L_scale_k4_seed1_final.png",
    "T1": DATA / "h2_t1/baseline_seed8_final.png",
}
CONDS = {"none": {}, "mean_sub": {"mean_sub": True}, "hann": {"window": "hann"}, "pad2": {"pad": 2}}


def cli_int(flag, default):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == flag and i + 1 < len(argv):
            return int(argv[i + 1])
    return default


def rnd(v, n=4):
    return "" if v is None or v != v else round(float(v), n)


def random_board(seed, shape):
    return np.random.default_rng(seed).choice(np.array([-1, 1], np.int8), shape)


def halves(a, b, axis="x"):
    p = a.copy()
    h, w = p.shape
    if axis == "x":
        p[:, w // 2:] = b[:, w // 2:]
    else:
        p[h // 2:, :] = b[h // 2:, :]
    return p


def patchwork(size, d):
    """\\ と / の領域(一辺 d)を市松に並べた盤。"""
    a, b = tile("dstripe2", (size, size)), tile("dstripe2r", (size, size))
    y, x = np.indices((size, size))
    return np.where(((y // d) + (x // d)) % 2 == 0, a, b).astype(np.int8)


def grid4(size):
    y, x = np.indices((size, size))
    return np.where((x % 4 == 0) | (y % 4 == 0), 1, -1).astype(np.int8)


def rings(size, lam, kind="circle", center=None):
    cy, cx = center if center else (size / 2 - 0.5, size / 2 - 0.5)
    y, x = np.indices((size, size))
    r = np.hypot(y - cy, x - cx) if kind == "circle" else np.maximum(np.abs(y - cy), np.abs(x - cx))
    return np.where(np.cos(2 * np.pi * r / lam) >= 0, 1, -1).astype(np.int8)


def shape_masks():
    from audit import load_display
    return {k: np.abs(load_display(p)) == 2 for k, p in SHAPES_M.items()}


def boards():
    out = []
    for size in (60, 64, 100, 62):
        for c in CELLS:
            out.append(("basic", f"{c}_{size}", tile(c, (size, size)), ["none"]))
    out.append(("overlap", "checker2_64", tile("checker2", (64, 64)), ["none"]))
    out.append(("overlap", "dstripe2_64", tile("dstripe2", (64, 64)), ["none"]))
    out.append(("overlap", "halves_x_64", halves(tile("dstripe2", (64, 64)), tile("dstripe2r", (64, 64))), ["none"]))
    for d in (8, 16, 32):
        out.append(("overlap", f"patch{d}_64", patchwork(64, d), ["none"]))
    out.append(("multi", "grid4_64", grid4(64), ["none"]))
    out.append(("multi", "hstripe2|vstripe2_64", halves(tile("hstripe2", (64, 64)), tile("vstripe2", (64, 64))), ["none"]))
    out.append(("multi", "hstripe|hstripe2_64", halves(tile("hstripe", (64, 64)), tile("hstripe2", (64, 64))), ["none"]))
    for lam in (4, 6, 8):
        out.append(("ring", f"circle_l{lam}_100", rings(100, lam), ["none"]))
        out.append(("ring", f"square_l{lam}_100", rings(100, lam, "square"), ["none"]))
    out.append(("ring", "circle_l6_offcenter_100", rings(100, 6, center=(30, 40)), ["none"]))
    masks = shape_masks()
    for sh, structs in (("H8", ("hstripe2", "dstripe2")), ("T1", ("dstripe2",))):
        for s in structs:
            out.append(("shape", f"M_{sh}<-{s}", np.where(masks[sh], tile(s, masks[sh].shape), 0).astype(np.int8), ["none"]))
    pre = [("preproc", "dstripe2_60", tile("dstripe2", (60, 60))), ("preproc", "dstripe2_62", tile("dstripe2", (62, 62))),
           ("preproc", "circle_l6_100", rings(100, 6)),
           ("preproc", "M_H8<-hstripe2", np.where(masks["H8"], tile("hstripe2", masks["H8"].shape), 0).astype(np.int8))]
    for g, n, p in pre:
        out.append((g, n, p, list(CONDS)))
    return out


def analyse(group, name, p, cond, eps=None, with_local=False):
    pre = CONDS[cond]
    eps = eps if eps is not None else (1e-6 if cond in ("none", "mean_sub") else 0.05)
    S, ky, kx, b = ab_spectrum(p, **pre)
    peaks, t = find_peaks(S, ky, kx, b)
    sets, caps = {}, {}
    for c in CELLS:
        sets[c], caps[c] = expected_kset(c, p.shape, eps=eps, **pre)
    w = spectral_weights(S, ky, kx, sets)
    ang = angular_profile(S, ky, kx)
    rad = radial_profile(S, ky, kx)
    row = {"group": group, "board": name, "condition": cond, "eps": eps, "shape": "x".join(map(str, p.shape)),
           "n_sites": int((p != 0).sum()), "b": rnd(b), "threshold": rnd(t, 2), "n_peaks": len(peaks),
           "peaks_top3": "; ".join(f"({q['kx']:+.3f},{q['ky']:+.3f}) S={q['S_pair']:.1f} lam={q['lambda']:.2f} th={q['theta_deg']:.0f}"
                                   for q in peaks[:3])}
    w2 = spectral_weights(S, ky, kx, {c: dilate_kset(m, 2) for c, m in sets.items()})
    for c in CELLS:
        row[f"W_{c}"] = rnd(w[c]["W"])
    for c in CELLS:
        row[f"W2_{c}"] = rnd(w2[c]["W"])
    row["W_chance"] = json.dumps({c: rnd(w[c]["chance"], 5) for c in CELLS})
    row["kset_points"] = json.dumps({c: w[c]["n_points"] for c in CELLS})
    row["kset_captured_min"] = rnd(min(caps.values()), 6)
    row["B_diag"] = rnd(balance(w["dstripe2"]["W"], w["dstripe2r"]["W"]))
    row["Q2"], row["Q4"] = rnd(ang["Q2"]), rnd(ang["Q4"])
    for k in ("ring_k", "ring_lambda", "ring_width", "ring_cv", "ring_Q2", "ring_Q4", "ring_R"):
        row[k] = rnd(rad[k])
    if peaks:
        pw = peak_width(S, ky, kx, peaks[0])
        row["top_sigma_k"], row["top_center_frac"] = rnd(pw["sigma_k"], 5), rnd(pw["center_frac"])
    loc = None
    if with_local:
        loc = local_spectra(p)
        for k in ("n_windows", "n_used", "B_mean_abs", "frac_one_sided", "frac_balanced"):
            row[f"local_{k}"] = rnd(loc[k])
    return row, peaks, {"S": S, "ky": ky, "kx": kx, "ang": ang, "rad": rad, "loc": loc}


def fpr(n_boards):
    rows = []
    masks = shape_masks()
    specs = [("random_60", (60, 60), None, "none"), ("random_100", (100, 100), None, "none"),
             ("random_60", (60, 60), None, "hann"), ("random_60", (60, 60), None, "pad2"),
             ("shape_H8+random", masks["H8"].shape, masks["H8"], "none"),
             ("shape_T1+random", masks["T1"].shape, masks["T1"], "none")]
    for name, shape, mask, cond in specs:
        hits, maxs = 0, []
        for seed in range(1, n_boards + 1):
            p = random_board(seed, shape)
            if mask is not None:
                p = np.where(mask, p, 0).astype(np.int8)
            S, ky, kx, b = ab_spectrum(p, **CONDS[cond])
            pk, t = find_peaks(S, ky, kx, b)
            hits += bool(pk)
            KY, KX = np.meshgrid(ky, kx, indexing="ij")
            maxs.append(float(S[~((KY == 0) & (KX == 0))].max() / b))
        rows.append({"boards": name, "condition": cond, "n": n_boards, "alpha": 0.01,
                     "threshold_over_b": rnd(math.log((S.size - 1) / 0.01), 3),
                     "frac_boards_with_peak": rnd(hits / n_boards), "max_S_over_b_mean": rnd(np.mean(maxs), 3),
                     "max_S_over_b_p99": rnd(np.quantile(maxs, 0.99), 3)})
    return rows


# ---------------------------------------------------------------------------
def _img(ax, p, title):
    img = np.ones(p.shape + (3,))
    img[p == 1] = (0.85, 0.1, 0.1)
    img[p == -1] = (0.1, 0.2, 0.9)
    ax.imshow(img, origin="lower", interpolation="nearest")
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])


def sheet(items, path):
    """行 = 盤: 盤 / log10 S / A(θ) / R(|k|)。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(len(items), 4, figsize=(15, 3.2 * len(items)))
    for i, (name, p, row, d) in enumerate(items):
        _img(axes[i, 0], p, name)
        ext = [d["kx"][0], d["kx"][-1], d["ky"][0], d["ky"][-1]]
        axes[i, 1].imshow(np.log10(d["S"] + 1e-3), origin="lower", extent=ext, cmap="magma", interpolation="nearest")
        axes[i, 1].set_title(f"log10 S  peaks={row['n_peaks']}", fontsize=8)
        a = d["ang"]
        axes[i, 2].plot(a["theta_deg"], a["A"], "o-", ms=3)
        axes[i, 2].set_title(f"A(theta)  Q2={row['Q2']} Q4={row['Q4']}", fontsize=8)
        axes[i, 2].set_xlabel("theta (deg)", fontsize=7)
        r = d["rad"]
        axes[i, 3].plot(r["k"], r["R"], "-")
        axes[i, 3].set_title(f"R(|k|)  ring k={row['ring_k']} lam={row['ring_lambda']} cv={row['ring_cv']}", fontsize=8)
        axes[i, 3].set_xlabel("|k|", fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=55)
    plt.close(fig)


def sheet_local(items, path):
    """行 = 盤: 盤 / 窓ごとの B(赤 = \\、青 = /、灰 = 使わない窓)/ B の分布。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(len(items), 3, figsize=(11, 3.3 * len(items)))
    for i, (name, p, row, d) in enumerate(items):
        _img(axes[i, 0], p, name)
        loc = d["loc"]
        B = np.where(loc["diag"] >= 0.5, loc["B"], np.nan)
        axes[i, 1].imshow(B, origin="lower", cmap="bwr", vmin=-1, vmax=1, interpolation="nearest")
        axes[i, 1].set_title(f"local B (win {loc['win']}, step {loc['step']})  used {loc['n_used']}/{loc['n_windows']}", fontsize=8)
        axes[i, 1].set_xticks([])
        axes[i, 1].set_yticks([])
        axes[i, 2].hist(B[~np.isnan(B)], bins=np.linspace(-1, 1, 21))
        axes[i, 2].set_title(f"B: one-sided={row['local_frac_one_sided']} balanced={row['local_frac_balanced']}  "
                             f"global B={row['B_diag']}", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=60)
    plt.close(fig)


def main():
    n_fpr = cli_int("--fpr", 200)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    rows, peak_rows, keep = [], [], {}
    local_boards = {"checker2_64", "dstripe2_64", "halves_x_64", "patch8_64", "patch16_64", "patch32_64",
                    "M_H8<-dstripe2", "M_T1<-dstripe2"}
    for group, name, p, conds in boards():
        for cond in conds:
            row, peaks, d = analyse(group, name, p, cond, with_local=(name in local_boards and cond == "none"))
            rows.append(row)
            keep[(name, cond)] = (p, row, d)
            for q in peaks:
                peak_rows.append({"group": group, "board": name, "condition": cond,
                                  **{k: (rnd(v, 5) if isinstance(v, float) else v) for k, v in q.items()}})
            if name.endswith("_62") and cond == "none":
                row2, _, _ = analyse(group, name, p, cond, eps=0.05)
                row2["condition"] = "none_eps0.05"
                rows.append(row2)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    for fname, data, fields in (("boards.csv", rows, keys), ("peaks.csv", peak_rows, list(peak_rows[0]))):
        with open(OUT_DIR / fname, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(data)
    fp = fpr(n_fpr)
    with open(OUT_DIR / "fpr.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(fp[0]))
        w.writeheader()
        w.writerows(fp)
    np.savez_compressed(OUT_DIR / "profiles.npz", **{
        f"{n}|{c}|{k}": v for (n, c), (_, _, d) in keep.items()
        for k, v in (("A", d["ang"]["A"]), ("R", d["rad"]["R"]), ("k", d["rad"]["k"]))},
        **{f"{n}|{c}|local_B": d["loc"]["B"] for (n, c), (_, _, d) in keep.items() if d["loc"] is not None})

    def items(names, cond="none"):
        return [(n, *keep[(n, cond)]) for n in names]
    sheet(items([f"{c}_64" for c in CELLS] + ["dstripe2_62"]), OUT_DIR / "sheet_basic.png")
    sheet_local(items(["checker2_64", "dstripe2_64", "halves_x_64", "patch8_64", "patch16_64", "patch32_64"]),
                OUT_DIR / "sheet_overlap.png")
    sheet(items(["grid4_64", "hstripe2|vstripe2_64", "hstripe|hstripe2_64", "circle_l6_100", "square_l6_100",
                 "circle_l6_offcenter_100", "circle_l4_100", "square_l4_100"]), OUT_DIR / "sheet_multi_ring.png")
    sheet(items(["M_H8<-hstripe2", "M_H8<-dstripe2", "M_T1<-dstripe2"]), OUT_DIR / "sheet_shape.png")
    sheet_local(items(["M_H8<-dstripe2", "M_T1<-dstripe2"]), OUT_DIR / "sheet_shape_local.png")
    print(f"{len(rows)} 行、{len(peak_rows)} ピーク、偶然の検出率 {len(fp)} 通り × {n_fpr} 枚、{time.perf_counter() - start:.0f} s")
    print(f"saved: {OUT_DIR}")


if __name__ == "__main__":
    main()
