r"""plot_xi.py: verify_xi.py(ver1.3.07.07)の表から図と、条件ごとの平均の表を作る。図の文字は英語。

    fig_xi_endpoints.png  Γ_raw の曲線と終端 A・B・C3 の位置、ξ_50 と L(終端ごと、dstripe2・checker2)、B の原因の区分
    fig_xi_coef.png       係数 c = L / ξ_50(raw、終端 A・B・C3)と L: 模様 × 領域の模型
    fig_xi_C.png          C の解の数・初期値依存・上限・巡回の割合(κ ごと、模型ごと、L ごと)
    fig_xi_point.png      点の乱れを重ねた盤: raw と corr_mean、終端 A と B、比 raw / corr_mean
    fig_xi_shape.png      形の上の領域: 終端 A・B の ξ_50 と全面の値、B の原因
    xi_means.csv          条件 × 曲線ごとの、終端ごとの ξ_50・c の平均と変動係数、判定・原因・C の状態の数、終端での Γ_chance
実行: python checks/fourier/plot_xi.py
"""
import collections
import csv
import statistics as st
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

D = Path(__file__).resolve().parent / "output" / "verify_xi"
KEYS = ("group", "cell", "model", "rule", "L_dom", "shape", "point", "p", "v", "curve")
ENDS = ("A", "B", "C2", "C3", "C4")
CELLS = ("dstripe2", "dstripe2r", "checker2", "hstripe", "vstripe2")
LS = (4, 6, 8, 12, 16, 25, 50)
C_REF = 0.44                     # 等方的な領域の c の目安(終端 A、raw)。±15% の帯を描く


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def sel(R, **kw):
    return [r for r in R if all(str(r.get(k, "")) == str(v) for k, v in kw.items())]


def mean(v):
    v = [x for x in v if x == x]
    return st.mean(v) if v else float("nan")


def cv(v):
    v = [x for x in v if x == x]
    return st.pstdev(v) / st.mean(v) if len(v) > 1 and st.mean(v) else float("nan")


def ok_xi(r, e):
    """判定が ok の盤の ξ だけを使う(回復なし・1 点より狭いは除く)。"""
    return f(r.get(f"{e}_xi_50")) if r.get(f"{e}_why") == "ok" else float("nan")


