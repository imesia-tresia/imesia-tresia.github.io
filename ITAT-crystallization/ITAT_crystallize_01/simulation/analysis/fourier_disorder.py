r"""乱れ・有限の大きさ・領域・形の影響を分けて見るための、フーリエ空間の比較の指標(ver1.3.07.06 第 1 段階)。観察用。

fourier.py(ver1.3.07.04)と fourier_features.py(ver1.3.07.05)を使う。どちらも変えていない。
スペクトルは S(k) = |F|² / n_sites(前処理なし)。占有が同じで各サイトが ±1 なら ΣS = N_k(盤の点の数)で一定(Parseval)。
そのため、ピークが弱くなったときは「強度がどこへ移ったか」として読む。

比べる相手の盤(reference_spectra)
    実際の盤と同じ占有(結晶のあるサイト)に、完全な構造(登録したセル)を位相ごとに埋めた盤。
    位相ごとのスペクトル S_φ と、その平均 ⟨S_ref⟩(強度を先に平均する)を返す。

Γ(r)(gamma_profile): ピークの周り半径 r への強度の集まり方。位相のそろいそのものではない。
    K_r = 基準の構造のちょうどの点(expected_kset)を半径 r 点だけ広げた集合(k = 0 は除く)。中心は基準の構造で固定。
    I_obs(r) = Σ_{K_r} S_obs、I_ref(r) = Σ_{K_r} ⟨S_ref⟩(位相について強度を先に平均)。
    Γ_raw(r) = I_obs / I_ref(主指標)。位相ごとの比 I_obs / I_φ も副次に返す。
    Γ_corrected(r) = (I_obs − b_obs·|K_r|) / (I_ref − b_ref·|K_r|)
        b = b_far(下記)。背景が K_r の各点に同じ強さであるという近似による比較指標で、厳密な物理量ではない。
        負の値や極端な値も丸めずにそのまま返す。
    valid(解釈してよいか)は raw と corrected で別々に判定し、理由を返す:
        raw:       I_ref ≥ valid_frac · ΣS_ref なら "ok"、そうでなければ "ref_small"
        corrected: 分母 ≤ 0 なら "den_le0"、分母 < valid_frac · ΣS_ref なら "den_small"、そうでなければ "ok"
    valid_frac = 0.01 は暫定の値。これが従来の基準(valid_old)。r = 0 での I_ref / ΣS_ref(列 frac_ref_in_K = f_ref)は、
    完全な構造では結晶の占有率とほぼ同じになり、占有率に依存する(第 1 段階で確認)。
    偶然の水準による基準(valid_chance、ver1.3.07.06 で追加。従来の基準と独立に記録する):
        Γ_chance(r) = |K_r| / I_ref(r)。ランダムな ±1 の並びでは S の期待値が各点 1 なので、これはランダムな並びの Γ_raw の期待値
        (形ごとのランダムな並び 200 枚の平均と一致した)。評価できるかの目安で、有意性の検定ではない。
        raw:       Γ_chance ≤ chance_max なら "ok"、そうでなければ "chance_high"
        corrected: 分母 ≤ 0 なら "den_le0"、Γ_chance > chance_max なら "chance_high"、そうでなければ "ok"
        chance_max = 0.1 は暫定の値。

強度の配分表(power_budget): 重なりのない 4 つの領域。各 r で足すと 1(全 k、k = 0 を含む ΣS に対する割合)。
    優先順位は 1 → 4(先の領域に入った点は後の領域に入れない)。
    1 center: ちょうどの点(expected_kset の点。k = 0 は除く)
    2 around: 中心を除き、半径 r 点以内(r = 0 では空)
    3 zero:   |k| < kmin(既定 0.05)の点のうち、1・2 に入らないもの(k = 0 を含む)
    4 other:  それ以外

b_far(far_background): ピークから離れた所の背景の強度。経験的な指標で、理論値との一致を合否に使わない。
    除く点: 与えた構造の集合すべてを半径 r_ex 点広げた範囲、と |k| < kmin。残りの点の S の中央値(と平均)。
    注意: 散らばった強度が独立な指数分布に近いなら、中央値は平均の ln 2 ≈ 0.69 倍になる。

位相の打ち消しの予測(phase_prediction): 領域 i(サイト数 n_i、敷き詰めの位相 a_i)の盤で、ちょうどの点 k の
    |Σ_i n_i e^{2πi k·a_i}|² / n²。領域の中の形や境界の影響は入っていない近似。点ごとの値と、比べる相手の強度で重み付けした平均を返す。
"""
import math

