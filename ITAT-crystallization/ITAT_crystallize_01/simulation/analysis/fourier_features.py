r"""フーリエ空間の特徴の定量化(ver1.3.07.05): ピーク・周期・構造ごとの重み・方向・リング・局所スペクトル。観察用。

fourier.py(ver1.3.07.04)のスペクトル S(k) = |F|² / n_sites(A/B 画像)を使う。fourier.py は変えていない。
どの指標も、それだけで模様を決めるものではない。図(スペクトル、A(θ)、R(|k|))と画像と合わせて読む。

ピーク(find_peaks)
    S の極大(周り 8 点より大きい。k 空間は周期的なのでつないで比べる)で、閾値を超えたもの。k = 0 は除く。±k の対は 1 つにまとめる。
    閾値 t = b · ln(N_k / α)。
        b   = 背景の水準 = Σ_r |f'(r)|² / n_sites(f' は前処理後の画像)。ランダムな ±1 の結晶では各 k の S の期待値がちょうど b
              (前処理なしの A/B 画像では b = 1)。
        N_k = k ≠ 0 の点の数(ゼロ埋め後の配列)。α = 0.01。
        S が独立な指数分布(平均 b)なら、どこかの点が偶然 t を超える確率が約 α になる近似。実際には S(k) = S(−k) で点は独立でなく、
        ゼロ埋めや窓関数で隣どうしが相関し、結晶の形でも分布が変わる。実際の偶然の検出率は、ランダムな盤で確かめる(verify_features.py)。
    ピークごとに: k(格子の点)、重心で補間した k、S、S_pair(±k の和)、|k|、λ = 1/|k|(縞に垂直な向きの周期)、
        θ = atan2(ky, kx) を 0〜180° にしたもの(縞に垂直な向き)、軸ごとの周期 1/|kx|・1/|ky|。
    注意: k が ±0.5(格子で表せる一番短い周期 2)の点は、+0.5 と −0.5 が同じ点なので、向きがあいまいになる。
        例 市松のピーク (0.5, 0.5) は (0.5, −0.5) と同じで、θ を 45° とも 135° とも言える。

期待される k の集合(expected_kset)
    登録したセルを同じ大きさの盤に敷き詰め、評価するのと同じ前処理でスペクトルを求め、強度の大きい順に点を加えて、
    k ≠ 0 の強度の (1 − eps) 以上を含む最小の集合を R_X とする(eps = 取りこぼしてよい強度の割合)。
    盤の一辺が周期の倍数で前処理なしなら、強度は数点に集まるので、eps = 1e-6 で数値の誤差(~1e-28)を拾わない。
    倍数でない盤や窓関数ありでは強度が周りに漏れ、eps が小さいと集合が大きくなる。そのときは eps を大きくし(例 0.05)、取りこぼしを記録する。

構造ごとの重み(spectral_weights)
    W_X = Σ_{k∈R_X} S(k) / Σ_{k≠0} S(k)。理想の盤で 1、ランダムな盤で約 |R_X| / N_k(chance)。
    2×2 市松の集合は \ と / の集合の和なので、W(checker2) = W(\) + W(/) が成り立つ(重なりのある組)。
    注意: 構造 X の領域が盤の一部(面積の割合 a)だと、ちょうどの点に入る強度は約 a²(残りは周りに漏れる)。W は面積の割合ではない。
    周りまで広げた集合(dilate_kset、半径 2 点の W2)と並べて読む。広げると、近くの別の構造の点と重なりうる。
    \ と / の偏り B = (W\ − W/) / (W\ + W/)。

方向(angular_profile)と動径(radial_profile)
    A(θ): |k| が [kmin, kmax] の点を θ(0〜180°)の区間に分け、区間ごとの S の平均(区間の点の数で割る: 格子の向きによる点の数の違いを除く)。
    Q_m = |Σ_b A_b e^{i m θ_b}| / Σ_b A_b(m = 2, 4)。
        Q2: 1 つの向きに偏っていると 1。Q4: 4 回対称(90° ごと)にそろっていると 1。
        ただし 1 つの向きだけの構造でも Q4 = 1 になる(e^{4iθ} も 1 点にそろう)。4 回対称と言えるのは Q2 が小さく Q4 が大きいとき。
        Q2・Q4 だけで構造を決めない。A(θ) を必ず並べる。
    R(|k|): |k| の輪ごとの S の平均。リングの半径(R が最大の |k|)、幅、リングの上での A(θ) のばらつき(CV)と Q2・Q4。

局所スペクトル(local_spectra)
    盤を小さな窓(既定 16×16、8 ずつずらす、Hann 窓)に分け、結晶で埋まった窓(min_fill 以上)ごとにスペクトルを求め、
    窓ごとの \ と / の重み W\・W/ と偏り B を出す。2×2 市松はどの窓でも B ≈ 0、\ と / の領域が混ざった盤では窓ごとに ±1 に分かれるはず
    (結果で確かめる)。期待される集合は、同じ窓の大きさ・窓関数で作る。

ピークの幅(peak_width、定義だけ。系統的な検証は ver1.3.07.06)
    ピークの周り半径 r 点の中の、S で重み付けした k のずれの二乗平均の平方根(σ)と、中心の点の割合。
"""
import math