def means_table(R):
    g = collections.defaultdict(list)
    for r in R:
        g[tuple(r.get(k, "") for k in KEYS)].append(r)
    out = []
    for k, rows in g.items():
        row = dict(zip(KEYS, k))
        row["n_boards"] = len(rows)
        for e in ENDS:
            xs = [ok_xi(r, e) for r in rows]
            row[f"{e}_xi50"] = round(mean(xs), 3)
            row[f"{e}_xi50_cv"] = round(cv(xs), 3)
            row[f"{e}_c"] = round(mean([f(r[f"{e}_c"]) if r.get(f"{e}_why") == "ok" else float("nan") for r in rows]), 4)
            row[f"{e}_rout"] = round(mean([f(r.get(f"{e}_rout")) for r in rows]), 3)
            row[f"{e}_chance"] = round(mean([f(r.get(f"{e}_chance")) for r in rows]), 4)
            for col in ("why", "cause"):
                cnt = collections.Counter(r.get(f"{e}_{col}" if col == "why" else f"cause_{e}", "") for r in rows)
                row[f"{e}_{col}"] = " ".join(f"{a}:{b}" for a, b in sorted(cnt.items()))
        for kk in (2, 3, 4):
            cnt = collections.Counter(r[f"C{kk}_status"] for r in rows)
            row[f"C{kk}_status"] = " ".join(f"{a}:{b}" for a, b in sorted(cnt.items()))
            row[f"C{kk}_multi"] = round(mean([1.0 if f(r[f"C{kk}_n_exact"]) >= 2 else 0.0 for r in rows]), 3)
        ab = [ok_xi(r, "B") / ok_xi(r, "A") for r in rows]
        row["B_over_A"] = round(mean(ab), 3)
        row["frac_AB_within15"] = round(mean([1.0 if abs(x - 1) <= 0.15 else 0.0 for x in ab if x == x]), 3)
        row["r_cap"] = rows[0]["r_cap"]
        row["r_c"] = round(mean([f(r["r_c"]) for r in rows]), 2)
        out.append(row)
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(D / "xi_means.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    return out


def fig_endpoints(R, M):
    fig, ax = plt.subplots(1, 4, figsize=(21, 4.6))
    # (a) dstripe2 のタイルの曲線と終端
    cur = curve_means(R)
    for L, c in zip((4, 8, 16, 25), ("C0", "C1", "C2", "C3")):
        rho, y = cur[L]
        ax[0].plot(rho, y, color=c, label=f"tile L={L}")
        rows = sel(R, group="domains", cell="dstripe2", model="tile", L_dom=L, curve="raw")
        for e, mk in (("A", "o"), ("B", "s"), ("C3", "^")):
            x = mean([f(r[f"{e}_rout"]) for r in rows])
            ax[0].plot([x], [np.interp(x, rho, y)], mk, color=c, ms=7, mfc="none" if e != "A" else c)
    ax[0].set_xlabel("r (points, N=100)")
    ax[0].set_ylabel("Gamma_raw (mean of 20 seeds)")
    ax[0].set_title("dstripe2 tiles: endpoints A (filled o), B (square), C3 (triangle)", fontsize=9)
    ax[0].legend(fontsize=6)
    for j, cell in ((1, "dstripe2"), (2, "checker2")):
        for e, mk, c in (("A", "o", "k"), ("B", "s", "C0"), ("C2", "v", "C1"), ("C3", "^", "C2"), ("C4", "D", "C3")):
            y, s = [], []
            for L in LS:
                xs = [ok_xi(r, e) for r in sel(R, group="domains", cell=cell, model="tile", L_dom=L, curve="raw")]
                y.append(mean(xs))
                s.append(np.nanstd(xs) if any(x == x for x in xs) else np.nan)
            ax[j].errorbar(LS, y, s, fmt=mk + "-", color=c, ms=4, capsize=2, label=e)
        ax[j].plot(LS, [L / C_REF for L in LS], "k:", lw=0.7, label=f"L / {C_REF}")
        ax[j].set_xscale("log")
        ax[j].set_yscale("log")
        ax[j].set_xlabel("tile size L")
        ax[j].set_ylabel("xi_50 raw (boards with why=ok)")
        ax[j].set_title(f"{cell} tiles: xi_50 by endpoint", fontsize=9)
        ax[j].legend(fontsize=6)
    cats = ("ok", "chance_limit", "end_cutoff", "recovery_small")
    x = np.arange(len(CELLS) * 3)
    labels, bottoms = [], np.zeros(len(x))
    data = {c: [] for c in cats}
    for cell in CELLS:
        for L in (4, 8, 16):
            rows = sel(R, group="domains", cell=cell, L_dom=L, curve="raw")
            labels.append(f"{cell[:7]} {L}")
            cnt = collections.Counter(r["cause_B"] for r in rows)
            for c in cats:
                data[c].append(cnt.get(c, 0) / len(rows))
    for c, col in zip(cats, ("C2", "C3", "C1", "C7")):
        ax[3].bar(x, data[c], bottom=bottoms, color=col, label=c)
        bottoms += np.array(data[c])
    ax[3].set_xticks(x)
    ax[3].set_xticklabels(labels, rotation=60, fontsize=6)
    ax[3].set_ylabel("fraction of boards (all domain models)")
    ax[3].set_title("endpoint B: cause, by pattern and L", fontsize=9)
    ax[3].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_xi_endpoints.png", dpi=70)
    plt.close(fig)


def curve_means(R):
    """dstripe2 のタイルの Γ_raw の平均の曲線を、盤を作り直して求める(boards.csv には曲線がないため)。"""
    import verify_disorder as vd
    from simulation.analysis.fourier import fourier_analysis
    from simulation.analysis.fourier_breadth import gamma_curve, value_at
    out = {}
    grid = np.arange(0, 30.01, 0.5)
    for L in (4, 8, 16, 25):
        ys = []
        for s in range(20):
            b = vd._domains("dstripe2", "tile", L, "rand_all", s)[0]
            fa = fourier_analysis(b)
            ks, _ = vd.kset("dstripe2", b.shape)
            cur = gamma_curve(fa["ab"]["S"], vd.reference(b != 0, "dstripe2"), ks, 30)
            ys.append([value_at(cur["rho"], cur["gamma_raw"], r) for r in grid])
        out[L] = (grid, np.mean(ys, 0))
    return out


def fig_coef(R):
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.6))
    models = (("tile", "rand_all", "o"), ("voronoi", "rand_all", "s"), ("stripe_v", "alt_half", "^"), ("stripe_h", "alt_half", "v"),
              ("stripe_v", "rand_all", "<"), ("stripe_h", "rand_all", ">"))
    for j, e in enumerate(("A", "B", "C3")):
        for cell, c in zip(CELLS, ("C0", "C1", "C2", "C3", "C4")):
            for model, rule, mk in models:
                y = [mean([f(r[f"{e}_c"]) if r.get(f"{e}_why") == "ok" else float("nan")
                           for r in sel(R, group="domains", cell=cell, model=model, rule=rule, L_dom=L, curve="raw")]) for L in LS]
                ax[j].plot(LS, y, mk + "-", color=c, ms=4, lw=0.6,
                           label=f"{cell} {model} {rule}" if j == 0 and cell in ("dstripe2", "checker2") else None)
        ax[j].axhspan(C_REF * 0.85, C_REF * 1.15, color="gray", alpha=0.2)
        ax[j].set_xscale("log")
        ax[j].set_ylim(0, 0.7)
        ax[j].set_xlabel("domain size L")
        ax[j].set_ylabel("c = L / xi_50 (raw)")
        ax[j].set_title(f"coefficient c, endpoint {e} (band: {C_REF} +-15%); colors = pattern", fontsize=9)
    ax[0].legend(fontsize=5, ncol=2)
    fig.tight_layout()
    fig.savefig(D / "fig_xi_coef.png", dpi=70)
    plt.close(fig)


