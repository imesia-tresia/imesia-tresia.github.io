r"""積分幅 β・向きごとの積分幅・Γ(r) の回復の距離(ver1.3.07.06 第 3 段階)。観察用・検証中で、大きさの推定の指標としてはまだ確定していない。

既存の定義(fourier_features.peak_width の σ、fourier_disorder.gamma_profile の Γ)は変えていない。ここは独立した追加。
スペクトルは S(k) = |F|² / n_sites(前処理なし)。k の単位は「周期 / サイト」、点の間隔は Δk = 1/N。

積分幅 β(integral_breadth)
    中心の点 c(A/B 画像なら基準の構造のちょうどの点、占有画像なら k = 0)の周り、周期的な距離が r 点以内の円板 D_r で
        A(r) = Σ_{D_r} S · Δky·Δkx(面積。単位 (周期/サイト)²)
        β(r) = sqrt( A(r) / S_den )(単位 周期/サイト)。1/β は「そろって並んでいるサイトの数の平方根」の目安
    分母 S_den: "center" = S(c)(ちょうどの点の値)、"max" = D_r の中の最大値。r = None は k 空間の全部
    (A/B 画像では ± の相手の点や他のピークも入るので、A/B では有限の r だけを使う)。
    確かめた性質: 占有画像で窓を全部にすると、どんな形でも β = 1/sqrt(n_sites)(Parseval)。完全な全面の盤の A/B では β = 1/N。
    注意: 基準の構造のちょうどの点が ± の 1 組だけ(dstripe2 など)なら、
        β_center,obs(r)² / β_center,ref(r)² = Γ_raw(r) / Γ_raw(0)
    がちょうど成り立つ(分子も分母も同じ和の比になるため)。つまり β は「形の β」と「Γ(r) の回復」の積で、Γ(r) と独立な情報ではない。

向きごとの積分幅(directional_breadth)
    中心の周りの正方形の窓 |Δy|, |Δx| ≤ r 点で、S を ky について足した 1 次元の分布 P_x(kx) と、kx について足した P_y(ky) を作り
        β_x = Σ P_x · Δkx / P_x(中心)、β_y = Σ P_y · Δky / P_y(中心)
    窓を全部にすると、長方形 Ly×Lx の占有では β_x = 1/Lx、β_y = 1/Ly。1/β_x は x の向きにそろっている長さの目安。
    分母を 1 次元の分布の最大値にする版(denom="max")もある。半周期の交互の帯のようにピークが割れて中心が打ち消されると、
    中心の値を分母にした β は発散する(第 3 段階で確認)。
    軸(x・y)の向きしか見ない。斜めの境界は扱わない。

Γ(r) の曲線と回復の距離(gamma_curve・recovery_distance)
    gamma_curve: ちょうどの点の集合から周期的な距離が ρ 以内の点の集合 K_ρ について、現れる距離すべて(整数に限らない)で
        Γ_raw(ρ) = Σ_{K_ρ} S_obs / Σ_{K_ρ} ⟨S_ref⟩、Γ_corr(ρ) = (Σ S_obs − b_obs·|K_ρ|) / (Σ ⟨S_ref⟩ − b_ref·|K_ρ|)、Γ_chance(ρ) = |K_ρ| / Σ ⟨S_ref⟩
        (整数の ρ では gamma_profile と同じ値)
    recovery_distance: 曲線から「回復の距離」を読む。
        Γ_0 = Γ(0)、Γ_out = Γ(r_out)(r_out は外側の半径、点)、ΔΓ = Γ_out − Γ_0(回復した量)
        r_f = Γ(ρ) が初めて Γ_0 + f·ΔΓ に届く ρ(直前の距離との間を直線で補間)。f = 0.5 が半回復の距離
        ξ_f = N / r_f(サイト)。k の単位での距離 r_f / N の逆数
        判定 why: "ok"、"no_recovery"(ΔΓ < dmin: 回復がない。距離は決まらない)、"below_1pt"(r_f < 1 点: 盤の分解能より狭い)
        dmin = 0.1 は暫定の値。
"""
import math

import numpy as np

_DIST_CACHE = {}


def _pdist(shape, iy, ix):
    """点 (iy, ix) からの周期的な距離(点の単位)。"""
    y = np.abs(np.arange(shape[0]) - iy)
    x = np.abs(np.arange(shape[1]) - ix)
    dy = np.minimum(y, shape[0] - y)
    dx = np.minimum(x, shape[1] - x)
    return np.hypot(dy[:, None], dx[None, :])


def kset_distance(kset):
    """集合の点のどれかからの、周期的な距離の最小値(点の単位)。"""
    key = (kset.shape, kset.tobytes())
    if key not in _DIST_CACHE:
        if len(_DIST_CACHE) > 64:
            _DIST_CACHE.clear()
        pts = np.argwhere(kset)
        d = np.full(kset.shape, np.inf)
        for iy, ix in pts:
            d = np.minimum(d, _pdist(kset.shape, iy, ix))
        _DIST_CACHE[key] = d
    return _DIST_CACHE[key]


def _zero_index(ky, kx):
    return int(np.argmin(np.abs(ky))), int(np.argmin(np.abs(kx)))