import numpy as np

from simulation.analysis.fourier import fourier_analysis, preprocess
from simulation.analysis.unitcell import tile

ALPHA = 0.01


def ab_spectrum(crystal, **pre):
    """A/B 画像のスペクトル(S, ky, kx)と、背景の水準 b。pre は fourier_analysis の前処理(mean_sub, window, pad)。"""
    crystal = np.asarray(crystal)
    r = fourier_analysis(crystal, **pre)["ab"]
    n = int((crystal != 0).sum())
    f = preprocess(crystal.astype(float), **pre)
    b = float((f ** 2).sum() / n) if n else float("nan")
    return r["S"], r["ky"], r["kx"], b


def _kgrid(ky, kx):
    KY, KX = np.meshgrid(ky, kx, indexing="ij")
    return KY, KX


def _wrap(v):
    return ((v + 0.5) % 1.0) - 0.5


def _partner_index(k):
    """各添字の −k(周期的に −0.5〜0.5 に戻した値)の添字。"""
    lookup = {round(float(v), 9): i for i, v in enumerate(k)}
    return np.array([lookup[round(float(_wrap(-v)), 9)] for v in k])


def threshold(S, b, alpha=ALPHA):
    n_k = S.size - 1
    return b * math.log(n_k / alpha)


def find_peaks(S, ky, kx, b, alpha=ALPHA):
    """閾値を超える極大を、±k の対ごとに 1 つにまとめて返す(S_pair の大きい順)。"""
    t = threshold(S, b, alpha)
    nb = [np.roll(np.roll(S, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0)]
    is_max = (S > t) & np.all([S > x for x in nb[:4]] + [S >= x for x in nb[4:]], axis=0)
    KY, KX = _kgrid(ky, kx)
    is_max &= ~((KY == 0) & (KX == 0))
    py, px = _partner_index(ky), _partner_index(kx)
    dky, dkx = (ky[1] - ky[0]), (kx[1] - kx[0])
    seen, out = set(), []
    for iy, ix in zip(*np.nonzero(is_max)):
        jy, jx = py[iy], px[ix]
        key = max((iy, ix), (jy, jx), key=lambda a: (ky[a[0]], kx[a[1]]))
        if key in seen:
            continue
        seen.add(key)
        cy, cx = key
        w = np.array([[S[(cy + a) % S.shape[0], (cx + c) % S.shape[1]] for c in (-1, 0, 1)] for a in (-1, 0, 1)])
        off = np.array([-1, 0, 1])
        kyc = float(ky[cy] + (w.sum(1) @ off) / w.sum() * dky)
        kxc = float(kx[cx] + (w.sum(0) @ off) / w.sum() * dkx)
        kyv, kxv = float(ky[cy]), float(kx[cx])
        kabs = math.hypot(kyv, kxv)
        same = (jy, jx) == (iy, ix)
        out.append({
            "kx": kxv, "ky": kyv, "kx_c": kxc, "ky_c": kyc, "S": float(S[cy, cx]),
            "S_pair": float(S[cy, cx] if same else S[cy, cx] + S[py[cy], px[cx]]),
            "k_abs": kabs, "lambda": 1 / kabs, "theta_deg": math.degrees(math.atan2(kyv, kxv)) % 180.0,
            "period_x": 1 / abs(kxv) if kxv else float("inf"), "period_y": 1 / abs(kyv) if kyv else float("inf"),
            "nyquist": abs(kxv) == 0.5 or abs(kyv) == 0.5,
        })
    out.sort(key=lambda p: -p["S_pair"])
    return out, t


def expected_kset(cell, shape, eps=1e-6, **pre):
    """登録したセル cell を shape に敷き詰めたスペクトルで、k ≠ 0 の強度の (1 − eps) 以上を含む最小の点の集合(bool 配列)。
    戻り値 (mask, captured)。captured = 集合に入った強度の割合。"""
    S, ky, kx, _ = ab_spectrum(tile(cell, shape), **pre)
    KY, KX = _kgrid(ky, kx)
    s = np.where((KY == 0) & (KX == 0), 0.0, S)
    order = np.argsort(-s, axis=None)
    vals = s.ravel()[order]
    total = vals.sum()
    n = int(np.searchsorted(np.cumsum(vals), (1 - eps) * total) + 1)
    mask = np.zeros(s.size, bool)
    mask[order[:n]] = True
    return mask.reshape(s.shape), float(vals[:n].sum() / total)


def dilate_kset(mask, r):
    """集合を、k 空間で半径 r 点(ユークリッド距離)まで広げる(周期的につなぐ)。有限の領域では強度がちょうどの点から漏れるため。"""
    out = mask.copy()
    for a in range(-r, r + 1):
        for c in range(-r, r + 1):
            if a * a + c * c <= r * r:
                out |= np.roll(np.roll(mask, a, 0), c, 1)
    return out


def spectral_weights(S, ky, kx, ksets):
    """W_X = Σ_{R_X} S / Σ_{k≠0} S。ksets: {名前: mask}。戻り値 {名前: {W, n_points, chance}}。"""
    KY, KX = _kgrid(ky, kx)
    nz = ~((KY == 0) & (KX == 0))
    total = S[nz].sum()
    return {name: {"W": float(S[m & nz].sum() / total) if total else float("nan"),
                   "n_points": int((m & nz).sum()), "chance": float((m & nz).sum() / nz.sum())}
            for name, m in ksets.items()}


def balance(w_back, w_fwd):
    """B = (W\\ − W/) / (W\\ + W/)。"""
    s = w_back + w_fwd
    return (w_back - w_fwd) / s if s > 0 else float("nan")


def _q(A, centers_deg, m):
    ok = ~np.isnan(A)
    if not ok.any() or A[ok].sum() == 0:
        return float("nan")
    th = np.radians(centers_deg[ok])
    return float(abs((A[ok] * np.exp(1j * m * th)).sum()) / A[ok].sum())


def angular_profile(S, ky, kx, kmin=0.05, kmax=0.75, nbins=18):
    """A(θ)(区間ごとの S の平均)、区間の中心、点の数、Q2、Q4。θ は 0〜180°。"""
    KY, KX = _kgrid(ky, kx)
    kabs = np.hypot(KY, KX)
    th = np.degrees(np.arctan2(KY, KX)) % 180.0
    sel = (kabs >= kmin) & (kabs <= kmax)
    idx = np.minimum((th[sel] / (180.0 / nbins)).astype(int), nbins - 1)
    counts = np.bincount(idx, minlength=nbins)
    sums = np.bincount(idx, weights=S[sel], minlength=nbins)
    A = np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)
    centers = (np.arange(nbins) + 0.5) * 180.0 / nbins
    return {"A": A, "theta_deg": centers, "counts": counts, "Q2": _q(A, centers, 2), "Q4": _q(A, centers, 4),
            "kmin": kmin, "kmax": kmax}