import numpy as np

from simulation.analysis.fourier import fourier_analysis
from simulation.analysis.fourier_features import _kgrid, ab_spectrum, dilate_kset
from simulation.analysis.unitcell import phases, tile

VALID_FRAC = 0.01
CHANCE_MAX = 0.1
KMIN = 0.05
_DILATE_CACHE = {}


def _dilated(mask, r):
    """dilate_kset の結果を覚えておく(同じ集合を何度も広げるため。結果は同じ)。"""
    key = (mask.shape, mask.tobytes(), r)
    if key not in _DILATE_CACHE:
        if len(_DILATE_CACHE) > 4096:
            _DILATE_CACHE.clear()
        _DILATE_CACHE[key] = dilate_kset(mask, r)
    return _DILATE_CACHE[key]


def occ_spectrum(crystal):
    """占有画像のスペクトル(S, ky, kx)。正規化は A/B 画像と同じ |F|² / n_sites。"""
    r = fourier_analysis(np.asarray(crystal))["occ"]
    return r["S"], r["ky"], r["kx"]


def fill_reference(mask, cell, phase):
    """占有 mask に、セル cell を位相 phase で埋めた盤。"""
    mask = np.asarray(mask, bool)
    return np.where(mask, tile(cell, mask.shape, phase), 0).astype(np.int8)


def reference_spectra(mask, cell):
    """位相ごとのスペクトルの一覧と、その平均。戻り値 dict(S_mean, S_phase(list), phases, ky, kx)。"""
    mask = np.asarray(mask, bool)
    out = []
    for ph in phases(cell):
        S, ky, kx, _ = ab_spectrum(fill_reference(mask, cell, ph))
        out.append(S)
    return {"S_mean": np.mean(out, axis=0), "S_phase": out, "phases": phases(cell), "ky": ky, "kx": kx}


def _nonzero(ky, kx):
    KY, KX = _kgrid(ky, kx)
    return ~((KY == 0) & (KX == 0))


def _near_zero(ky, kx, kmin):
    KY, KX = _kgrid(ky, kx)
    return np.hypot(KY, KX) < kmin


def far_background(S, ky, kx, exclude_sets, r_ex, kmin=KMIN):
    """ピークから離れた点の S の中央値と平均。exclude_sets: 除く構造の集合(bool 配列)の一覧。"""
    ex = np.zeros(S.shape, bool)
    for m in exclude_sets:
        ex |= m
    ex = _dilated(ex, r_ex) | _near_zero(ky, kx, kmin)
    v = S[~ex]
    return {"median": float(np.median(v)) if v.size else float("nan"),
            "mean": float(v.mean()) if v.size else float("nan"), "n_points": int(v.size)}


def power_budget(S, ky, kx, kset, r, kmin=KMIN):
    """重なりのない 4 つの領域(center / around / zero / other)の、全強度に対する割合と点の数。"""
    nz = _nonzero(ky, kx)
    center = kset & nz
    around = _dilated(center, r) & nz & ~center
    zero = _near_zero(ky, kx, kmin) & ~center & ~around
    other = ~(center | around | zero)
    total = float(S.sum())
    out = {}
    for name, m in (("center", center), ("around", around), ("zero", zero), ("other", other)):
        out[f"frac_{name}"] = float(S[m].sum() / total) if total else float("nan")
        out[f"n_{name}"] = int(m.sum())
    return out