# ---------- β ----------
def integral_breadth(S, ky, kx, center, r=None, denom="center"):
    """center = (iy, ix)。戻り値 dict(beta, area, S_den, n_points)。"""
    iy, ix = center
    d = _pdist(S.shape, iy, ix)
    D = np.ones(S.shape, bool) if r is None else d <= r + 1e-9
    dk2 = abs(float(ky[1] - ky[0])) * abs(float(kx[1] - kx[0]))
    area = float(S[D].sum()) * dk2
    s_den = float(S[iy, ix]) if denom == "center" else float(S[D].max())
    beta = math.sqrt(area / s_den) if s_den > 0 and area > 0 else float("nan")
    return {"beta": beta, "area": area, "S_den": s_den, "n_points": int(D.sum())}


def directional_breadth(S, ky, kx, center, r=None, denom="center"):
    """正方形の窓での向きごとの積分幅。denom: "center"(1 次元の分布の中心の値)か "max"(分布の最大値)。戻り値 dict(beta_x, beta_y)。"""
    iy, ix = center
    ny, nx = S.shape
    if r is None:                      # 全部を 1 回ずつ
        ys, xs = np.arange(ny), np.arange(nx)
    else:                              # 同じ点を 2 回数えない幅まで
        ry, rx = min(r, (ny - 1) // 2), min(r, (nx - 1) // 2)
        ys = (iy + np.arange(-ry, ry + 1)) % ny
        xs = (ix + np.arange(-rx, rx + 1)) % nx
    W = S[np.ix_(ys, xs)]
    Px = W.sum(0)                      # kx の関数(ky について足す)
    Py = W.sum(1)
    cx = int(np.flatnonzero(xs == ix)[0])
    cy = int(np.flatnonzero(ys == iy)[0])
    dkx, dky = abs(float(kx[1] - kx[0])), abs(float(ky[1] - ky[0]))
    dx_, dy_ = (Px[cx], Py[cy]) if denom == "center" else (Px.max(), Py.max())
    bx = float(Px.sum() * dkx / dx_) if dx_ > 0 else float("nan")
    by = float(Py.sum() * dky / dy_) if dy_ > 0 else float("nan")
    return {"beta_x": bx, "beta_y": by}


# ---------- Γ(r) の曲線と回復の距離 ----------
def gamma_curve(S_obs, ref, kset, rmax, b_obs=0.0, b_ref=0.0):
    """距離 ρ ≤ rmax に現れるすべての距離での Γ。ref は fourier_disorder.reference_spectra の戻り値。"""
    ky, kx = ref["ky"], ref["kx"]
    iz = _zero_index(ky, kx)
    ks = kset.copy()
    ks[iz] = False
    d = kset_distance(ks).copy()
    d[iz] = np.inf                       # k = 0 は除く
    sel = d <= rmax + 1e-9
    dd = np.round(d[sel], 9)
    order = np.argsort(dd, kind="stable")
    dd, so, sr = dd[order], S_obs[sel][order], ref["S_mean"][sel][order]
    rho, idx = np.unique(dd, return_index=True)
    last = np.r_[idx[1:], dd.size] - 1
    I_obs = np.cumsum(so)[last]
    I_ref = np.cumsum(sr)[last]
    n = (last + 1).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = np.where(I_ref > 0, I_obs / I_ref, np.nan)
        den = I_ref - b_ref * n
        corr = np.where(den != 0, (I_obs - b_obs * n) / den, np.nan)
        chance = np.where(I_ref > 0, n / I_ref, np.inf)
    return {"rho": rho, "n_points": n, "I_obs": I_obs, "I_ref": I_ref, "gamma_raw": raw, "gamma_corr": corr,
            "gamma_chance": chance, "den_corr": den}


def value_at(rho, y, r):
    """曲線の、距離 r 以下で最大の距離での値(K_r と同じ数え方)。"""
    j = int(np.searchsorted(rho, r + 1e-9, side="right")) - 1
    return float(y[j]) if j >= 0 else float("nan")


def recovery_distance(rho, gamma, N, r_out, fracs=(0.25, 0.5, 0.75), dmin=0.1):
    """戻り値 dict(g0, gout, dgamma, why, r_{f}, xi_{f}(f ごと、f は 25・50・75 のように百分率で))。"""
    rho = np.asarray(rho, float)
    gamma = np.asarray(gamma, float)
    keep = rho <= r_out + 1e-9
    rho, gamma = rho[keep], gamma[keep]
    g0, gout = float(gamma[0]), float(gamma[-1])
    dg = gout - g0
    out = {"g0": g0, "gout": gout, "dgamma": dg}
    why = "ok" if dg >= dmin else "no_recovery"
    for f in fracs:
        tag = int(round(f * 100))
        r = float("nan")
        if dg > 0:
            target = g0 + f * dg
            j = int(np.argmax(gamma >= target - 1e-12))
            if gamma[j] >= target - 1e-12 and j > 0:
                y0, y1 = gamma[j - 1], gamma[j]
                t = (target - y0) / (y1 - y0) if y1 != y0 else 1.0
                r = float(rho[j - 1] + t * (rho[j] - rho[j - 1]))
        out[f"r_{tag}"] = r
        out[f"xi_{tag}"] = N / r if r == r and r > 0 else float("nan")
    if why == "ok" and out.get("r_50", float("nan")) == out.get("r_50", float("nan")) and out["r_50"] < 1:
        why = "below_1pt"
    out["why"] = why
    return out
