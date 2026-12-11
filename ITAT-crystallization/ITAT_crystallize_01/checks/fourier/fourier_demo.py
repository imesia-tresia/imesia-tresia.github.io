r"""fourier_demo.py: ver1.3.07.04 —— 2 次元フーリエ解析の動作確認。結晶成長の計算はしない。

ピークの分類や模様の判定はしない(ver1.3.07.05)。ここで確かめるのは、向き(\ と / のピークの位置)、
パーセバルの式(前処理の条件ごと)、ランダムな盤で S がほぼ平らになること、形がスペクトルにどう出るか(最初の観察)。

盤
    理想構造: 基本 8 模様(60×60、位相 0)
    ランダム: ±1 の盤 60×60(seed 1)
    M(形の対照、100×100): 実際の結晶の形に理想構造の A/B を埋めた人工の盤(元の A/B は使わない)
        H8 L 増減型 κ=4 seed 1(樹枝状)× hstripe2 / dstripe2、T1 基準 seed 8 × dstripe2
    形だけ: 同じ 2 つの形に、ランダムな ±1(seed 1)を埋めた盤
条件: 既定(前処理なし)に加え、平均を引く / Hann / 2 倍ゼロ埋め / 3 つすべて、の 5 条件でパーセバルの式を確かめる。
      図と npz・json は既定の条件だけ。前処理の比較図は M の 1 枚(H8 × hstripe2)だけ。
出力: checks/fourier/output/fourier_demo/
    boards/<盤>.png / .npz / .json、summary.csv(盤 × 条件)、overview.png(全盤の A/B の log10 S)、preprocess_M.png
実行: python checks/fourier/fourier_demo.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

import csv

import numpy as np

from simulation.analysis.fourier import fourier_analysis, save_fourier, summary_row
from simulation.analysis.unitcell import CELLS_IMAGE, tile

OUT_DIR = Path(__file__).resolve().parent / "output" / "fourier_demo"
DATA = ROOT / "data" / "runs_1554"          # 計算結果(読むだけ)
SHAPES_M = {
    "H8_L_scale_k4_s1": DATA / "h8_t1/L_scale_k4_seed1_final.png",
    "T1_baseline_s8": DATA / "h2_t1/baseline_seed8_final.png",
}
CONDITIONS = {"default": dict(), "mean_sub": dict(mean_sub=True), "hann": dict(window="hann"),
              "pad2": dict(pad=2), "all3": dict(mean_sub=True, window="hann", pad=2)}


def random_board(seed, shape):
    return np.random.default_rng(seed).choice(np.array([-1, 1], np.int8), shape)


def boards():
    out = {f"ideal_{n}": tile(n, (60, 60)) for n in CELLS_IMAGE}
    out["random_s1"] = random_board(1, (60, 60))
    from audit import load_display          # tools/audit(画像から結晶を読み戻す)
    for shape_name, path in SHAPES_M.items():
        mask = np.abs(load_display(path)) == 2
        structs = ("hstripe2", "dstripe2") if shape_name.startswith("H8") else ("dstripe2",)
        for s in structs:
            out[f"M_{shape_name}<-{s}"] = np.where(mask, tile(s, mask.shape), 0).astype(np.int8)
        out[f"M_{shape_name}<-random"] = np.where(mask, random_board(1, mask.shape), 0).astype(np.int8)
    return out


def overview(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(results)
    ncol = 4
    nrow = -(-len(names) // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(4 * ncol, 3.8 * nrow))
    for ax, name in zip(axes.flat, names):
        r = results[name]["ab"]
        ext = [r["kx"][0], r["kx"][-1], r["ky"][0], r["ky"][-1]]
        ax.imshow(np.log10(r["S"] + 1e-3), origin="lower", interpolation="nearest", extent=ext, cmap="magma",
                  vmin=-1, vmax=np.log10(max(1.0, results[name]["conditions"]["n_sites"])))
        ax.set_title(f"{name}\nA/B log10 S", fontsize=8)
        ax.set_xlabel("kx", fontsize=7)
        ax.set_ylabel("ky", fontsize=7)
    for ax in list(axes.flat)[len(names):]:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=55)
    plt.close(fig)


def preprocess_figure(crystal, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, len(CONDITIONS), figsize=(4 * len(CONDITIONS), 7.6))
    for j, (cname, cond) in enumerate(CONDITIONS.items()):
        res = fourier_analysis(crystal, **cond)
        for i, name in enumerate(("occ", "ab")):
            r = res[name]
            ext = [r["kx"][0], r["kx"][-1], r["ky"][0], r["ky"][-1]]
            axes[i, j].imshow(np.log10(r["S"] + 1e-3), origin="lower", interpolation="nearest", extent=ext, cmap="magma")
            axes[i, j].set_title(f"{cname}: {name} log10 S", fontsize=9)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=55)
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows, default = [], {}
    for name, p in boards().items():
        for cname, cond in CONDITIONS.items():
            res = fourier_analysis(p, **cond)
            rows.append({"board": name, "condition": cname, **summary_row(res)})
            if cname == "default":
                default[name] = res
                save_fourier(res, p, OUT_DIR / "boards" / name.replace("<-", "__"), title=name)
    with open(OUT_DIR / "summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    overview(default, OUT_DIR / "overview.png")
    bd = boards()
    preprocess_figure(bd["M_H8_L_scale_k4_s1<-hstripe2"], OUT_DIR / "preprocess_M.png", "M H8 L shape <- hstripe2")

    worst = max(max(float(r["occ_parseval_rel_err"]), float(r["ab_parseval_rel_err"])) for r in rows)
    print(f"{len(default)} 枚の盤 × {len(CONDITIONS)} 条件。パーセバルの式の相対誤差の最大 {worst:.1e}")
    print(f"\n{'board':34}{'n':>6}{'ab_S0':>9}{'ab_mean':>9}  A/B の上位 4 点 (kx, ky): S")
    for r in rows:
        if r["condition"] == "default":
            top = r["ab_top"].strip("[]").split("), (")
            print(f"{r['board']:34}{r['n_sites']:>6}{r['ab_S0']:>9}{r['ab_mean_S']:>9}  " + ", ".join(top[:4]))
    print(f"\nsaved: {OUT_DIR}")


if __name__ == "__main__":
    main()
