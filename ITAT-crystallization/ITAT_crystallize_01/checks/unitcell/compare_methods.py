r"""compare_methods.py: ver1.3.07.03(ver1.3.07.03.5 で基本 8 模様に)—— 盤全体方式と局所窓方式を、人工の盤で比べる。結晶成長の計算はしない。

目的は優劣を決めることではなく、2 つの方式がどの構造・条件で違う情報を拾うかを調べること。
    盤全体方式 global_phase_match: セルを盤全体に 1 つの位相で敷き詰め、結晶のある場所だけで一致の割合 M を位相ごとに求める。
               global_null: 形と A/B の数はそのままに A/B の場所だけを入れ替えた盤(200 枚)で、最大の M の偶然の分布。
    局所窓方式 match_cells / phase_profile(ver1.3.07.01〜02)と、隣への続き方 continuation_profile(主な指標)。

盤(60×60。M は元の結晶の盤 100×100)
    A〜H  ver1.3.07.02 の verify_cells.py と同じ盤
    I  同じ構造で、片側の A/B を逆にした盤(左右で分ける盤と、上下で分ける盤を別々に。境目 30)
    J  同じ構造で、片側の位相をずらした盤(左右・上下、位相の組をすべて。境目 30)
    K  左右で違う構造(\ | /、checker2 | \、横縞 | 縦縞、2×2 横しま | 2×2 縦しま。境目 30)
    L  結晶の大きさ: 理想構造またはランダムな ±1 の正方形(一辺 4〜60)を盤の中央に置き、ほかは空
    M  実際の結晶の形に、理想構造の A/B を埋めた人工の盤(元の A/B は使わない。形だけを借りる)
         形: ver1.3.06 H8 L 増減型 κ=4 seed 1(樹枝状)、ver1.3.03 T1 基準 seed 8(\ の結晶)
         構造・セル: 登録した 8 つ(ver1.3.07.03.5 で hstripe2 などを登録したので、この検証だけのセルはなくした)

出力: checks/unitcell/output/compare_methods/
    rows.csv(1 行 = 1 つの盤 × 1 つのセル)、sheet_IJK.png、sheet_L.png、sheet_M.png
    境目のある盤(E・I・J・K)は、局所窓を「境目をまたぐ窓」と「内側の窓」に分けて数える。
実行: python checks/unitcell/compare_methods.py [--null N](入れ替え盤の枚数、既定 200)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

import csv
import json
import statistics
import time

import numpy as np

from simulation.analysis.unitcell import (
    CELLS_IMAGE, continuation_profile, get_cell, global_null, global_phase_match, phase_profile, phases,
    match_cells, tile,
)
from verify_cells import RATES, SHAPE, SIZE, flip, holes, insert_board, random_board

OUT_DIR = Path(__file__).resolve().parent / "output" / "compare_methods"
CELLS = list(CELLS_IMAGE)
NULL_SEED = 20261127
DATA = ROOT / "data" / "runs_1554"          # 計算結果(読むだけ)
SHAPES_M = {
    "H8_L_scale_k4_s1": DATA / "h8_t1/L_scale_k4_seed1_final.png",
    "T1_baseline_s8": DATA / "h2_t1/baseline_seed8_final.png",
}


def cli_int(flag, default):
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == flag and i + 1 < len(argv):
            return int(argv[i + 1])
    return default


def rnd(v, n=4):
    return "" if v != v else round(float(v), n)


def jl(values, n=4):
    return json.dumps([rnd(v, n) for v in values])


def struct(name, shape, phase=(0, 0)):
    return tile(name, shape, phase)


def cell_of(name):
    return name


# ---------------------------------------------------------------------------
# 盤を作る。1 つの盤 = dict(group, board, params, p, cells, boundary=(axis, cut) or None)
# ---------------------------------------------------------------------------
def boards_a_to_h():
    out = []
    for c in CELLS:
        for k, a in enumerate(phases(c)):
            out.append(dict(group="A", board=f"{c}_ph{k}", params={"structure": c, "phase": k}, p=tile(c, SHAPE, a), cells=[c]))
    for s in CELLS:
        out.append(dict(group="B", board=s, params={"structure": s}, p=tile(s, SHAPE), cells=CELLS))
    for seed in range(1, 6):
        out.append(dict(group="C", board=f"random_s{seed}", params={"seed": seed}, p=random_board(seed), cells=CELLS))
    for c in CELLS:
        base = tile(c, SHAPE)
        for op, p in {"rot90": np.rot90(base, 1), "rot180": np.rot90(base, 2), "rot270": np.rot90(base, 3),
                      "swapAB": -base}.items():
            out.append(dict(group="D", board=f"{c}_{op}", params={"structure": c, "operation": op}, p=p.copy(), cells=CELLS))
    for c in CELLS:
        for kb in range(1, len(phases(c))):
            for axis in ("x", "y"):
                for cut in (15, 30, 45):
                    out.append(dict(group="E", board=f"{c}_ph0|ph{kb}_{axis}{cut}",
                                    params={"structure": c, "phase_a": 0, "phase_b": kb, "axis": axis, "cut": cut},
                                    p=split(tile(c, SHAPE), tile(c, SHAPE, phases(c)[kb]), axis, cut), cells=[c],
                                    boundary=(axis, cut)))
    for c in CELLS:
        for r in RATES:
            for seed in range(1, 6):
                out.append(dict(group="F", board=f"{c}_flip{r}_s{seed}", params={"structure": c, "rate": r, "seed": seed},
                                p=flip(tile(c, SHAPE), r, seed), cells=[c]))
                out.append(dict(group="G", board=f"{c}_hole{r}_s{seed}", params={"structure": c, "rate": r, "seed": seed},
                                p=holes(tile(c, SHAPE), r, seed), cells=[c]))
    for s in CELLS:
        for ins in [o for o in CELLS if o != s] + ["random"]:
            for side in (20, 30, 40):
                out.append(dict(group="H", board=f"{s}+{ins}_{side}", params={"base": s, "insert": ins, "side": side},
                                p=insert_board(s, ins, side), cells=CELLS))
    return out


def split(a, b, axis, cut):
    p = a.copy()
    if axis == "x":
        p[:, cut:] = b[:, cut:]
    else:
        p[cut:, :] = b[cut:, :]
    return p


def boards_i_to_m():
    out = []
    for c in CELLS:
        for axis in ("x", "y"):
            base = tile(c, SHAPE)
            out.append(dict(group="I", board=f"{c}_swapAB_{axis}30", params={"structure": c, "axis": axis, "cut": 30},
                            p=split(base, -base, axis, 30), cells=CELLS, boundary=(axis, 30)))
    for c in CELLS:
        ph = phases(c)
        for ka in range(len(ph)):
            for kb in range(ka + 1, len(ph)):
                for axis in ("x", "y"):
                    out.append(dict(group="J", board=f"{c}_ph{ka}|ph{kb}_{axis}30",
                                    params={"structure": c, "phase_a": ka, "phase_b": kb, "axis": axis, "cut": 30},
                                    p=split(tile(c, SHAPE, ph[ka]), tile(c, SHAPE, ph[kb]), axis, 30), cells=[c],
                                    boundary=(axis, 30)))
    for left, right in (("dstripe2", "dstripe2r"), ("checker2", "dstripe2"), ("hstripe", "vstripe"),
                        ("hstripe2", "vstripe2")):
        out.append(dict(group="K", board=f"{left}|{right}", params={"left": left, "right": right, "axis": "x", "cut": 30},
                        p=split(struct(left, SHAPE), struct(right, SHAPE), "x", 30), cells=CELLS, boundary=("x", 30)))
    for side in (4, 6, 8, 12, 16, 24, 32, 60):
        lo = (SIZE - side) // 2
        for src in CELLS + [f"random_s{s}" for s in range(1, 6)]:
            full = random_board(int(src.split("_s")[1])) if src.startswith("random") else tile(src, SHAPE)
            p = np.zeros(SHAPE, np.int8)
            p[lo:lo + side, lo:lo + side] = full[lo:lo + side, lo:lo + side]
            out.append(dict(group="L", board=f"{src}_side{side}", params={"structure": src, "side": side}, p=p, cells=CELLS))
    from audit import load_display          # tools/audit(ver1.3.06 の見直しのスクリプト。画像から結晶を読み戻す)
    for shape_name, path in SHAPES_M.items():
        d = load_display(path)
        mask = np.abs(d) == 2
        for s in CELLS:
            full = struct(s, mask.shape)
            p = np.where(mask, full, 0).astype(np.int8)
            out.append(dict(group="M", board=f"{shape_name}<-{s}", params={"shape": shape_name, "structure": s},
                            p=p, cells=CELLS))
    return out


# ---------------------------------------------------------------------------
def boundary_counts(r, cell, boundary):
    """局所窓を、境目をまたぐ窓と内側の窓に分けて、完全な窓と完全一致の数を数える。"""
    if boundary is None:
        return {}
    axis, cut = boundary
    h, w = get_cell(cell).shape
    m = r["maps"]
    ny, nx = m["complete"].shape
    yy, xx = np.indices((ny, nx))
    start, size = (xx, w) if axis == "x" else (yy, h)
    straddle = (start < cut) & (start + size > cut)
    ex = m["exact_phase"] >= 0
    comp = m["complete"]
    return {"inner_complete": int((comp & ~straddle).sum()), "inner_exact": int((ex & ~straddle).sum()),
            "bnd_complete": int((comp & straddle).sum()), "bnd_exact": int((ex & straddle).sum())}


def evaluate(b, cell, n_null):
    p = b["p"]
    c = cell_of(cell)
    g = global_phase_match(p, c)
    nl = global_null(p, c, n=n_null, seed=NULL_SEED)
    r = match_cells(p, c, return_maps=True)
    pr = phase_profile(r)
    ct = continuation_profile(r)
    row = {"group": b["group"], "board": b["board"], "params": json.dumps(b["params"], ensure_ascii=False), "cell": cell,
           # 盤全体方式(分母 = 照合した結晶粒子の数 n_sites。どの位相でも同じ)
           "n_sites": g["n_sites"], "M": jl(g["M"]), "M_max": rnd(g["M_max"]), "M_best_phase": g["best_phase"],
           "M_spread": rnd(g["M_spread"]), "sd_single_random": rnd(g["sd_single_random"]),
           "null_mean": rnd(nl["null_mean"]), "null_p95": rnd(nl["null_p95"]), "null_max": rnd(nl["null_max"]),
           "null_frac_ge": rnd(nl["frac_ge"]), "null_n": nl["n"], "null_seed": nl["seed"],
           # 局所窓方式
           "n_complete": pr["n_complete"], "n_partial": r["n_partial"], "n_exact": pr["n_exact"],
           "frac_exact": rnd(pr["frac_exact"]), "chance_exact": rnd(pr["chance_exact"], 6),
           "n_phases_exact": pr["n_phases_exact"], "top_share": rnd(pr["top_share"]),
           "share_of_exact": jl(pr["share_of_exact"]), "n_multi_exact": pr["n_multi_exact"],
           # 隣への続き方(主)と、今の定義(記録として残す)
           "cont_all": rnd(ct["cont_all"]), "den_all": ct["den_all"], "chance_cont": rnd(ct["chance_all"]),
           "cont_dirs": json.dumps({d: rnd(v) for d, v in ct["cont"].items()}), "den_dirs": json.dumps(ct["den"]),
           "cont_c_all": rnd(ct["cont_c_all"]), "den_c_all": ct["den_c_all"], "chance_c": rnd(ct["chance_c_all"]),
           "same_phase_frac": rnd(pr["same_phase_frac"]), "n_pairs": pr["n_pairs"]}
    row.update(boundary_counts(r, c, b.get("boundary")))
    return row, r, g


# ---------------------------------------------------------------------------
def sheet(items, path, n_null):
    """行 = (盤, セル)。列: 盤 / 局所窓で完全一致した窓(位相ごとに色、灰 = 覆われない結晶) /
    盤全体で最大の M の位相に合う粒子(緑)・合わない粒子(黒)。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cmap = matplotlib.colormaps["tab10"]
    fig, axes = plt.subplots(len(items), 3, figsize=(9, 3.0 * len(items)))
    for i, (b, cell) in enumerate(items):
        p = b["p"]
        row, r, g = evaluate(b, cell, n_null)
        img = np.ones(p.shape + (3,))
        img[p == 1] = (0.85, 0.1, 0.1)
        img[p == -1] = (0.1, 0.2, 0.9)
        cov = r["maps"]["covered"]
        im2 = np.ones(p.shape + (3,))
        im2[p != 0] = (0.75, 0.75, 0.75)
        for k in range(len(r["phases"])):
            im2[cov == k] = cmap(k % 10)[:3]
        im3 = np.ones(p.shape + (3,))
        if g["n_sites"]:
            T = tile(cell_of(cell), p.shape, g["phases"][g["best_phase"]])
            im3[(p != 0) & (p == T)] = (0.2, 0.7, 0.2)
            im3[(p != 0) & (p != T)] = (0.0, 0.0, 0.0)
        for j, (im, t) in enumerate([
                (img, f"{b['group']} {b['board']}"),
                (im2, f"local {cell}: exact={row['frac_exact']} ph={row['n_phases_exact']} cont={row['cont_all']}"),
                (im3, f"global {cell}: Mmax={row['M_max']} null95={row['null_p95']} n={row['n_sites']}")]):
            axes[i, j].imshow(im, origin="lower", interpolation="nearest")
            axes[i, j].set_title(t, fontsize=7)
            axes[i, j].set_xticks([])
            axes[i, j].set_yticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=65)
    plt.close(fig)


