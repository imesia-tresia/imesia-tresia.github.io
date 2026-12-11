r"""plot_width.py: verify_width.py(ver1.3.07.06 第 2 段階)の表から図と、条件ごとの平均の表を作る。図の文字は英語。

    fig_width_finite.png   完全な結晶: σ(r)と L(r = 2・3・5・8)、同じ L で盤の大きさ N を変えたとき、r を k の単位にしたとき
    fig_width_domains.png  全面の領域: σ_peak と L_dom(r ごと)、同じ盤の Γ_raw(r)と L_dom
    fig_width_ratio.png    ρ = σ_peak / σ_occ: 形 × 並び(完全・反転 p = 0.3・領域 L = 8/16/32)を r ごとに
    width_means.csv        条件 × r ごとの平均と標準偏差
実行: python checks/fourier/plot_width.py
"""
import collections
import csv
import statistics as st
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

D = Path(__file__).resolve().parent / "output" / "verify_disorder" / "stage2"
RW = (2, 3, 5, 8)
KEYS = ("group", "kind", "model", "shape", "L", "L_dom", "rule", "p", "N")


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def load():
    return list(csv.DictReader(open(D / "widths.csv", encoding="utf-8-sig")))


def means(R):
    g = collections.defaultdict(list)
    for r in R:
        g[tuple(r.get(k, "") for k in KEYS) + (r["r"],)].append(r)
    out = []
    for k, rows in g.items():
        row = dict(zip(KEYS + ("r",), k))
        row["n_boards"] = len(rows)
        for c in ("sigma_peak", "sigma_occ", "rho", "center_frac_peak", "center_frac_occ", "gamma_raw", "gamma_chance"):
            v = [f(x[c]) for x in rows if f(x[c]) == f(x[c])]
            if v:
                row[c] = round(st.mean(v), 5)
                row[c + "_sd"] = round(st.pstdev(v), 5)
        out.append(row)
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(D / "width_means.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    return out


def pick(M, **kw):
    return [m for m in M if all(str(m.get(k, "")) == str(v) for k, v in kw.items())]


def fig_finite(M):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    Ls = (8, 12, 16, 24, 32, 50, 64)
    for r, c in zip(RW, ("C0", "C1", "C2", "C3")):
        y = [f(pick(M, group="finite", L=L, N=100, r=r)[0]["sigma_peak"]) for L in Ls]
        ax[0].loglog(Ls, y, "o-", color=c, label=f"r={r} (r_k={r / 100:.2f})")
        ax[0].axhline(r / 100 / np.sqrt(2), color=c, lw=0.4, ls=":")
    ax[0].loglog(Ls, 0.443 / np.array(Ls), "k--", lw=0.8, label="0.443/L (half width of sinc^2 main lobe)")
    ax[0].set_xlabel("crystal L (N = 100)")
    ax[0].set_title("sigma_peak (= sigma_occ) of perfect crystals; dotted: r_k/sqrt2", fontsize=9)
    for L, mk in ((16, "o"), (32, "s")):
        for n, c in ((64, "C0"), (100, "C1"), (128, "C2")):
            y = [f(pick(M, group="finite", L=L, N=n, r=r)[0]["sigma_peak"]) for r in RW]
            ax[1].plot(RW, y, mk + "-", color=c, label=f"L={L} N={n}")
            ax[2].plot([r / n for r in RW], y, mk + "-", color=c, label=f"L={L} N={n}")
    ax[1].set_xlabel("r (points)")
    ax[1].set_title("same crystal, different board N: sigma vs r (points)", fontsize=9)
    ax[2].set_xlabel("r_k = r / N (cycles per site)")
    ax[2].set_title("same data vs r in k units", fontsize=9)
    for a in ax:
        a.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_width_finite.png", dpi=70)
    plt.close(fig)


def fig_domains(M):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    Ls = (4, 6, 8, 12, 16, 25, 50)
    for model, ls in (("tile", "-"), ("voronoi", "--"), ("stripe_v", ":")):
        for r, c in zip(RW, ("C0", "C1", "C2", "C3")):
            y = [f(pick(M, group="domains", model=model, L_dom=L, N=100, r=r)[0]["sigma_peak"]) for L in Ls]
            g = [f(pick(M, group="domains", model=model, L_dom=L, N=100, r=r)[0]["gamma_raw"]) for L in Ls]
            ax[0].semilogx(Ls, y, "o" + ls, color=c, ms=3, label=f"{model} r={r}" if model != "stripe_v" or r == 3 else None)
            ax[1].semilogx(Ls, g, "o" + ls, color=c, ms=3, label=f"{model} r={r}" if model != "stripe_v" or r == 3 else None)
    ax[0].set_title("full-board domains: sigma_peak (sigma_occ = 0)", fontsize=9)
    ax[1].set_title("same boards: Gamma_raw(r)", fontsize=9)
    for a in ax[:2]:
        a.set_xlabel("domain size L_dom")
        a.legend(fontsize=5, ncol=2)
    rows = [m for m in M if m["group"] == "incrystal"]
    for Ld, c in (("", "k"), (8, "C0"), (16, "C1"), (32, "C2")):
        ax[2].plot(RW, [f(pick(rows, L_dom=Ld, r=r)[0]["rho"]) for r in RW], "o-", color=c,
                   label=f"crystal 64 + domains L={Ld}" if Ld else "crystal 64 perfect")
    ax[2].set_xlabel("r (points)")
    ax[2].set_title("rho = sigma_peak / sigma_occ, domains inside a 64x64 crystal", fontsize=9)
    ax[2].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_width_domains.png", dpi=70)
    plt.close(fig)


def fig_ratio(M):
    shapes = ("H8", "T1", "disk30", "square60", "dendrite_w2", "dendrite_w4", "porous30")
    arr = (("shape_perfect", "", "perfect"), ("shape_flip", "", "flip p=0.3"), ("shape_domain", 8, "domains L=8"),
           ("shape_domain", 16, "domains L=16"), ("shape_domain", 32, "domains L=32"))
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.5))
    x = np.arange(len(shapes))
    for j, r in enumerate(RW):
        for k, (kind, Ld, lab) in enumerate(arr):
            y = [f(pick(M, kind=kind, shape=s, L_dom=Ld, r=r)[0]["rho"]) for s in shapes]
            ax[j].bar(x + (k - 2) * 0.16, y, 0.15, label=lab)
        ax[j].axhline(1, color="k", lw=0.6)
        ax[j].set_xticks(x)
        ax[j].set_xticklabels(shapes, rotation=30, fontsize=7)
        ax[j].set_ylim(0, 3.5)
        ax[j].set_title(f"rho = sigma_peak / sigma_occ, r = {r}", fontsize=9)
        ax[j].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_width_ratio.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    M = means(load())
    fig_finite(M)
    fig_domains(M)
    fig_ratio(M)
    print("width_means:", len(M))
