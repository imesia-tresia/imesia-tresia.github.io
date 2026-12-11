r"""Γ(r) の回復の距離 ξ_50 の終端(r_out)の選び方の比較(ver1.3.07.07)。検証用で、ξ_50 の定義はまだ確定していない。

fourier_breadth.py(ver1.3.07.06 第 3 段階)の gamma_curve・recovery_distance を使う。どちらも変えていない。
ξ_50 = N / r_50。r_50 は Γ が初めて Γ_0 + 0.5·(Γ(r_out) − Γ_0) に届く距離(fourier_breadth の定義のまま)。ここでは r_out の選び方だけを比べる。

終端の案(検証の前に決めた定義)
    A  r_out = 0.25·N(固定。第 3 段階の旧定義)
    B  r_out = min(r_c, r_cap)。r_c = Γ_chance(ρ) が初めて CHANCE_MAX(0.1)を超える直前の距離
    C  r_out = κ·r_50(r_out) を満たす自己無撞着な距離(κ = 2・3・4)。範囲は [R_LO, r_cap]
上限 r_cap(endpoint_cap): 違うちょうどの点どうしの周期的な距離の半分、k = 0 からの距離 − KMIN·N、0.4·N のうち最小。
    A がこれを超える模様(vstripe2: r_cap = 20 < 25)では、A は k = 0 の近くまで入る(旗 A_beyond_cap)。

C の解き方(c_endpoint)
    r_50(R) は、R 以下で最大の距離 ρ_j での Γ だけで決まるので、R について階段状(区間 [ρ_j, ρ_{j+1}) で一定)。
    よって g(R) = κ·r_50(R) も階段状で、
        厳密な解: 区間 j で G_j = κ·r_50(ρ_j) が ρ_j ≤ G_j < ρ_{j+1} を満たすとき R* = G_j(すべて数え上げる)
        飛び越し: g − R が区間の境目で + から − に変わるが、厳密な解がない(境目 ρ_{j+1} を記録する)
    反復 R ← clip(κ·r_50(R), R_LO, r_cap) を 3 つの初期値から行う:
        A = min(0.25·N, r_cap)、小 = r_50 が初めて決まる終端(回復量が DMIN に届く最小の距離。これより内側では r_50 が決まらず
        反復が進まないため)、大 = r_cap。
        収束: 同じ区間に戻ったら止める(階段状なので有限回で厳密に止まる)。MAX_ITER 回で止まらなければ "no_conv"、
        すでに通った区間を繰り返したら "cycle"、r_50 が決まらない(回復なし)と "undefined"、上限で止まったら "cap"。
    主な値: 初期値 A から収束した値。初期値依存: 収束した値どうしの (最大 − 最小) / 平均 > INIT_TOL(0.05)なら "init_dep"。

原因の区分(diagnose。検証の前に決めた。新しい判定基準ではなく、原因を調べるための記録)
    rec_ref = Γ(r_A) − Γ_0(A の終端での回復量。基準の窓)
    r_q80   = Γ − Γ_0 が初めて Q_NEED(0.8)·rec_ref に届く距離(回復の 8 割を見るのに必要な終端の目安)
    各終端 E について cause_E:
        "recovery_small"  rec_ref < DMIN(0.1): 回復量そのものが小さい(終端のせいではない)
        "chance_limit"    E が B で、偶然の水準の制約(r_c < r_cap)で止まり、r_out < r_q80
        "end_cutoff"      それ以外の理由(上限・κ が小さいなど)で r_out < r_q80
        "ok"              r_out ≥ r_q80
    chance_over_E = Γ_chance(r_out) > CHANCE_MAX
    注意: r_q80 は A の窓を基準にした相対的な目安で、A の窓より外の回復は見ていない。0.8 は暫定の値。
"""
import math

import numpy as np

from simulation.analysis.fourier_breadth import kset_distance, recovery_distance, value_at

CHANCE_MAX = 0.1
DMIN = 0.1
Q_NEED = 0.8
R_LO = 1.0
KAPPAS = (2, 3, 4)
MAX_ITER = 60
INIT_TOL = 0.05
KMIN = 0.05


