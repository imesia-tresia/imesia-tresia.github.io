r"""verify_cells.py: ver1.3.07.02 —— ユニットセル認識の検証(人工の構造で)。結晶成長の計算はしない。

    A  理想構造 × すべての位相: 1 つの位相だけが 100%、隣も同じ位相か
    B  理想構造 × セル(相互認識の表、基準として保存。ver1.3.07.03.5 から基本 8 模様)
    C  ランダムな ±1 の盤: 偶然の水準 K / 2^N と比べる
    D  90° 回転・A/B の入れ替え: 回転・入れ替えた配置が、元のセルの併進の集合(位相のどれか)に入るか。登録したほかのセルと同じか
    E  位相の違う 2 つの領域(境目が縦・横、面積比 0.25 / 0.5 / 0.75): 領域の内側と境目の窓を分けて数える
    F  種類の入れ替え(各マスを確率 r で): 理論 (1 − r)^N(位相 0)、Σ_k r^d_k (1 − r)^(N − d_k)(どれかの位相)と比べる
    G  空隙(各マスを確率 h で空に): 完全な窓の数と、完全な窓の中での一致を分ける。理論 完全な窓 / 全窓 = (1 − h)^N
    H  一部を別の構造(またはランダム)に置き換える: 中央の正方形(一辺 20 / 30 / 40)

盤は 60×60。ランダムを使う盤は seed 1〜5(--seeds N で 1〜N に増やせる)。
出力: checks/unitcell/output/verify_cells/ に A.csv 〜 H.csv、sheet_B.png(理想構造)、sheet_cases.png(代表の盤)
実行: python checks/unitcell/verify_cells.py [--seeds N]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import csv
import json
import statistics

import numpy as np

from simulation.analysis.unitcell import (
    CELLS_IMAGE, chance_exact, flip_exact_theory, get_cell, match_profile, phases, tile, translation_phase,
)

OUT_DIR = Path(__file__).resolve().parent / "output" / "verify_cells"
SIZE = 60
SHAPE = (SIZE, SIZE)
CELLS = list(CELLS_IMAGE)
RATES = (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5)


def cli_seeds(default=5):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == "--seeds" and i + 1 < len(argv):
            return int(argv[i + 1])
    return default


def rnd(v, n=4):
    return "" if v != v else round(float(v), n)


def jl(values, n=4):
    return json.dumps([rnd(v, n) for v in values])


def prof_cols(prof):
    """phase_profile の結果を csv の列にする(位相ごとのものは JSON の並び、位相の番号順)。"""
    return {
        "n_complete": prof["n_complete"], "n_exact": prof["n_exact"],
        "frac_complete_of_crystal_windows": rnd(prof["frac_complete_of_crystal_windows"]),
        "frac_exact": rnd(prof["frac_exact"]), "chance_exact": rnd(prof["chance_exact"], 6),
        "n_phases_exact": prof["n_phases_exact"], "top_share": rnd(prof["top_share"]),
        "score_spread": rnd(prof["score_spread"]),
        "n_pairs": prof["n_pairs"], "same_phase_frac": rnd(prof["same_phase_frac"]),
        "n_multi_exact": prof["n_multi_exact"],
        "exact_per_complete": jl(prof["exact_per_complete"]), "share_of_exact": jl(prof["share_of_exact"]),
        "mean_score": jl(prof["mean_score"]),
    }


def write(name, rows):
    with open(OUT_DIR / f"{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def random_board(seed, shape=SHAPE):
    return np.random.default_rng(seed).choice(np.array([-1, 1], np.int8), shape)


def flip(p, r, seed):
    m = np.random.default_rng(seed).random(p.shape) < r
    return np.where(m, -p, p).astype(np.int8)


def holes(p, h, seed):
    m = np.random.default_rng(seed).random(p.shape) < h
    return np.where(m, 0, p).astype(np.int8)


# ---------------------------------------------------------------------------
def exp_a():
    rows = []
    for c in CELLS:
        for k, a in enumerate(phases(c)):
            _, pr = match_profile(tile(c, SHAPE, a), c)
            ok = (pr["frac_exact"] == 1.0 and pr["n_phases_exact"] == 1 and pr["share_of_exact"][k] == 1.0
                  and pr["same_phase_frac"] == 1.0 and pr["n_multi_exact"] == 0)
            rows.append({"cell": c, "phase": k, "shift": str(a), "ok": ok, **prof_cols(pr)})
    return rows


def exp_b():
    rows = []
    for s in CELLS:
        for c in CELLS:
            _, pr = match_profile(tile(s, SHAPE), c)
            rows.append({"structure": s, "cell": c, **prof_cols(pr)})
    return rows


def exp_c(seeds):
    rows = []
    for seed in range(1, seeds + 1):
        p = random_board(seed)
        for c in CELLS:
            _, pr = match_profile(p, c)
            rows.append({"seed": seed, "cell": c, **prof_cols(pr)})
    return rows


def exp_d():
    rows = []
    for c in CELLS:
        base = tile(c, SHAPE)
        boards = {f"rot{90 * k}": np.rot90(base, k) for k in (1, 2, 3)}
        boards["swapAB"] = -base
        for op, p in boards.items():
            k_own = translation_phase(p, c)
            same_as = [o for o in CELLS if translation_phase(p, o) is not None]
            rows.append({"cell": c, "operation": op,
                         "in_own_translation_set": k_own is not None,
                         "own_phase": "" if k_own is None else k_own,
                         "equals_registered": " ".join(same_as)})
    return rows


def exp_e():
    rows = []
    for c in CELLS:
        h, w = get_cell(c).shape
        for kb in range(1, len(phases(c))):
            for axis in ("x", "y"):
                for cut in (15, 30, 45):
                    p = tile(c, SHAPE, phases(c)[0])
                    other = tile(c, SHAPE, phases(c)[kb])
                    if axis == "x":
                        p[:, cut:] = other[:, cut:]
                    else:
                        p[cut:, :] = other[cut:, :]
                    r, pr = match_profile(p, c)
                    m = r["maps"]
                    ny, nx = m["complete"].shape
                    yy, xx = np.indices((ny, nx))
                    start, size = (xx, w) if axis == "x" else (yy, h)
                    in0 = start + size <= cut
                    in1 = start >= cut
                    straddle = ~in0 & ~in1
                    ex = m["exact_phase"]
                    rows.append({
                        "cell": c, "phase_b": kb, "boundary": axis, "cut": cut, "area_b": round(1 - cut / SIZE, 2),
                        "n_win_region0": int(in0.sum()), "exact0_phase0": int((ex[in0] == 0).sum()),
                        "n_win_region1": int(in1.sum()), "exact1_phaseb": int((ex[in1] == kb).sum()),
                        "n_win_boundary": int(straddle.sum()), "exact_boundary": int((ex[straddle] >= 0).sum()),
                        **prof_cols(pr)})
    return rows


def exp_f(seeds):
    rows = []
    for c in CELLS:
        base = tile(c, SHAPE)
        for r_ in RATES:
            own_t, any_t = flip_exact_theory(c, r_)
            for seed in range(1, seeds + 1):
                _, pr = match_profile(flip(base, r_, seed), c)
                rows.append({"cell": c, "rate": r_, "seed": seed, "theory_phase0": rnd(own_t, 6),
                             "theory_any": rnd(any_t, 6), "measured_phase0": rnd(pr["exact_per_complete"][0], 6),
                             **prof_cols(pr)})
    return rows


def exp_g(seeds):
    rows = []
    for c in CELLS:
        hh, ww = get_cell(c).shape
        n_win = (SIZE - hh + 1) * (SIZE - ww + 1)
        base = tile(c, SHAPE)
        for h_ in RATES:
            for seed in range(1, seeds + 1):
                _, pr = match_profile(holes(base, h_, seed), c)
                rows.append({"cell": c, "hole_rate": h_, "seed": seed,
                             "theory_complete_of_all": rnd((1 - h_) ** (hh * ww), 6),
                             "complete_of_all": rnd(pr["n_complete"] / n_win, 6), **prof_cols(pr)})
    return rows


def insert_board(base_name, insert_name, side):
    p = tile(base_name, SHAPE)
    ins = random_board(1) if insert_name == "random" else tile(insert_name, SHAPE)
    lo = (SIZE - side) // 2
    p[lo:lo + side, lo:lo + side] = ins[lo:lo + side, lo:lo + side]
    return p


def exp_h():
    rows = []
    for s in CELLS:
        for ins in [o for o in CELLS if o != s] + ["random"]:
            for side in (20, 30, 40):
                p = insert_board(s, ins, side)
                for c in CELLS:
                    _, pr = match_profile(p, c)
                    rows.append({"base": s, "insert": ins, "side": side, "area_insert": round(side ** 2 / SIZE ** 2, 3),
                                 "cell": c, **prof_cols(pr)})
    return rows


# ---------------------------------------------------------------------------
def sheet(boards, path):
    """行 = 盤。列 = 結晶(赤 A / 青 B / 白 空)と、セルごとの完全一致した窓に覆われた粒子(位相ごとに色、灰色 = 覆われない)。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cmap = matplotlib.colormaps["tab10"]
    fig, axes = plt.subplots(len(boards), 1 + len(CELLS), figsize=(2.3 * (1 + len(CELLS)), 2.5 * len(boards)))
    for i, (title, p) in enumerate(boards):
        img = np.ones(p.shape + (3,))
        img[p == 1] = (0.85, 0.1, 0.1)
        img[p == -1] = (0.1, 0.2, 0.9)
        axes[i, 0].imshow(img, origin="lower", interpolation="nearest")
        axes[i, 0].set_title(title, fontsize=8)
        for j, c in enumerate(CELLS):
            r, pr = match_profile(p, c)
            cov = r["maps"]["covered"]
            im2 = np.ones(p.shape + (3,))
            im2[p != 0] = (0.75, 0.75, 0.75)
            for k in range(len(r["phases"])):
                im2[cov == k] = cmap(k % 10)[:3]
            ax = axes[i, j + 1]
            ax.imshow(im2, origin="lower", interpolation="nearest")
            ax.set_title(f"{c} ex={rnd(pr['frac_exact'], 2)} ph={pr['n_phases_exact']} "
                         f"same={rnd(pr['same_phase_frac'], 2)}", fontsize=7)
    for ax in axes.flat:
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=70)
    plt.close(fig)


