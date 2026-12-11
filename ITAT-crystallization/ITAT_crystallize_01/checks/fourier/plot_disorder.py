r"""plot_disorder.py: verify_disorder.py(ver1.3.07.06 第 1 段階)の表から図を作る。図の文字は英語(日本語の字体に依存しないため)。

    fig_point.png    点の乱れ: Γ(0)・W と p・v、b_far(中央値・平均、A/B・占有)、Γ_raw / Γ_corrected と r、盤とスペクトルの例
    fig_finite.png   有限の大きさ: W と L・N、Γ、σ_k(r = 3)と L、ピークの数
    fig_domains.png  位相の違う領域: 盤とスペクトルの例、Γ_raw(r) と L(帯・タイル・ボロノイ)、Γ(0) と盤ごとの予測
    fig_mixture.png  混在: \ の Γ(r)(2×2 市松と混在)、局所スペクトルの片寄った窓の割合(L × 窓)
    fig_shape.png    形: 形ごとの完全な盤とスペクトル、Γ_raw(r)、W と Γ(0)、偶然の水準
    fig_triplet.png  W がほぼ同じになる 3 種類: 盤、スペクトル、Γ(r)、配分表、b_far
    fig_background_valid.png  Γ_corrected の背景の比較(中央値 = 正式、平均、中央値 / ln 2)と、2 つの valid の基準(f_ref と Γ_chance)
    condition_means.csv  条件ごとの平均。比較用の Γ_corrected と Γ_chance、valid の割合も含む
実行: python checks/fourier/plot_disorder.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import collections
import csv
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import make_disorder as md  # noqa: E402
import verify_disorder as vd  # noqa: E402
from simulation.analysis.fourier_features import ab_spectrum  # noqa: E402
from simulation.analysis.unitcell import tile  # noqa: E402

D = vd.OUT_DIR
RADII = list(vd.RADII)


def load(name):
    p = D / name
    return list(csv.DictReader(open(p, encoding="utf-8-sig"))) if p.exists() else []


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def mean_by(rows, keyf, val):
    g = collections.defaultdict(list)
    for r in rows:
        g[keyf(r)].append(f(r[val]))
    return {k: (st.mean(v), st.pstdev(v)) for k, v in g.items()}


def gamma_curves(G, sel, col="gamma_raw"):
    """sel(row) が真の行の、r ごとの平均。"""
    g = collections.defaultdict(list)
    for r in G:
        if sel(r):
            g[int(r["r"])].append(f(r[col]))
    return [st.mean(g[r]) for r in RADII]


def show_board(ax, b, title):
    ax.imshow(b, origin="lower", cmap="bwr_r", vmin=-1, vmax=1, interpolation="nearest")
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])


def show_spec(ax, b, title, zoom=None):
    S, ky, kx, _ = ab_spectrum(b)
    ext = [kx[0], kx[-1], ky[0], ky[-1]]
    ax.imshow(np.log10(S + 1e-3), origin="lower", extent=ext, cmap="magma", vmin=-3, vmax=np.log10(S.max() + 1e-3))
    if zoom:
        ax.set_xlim(zoom[0], zoom[1])
        ax.set_ylim(zoom[2], zoom[3])
    ax.set_title(title, fontsize=8)
    ax.tick_params(labelsize=6)


def fig_point():
    B, G = load("point_boards.csv"), load("point_gamma.csv")
    fig, ax = plt.subplots(2, 4, figsize=(17, 8))
    d = [r for r in B if r["cell"] == "dstripe2"]
    for kind, mk in (("flip_indep", "o"), ("flip_exact", "x")):
        m = mean_by([r for r in d if r["kind"] == kind], lambda r: f(r["p"]), "gamma_raw_r0")
        ps = sorted(m)
        ax[0, 0].errorbar(ps, [m[p][0] for p in ps], [m[p][1] for p in ps], marker=mk, ls="", label=f"Gamma_raw(0) {kind}")
    pp = np.linspace(0, 0.5, 50)
    ax[0, 0].plot(pp, (1 - 2 * pp) ** 2, "k--", lw=1, label="(1-2p)^2")
    m = mean_by([r for r in d if r["kind"] == "vacancy"], lambda r: f(r["v"]), "gamma_raw_r0")
    mw = mean_by([r for r in d if r["kind"] == "vacancy"], lambda r: f(r["v"]), "W")
    vs = sorted(m)
    ax[0, 0].plot(vs, [m[v][0] for v in vs], "s", label="Gamma_raw(0) vacancy (x = v)")
    ax[0, 0].plot(vs, [mw[v][0] for v in vs], "^", label="W vacancy (x = v)")
    ax[0, 0].plot(pp, 1 - pp, "g:", lw=1, label="1 - v")
    ax[0, 0].set_xlabel("p or v")
    ax[0, 0].set_title("peak: Gamma_raw(0) and W", fontsize=9)
    ax[0, 0].legend(fontsize=6)
    for col, lab, ls in (("bfar_ab_ex4", "ab median", "o-"), ("bfar_ab_mean_ex4", "ab mean", "o--"),
                         ("bfar_occ_ex4", "occ median", "s-"), ("bfar_occ_mean_ex4", "occ mean", "s--")):
        m = mean_by([r for r in d if r["kind"] == "flip_indep"], lambda r: f(r["p"]), col)
        ps = sorted(m)
        ax[0, 1].plot(ps, [m[p][0] for p in ps], ls, label=f"flip: {lab}")
        m = mean_by([r for r in d if r["kind"] == "vacancy"], lambda r: f(r["v"]), col)
        vs = sorted(m)
        ax[0, 2].plot(vs, [m[v][0] for v in vs], ls, label=f"vacancy: {lab}")
    ax[0, 1].plot(pp, 4 * pp * (1 - pp), "k:", label="4p(1-p)")
    ax[0, 1].plot(pp, np.log(2) * 4 * pp * (1 - pp), "k-.", lw=0.8, label="ln2 * 4p(1-p)")
    ax[0, 2].plot(pp * 1.2, pp * 1.2, "k:", label="v")
    ax[0, 2].plot(pp * 1.2, np.log(2) * pp * 1.2, "k-.", lw=0.8, label="ln2 * v")
    for a, t in ((ax[0, 1], "b_far vs p (independent flips), r_ex = 4"), (ax[0, 2], "b_far vs v (vacancies), r_ex = 4")):
        a.set_title(t, fontsize=9)
        a.legend(fontsize=6)
    for p, c in ((0.1, "C0"), (0.3, "C1"), (0.5, "C2")):
        sel = lambda r, p=p: r["cell"] == "dstripe2" and r["kind"] == "flip_indep" and f(r["p"]) == p
        ax[0, 3].plot(RADII, gamma_curves(G, sel), "o-", color=c, label=f"p={p} raw")
        for rex, ls in ((2, ":"), (4, "--"), (8, "-.")):
            ax[0, 3].plot(RADII, gamma_curves(G, sel, f"gamma_corr_ex{rex}"), ls, color=c, lw=0.9,
                          label=f"p={p} corr ex{rex}" if p == 0.1 else None)
        ax[0, 3].axhline((1 - 2 * p) ** 2, color=c, lw=0.5)
    sel = lambda r: r["cell"] == "dstripe2" and r["kind"] == "vacancy" and f(r["v"]) == 0.4
    ax[0, 3].plot(RADII, gamma_curves(G, sel), "s-", color="C3", label="v=0.4 raw")
    ax[0, 3].plot(RADII, gamma_curves(G, sel, "gamma_corr_ex4"), "s--", color="C3", lw=0.9, label="v=0.4 corr ex4")
    ax[0, 3].set_xlabel("r (points)")
    ax[0, 3].set_title("Gamma(r): raw (solid) and corrected", fontsize=9)
    ax[0, 3].legend(fontsize=6)
    full = tile("dstripe2", (100, 100))
    b1 = md.flip_independent(full, 0.1, vd.rng_for("pi", 100, 0))
    b2 = md.vacancies(full, 0.2, vd.rng_for("v", 200, 0))
    show_board(ax[1, 0], b1[:40, :40], "flip p=0.1 (40x40 crop)")
    show_spec(ax[1, 1], b1, "log10 S, flip p=0.1")
    show_board(ax[1, 2], b2[:40, :40], "vacancy v=0.2 (40x40 crop)")
    show_spec(ax[1, 3], b2, "log10 S, vacancy v=0.2")
    fig.tight_layout()
    fig.savefig(D / "fig_point.png", dpi=70)
    plt.close(fig)


def fig_finite():
    B = load("finite_boards.csv")
    fig, ax = plt.subplots(1, 4, figsize=(18, 4.2))
    for kind, mk in (("crystal_L", "o-"), ("board_N", "s"), ("crystal32_N", "^")):
        rows = [r for r in B if r["kind"] == kind]
        x = [f(r["L"]) if kind != "crystal32_N" else f(r["N"]) for r in rows]
        ax[0].plot(x, [f(r["W"]) for r in rows], mk, label=f"W {kind}")
        ax[0].plot(x, [f(r["W2"]) for r in rows], mk, mfc="none", label=f"W2 {kind}")
        ax[1].plot(x, [f(r["gamma_raw_r0"]) for r in rows], mk, label=f"Gamma_raw(0) {kind}")
        ax[1].plot(x, [f(r["gamma_raw_r12"]) for r in rows], mk, mfc="none", label=f"Gamma_raw(12) {kind}")
        ax[3].plot(x, [f(r["n_peaks"]) for r in rows], mk, label=kind)
    L = np.array([8, 12, 16, 24, 32, 50, 64, 100])
    ax[0].plot(L, (L / 100) ** 2, "k:", label="(L/N)^2, N=100")
    ax[0].set_xlabel("L (crystal) or N (board)")
    ax[0].set_title("W and W2 (x: L for crystal_L/board_N, N for crystal32_N)", fontsize=8)
    ax[1].set_ylim(0, 1.1)
    ax[1].set_title("Gamma_raw (reference = same occupancy)", fontsize=9)
    rows = [r for r in B if r["kind"] == "crystal_L"]
    ax[2].loglog([f(r["L"]) for r in rows], [f(r["sigma_k_r3"]) for r in rows], "o-", label="sigma_k (r=3), N=100")
    rows = [r for r in B if r["kind"] == "crystal32_N"]
    ax[2].loglog([32] * len(rows), [f(r["sigma_k_r3"]) for r in rows], "^", label="L=32, N=64/100/128")
    ax[2].loglog(L, 0.886 / L / 2, "k:", label="0.443/L (reference slope)")
    ax[2].set_xlabel("L")
    ax[2].set_title("existing peak width sigma_k (r = 3 points)", fontsize=9)
    ax[3].set_title("number of peaks above threshold", fontsize=9)
    for a in ax:
        a.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_finite.png", dpi=70)
    plt.close(fig)


def fig_domains():
    B, G = load("domains_boards.csv"), load("domains_gamma.csv")
    V, GV = load("voronoi_boards.csv"), load("voronoi_gamma.csv")
    fig = plt.figure(figsize=(18, 11))
    ex = [("stripe", "v", 16, "alt_half", 0), ("stripe", "v", 16, "alt_quarter", 0), ("tile", "", 16, "rand_all", 0),
          ("voronoi", "", 16, "rand_all", 0)]
    zoom = (0.05, 0.45, 0.05, 0.45)
    for i, (model, o, L, rule, s) in enumerate(ex):
        b, _, _ = vd._domains("dstripe2", model, L, rule, s, o)
        show_board(fig.add_subplot(3, 6, i + 1 if i < 2 else i + 1), b[:50, :50], f"{model} {o} L={L} {rule} (50x50)")
    for i, (model, o, L, rule, s) in enumerate(ex[:2]):
        b, _, _ = vd._domains("dstripe2", model, L, rule, s, o)
        show_spec(fig.add_subplot(3, 6, 5 + i), b, f"log10 S near (1/4,1/4): {rule}", zoom)
    panels = [("stripe v, alt_half", B, G, lambda r: r["model"] == "stripe" and r["orient"] == "v" and r["rule"] == "alt_half"),
              ("stripe v, rand_all", B, G, lambda r: r["model"] == "stripe" and r["orient"] == "v" and r["rule"] == "rand_all"),
              ("tile, rand_all", B, G, lambda r: r["model"] == "tile" and r["rule"] == "rand_all"),
              ("tile, rand_quarter", B, G, lambda r: r["model"] == "tile" and r["rule"] == "rand_quarter"),
              ("voronoi, rand_all", V, GV, lambda r: r["rule"] == "rand_all"),
              ("stripe d, alt_half", B, G, lambda r: r["model"] == "stripe" and r["orient"] == "d" and r["rule"] == "alt_half")]
    for j, (title, _, GG, sel) in enumerate(panels):
        ax = fig.add_subplot(3, 6, 7 + j)
        Ls = sorted({int(r["L"]) for r in GG if sel(r) and r["cell"] == "dstripe2"})
        for L in Ls:
            ax.plot(RADII, gamma_curves(GG, lambda r, L=L: sel(r) and r["cell"] == "dstripe2" and int(r["L"]) == L), "o-",
                    ms=3, label=f"L={L}")
        if "alt_half" in title and "stripe v" in title:
            for L in Ls:
                ax.axvline(100 / (2 * L), color="gray", lw=0.4)
            ax.axhline(8 / np.pi ** 2, color="k", ls=":", lw=0.8)
        ax.set_ylim(-0.02, 1.02)
        ax.set_title(f"Gamma_raw(r): {title}", fontsize=8)
        ax.set_xlabel("r (points)", fontsize=7)
        ax.legend(fontsize=5)
    ax = fig.add_subplot(3, 3, 7)
    rows = [r for r in B + V if r.get("pred_r0", "") != ""]
    ax.plot([f(r["pred_r0"]) for r in rows], [f(r["gamma_raw_r0"]) for r in rows], ".", ms=3)
    ax.plot([0, 1], [0, 1], "k:", lw=0.8)
    ax.set_xlabel("predicted |sum n_i e^(i phi_i)|^2 / n^2")
    ax.set_ylabel("Gamma_raw(0)")
    ax.set_title(f"Gamma_raw(0) vs per-board prediction ({len(rows)} boards)", fontsize=9)
    ax = fig.add_subplot(3, 3, 8)
    for model, BB, mk in (("tile", B, "o"), ("voronoi", V, "s")):
        for rule, c in (("rand_half", "C0"), ("rand_quarter", "C1"), ("rand_all", "C2")):
            rows = [r for r in BB if (BB is V or r["model"] == model) and r["rule"] == rule and r["cell"] == "dstripe2"]
            m = mean_by(rows, lambda r: int(r["L"]), "gamma_raw_r0")
            Ls = sorted(m)
            ax.errorbar(Ls, [m[L][0] for L in Ls], [m[L][1] for L in Ls], marker=mk, color=c, ls="-" if model == "tile" else "--",
                        capsize=2, label=f"{model} {rule}")
    Ls = np.array([4, 6, 8, 12, 16, 25, 50])
    ax.plot(Ls, (Ls / 100.0) ** 2, "k:", label="(L/N)^2")
    ax.set_xscale("log")
    ax.set_xlabel("L")
    ax.set_title("Gamma_raw(0): mean +- sd over 20 seeds", fontsize=9)
    ax.legend(fontsize=6)
    ax = fig.add_subplot(3, 3, 9)
    for model, BB, GG, mk in (("tile", B, G, "o-"), ("voronoi", V, GV, "s--")):
        for r_ in (2, 5, 12):
            rows = [g for g in GG if (GG is GV or g["model"] == model) and g["rule"] == "rand_all" and g["cell"] == "dstripe2"
                    and int(g["r"]) == r_]
            m = mean_by(rows, lambda r: int(r["L"]), "gamma_raw")
            Ls = sorted(m)
            ax.plot(Ls, [m[L][0] for L in Ls], mk, label=f"{model} r={r_}")
    ax.set_xscale("log")
    ax.set_xlabel("L")
    ax.set_title("Gamma_raw(r) vs L, rand_all", fontsize=9)
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_domains.png", dpi=65)
    plt.close(fig)


def fig_mixture():
    B, G = load("mixture_boards.csv"), load("mixture_gamma.csv")
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.5))
    sel = lambda r: r["pair"] == "checker2" and r["struct"] == "dstripe2"
    ax[0].plot(RADII, gamma_curves(G, sel), "k*-", label="checker2 board: \\")
    for L, c in ((4, "C0"), (8, "C1"), (16, "C2"), (50, "C3")):
        sel = lambda r, L=L: r["pair"] == "dstripe2|dstripe2r" and r["model"] == "tile" and f(r["a"]) == 0.5 and \
            int(f(r["L"])) == L and r["struct"] == "dstripe2"
        ax[0].plot(RADII, gamma_curves(G, sel), "o-", color=c, label=f"\\|/ tiles a=0.5 L={L}: \\")
    ax[0].set_title("Gamma_raw(r) for \\: checker2 vs \\|/ mixtures", fontsize=9)
    ax[0].set_ylim(0, 0.6)
    for a, c in ((0.1, "C0"), (0.25, "C1"), (0.5, "C2")):
        for struct, mk in (("dstripe2", "o-"), ("dstripe2r", "s--")):
            sel = lambda r, a=a, s=struct: r["pair"] == "dstripe2|dstripe2r" and r["model"] == "tile" and f(r["a"]) == a and \
                int(f(r["L"])) == 16 and r["struct"] == s
            ax[1].plot(RADII, gamma_curves(G, sel), mk, color=c, label=f"a(/)={a}: {struct}")
        ax[1].axhline(a, color=c, lw=0.4)
        ax[1].axhline(1 - a, color=c, lw=0.4)
    ax[1].set_title("Gamma_raw(r), \\|/ tiles L=16 (lines: area fractions)", fontsize=9)
    rows = [r for r in B if r["pair"] == "dstripe2|dstripe2r" and r["struct"] == "dstripe2" and r["model"] == "tile"
            and f(r["a"]) == 0.5]
    Ls = sorted({int(f(r["L"])) for r in rows})
    for k, (col, title) in enumerate((("one_sided", "local: fraction one-sided |B|>=0.8"), ("balanced", "local: fraction |B|<=0.2"))):
        M = np.array([[st.mean(f(r[f"loc{w}_{col}"]) for r in rows if int(f(r["L"])) == L) for w in (8, 16, 32)] for L in Ls])
        im = ax[2 + k].imshow(M, vmin=0, vmax=1, cmap="viridis")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                ax[2 + k].text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", color="w", fontsize=7)
        ax[2 + k].set_xticks(range(3))
        ax[2 + k].set_xticklabels(["win 8", "win 16", "win 32"])
        ax[2 + k].set_yticks(range(len(Ls)))
        ax[2 + k].set_yticklabels([f"L={L}" for L in Ls])
        ax[2 + k].set_title(f"{title}\n\\|/ tiles a=0.5 (checker2: one-sided 0, balanced 1)", fontsize=8)
    for a in ax[:2]:
        a.set_xlabel("r (points)")
        a.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_mixture.png", dpi=70)
    plt.close(fig)


def fig_shape():
    B, G, N = load("shape_boards.csv"), load("shape_gamma.csv"), load("shape_null.csv")
    masks = md.shape_masks(vd.rng_for("porous"))
    names = list(masks)
    fig = plt.figure(figsize=(19, 12))
    full = tile("dstripe2", (100, 100))
    for i, n in enumerate(names):
        b = np.where(masks[n], full, 0)
        show_board(fig.add_subplot(4, 7, i + 1), b, f"{n} perfect (n={int(masks[n].sum())})")
        show_spec(fig.add_subplot(4, 7, 8 + i), b, f"log10 S {n}")
    for j, (kind, extra, title) in enumerate((("perfect", None, "perfect"), ("flip_indep", ("p", 0.3), "flip p=0.3"),
                                             ("domain", ("L", 16), "tiles L=16 rand_all"))):
        ax = fig.add_subplot(4, 4, 9 + j)
        for n in names:
            sel = lambda r, n=n: r["shape"] == n and r["kind"] == kind and (extra is None or f(r[extra[0]]) == extra[1])
            ax.plot(RADII, gamma_curves(G, sel), "o-", ms=3, label=n)
        ax.set_ylim(0, 1.05)
        ax.set_title(f"Gamma_raw(r): {title}", fontsize=9)
        ax.set_xlabel("r (points)", fontsize=7)
        ax.legend(fontsize=5)
    ax = fig.add_subplot(4, 4, 12)
    x = np.arange(len(names))
    for k, (kind, extra, lab) in enumerate((("perfect", None, "perfect"), ("flip_indep", ("p", 0.3), "p=0.3"),
                                           ("domain", ("L", 16), "L=16"))):
        rows = lambda n: [r for r in B if r["shape"] == n and r["kind"] == kind and (extra is None or f(r[extra[0]]) == extra[1])]
        ax.bar(x + k * 0.27 - 0.27, [st.mean(f(r["W"]) for r in rows(n)) for n in names], 0.25, label=f"W {lab}")
        ax.plot(x + k * 0.27 - 0.27, [st.mean(f(r["gamma_raw_r0"]) for r in rows(n)) for n in names], "k_", ms=10)
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=30, fontsize=6)
    ax.set_title("bars: W, black marks: Gamma_raw(0)", fontsize=9)
    ax.legend(fontsize=6)
    ax = fig.add_subplot(4, 4, 13)
    for n in names + ["full"]:
        v = sorted(f(r["gamma_raw_r0"]) for r in N if r["shape"] == n)
        ax.plot(v, np.linspace(0, 1, len(v)), label=f"{n} (n={N[[r['shape'] for r in N].index(n)]['n_sites']})")
    ax.set_xscale("log")
    ax.set_title("null: Gamma_raw(0), random A/B on shape (200 each), CDF", fontsize=9)
    ax.legend(fontsize=5)
    ax = fig.add_subplot(4, 4, 14)
    for col, mk in (("bfar_ab_ex4", "o"), ("bfar_occ_ex4", "s"), ("bfar_ref_ex4", "^")):
        for k, (kind, extra) in enumerate((("perfect", None), ("flip_indep", ("p", 0.3)))):
            rows = lambda n: [r for r in B if r["shape"] == n and r["kind"] == kind and (extra is None or f(r[extra[0]]) == extra[1])]
            ax.plot(x + 0.15 * k, [st.mean(f(r[col]) for r in rows(n)) for n in names], mk, mfc="none" if k else None,
                    label=f"{col} {kind}")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=30, fontsize=6)
    ax.set_title("b_far (median, r_ex=4) on shapes", fontsize=9)
    ax.legend(fontsize=5)
    ax = fig.add_subplot(4, 4, 15)
    for n in names:
        sel = lambda r, n=n: r["shape"] == n and r["kind"] == "flip_indep" and f(r["p"]) == 0.3
        ax.plot(RADII, gamma_curves(G, sel), "o-", ms=3, label=f"{n} raw")
        ax.plot(RADII, gamma_curves(G, sel, "gamma_corr_ex4"), "--", lw=0.8)
    ax.axhline(0.16, color="k", lw=0.5)
    ax.set_title("p=0.3 on shapes: raw (solid) vs corrected ex4 (dashed)", fontsize=9)
    ax.legend(fontsize=5)
    ax = fig.add_subplot(4, 4, 16)
    for n in names:
        rows = [r for r in B if r["shape"] == n and r["kind"] == "domain"]
        ax.plot([f(r["pred_r0"]) for r in rows], [f(r["gamma_raw_r0"]) for r in rows], ".", ms=3, label=n)
    ax.plot([0, 1], [0, 1], "k:", lw=0.8)
    ax.set_title("domains on shapes: Gamma_raw(0) vs prediction", fontsize=9)
    ax.legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(D / "fig_shape.png", dpi=60)
    plt.close(fig)


def fig_triplet():
    B, G, U = load("indep_boards.csv"), load("indep_gamma.csv"), load("indep_budget.csv")
    full = tile("dstripe2", (100, 100))
    boards = {"crystal_L50": np.where(md.square(100, 50), full, 0).astype(np.int8),
              "flip_p0.25": md.flip_independent(full, 0.25, vd.rng_for("tp", 0)),
              "domain_tile_L50": vd._domains("dstripe2", "tile", 50, "rand_all", 1000)[0]}
    fig, ax = plt.subplots(3, 5, figsize=(20, 11))
    for i, (name, b) in enumerate(boards.items()):
        rows = [r for r in B if r["triplet"] == name]
        show_board(ax[i, 0], b, f"{name}  W={st.mean(f(r['W']) for r in rows):.3f} (seed mean)")
        show_spec(ax[i, 1], b, "log10 S (full)")
        show_spec(ax[i, 2], b, "log10 S near (1/4,1/4)", (0.1, 0.4, 0.1, 0.4))
        sel = lambda r, n=name: r["triplet"] == n
        ax[i, 3].plot(RADII, gamma_curves(G, sel), "o-", label="Gamma_raw")
        ax[i, 3].plot(RADII, gamma_curves(G, sel, "gamma_corr_ex4"), "s--", label="Gamma_corr ex4")
        ax[i, 3].set_ylim(0, 1.05)
        ax[i, 3].set_title(f"Gamma(r)  b_far ab={st.mean(f(r['bfar_ab_ex4']) for r in rows):.3f} "
                           f"occ={st.mean(f(r['bfar_occ_ex4']) for r in rows):.3f} fill={st.mean(f(r['fill']) for r in rows):.2f}",
                           fontsize=8)
        ax[i, 3].legend(fontsize=6)
        bottoms = np.zeros(len(RADII))
        for part, c in (("center", "C3"), ("around", "C1"), ("zero", "C2"), ("other", "C7")):
            v = np.array([st.mean(f(u[f"frac_{part}"]) for u in U if u["triplet"] == name and int(u["r"]) == r_) for r_ in RADII])
            ax[i, 4].bar(range(len(RADII)), v, bottom=bottoms, color=c, label=part)
            bottoms += v
        ax[i, 4].set_xticks(range(len(RADII)))
        ax[i, 4].set_xticklabels([f"r={r_}" for r_ in RADII], fontsize=6)
        ax[i, 4].set_title("power budget (disjoint, sums to 1)", fontsize=8)
        ax[i, 4].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_triplet.png", dpi=65)
    plt.close(fig)


COND_KEYS = ("group", "kind", "cell", "struct", "shape", "model", "orient", "rule", "pair", "triplet", "p", "v", "L", "a", "N")
MEAN_COLS = ("fill", "W", "W2", "n_peaks", "sigma_k_r3", "bfar_ab_ex4", "bfar_ab_mean_ex4", "bfar_occ_ex4", "pred_r0")


def condition_means():
    """条件ごと(seed をまとめる)の主な指標の平均と標準偏差 → condition_means.csv。Γ は r = 0・2・5・12。"""
    out = []
    for g in vd.GROUPS:
        B, G = load(f"{g}_boards.csv"), load(f"{g}_gamma.csv")
        if not B:
            continue
        key = lambda r: tuple(r.get(k, "") for k in COND_KEYS)
        gb = collections.defaultdict(list)
        for r in B:
            gb[key(r)].append(r)
        gg = collections.defaultdict(list)
        for r in G:
            gg[key({**r, "N": "", "group": g}) + (r["r"],)].append(r)
        for k, rows in gb.items():
            row = dict(zip(COND_KEYS, k))
            row["n_boards"] = len(rows)
            for c in MEAN_COLS:
                v = [f(r.get(c, "")) for r in rows]
                v = [x for x in v if x == x]
                if v:
                    row[c] = round(st.mean(v), 4)
                    row[c + "_sd"] = round(st.pstdev(v), 4)
            kg = tuple("" if c == "N" else x for c, x in zip(COND_KEYS, k))
            for r_ in ("0", "2", "5", "12"):
                gr = gg.get(kg + (r_,), [])
                for c, name in (("gamma_raw", f"G_raw_r{r_}"), ("gamma_corr_ex4", f"G_corr_ex4_r{r_}"),
                                ("gamma_corr_mean_ex4", f"G_corr_mean_ex4_r{r_}"), ("gamma_corr_mln2_ex4", f"G_corr_mln2_ex4_r{r_}"),
                                ("gamma_chance", f"G_chance_r{r_}"), ("frac_ref_in_K", f"f_ref_r{r_}")):
                    v = [f(x.get(c, "")) for x in gr if f(x.get(c, "")) == f(x.get(c, ""))]
                    if v:
                        row[name] = round(st.mean(v), 4)
                        row[name + "_sd"] = round(st.pstdev(v), 4)
                if gr:
                    row[f"valid_old_frac_r{r_}"] = round(st.mean(x["valid_raw"] == "True" for x in gr), 4)
                    row[f"valid_chance_frac_r{r_}"] = round(st.mean(x.get("valid_chance") == "True" for x in gr), 4)
            out.append(row)
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(D / "condition_means.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    return len(out)


def fig_background_valid():
    P, F, S, I, Dm = (load(f"{g}_gamma.csv") for g in ("point", "finite", "shape", "indep", "domains"))
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.5))
    cases = [("p=0.1 full", P, lambda r: r["cell"] == "dstripe2" and r["kind"] == "flip_indep" and f(r["p"]) == 0.1, 0.64),
             ("p=0.3 full", P, lambda r: r["cell"] == "dstripe2" and r["kind"] == "flip_indep" and f(r["p"]) == 0.3, 0.16),
             ("p=0.3 on H8", S, lambda r: r["shape"] == "H8" and r["kind"] == "flip_indep" and f(r["p"]) == 0.3, 0.16)]
    for k, (title, G, sel, th) in enumerate(cases):
        a = ax[k]
        a.plot(RADII, gamma_curves(G, sel), "ko-", label="raw")
        for col, mk, lab in (("gamma_corr_ex4", "s-", "corr: median (official)"), ("gamma_corr_mean_ex4", "^--", "corr: mean"),
                             ("gamma_corr_mln2_ex4", "v:", "corr: median / ln2")):
            a.plot(RADII, gamma_curves(G, sel, col), mk, label=lab)
        a.axhline(th, color="gray", lw=0.6)
        a.set_title(f"{title} (gray: (1-2p)^2), r_ex = 4", fontsize=9)
        a.set_xlabel("r (points)")
        a.legend(fontsize=6)
    a = ax[3]
    rows = [r for r in F if r["kind"] == "crystal_L"]
    for r_, c in ((0, "C0"), (3, "C1"), (12, "C2")):
        rr = [x for x in rows if int(x["r"]) == r_]
        a.loglog([f(x["L"]) for x in rr], [f(x["frac_ref_in_K"]) for x in rr], "o-", color=c, label=f"f_ref r={r_}")
        a.loglog([f(x["L"]) for x in rr], [f(x["gamma_chance"]) for x in rr], "s--", color=c, label=f"Gamma_chance r={r_}")
    a.axhline(0.01, color="k", lw=0.6, ls="-", label="old threshold f_ref >= 0.01")
    a.axhline(0.1, color="r", lw=0.6, ls="--", label="chance threshold <= 0.1")
    a.set_xlabel("crystal L (N = 100)")
    a.set_title("validity: f_ref (old) vs Gamma_chance (new), perfect L x L crystal", fontsize=9)
    a.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(D / "fig_background_valid.png", dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    print("condition_means:", condition_means())
    for fn in (fig_point, fig_finite, fig_domains, fig_mixture, fig_shape, fig_triplet, fig_background_valid):
        fn()
        print(fn.__name__)