def radial_profile(S, ky, kx, kmin=0.05, ring_nbins=18):
    """R(|k|)(輪ごとの S の平均。輪の幅 = k の刻み)と、リングの指標(R が最大の輪の半径、幅、輪の上の A(θ) の CV・Q2・Q4)。"""
    KY, KX = _kgrid(ky, kx)
    kabs = np.hypot(KY, KX)
    dk = float(min(ky[1] - ky[0], kx[1] - kx[0]))
    idx = np.rint(kabs / dk).astype(int)
    nb = idx.max() + 1
    counts = np.bincount(idx.ravel(), minlength=nb)
    sums = np.bincount(idx.ravel(), weights=S.ravel(), minlength=nb)
    R = np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)
    radii = np.arange(nb) * dk
    ok = (radii >= kmin) & ~np.isnan(R)
    j = int(np.nanargmax(np.where(ok, R, -np.inf)))
    r0 = float(radii[j])
    near = ok & (np.abs(radii - r0) <= 3 * dk)
    w = np.where(near, R, 0.0)
    width = float(math.sqrt((w * (radii - r0) ** 2).sum() / w.sum())) if w.sum() else float("nan")
    ring = angular_profile(S, ky, kx, kmin=r0 - 0.5 * dk, kmax=r0 + 0.5 * dk, nbins=ring_nbins)
    A = ring["A"][~np.isnan(ring["A"])]
    return {"R": R, "k": radii, "counts": counts, "ring_k": r0, "ring_lambda": 1 / r0 if r0 else float("inf"),
            "ring_width": width, "ring_R": float(R[j]), "ring_cv": float(A.std() / A.mean()) if A.size and A.mean() else float("nan"),
            "ring_Q2": ring["Q2"], "ring_Q4": ring["Q4"], "ring_A": ring["A"], "ring_theta_deg": ring["theta_deg"]}