def endpoint_cap(kset, ky, kx, kmin=KMIN, frac_max=0.4):
    """終端の上限(点の単位)。"""
    iz = (int(np.argmin(np.abs(ky))), int(np.argmin(np.abs(kx))))
    ks = kset.copy()
    ks[iz] = False
    pts = np.argwhere(ks)
    N = kset.shape[0]
    caps = [frac_max * N]
    d = kset_distance(ks)
    caps.append(float(d[iz]) - kmin * N)
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            dy = abs(pts[a][0] - pts[b][0])
            dx = abs(pts[a][1] - pts[b][1])
            dy, dx = min(dy, kset.shape[0] - dy), min(dx, kset.shape[1] - dx)
            caps.append(math.hypot(dy, dx) / 2)
    return float(min(caps))


def chance_radius(rho, chance, chance_max=CHANCE_MAX):
    """Γ_chance が初めて chance_max を超える直前の距離(最初の点から超えていれば 0)。"""
    over = np.flatnonzero(np.asarray(chance) > chance_max)
    if over.size == 0:
        return float(rho[-1])
    j = int(over[0])
    return float(rho[j - 1]) if j > 0 else 0.0


def r50_all(rho, gamma, dmin=DMIN, f=0.5):
    """終端を各距離 ρ_j にしたときの r_f(回復なしなら nan)。recovery_distance と同じ数え方。"""
    rho = np.asarray(rho, float)
    gamma = np.asarray(gamma, float)
    g0 = gamma[0]
    out = np.full(rho.size, np.nan)
    for j in range(1, rho.size):
        dg = gamma[j] - g0
        if not dg >= dmin:
            continue
        target = g0 + f * dg
        hit = gamma[:j + 1] >= target - 1e-12
        i = int(np.argmax(hit))
        if not hit[i] or i == 0:
            continue
        y0, y1 = gamma[i - 1], gamma[i]
        t = (target - y0) / (y1 - y0) if y1 != y0 else 1.0
        out[j] = rho[i - 1] + t * (rho[i] - rho[i - 1])
    return out


def _interval(rho, R):
    return int(np.searchsorted(rho, R + 1e-9, side="right")) - 1


def c_endpoint(rho, r50s, kappa, r_hi, r_lo=R_LO, inits=None, max_iter=MAX_ITER):
    """C の自己無撞着な終端。rho・r50s は r50_all と同じ並び。戻り値 dict。"""
    rho = np.asarray(rho, float)
    G = kappa * np.asarray(r50s, float)
    use = (rho >= r_lo - 1e-9) & (rho <= r_hi + 1e-9)
    idx = np.flatnonzero(use)
    exact, jumps = [], []
    for n, j in enumerate(idx):
        hi = rho[idx[n + 1]] if n + 1 < len(idx) else r_hi + 1e-9
        if G[j] == G[j] and rho[j] - 1e-9 <= G[j] < hi:
            exact.append(float(G[j]))
        if n + 1 < len(idx):
            k = idx[n + 1]
            if G[j] == G[j] and G[k] == G[k] and G[j] > rho[k] and G[k] < rho[k]:
                jumps.append(float(rho[k]))
    inits = inits if inits is not None else {"A": r_hi}
    res = {}
    for name, R0 in inits.items():
        R = float(np.clip(R0, r_lo, r_hi))
        seen, status = [], "no_conv"
        for _ in range(max_iter):
            j = _interval(rho, R)
            if j in seen:
                if seen[-1] != j:
                    status = "cycle"
                elif G[j] > r_hi + 1e-9:
                    status = "cap"            # 上限で止まった(自己無撞着な解は上限より外)
                elif G[j] < r_lo - 1e-9:
                    status = "floor"          # 下限で止まった(r_50 が R_LO / κ より小さい)
                else:
                    status = "converged"
                break
            seen.append(j)
            g = G[j] if j >= 0 else float("nan")
            if not g == g:
                status = "undefined"
                break
            R = float(np.clip(g, r_lo, r_hi))
        ok = status in ("converged", "cap", "floor")
        res[name] = {"R": R if ok else float("nan"), "status": status, "iters": len(seen)}
    vals = [v["R"] for v in res.values() if v["status"] == "converged"]
    spread = (max(vals) - min(vals)) / np.mean(vals) if len(vals) > 1 else float("nan")
    main = res.get("A", next(iter(res.values())))
    status = main["status"]
    if status == "converged" and spread == spread and spread > INIT_TOL:
        status = "init_dep"
    return {"R": main["R"], "status": status, "n_exact": len(exact), "n_jump": len(jumps),
            "exact": exact, "jumps": jumps, "init_spread": spread, "per_init": res}


