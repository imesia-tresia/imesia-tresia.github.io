r"""plot_runs.py: analyse_runs.py の表(1554 回)から、条件ごとの表と図を作る(ver1.3.07.08)。図の文字は英語。

集計用の区分(模様ごと。読むための目安で、新しい指標ではない。閾値 G_ALIGNED = 0.5 は暫定)
    aligned   位相までそろっている: Γ_raw(0) ≥ 0.5 で、終端 B で回復がない(判定が ok でない)
    domains   ξ_50 が測れた: 終端 B の判定 ok、cause_B = ok(位相のずれた領域がある)
    chance    偶然の水準の中: cause_B = chance_limit(その模様がないか、領域が L_min より小さい。区別できない)
    weak      それ以外(回復がなく Γ_raw(0) < 0.5: その模様は弱いか、ない)
    Γ は同じ占有に完全な構造を埋めた盤と比べるので、形(樹枝状など)を打ち消す。aligned は「粒子の種類の割り当てが、その模様の
    1 つの位相に従う」ことで、連続した層や縞が目に見えることではない。形は m_full4 などと画像で見る。

    cond_means.csv     条件ごと: 結晶の数、形、Γ_raw(0)・Γ_raw(5)、区分の割合、ξ_50(domains の盤の中央値)、L_min、B_diag、ユニットセルの M_max
    fig_runs_gamma.png 条件ごとの Γ_raw(0)・Γ_raw(5)(\、/、横縞 hstripe2)と結晶の数
    fig_runs_state.png 条件ごとの区分の割合(\、/、hstripe2)
    fig_runs_xi.png    domains の盤の ξ_50_raw(終端 B)と ξ_50_corr_mean、L_min
    fig_runs_lmin.png  L_min と結晶の大きさ、chance の割合
    fig_runs_examples.png 代表例の結晶とスペクトル(条件ごとに、結晶の数が中央値に最も近い seed)
実行: python studies/runs_1554/plot_runs.py
"""
import collections
import csv
import statistics as st
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
MAIN = (("dstripe2", "\\"), ("dstripe2r", "/"), ("hstripe2", "hstripe2"))
STATES = ("aligned", "domains", "chance", "weak")
G_ALIGNED = 0.5
VCOL = {"1.3.03": "C0", "1.3.04": "C1", "1.3.05": "C2", "1.3.06": "C3"}
EXAMPLES = (("1.3.03", "baseline"), ("1.3.03", "C_k4"), ("1.3.04", "Cs_k2"), ("1.3.05", "D_absx_k4"),
            ("1.3.06", "L_scale_k4"), ("1.3.06", "N_scale_k4"))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def mean(v):
    v = [x for x in v if x == x]
    return st.mean(v) if v else float("nan")


def median(v):
    v = [x for x in v if x == x]
    return st.median(v) if v else float("nan")


def state(r, c):
    if r[f"{c}_why_B"] == "ok" and r[f"{c}_cause_B"] == "ok":
        return "domains"
    if r[f"{c}_cause_B"] == "chance_limit":
        return "chance"
    if f(r[f"{c}_G0"]) >= G_ALIGNED:
        return "aligned"
    return "weak"


def groups(R):
    g = collections.OrderedDict()
    for r in R:
        g.setdefault((r["version"], r["condition"]), []).append(r)
    return g