def gamma_profile(S_obs, ref, kset, radii, b_obs=0.0, b_ref=0.0, valid_frac=VALID_FRAC, chance_max=CHANCE_MAX):
    """r ごとの Γ_raw・Γ_corrected と、比を取る前の分子・分母。ref は reference_spectra の戻り値。戻り値 list(dict)。"""
    nz = _nonzero(ref["ky"], ref["kx"])
    S_ref = ref["S_mean"]
    total_ref = float(S_ref.sum())
    rows = []
    for r in radii:
        K = _dilated(kset & nz, r) & nz
        nK = int(K.sum())
        I_obs = float(S_obs[K].sum())
        I_ref = float(S_ref[K].sum())
        I_ph = [float(s[K].sum()) for s in ref["S_phase"]]
        num_c = I_obs - b_obs * nK
        den_c = I_ref - b_ref * nK
        raw = I_obs / I_ref if I_ref > 0 else float("nan")
        corr = num_c / den_c if den_c != 0 else float("nan")
        if I_ref >= valid_frac * total_ref:
            vr, why_r = True, "ok"
        else:
            vr, why_r = False, "ref_small"
        if den_c <= 0:
            vc, why_c = False, "den_le0"
        elif den_c < valid_frac * total_ref:
            vc, why_c = False, "den_small"
        else:
            vc, why_c = True, "ok"
        chance = nK / I_ref if I_ref > 0 else float("inf")
        vch, why_ch = (True, "ok") if chance <= chance_max else (False, "chance_high")
        if den_c <= 0:
            vchc, why_chc = False, "den_le0"
        else:
            vchc, why_chc = vch, why_ch
        per = [I_obs / x for x in I_ph if x > 0] or [float("nan")]
        rows.append({"r": r, "n_points": nK, "I_obs": I_obs, "I_ref": I_ref, "bg_obs": b_obs * nK, "bg_ref": b_ref * nK,
                     "num_corr": num_c, "den_corr": den_c, "gamma_raw": raw, "gamma_corr": corr,
                     "valid_raw": vr, "why_raw": why_r, "valid_corr": vc, "why_corr": why_c,
                     "gamma_raw_phase_min": float(min(per)), "gamma_raw_phase_max": float(max(per)),
                     "frac_ref_in_K": I_ref / total_ref if total_ref else float("nan"),
                     "gamma_chance": chance, "valid_chance": vch, "why_chance": why_ch,
                     "valid_chance_corr": vchc, "why_chance_corr": why_chc})
    return rows


def phase_prediction(labels, shifts, kset, ky, kx, weights=None):
    """位相の打ち消しの予測 |Σ_i n_i e^{2πi k·a_i}|² / n²。

    labels: 領域の番号の配列(結晶のないサイトは −1)。shifts: {番号: (ay, ax)}(tile の phase と同じ向き)。
    weights: 点ごとの重み(比べる相手の強度 ⟨S_ref⟩)。戻り値 dict(weighted, per_point(list of (ky, kx, value)))。
    """
    labels = np.asarray(labels)
    ids, counts = np.unique(labels[labels >= 0], return_counts=True)
    n = counts.sum()
    KY, KX = _kgrid(ky, kx)
    pts = list(zip(*np.nonzero(kset & _nonzero(ky, kx))))
    per, num, den = [], 0.0, 0.0
    for iy, ix in pts:
        k = (KY[iy, ix], KX[iy, ix])
        z = sum(c * np.exp(2j * math.pi * (k[0] * shifts[i][0] + k[1] * shifts[i][1])) for i, c in zip(ids, counts))
        v = float(abs(z) ** 2 / n ** 2)
        per.append((float(k[0]), float(k[1]), v))
        w = 1.0 if weights is None else float(weights[iy, ix])
        num += w * v
        den += w
    return {"weighted": num / den if den else float("nan"), "per_point": per}
