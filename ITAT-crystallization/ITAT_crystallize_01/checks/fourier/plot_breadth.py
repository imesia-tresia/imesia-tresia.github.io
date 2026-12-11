r"""plot_breadth.py: verify_breadth.py(ver1.3.07.06 第 3 段階)の表から図と、条件ごとの平均の表を作る。図の文字は英語。

    fig_breadth_finite.png  完全な結晶の 1/β: L ごと(N = 100)、N を変えて r を k の単位で、形ごと(√n で割る)
    fig_gamma_curves.png    Γ(r) の曲線: 領域の模型 × L(横軸 r_k と r_k·L)、点の乱れでの raw・corr・corr_mean
    fig_xi.png              回復の距離 ξ_50 と L、β(中心 / 最大)と L(盤ごとのばらつき)、形の上の領域、点の乱れを重ねたとき
    fig_directional.png     向きごとの 1/β_x・1/β_y: 帯(縦・横、4 位相ランダム / 半周期の交互。交互では分母 = 最大の版も)とタイル、長方形の結晶
    breadth_means.csv       条件ごとの ξ_50(raw・corr・corr_mean × r_out)の平均・変動係数・判定の数、β の平均
実行: python checks/fourier/plot_breadth.py
"""
import collections
import csv
import statistics as st
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

D = Path(__file__).resolve().parent / "output" / "verify_disorder" / "stage3"
KEYS = ("group", "kind", "model", "shape", "L", "L_dom", "rule", "p", "v", "N", "Ly", "Lx")
SHAPES = ("H8", "T1", "disk30", "square60", "dendrite_w2", "dendrite_w4", "porous30")


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def load(name):
    return list(csv.DictReader(open(D / name, encoding="utf-8-sig")))


def sel(R, **kw):
    return [r for r in R if all(str(r.get(k, "")) == str(v) for k, v in kw.items())]


def mean(v):
    v = [x for x in v if x == x]
    return st.mean(v) if v else float("nan")


def cv(v):
    v = [x for x in v if x == x]
    return st.pstdev(v) / st.mean(v) if len(v) > 1 and st.mean(v) else float("nan")


def curve(C, col, **kw):
    g = collections.defaultdict(list)
    for c in sel(C, **kw):
        g[int(c["r"])].append(f(c[col]))
    rs = sorted(g)
    return np.array(rs), np.array([mean(g[r]) for r in rs])