def show(title, rows, keys, group):
    print(f"\n== {title}")
    print("".join(f"{k[:13]:>14}" for k in group + keys))
    for gk in dict.fromkeys(tuple(r[k] for k in group) for r in rows):
        sel = [r for r in rows if tuple(r[k] for k in group) == gk]

        def m(k):
            v = [r[k] for r in sel if r.get(k, "") != ""]
            return statistics.mean(v) if v else float("nan")
        print("".join(f"{str(x)[:13]:>14}" for x in gk) + "".join(f"{m(k):>14.4f}" for k in keys))


def main():
    n_null = cli_int("--null", 200)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    boards = boards_a_to_h() + boards_i_to_m()
    rows = [evaluate(b, c, n_null)[0] for b in boards for c in b["cells"]]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT_DIR / "rows.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(boards)} 枚の盤、{len(rows)} 行、{time.perf_counter() - start:.0f} s")

    for r in rows:
        r["struct"] = json.loads(r["params"]).get("structure", json.loads(r["params"]).get("left", ""))
    for r in rows:
        r["kind"] = "random" if r["struct"].startswith("random") else r["struct"]
        r["side"] = json.loads(r["params"]).get("side", "")
        r["shape"] = json.loads(r["params"]).get("shape", "")
    cols = ["n_sites", "M_max", "null_p95", "frac_exact", "n_phases_exact", "cont_all", "cont_c_all", "chance_cont"]
    show("C ランダムな盤", [r for r in rows if r["group"] == "C"], cols, ["cell"])
    show("I 片側の A/B を逆に(左右・上下の平均)", [r for r in rows if r["group"] == "I"],
         cols + ["bnd_exact", "bnd_complete"], ["struct", "cell"])
    show("J 片側の位相をずらす(位相の組・向きの平均)", [r for r in rows if r["group"] == "J"],
         cols + ["bnd_exact", "bnd_complete"], ["struct", "cell"])
    show("K 左右で違う構造", [r for r in rows if r["group"] == "K"], cols, ["board", "cell"])
    show("L 大きさ(理想構造は自分のセル、ランダムは seed 1〜5 の平均)",
         [r for r in rows if r["group"] == "L" and r["kind"] in (r["cell"], "random")], cols, ["kind", "cell", "side"])
    show("M 実際の結晶の形 + 理想構造(すべて)", [r for r in rows if r["group"] == "M"], cols, ["shape", "struct", "cell"])

    by = {b["board"]: b for b in boards}
    sheet([(by["dstripe2_swapAB_x30"], "dstripe2"), (by["dstripe2_ph0|ph1_x30"], "dstripe2"),
           (by["checker2_ph0|ph3_y30"], "checker2"), (by["dstripe2|dstripe2r"], "dstripe2"),
           (by["checker2|dstripe2"], "checker2"), (by["hstripe|vstripe"], "hstripe")], OUT_DIR / "sheet_IJK.png", n_null)
    sheet([(by[f"dstripe2_side{s}"], "dstripe2") for s in (4, 8, 16, 32)]
          + [(by[f"random_s1_side{s}"], "dstripe2") for s in (4, 8, 16)], OUT_DIR / "sheet_L.png", n_null)
    sheet([(by["H8_L_scale_k4_s1<-hstripe2"], "hstripe2"), (by["H8_L_scale_k4_s1<-hstripe2"], "hstripe"),
           (by["H8_L_scale_k4_s1<-dstripe2"], "dstripe2"), (by["T1_baseline_s8<-dstripe2"], "dstripe2"),
           (by["T1_baseline_s8<-hstripe2"], "hstripe2")], OUT_DIR / "sheet_M.png", n_null)
    print(f"saved: {OUT_DIR}  ({time.perf_counter() - start:.0f} s)")


if __name__ == "__main__":
    main()