def fig_C(R):
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.6))
    groups = (("tile", "rand_all"), ("voronoi", "rand_all"), ("stripe_v", "alt_half"), ("stripe_v", "rand_all"))
    stats = ("multi", "init_dep", "cap", "cycle")
    for j, curve in enumerate(("raw", "corr_mean")):
        x = np.arange(len(groups) * 3)
        w = 0.2
        for k, s in enumerate(stats):
            y = []
            for model, rule in groups:
                for kk in (2, 3, 4):
                    rows = [r for r in sel(R, group="domains", rule=rule, curve=curve) if r["model"].startswith(model[:6])
                            and (model != "stripe_v" or r["model"].startswith("stripe"))]
                    if s == "multi":
                        y.append(mean([1.0 if f(r[f"C{kk}_n_exact"]) >= 2 else 0.0 for r in rows]))
                    else:
                        y.append(mean([1.0 if r[f"C{kk}_status"] == s else 0.0 for r in rows]))
            ax[j].bar(x + (k - 1.5) * w, y, w, label=s)
        ax[j].set_xticks(x)
        ax[j].set_xticklabels([f"{m[:7]} {r[:3]} k{kk}" for m, r in groups for kk in (2, 3, 4)], rotation=60, fontsize=6)
        ax[j].set_ylabel("fraction of boards (5 patterns)")
        ax[j].set_title(f"endpoint C ({curve}): >=2 exact solutions, init dependence, cap, cycle", fontsize=9)
        ax[j].legend(fontsize=6)
    for s, c in (("multi", "C0"), ("init_dep", "C1"), ("cap", "C2")):
        y = []
        for L in LS:
            rows = sel(R, group="domains", L_dom=L, curve="raw")
            if s == "multi":
                y.append(mean([1.0 if f(r["C3_n_exact"]) >= 2 else 0.0 for r in rows]))
            else:
                y.append(mean([1.0 if r["C3_status"] == s else 0.0 for r in rows]))
        ax[2].plot(LS, y, "o-", color=c, label=s)
    ax[2].set_xscale("log")
    ax[2].set_xlabel("domain size L")
    ax[2].set_title("endpoint C3 (raw), all domain models, vs L", fontsize=9)
    ax[2].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_xi_C.png", dpi=70)
    plt.close(fig)