def cond_table(G):
    out = []
    for (v, c), rows in G.items():
        row = {"version": v, "action": rows[0]["action"], "condition": c, "n": len(rows),
               "crystal": round(mean([f(r["n_sites"]) for r in rows]), 1), "m_full4": round(mean([f(r["m_full4"]) for r in rows]), 3),
               "D": round(mean([f(r["s_D"]) for r in rows]), 3), "B_diag": round(mean([f(r["B_diag"]) for r in rows]), 3)}
        for cell, _ in MAIN:
            for k in ("G0", "G5"):
                row[f"{cell}_{k}"] = round(mean([f(r[f"{cell}_{k}"]) for r in rows]), 3)
            cnt = collections.Counter(state(r, cell) for r in rows)
            for s in STATES:
                row[f"{cell}_{s}"] = round(cnt.get(s, 0) / len(rows), 3)
            dom = [r for r in rows if state(r, cell) == "domains"]
            row[f"{cell}_xi_B_med"] = round(median([f(r[f"{cell}_xi_B"]) for r in dom]), 2)
            row[f"{cell}_cm_xi_B_med"] = round(median([f(r[f"{cell}_cm_xi_B"]) for r in dom]), 2)
            row[f"{cell}_L_min_med"] = round(median([f(r[f"{cell}_L_min"]) for r in rows]), 2)
            row[f"{cell}_Mmax"] = round(mean([f(r[f"gm_{cell}_Mmax"]) for r in rows]), 3)
        out.append(row)
    with open(OUT / "cond_means.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


def _xlabels(ax, M):
    ax.set_xticks(range(len(M)))
    ax.set_xticklabels([f"{m['version'][-2:]} {m['condition']}" for m in M], rotation=90, fontsize=6)
    for i, m in enumerate(M):
        ax.get_xticklabels()[i].set_color(VCOL[m["version"]])


def fig_gamma(M):
    fig, ax = plt.subplots(4, 1, figsize=(17, 13), sharex=True)
    x = np.arange(len(M))
    for j, (cell, lab) in enumerate(MAIN):
        ax[j].bar(x - 0.2, [m[f"{cell}_G0"] for m in M], 0.4, color="C0", label="Gamma_raw(0)")
        ax[j].bar(x + 0.2, [m[f"{cell}_G5"] for m in M], 0.4, color="C1", label="Gamma_raw(5)")
        ax[j].set_ylim(0, 1.05)
        ax[j].set_ylabel(lab)
        ax[j].legend(fontsize=7, loc="upper right")
        ax[j].set_title(f"{cell} ({lab}): mean over seeds; shape is cancelled by the same-mask reference", fontsize=9)
    ax[3].bar(x, [m["crystal"] for m in M], color=[VCOL[m["version"]] for m in M])
    ax[3].set_ylabel("crystal sites")
    ax3 = ax[3].twinx()
    ax3.plot(x, [m["m_full4"] for m in M], "k.-", lw=0.6, label="full4")
    ax3.set_ylabel("full4 (fraction of sites with 4 crystal neighbours)")
    _xlabels(ax[3], M)
    fig.tight_layout()
    fig.savefig(OUT / "fig_runs_gamma.png", dpi=70)
    plt.close(fig)


def fig_state(M):
    fig, ax = plt.subplots(3, 1, figsize=(17, 10), sharex=True)
    x = np.arange(len(M))
    cols = {"aligned": "C2", "domains": "C0", "chance": "C7", "weak": "C1"}
    for j, (cell, lab) in enumerate(MAIN):
        bottom = np.zeros(len(M))
        for s in STATES:
            y = np.array([m[f"{cell}_{s}"] for m in M])
            ax[j].bar(x, y, bottom=bottom, color=cols[s], label=s)
            bottom += y
        ax[j].set_ylabel(f"{lab} fraction")
        ax[j].set_title(f"{cell}: aligned (G0>=0.5, no recovery) / domains (xi measured) / chance (absent or < L_min) / weak", fontsize=9)
        ax[j].legend(fontsize=7, loc="upper right", ncol=4)
    _xlabels(ax[2], M)
    fig.tight_layout()
    fig.savefig(OUT / "fig_runs_state.png", dpi=70)
    plt.close(fig)


def fig_xi(R, M):
    fig, ax = plt.subplots(2, 1, figsize=(17, 9), sharex=True)
    G = groups(R)
    keys = [(m["version"], m["condition"]) for m in M]
    for j, (cell, lab) in enumerate(MAIN[:2]):
        for i, k in enumerate(keys):
            rows = [r for r in G[k] if state(r, cell) == "domains"]
            ax[j].plot([i - 0.15] * len(rows), [f(r[f"{cell}_xi_B"]) for r in rows], ".", color="C0", ms=3)
            ax[j].plot([i + 0.15] * len(rows), [f(r[f"{cell}_cm_xi_B"]) for r in rows], ".", color="C1", ms=3)
            ax[j].plot([i - 0.3, i + 0.3], [M[i][f"{cell}_L_min_med"] / 0.44] * 2, "k-", lw=1)
        ax[j].plot([], [], ".", color="C0", label="xi_50 raw (endpoint B)")
        ax[j].plot([], [], ".", color="C1", label="xi_50 corr_mean (endpoint B)")
        ax[j].plot([], [], "k-", label="xi at L_min (= L_min / 0.44)")
        ax[j].set_ylabel(f"{lab} xi_50 (sites)")
        ax[j].set_ylim(0, 100)
        ax[j].legend(fontsize=7, loc="upper right")
        ax[j].set_title(f"{cell}: boards in state 'domains' only", fontsize=9)
    _xlabels(ax[1], M)
    fig.tight_layout()
    fig.savefig(OUT / "fig_runs_xi.png", dpi=70)
    plt.close(fig)


def fig_lmin(R):
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    for v, c in VCOL.items():
        rows = [r for r in R if r["version"] == v]
        ax[0].plot([f(r["sqrt_n"]) for r in rows], [f(r["dstripe2_L_min"]) for r in rows], ".", color=c, ms=3, label=v)
        ax[1].plot([f(r["sqrt_n"]) for r in rows], [f(r["dstripe2_r_c"]) for r in rows], ".", color=c, ms=3, label=v)
    ax[0].set_xlabel("sqrt(crystal sites)")
    ax[0].set_ylabel("L_min (dstripe2) = c k N / r_c")
    ax[0].set_ylim(0, 40)
    ax[0].set_title("estimated lower bound of measurable domain size (conditional estimate)", fontsize=9)
    ax[1].set_xlabel("sqrt(crystal sites)")
    ax[1].set_ylabel("r_c (points)")
    ax[1].set_title("chance radius r_c from the crystal mask (dstripe2)", fontsize=9)
    for a in ax:
        a.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "fig_runs_lmin.png", dpi=70)
    plt.close(fig)


