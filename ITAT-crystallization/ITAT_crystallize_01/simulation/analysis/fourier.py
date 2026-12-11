r"""2 次元フーリエ解析(ver1.3.07.04): 結晶の画像を 2 次元フーリエ変換し、強度と条件を保存する。観察用。

ピークの分類・模様の判定・理想構造との対応づけはしない(ver1.3.07.05 で行う)。

画像(結晶の配列 crystal[y, x] から作る。y は上が大きい側で、図は origin="lower" で描く)
    occ : 占有画像  結晶 = 1、空 = 0          (結晶の形と広がり)
    ab  : A/B 画像  A = +1、B = −1、空 = 0    (A/B の並び)

前処理(既定はすべてなし。この順に行い、条件を毎回記録する)
    mean_sub : 画像全体の平均を引く(空のマスも含めた平均)
    window   : "none" / "hann"(縦横の Hann 窓の積を掛ける)
    pad      : 1(なし)/ 2(縦横 2 倍にゼロ埋め。画像は配列の左下 = 添字の小さい側に置く)

変換と規格化
    F(k) = Σ_r f(r) exp(−2πi k·r)(numpy.fft.fft2 の規約)。|F|² を「規格化前の強度」P として保存する。
    S(k) = P(k) / n_sites(n_sites = 結晶粒子の数。前処理によらず同じ数で割る)。
    k は「1 マスあたりの周期の数」(−0.5 〜 0.5)。配列は中心が k = 0 になるよう並べ替えてある(fftshift)。
    S[iy, ix] の iy が ky(上が大きい側)、ix が kx。

パーセバルの式(検証に使う): FFT の配列の大きさを Ny' × Nx'(ゼロ埋め後)、前処理後の画像を f' とすると
    Σ_k P(k) = Ny'·Nx'·Σ_r |f'(r)|²、すなわち Σ_k S(k) = Ny'·Nx'·Σ_r |f'(r)|² / n_sites。
    前処理なしの A/B 画像では Σ_r |f|² = n_sites なので、Σ_k S = Ny·Nx(k の全点での S の平均はいつも 1)。
    これは並びによらない恒等式で、ランダムかどうかとは関係しない。ランダムな盤の特徴は、S が k によらずほぼ平ら(ピークがない)なこと。
実数の画像なので S(k) = S(−k)。上位の点は ±k の対で現れる。
"""
import numpy as np

VERSION = "ver1.3.07.04"
WINDOWS = ("none", "hann")
IMAGES = ("occ", "ab")


def make_images(crystal):
    crystal = np.asarray(crystal)
    return {"occ": (crystal != 0).astype(float), "ab": crystal.astype(float)}


def preprocess(img, mean_sub=False, window="none", pad=1):
    """前処理をこの順に行う: 平均を引く → 窓関数 → ゼロ埋め。戻り値は FFT に渡す配列。"""
    if window not in WINDOWS:
        raise ValueError(f"window は {WINDOWS} のどれか: {window!r}")
    if pad not in (1, 2):
        raise ValueError(f"pad は 1 か 2: {pad!r}")
    f = np.asarray(img, dtype=float).copy()
    if mean_sub:
        f -= f.mean()
    if window == "hann":
        f *= np.hanning(f.shape[0])[:, None] * np.hanning(f.shape[1])[None, :]
    if pad == 2:
        g = np.zeros((2 * f.shape[0], 2 * f.shape[1]))
        g[:f.shape[0], :f.shape[1]] = f
        f = g
    return f


def k_axes(shape):
    """fftshift した配列の各添字に対応する (ky, kx)(1 マスあたりの周期の数)。"""
    return np.fft.fftshift(np.fft.fftfreq(shape[0])), np.fft.fftshift(np.fft.fftfreq(shape[1]))


def top_points(S, ky, kx, n=8, exclude_zero=True):
    """S の大きい点を n 個(生の値。分類しない)。同じ値は (ky, kx) の小さい順。k = 0 は除く。"""
    iy, ix = np.indices(S.shape)
    keep = np.ones(S.shape, bool)
    if exclude_zero:
        keep &= ~((ky[iy] == 0) & (kx[ix] == 0))
    vals = S[keep]
    order = np.lexsort((kx[ix[keep]], ky[iy[keep]], -vals))[:n]
    return [{"kx": float(kx[ix[keep]][i]), "ky": float(ky[iy[keep]][i]), "S": float(vals[i])} for i in order]