def show(title, rows, keys, group):
    print(f"\n== {title}")
    print("".join(f"{k:>14}" for k in group + keys))
    for g in dict.fromkeys(tuple(r[k] for k in group) for r in rows):
        sel = [r for r in rows if tuple(r[k] for k in group) == g]

        def m(k):
            v = [r[k] for r in sel if r[k] != ""]
            return statistics.mean(v) if v else float("nan")
        print("".join(f"{str(x):>14}" for x in g) + "".join(f"{m(k):>14.4f}" for k in keys))


def main():
    seeds = cli_seeds()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    a, b, c, d = exp_a(), exp_b(), exp_c(seeds), exp_d()
    e, f, g, h = exp_e(), exp_f(seeds), exp_g(seeds), exp_h()
    for name, rows in zip("ABCDEFGH", (a, b, c, d, e, f, g, h)):
        write(name, rows)

    print(f"A: {sum(r['ok'] for r in a)} / {len(a)} が期待どおり(1 つの位相だけ 100%、隣も同じ位相、重なりなし)")
    show("B 理想構造 × セル", b, ["frac_exact", "chance_exact", "n_phases_exact", "top_share", "same_phase_frac",
                               "score_spread"], ["structure", "cell"])
    show(f"C ランダムな盤(seed 1〜{seeds} の平均)", c,
         ["frac_exact", "chance_exact", "top_share", "same_phase_frac", "n_pairs"], ["cell"])
    print("\n== D 回転・入れ替え")
    for r in d:
        print(f"  {r['cell']:10}{r['operation']:8} 元のセルの併進に入る={r['in_own_translation_set']!s:5} "
              f"位相={r['own_phase']!s:3} 同じ配置になる登録セル={r['equals_registered']}")
    print("\n== E 2 つの領域(境目の窓の完全一致 / 境目の窓、内側の窓の一致がすべて期待どおりか)")
    for cell in CELLS:
        sel = [r for r in e if r["cell"] == cell]
        inner_ok = all(r["exact0_phase0"] == r["n_win_region0"] and r["exact1_phaseb"] == r["n_win_region1"] for r in sel)
        nb = sum(r["n_win_boundary"] for r in sel)
        eb = sum(r["exact_boundary"] for r in sel)
        print(f"  {cell:10} 内側すべて一致={inner_ok}  境目の窓 {eb} / {nb} が完全一致")
    show(f"F 種類の入れ替え(seed 平均)", f, ["theory_phase0", "measured_phase0", "theory_any", "frac_exact",
                                         "same_phase_frac"], ["cell", "rate"])
    show(f"G 空隙(seed 平均)", g, ["theory_complete_of_all", "complete_of_all", "frac_exact", "same_phase_frac"],
         ["cell", "hole_rate"])
    show("H 置き換え(一辺 30、セルごと)", [r for r in h if r["side"] == 30],
         ["frac_exact", "n_phases_exact", "top_share", "same_phase_frac"], ["base", "insert", "cell"])

    sheet([(s, tile(s, SHAPE)) for s in CELLS], OUT_DIR / "sheet_B.png")
    ph = phases("dstripe2")
    two = tile("dstripe2", SHAPE, ph[0])
    two[:, 30:] = tile("dstripe2", SHAPE, ph[2])[:, 30:]
    sheet([("random seed1", random_board(1)),
           ("E dstripe2 ph0|ph2", two),
           ("F dstripe2 r=0.05", flip(tile("dstripe2", SHAPE), 0.05, 1)),
           ("G dstripe2 hole=0.2", holes(tile("dstripe2", SHAPE), 0.2, 1)),
           ("H dstripe2 + checker2 30", insert_board("dstripe2", "checker2", 30)),
           ("H checker2 + random 30", insert_board("checker2", "random", 30))], OUT_DIR / "sheet_cases.png")
    print(f"\nsaved: {OUT_DIR}")


if __name__ == "__main__":
    main()