def peak_width(S, ky, kx, peak, r=3):
    """ピークの周り半径 r 点の中の、S で重み付けした k のずれの二乗平均の平方根 σ と、中心の点の割合(定義だけ)。"""
    iy = int(np.argmin(np.abs(ky - peak["ky"])))
    ix = int(np.argmin(np.abs(kx - peak["kx"])))
    dky, dkx = ky[1] - ky[0], kx[1] - kx[0]
    num = den = 0.0
    for a in range(-r, r + 1):
        for c in range(-r, r + 1):
            if a * a + c * c > r * r:
                continue
            s = S[(iy + a) % S.shape[0], (ix + c) % S.shape[1]]
            num += s * ((a * dky) ** 2 + (c * dkx) ** 2)
            den += s
    return {"sigma_k": math.sqrt(num / den) if den else float("nan"), "center_frac": float(S[iy, ix] / den) if den else float("nan")}


def local_spectra(crystal, win=16, step=8, window="hann", min_fill=1.0, eps=0.05, diag_min=0.5):
    """窓ごとの \\ と / の重みと偏り B。戻り値 dict(窓ごとの配列と、まとめ)。

    diag_min: 窓の強度のうち \\ と / の集合に入る割合(W\\ + W/)がこれ以上の窓だけを、B のまとめに使う。
    """
    crystal = np.asarray(crystal)
    H, W = crystal.shape
    sets = {n: expected_kset(n, (win, win), eps=eps, window=window)[0] for n in ("dstripe2", "dstripe2r")}
    ys = list(range(0, H - win + 1, step))
    xs = list(range(0, W - win + 1, step))
    Bmap = np.full((len(ys), len(xs)), np.nan)
    Dmap = np.full((len(ys), len(xs)), np.nan)
    for i, y0 in enumerate(ys):
        for j, x0 in enumerate(xs):
            sub = crystal[y0:y0 + win, x0:x0 + win]
            if (sub != 0).mean() < min_fill:
                continue
            S, ky, kx, _ = ab_spectrum(sub, window=window)
            w = spectral_weights(S, ky, kx, sets)
            wb, wf = w["dstripe2"]["W"], w["dstripe2r"]["W"]
            Dmap[i, j] = wb + wf
            Bmap[i, j] = balance(wb, wf)
    use = ~np.isnan(Bmap) & (Dmap >= diag_min)
    Bu = Bmap[use]
    return {"B": Bmap, "diag": Dmap, "y0": ys, "x0": xs, "win": win, "step": step, "window": window,
            "n_windows": int((~np.isnan(Dmap)).sum()), "n_used": int(use.sum()),
            "B_mean_abs": float(np.abs(Bu).mean()) if Bu.size else float("nan"),
            "frac_one_sided": float((np.abs(Bu) >= 0.8).mean()) if Bu.size else float("nan"),
            "frac_balanced": float((np.abs(Bu) <= 0.2).mean()) if Bu.size else float("nan")}