def diagnose(rho, gamma, chance, r_A, endpoints, r_c, r_cap, dmin=DMIN, q_need=Q_NEED):
    """原因の区分。endpoints: {名前: r_out}(B は名前 "B")。戻り値 dict(rec_ref, r_q80, chance_limit, cause_*, chance_over_*)。"""
    rho = np.asarray(rho, float)
    gamma = np.asarray(gamma, float)
    g0 = gamma[0]
    rec = value_at(rho, gamma, r_A) - g0
    r_q80 = float("nan")
    if rec >= dmin:
        hit = np.flatnonzero((gamma - g0 >= q_need * rec - 1e-12) & (rho <= r_A + 1e-9))
        r_q80 = float(rho[hit[0]]) if hit.size else float("nan")
    out = {"rec_ref": rec, "r_q80": r_q80, "chance_limit": bool(rec >= dmin and r_q80 > r_c)}
    for name, R in endpoints.items():
        if not rec >= dmin:
            cause = "recovery_small"
        elif not R == R:
            cause = "undefined"
        elif R < r_q80 - 1e-9:
            cause = "chance_limit" if name == "B" and r_c < r_cap else "end_cutoff"
        else:
            cause = "ok"
        out[f"cause_{name}"] = cause
        out[f"chance_over_{name}"] = bool(R == R and value_at(rho, chance, R) > CHANCE_MAX)
    return out


def xi_endpoints(cur, N, r_cap, dmin=DMIN, kappas=KAPPAS):
    """1 本の曲線(gamma_curve の戻り値から rho・gamma・chance を取ったもの)について、A・B・C の ξ_50 と診断をまとめる。

    cur: dict(rho, gamma, chance)。戻り値 dict(平らな列)。
    """
    rho, gamma, chance = (np.asarray(cur[k], float) for k in ("rho", "gamma", "chance"))
    r_A = 0.25 * N
    r_c = chance_radius(rho, chance)
    ends = {"A": r_A, "B": min(r_c, r_cap)}
    out = {"r_cap": r_cap, "r_c": r_c, "A_beyond_cap": bool(r_A > r_cap + 1e-9)}
    r50s = r50_all(rho, gamma, dmin)
    ok = np.flatnonzero(np.isfinite(r50s) & (rho >= R_LO - 1e-9))
    small = float(rho[ok[0]]) if ok.size else R_LO
    out["R_first_defined"] = small if ok.size else float("nan")
    for k in kappas:
        c = c_endpoint(rho, r50s, k, r_cap, inits={"A": min(r_A, r_cap), "small": small, "large": r_cap})
        ends[f"C{k}"] = c["R"]
        out[f"C{k}_status"] = c["status"]
        out[f"C{k}_n_exact"] = c["n_exact"]
        out[f"C{k}_n_jump"] = c["n_jump"]
        out[f"C{k}_init_spread"] = c["init_spread"]
        for nm, v in c["per_init"].items():
            out[f"C{k}_{nm}_R"] = v["R"]
            out[f"C{k}_{nm}_status"] = v["status"]
    for name, R in ends.items():
        out[f"{name}_rout"] = R
        if R == R and R > 0:
            rd = recovery_distance(rho, gamma, N, R, dmin=dmin)
            for k in ("g0", "gout", "dgamma", "r_25", "r_50", "r_75", "xi_50", "why"):
                out[f"{name}_{k}"] = rd[k]
            out[f"{name}_chance"] = value_at(rho, chance, R)
        else:
            out[f"{name}_why"] = "undefined"
    out.update(diagnose(rho, gamma, chance, r_A, ends, r_c, r_cap, dmin))
    return out