def means_table(B, C):
    g = collections.defaultdict(list)
    for b in B:
        g[tuple(b.get(k, "") for k in KEYS)].append(b)
    out = []
    for k, rows in g.items():
        row = dict(zip(KEYS, k))
        row["n_boards"] = len(rows)
        for name in ("raw", "corr", "corr_mean"):
            for o in ("o15", "o20", "o25"):
                v = [f(r[f"{name}_{o}_xi_50"]) for r in rows]
                row[f"{name}_{o}_xi50"] = round(mean(v), 3)
                row[f"{name}_{o}_xi50_cv"] = round(cv(v), 3)
                row[f"{name}_{o}_dgamma"] = round(mean([f(r[f"{name}_{o}_dgamma"]) for r in rows]), 4)
                cnt = collections.Counter(r[f"{name}_{o}_why"] for r in rows)
                row[f"{name}_{o}_why"] = " ".join(f"{a}:{b}" for a, b in sorted(cnt.items()))
        row["chance_o25"] = round(mean([f(r["chance_o25"]) for r in rows]), 4)
        out.append(row)
    ids = {b["id"]: tuple(b.get(k, "") for k in KEYS) for b in B}
    bc = collections.defaultdict(list)
    for c in C:
        if c["r"] in ("5", "12", "25"):
            bc[(ids[c["id"]], c["r"])].append(c)
    for row in out:
        key = tuple(row[k] for k in KEYS)
        for r in ("5", "12", "25"):
            rows = bc.get((key, r), [])
            for col in ("beta_peak", "beta_peak_max", "beta_occ", "betax_peak", "betay_peak", "betax_peak_max", "betay_peak_max"):
                v = [1 / f(c[col]) if f(c[col]) > 0 else float("nan") for c in rows]
                row[f"inv_{col}_r{r}"] = round(mean(v), 3)
                if col in ("beta_peak", "beta_peak_max"):
                    row[f"inv_{col}_r{r}_cv"] = round(cv(v), 3)
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(D / "breadth_means.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    return out


def fig_finite(C, B):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    for L, c in zip((8, 12, 16, 24, 32, 50, 64), plt.cm.viridis(np.linspace(0, 0.9, 7))):
        r, y = curve(C, "beta_peak", group="finite", L=L, N=100)
        ax[0].plot(r / 100, 1 / y / L, "o-", ms=2, color=c, label=f"L={L}")
    ax[0].axhline(1, color="k", lw=0.6)
    ax[0].set_xlabel("r_k = r / N")
    ax[0].set_ylabel("(1/beta) / L")
    ax[0].set_ylim(0.9, 2.5)
    ax[0].set_title("perfect LxL crystal (N=100): 1/beta_peak (= 1/beta_occ) -> L", fontsize=9)
    for L, mk in ((16, "o"), (32, "s")):
        for n, c in ((64, "C0"), (100, "C1"), (128, "C2")):
            r, y = curve(C, "beta_peak", group="finite", L=L, N=n)
            ax[1].plot(r / n, 1 / y, mk + "-", ms=2, color=c, label=f"L={L} N={n}")
    ax[1].set_xlabel("r_k = r / N")
    ax[1].set_ylabel("1/beta_peak")
    ax[1].set_title("same crystal, different N, vs r in k units", fontsize=9)
    for s, c in zip(SHAPES, plt.cm.tab10(np.arange(7))):
        r, y = curve(C, "beta_peak", kind="shape_perfect", shape=s)
        n = f(sel(B, kind="shape_perfect", shape=s)[0]["n_sites"])
        ax[2].plot(r / 100, 1 / y / np.sqrt(n), "-", color=c, label=f"{s} (n={int(n)})")
    ax[2].axhline(1, color="k", lw=0.6)
    ax[2].set_xlabel("r_k = r / N")
    ax[2].set_ylabel("(1/beta) / sqrt(n_sites)")
    ax[2].set_title("perfect structure on shapes: whole-k limit is sqrt(n_sites)", fontsize=9)
    for a in ax:
        a.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_breadth_finite.png", dpi=70)
    plt.close(fig)


def fig_curves(C):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    cols = dict(zip((4, 8, 16, 25), ("C0", "C1", "C2", "C3")))
    for model, ls in (("tile", "-"), ("voronoi", "--"), ("stripe_v", ":")):
        for L, c in cols.items():
            r, y = curve(C, "gamma_raw", group="domains", model=model, L_dom=L, N=100)
            lab = f"{model} L={L}"
            ax[0].plot(r / 100, y, ls, color=c, label=lab)
            ax[1].plot(r / 100 * L, y, ls, color=c, label=lab)
    for a in ax[:2]:
        a.axhline(0.5, color="k", lw=0.4, ls=":")
        a.set_ylabel("Gamma_raw (mean over seeds)")
        a.legend(fontsize=5, ncol=3)
    ax[0].set_xlabel("r_k = r / N")
    ax[0].set_title("full-board domains (4 random phases; stripes alternate half shift)", fontsize=9)
    ax[1].set_xlabel("r_k * L")
    ax[1].set_xlim(0, 2)
    ax[1].set_title("same, x scaled by L (vertical line: r_k*L = 0.5)", fontsize=9)
    ax[1].axvline(0.5, color="k", lw=0.4)
    for kind, kw, c in (("flip_full", {"p": 0.3}, "C3"), ("dom_clean", {"L_dom": 8}, "C0"), ("dom_flip", {"L_dom": 8, "p": 0.3}, "C1"),
                        ("vac_full", {"v": 0.3}, "C2")):
        for col, ls in (("gamma_raw", "-"), ("gamma_corr", "--"), ("gamma_corr_mean", ":")):
            r, y = curve(C, col, kind=kind, **kw)
            ax[2].plot(r / 100, y, ls, color=c, label=f"{kind} {kw} {col[6:] or 'raw'}")
    ax[2].set_xlabel("r_k = r / N")
    ax[2].set_title("point disorder: raw (solid), corr median (dashed), corr mean (dotted)", fontsize=9)
    ax[2].legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(D / "fig_gamma_curves.png", dpi=70)
    plt.close(fig)


def fig_xi(B, C):
    fig, ax = plt.subplots(1, 4, figsize=(20, 4.5))
    Ls = (4, 6, 8, 12, 16, 25, 50)
    for model, mk in (("tile", "o"), ("voronoi", "s"), ("stripe_v", "^")):
        for name, ls in (("raw", "-"), ("corr_mean", "--")):
            y, e = [], []
            for L in Ls:
                v = [f(r[f"{name}_o25_xi_50"]) for r in sel(B, group="domains", model=model, L_dom=L, N=100)]
                y.append(mean(v))
                e.append(np.nanstd(v))
            ax[0].errorbar(Ls, y, e, fmt=mk + ls, ms=4, capsize=2, label=f"{model} {name}")
    ax[0].plot(Ls, [2 * L for L in Ls], "k:", lw=0.8, label="2L")
    ax[0].axhline(100, color="gray", lw=0.6)
    ax[0].set_xscale("log")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("domain size L")
    ax[0].set_ylabel("xi_50 = N / r_50 (r_out = 0.25N)")
    ax[0].set_title("half-recovery distance of Gamma(r) (error bar: sd over seeds)", fontsize=9)
    for model, mk in (("tile", "o"), ("voronoi", "s")):
        for col, ls in (("beta_peak", "-"), ("beta_peak_max", "--")):
            for r, c in (("5", "C0"), ("25", "C3")):
                y, e = [], []
                for L in Ls:
                    v = [1 / f(x[col]) for x in sel(C, group="domains", model=model, L_dom=L, N=100, r=r)]
                    y.append(mean(v))
                    e.append(np.nanstd(v))
                ax[1].errorbar(Ls, y, e, fmt=mk + ls, color=c, ms=3, capsize=2, label=f"{model} {col} r={r}")
    ax[1].plot(Ls, Ls, "k:", lw=0.8, label="L")
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("domain size L")
    ax[1].set_ylabel("1/beta")
    ax[1].set_title("1/beta: denominator S(center) (solid) or max in window (dashed)", fontsize=9)
    x = np.arange(len(SHAPES))
    for k, Ld in enumerate((8, 16, 32)):
        y = [mean([f(r["raw_o25_xi_50"]) for r in sel(B, kind="shape_domain", shape=s, L_dom=Ld)]) for s in SHAPES]
        full = mean([f(r["raw_o25_xi_50"]) for r in sel(B, group="domains", model="tile", L_dom=Ld, N=100)]) if Ld != 32 else \
            mean([f(r["raw_o25_xi_50"]) for r in sel(B, group="incrystal", L_dom=32)])
        ax[2].bar(x + (k - 1) * 0.27, y, 0.25, color=f"C{k}", label=f"tiles L={Ld}")
        ax[2].axhline(full, color=f"C{k}", lw=0.8, ls="--")
    ax[2].set_xticks(x)
    ax[2].set_xticklabels(SHAPES, rotation=30, fontsize=7)
    ax[2].set_ylabel("xi_50 raw (r_out = 0.25N)")
    ax[2].set_title("domains on shapes; dashed: full board (L=32: inside 64x64 crystal)", fontsize=9)
    conds = (("dom_clean", {}), ("dom_flip", {"p": 0.1}), ("dom_flip", {"p": 0.3}), ("dom_vac", {"v": 0.2}))
    labels = ["clean", "flip p=0.1", "flip p=0.3", "vac v=0.2"]
    x = np.arange(len(conds))
    for k, (name, Ld) in enumerate((("raw", 8), ("corr", 8), ("corr_mean", 8), ("raw", 16), ("corr", 16), ("corr_mean", 16))):
        y = [mean([f(r[f"{name}_o25_xi_50"]) for r in sel(B, kind=kind, L_dom=Ld, **kw)]) for kind, kw in conds]
        ax[3].bar(x + (k - 2.5) * 0.13, y, 0.12, color=f"C{k % 3}", alpha=1 if Ld == 8 else 0.5, label=f"{name} L={Ld}")
    ax[3].set_xticks(x)
    ax[3].set_xticklabels(labels, fontsize=8)
    ax[3].set_ylabel("xi_50 (r_out = 0.25N)")
    ax[3].set_title("tiles + point disorder (dark: L=8, light: L=16)", fontsize=9)
    for a in ax:
        a.legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(D / "fig_xi.png", dpi=70)
    plt.close(fig)


def fig_directional(C, B):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
    Ls = (4, 8, 16, 25)
    for j, rule in enumerate(("rand_all", "alt_half")):
        for model, mk in (("stripe_v", "o"), ("stripe_h", "s"), ("tile", "^")):
            if model == "tile" and rule != "rand_all":
                continue
            kind = "dir_tile" if model == "tile" else "dir_stripe"
            for col, ls in (("betax_peak", "-"), ("betay_peak", "--"), ("betax_peak_max", "-."), ("betay_peak_max", ":")):
                if (rule == "rand_all") == col.endswith("_max"):     # 交互の帯は中心が打ち消されて発散するので、分母 = 最大の版だけ
                    continue
                y = [mean([1 / f(c[col]) for c in sel(C, kind=kind, model=model, rule=rule, L_dom=L, r=12)]) for L in Ls]
                ax[j].plot(Ls, y, mk + ls, label=f"{model} 1/{col}")
        ax[j].plot(Ls, Ls, "k:", lw=0.8, label="L")
        ax[j].set_yscale("log")
        ax[j].set_xlabel("stripe width / tile size L")
        ax[j].set_ylabel("1/beta (r = 12, square window)")
        ax[j].set_title(f"directional breadth, rule = {rule}" + (" (max denominator; center one diverges)" if rule == "alt_half" else ""),
                        fontsize=9)
        ax[j].legend(fontsize=6)
    for r in sel(B, kind="dir_rect"):
        rs, bx = curve(C, "betax_peak", id=r["id"])
        _, by = curve(C, "betay_peak", id=r["id"])
        ax[2].plot(rs / 100, 1 / bx, "-", label=f"{r['Ly']}x{r['Lx']} 1/beta_x")
        ax[2].plot(rs / 100, 1 / by, "--", label=f"{r['Ly']}x{r['Lx']} 1/beta_y")
    ax[2].set_xlabel("r_k = r / N")
    ax[2].set_title("perfect rectangular crystals (Ly x Lx)", fontsize=9)
    ax[2].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_directional.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    B, C = load("boards.csv"), load("curves.csv")
    M = means_table(B, C)
    fig_finite(C, B)
    fig_curves(C)
    fig_xi(B, C)
    fig_directional(C, B)
    print("breadth_means:", len(M))