def fig_point(R):
    conds = (("none", {}), ("flip", {"p": 0.1}), ("flip", {"p": 0.3}), ("vac", {}))
    fig, ax = plt.subplots(1, 4, figsize=(21, 4.6))
    for j, cell in enumerate(("dstripe2", "checker2", "hstripe", "vstripe2")):
        x = np.arange(len(conds) * 2)
        lab = []
        for k, (curve, e, c) in enumerate((("raw", "A", "C0"), ("raw", "B", "C1"), ("corr_mean", "A", "C2"), ("corr_mean", "B", "C3"))):
            y = []
            for L in (8, 16):
                for pt, kw in conds:
                    y.append(mean([f(r[f"{e}_xi_50"]) for r in sel(R, group="point", cell=cell, curve=curve, L_dom=L, point=pt, **kw)]))
            ax[j].bar(x + (k - 1.5) * 0.2, y, 0.2, color=c, label=f"{curve} {e}")
        for L in (8, 16):
            for pt, kw in conds:
                lab.append(f"L{L} {pt}{kw.get('p', '')}")
        ax[j].set_xticks(x)
        ax[j].set_xticklabels(lab, rotation=45, fontsize=7)
        ax[j].set_ylabel("xi_50 (mean of all boards)")
        ax[j].set_title(f"{cell}: tiles + point disorder", fontsize=9)
        ax[j].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_xi_point.png", dpi=70)
    plt.close(fig)


def fig_shape(R):
    shapes = ("H8", "T1", "disk30", "dendrite_w2")
    fig, ax = plt.subplots(1, 4, figsize=(21, 4.6))
    for j, cell in enumerate(("dstripe2", "checker2", "hstripe", "vstripe2")):
        x = np.arange(len(shapes) * 3)
        for k, (e, c) in enumerate((("A", "C0"), ("B", "C1"), ("C3", "C2"))):
            y, lim = [], []
            for Ld in (8, 16, 32):
                for s in shapes:
                    rows = sel(R, group="shape", cell=cell, shape=s, L_dom=Ld, curve="raw")
                    y.append(mean([ok_xi(r, e) for r in rows]))
                    lim.append(mean([1.0 if r["cause_B"] == "chance_limit" else 0.0 for r in rows]))
            ax[j].bar(x + (k - 1) * 0.27, y, 0.25, color=c, label=e)
            if e == "B":
                for xi, yi, li in zip(x, y, lim):
                    if li > 0.5:
                        ax[j].text(xi, yi, "*", ha="center", fontsize=12, color="r")
        for Ld, c in ((8, "C0"), (16, "C1")):
            full = mean([ok_xi(r, "A") for r in sel(R, group="domains", cell=cell, model="tile", L_dom=Ld, curve="raw")])
            ax[j].axhline(full, color=c, ls="--", lw=0.8)
        ax[j].set_xticks(x)
        ax[j].set_xticklabels([f"{s} L{Ld}" for Ld in (8, 16, 32) for s in shapes], rotation=60, fontsize=6)
        ax[j].set_ylabel("xi_50 raw (why=ok)")
        ax[j].set_title(f"{cell}: tiles on shapes; dashed: full board A (L=8,16); *: B chance_limit > 50%", fontsize=8)
        ax[j].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_xi_shape.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    R = list(csv.DictReader(open(D / "boards.csv", encoding="utf-8-sig")))
    M = means_table(R)
    fig_endpoints(R, M)
    fig_coef(R)
    fig_C(R)
    fig_point(R)
    fig_shape(R)
    print("xi_means:", len(M))