def fourier_analysis(crystal, mean_sub=False, window="none", pad=1, top=8):
    """占有画像と A/B 画像のスペクトルを求める。戻り値 dict(conditions、画像ごとの結果)。"""
    crystal = np.asarray(crystal)
    n_sites = int((crystal != 0).sum())
    conditions = {
        "version": VERSION, "shape": list(crystal.shape), "n_sites": n_sites,
        "mean_sub": bool(mean_sub), "window": window, "pad": int(pad),
        "order": "mean_sub -> window -> pad",
        "fft": "numpy.fft.fft2, F(k) = sum_r f(r) exp(-2 pi i k.r), fftshift",
        "normalization": "S = |F|^2 / n_sites",
        "k_unit": "cycles per site",
    }
    out = {"conditions": conditions}
    for name, img in make_images(crystal).items():
        f = preprocess(img, mean_sub, window, pad)
        P = np.abs(np.fft.fftshift(np.fft.fft2(f))) ** 2
        ky, kx = k_axes(f.shape)
        S = P / n_sites if n_sites else np.full(P.shape, np.nan)
        iy0, ix0 = int(np.where(ky == 0)[0][0]), int(np.where(kx == 0)[0][0])
        lhs, rhs = float(P.sum()), float(f.size * (f ** 2).sum())
        out[name] = {
            "P": P, "S": S, "ky": ky, "kx": kx, "fft_shape": list(f.shape),
            "S0": float(S[iy0, ix0]),
            "sum_S": float(S.sum()),
            "sum_S_nonzero": float(S.sum() - S[iy0, ix0]),
            "mean_S": float(S.mean()),
            "parseval_lhs": lhs, "parseval_rhs": rhs,
            "parseval_rel_err": abs(lhs - rhs) / rhs if rhs else 0.0,
            "top": top_points(S, ky, kx, top) if n_sites else [],
        }
    return out


def summary_row(result):
    """csv に並べやすい 1 行(配列は含めない)。"""
    c = result["conditions"]
    row = {k: c[k] for k in ("n_sites", "mean_sub", "window", "pad")}
    for name in IMAGES:
        r = result[name]
        row[f"{name}_fft_shape"] = "x".join(map(str, r["fft_shape"]))
        row[f"{name}_S0"] = round(r["S0"], 4)
        row[f"{name}_mean_S"] = round(r["mean_S"], 6)
        row[f"{name}_parseval_rel_err"] = f"{r['parseval_rel_err']:.1e}"
        row[f"{name}_top"] = "[" + ", ".join(f"({p['kx']:+.4f},{p['ky']:+.4f}):{p['S']:.2f}" for p in r["top"]) + "]"
    return row


def save_fourier(result, crystal, prefix, title=""):
    """図(png)、数値(npz)、条件と集計(json)を prefix に保存する。
    図: 元の盤 / 占有画像 / A/B 画像 / 占有画像の log10 S / A/B 画像の log10 S(上が y・ky の大きい側)。"""
    import json
    from pathlib import Path

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    crystal = np.asarray(crystal)
    np.savez_compressed(prefix.with_suffix(".npz"), crystal=crystal,
                        **{f"{n}_{k}": result[n][k] for n in IMAGES for k in ("S", "P", "kx", "ky")})
    meta = {"conditions": result["conditions"],
            **{n: {k: v for k, v in result[n].items() if k not in ("S", "P", "kx", "ky")} for n in IMAGES}}
    prefix.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    img = np.ones(crystal.shape + (3,))
    img[crystal == 1] = (0.85, 0.1, 0.1)
    img[crystal == -1] = (0.1, 0.2, 0.9)
    imgs = make_images(crystal)
    fig, axes = plt.subplots(1, 5, figsize=(20, 4.4))
    axes[0].imshow(img, origin="lower", interpolation="nearest")
    axes[0].set_title("crystal (red A / blue B)")
    axes[1].imshow(imgs["occ"], origin="lower", interpolation="nearest", cmap="gray_r", vmin=0, vmax=1)
    axes[1].set_title("occupancy (1 / 0)")
    axes[2].imshow(imgs["ab"], origin="lower", interpolation="nearest", cmap="bwr_r", vmin=-1, vmax=1)
    axes[2].set_title("A/B (+1 / -1 / 0)")
    for ax, name in zip(axes[3:], IMAGES):
        r = result[name]
        ext = [r["kx"][0] - 0.5 / len(r["kx"]), r["kx"][-1] + 0.5 / len(r["kx"]),
               r["ky"][0] - 0.5 / len(r["ky"]), r["ky"][-1] + 0.5 / len(r["ky"])]
        im = ax.imshow(np.log10(r["S"] + 1e-3), origin="lower", interpolation="nearest", extent=ext, cmap="magma")
        ax.set_title(f"log10 S, {name} (S0={r['S0']:.3g})")
        ax.set_xlabel("kx")
        ax.set_ylabel("ky")
        fig.colorbar(im, ax=ax, fraction=0.046)
    for ax in axes[:3]:
        ax.set_xticks([])
        ax.set_yticks([])
    c = result["conditions"]
    fig.suptitle(f"{title}  n_sites={c['n_sites']}  mean_sub={c['mean_sub']} window={c['window']} pad={c['pad']}")
    fig.tight_layout()
    fig.savefig(prefix.with_suffix(".png"), dpi=60)
    plt.close(fig)
    return meta