def fig_examples(R):
    sys.path.insert(0, str(HERE))
    import analyse_runs as ar
    from simulation.analysis.fourier import fourier_analysis
    fig, ax = plt.subplots(2, len(EXAMPLES), figsize=(3.2 * len(EXAMPLES), 6.6))
    for j, (v, c) in enumerate(EXAMPLES):
        rows = [r for r in R if r["version"] == v and r["condition"] == c]
        med = median([f(x["n_sites"]) for x in rows])
        r = min(rows, key=lambda x: (abs(f(x["n_sites"]) - med), int(x["seed"])))      # 結晶の数が中央値に最も近い seed
        run = next(x for x in ar.load_runs() if x["version"] == v and x["condition"] == c and x["seed"] == int(r["seed"]))
        cr = ar.read_crystal(run["path"])
        ax[0, j].imshow(cr, origin="lower", cmap="bwr", vmin=-1.5, vmax=1.5, interpolation="nearest")
        ax[0, j].set_title(f"{v} {c} seed{r['seed']}\nn={r['n_sites']} (median-size seed)", fontsize=8)
        S = fourier_analysis(cr)["ab"]["S"]
        ax[1, j].imshow(np.log10(S + 1e-3), origin="lower", cmap="magma", extent=(-0.5, 0.5, -0.5, 0.5))
        st_ = " ".join(f"{lab}:{state(r, cell)[:4]}" for cell, lab in MAIN)
        ax[1, j].set_title(f"log10 S(k)\n{st_}", fontsize=7)
        for a in ax[:, j]:
            a.set_xticks([])
            a.set_yticks([])
    fig.tight_layout()
    fig.savefig(OUT / "fig_runs_examples.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    R = list(csv.DictReader(open(OUT / "runs.csv", encoding="utf-8-sig")))
    M = cond_table(groups(R))
    fig_gamma(M)
    fig_state(M)
    fig_xi(R, M)
    fig_lmin(R)
    fig_examples(R)
    print("conditions:", len(M))
