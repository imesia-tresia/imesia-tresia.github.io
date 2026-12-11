r"""h8_t1.py: ver1.3.06 Stage 2 —— H8(脱離の確率)への作用。第 1 回(E0・E1・E1-N)。

遷造 T1: h2_t1.py などと同じ(checker2 + 4 体項 K<0、kT = 3)。
    E0   観察だけ: ver1.3.05 の L(H6 FieldAttach 増減型 κ = 1, 2)をそのまま再現し、脱離の記録だけを足す。seed 1〜12。
         ver1.3.05 の同じ条件・seed と、結晶の数と D が一致することも確かめる(観察が計算を変えないこと)。
    E1   L(hstripe2 の絶対座標型 T)を H8 だけに作用させる。FieldDetach
            保護型 p' = p·exp(−κ(1+q))  κ = 0.5 / 1 / 2
            増減型 p' = p·exp(−κq)      κ = 0.5 / 1 / 2 / 4
         seed 1〜30。
    E1-N 対照: N(固定ランダム ±1、ver1.3.05 と同じ配列)を H8 の増減型に。κ = 0.5 / 1 / 2 / 4、seed 1〜30。

観察(作用しない)
    付着: T との合い具合(obs_abs0 / obs_abs: 作用前 / 実際の確率で重み付け)、R(\)との合い具合 obs_q
    脱離: DetachObserver を作用の前(det_pre: 作用前の確率)と後(det_post: 実際の確率 + 実際に脱離した数)に置く
        合う粒子(q = +1)・合わない粒子(q = −1)ごとの試行数、確率の平均(作用前 / 後)、実際に脱離した数
        q の分布は列 det_hist(JSON)と detach_hist.csv(1 回 × q ごとに 1 行)に保存する

実行: python experiments/candidates/h8_t1.py [--workers N](既定 12 並列。30 分程度)
出力: experiments/candidates/output/h8_t1/summary.csv、detach_hist.csv、run_info.txt
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import csv
import io
import json
import statistics
import time
from dataclasses import replace

from simulation.analysis.order import classify, domain_fractions
from simulation.batch import cli_workers, run_and_save
from simulation.candidates.detach import DetachObserver, FieldDetach
from simulation.candidates.direction import RelationObserver
from simulation.candidates.field import (
    FieldAttach, FieldObserver, FieldQ, field_match, pattern_field, random_field,
)
from simulation.main import initialize
from simulation.runner import run

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h2_t1 import BASE_INIT, BASE_OUTPUT, BASE_PHYSICS  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output" / "h8_t1"
RUN_CONFIG = {"workers": 12}             # 並列数(標準 12、PC 操作優先 8、PC 不使用時 16)。--workers N で上書き(1 なら順に)
SHAPE = (BASE_INIT.size, BASE_INIT.size)
RANDOM_SEED = 20261126                   # N の配列(ver1.3.05 と同じ)
E0 = [{"exp": "E0", "target": "L", "hook": "H6", "form": "scale", "kappa": k} for k in (1.0, 2.0)]
E1 = [{"exp": "E1", "target": "L", "hook": "H8", "form": f, "kappa": k}
      for f, ks in (("protect", (0.5, 1.0, 2.0)), ("scale", (0.5, 1.0, 2.0, 4.0))) for k in ks]
E1N = [{"exp": "E1-N", "target": "N", "hook": "H8", "form": "scale", "kappa": k} for k in (0.5, 1.0, 2.0, 4.0)]
CASES = ([{**c, "seed": s} for c in E0 for s in range(1, 13)]
         + [{**c, "seed": s} for c in E1 + E1N for s in range(1, 31)])
VER105 = ROOT / "data" / "runs_1554" / "h6_field_t1" / "summary.csv"   # ver1.3.05 の結果(読むだけ)


def make_field(target):
    return pattern_field("hstripe2", SHAPE) if target == "L" else random_field(SHAPE, RANDOM_SEED)


def condition_name(case):
    if case["exp"] == "E0":
        return f"E0_Lx_k{case['kappa']:g}"
    return f"{case['target']}_{case['form']}_k{case['kappa']:g}"


def make_actions(case, field):
    if case["hook"] == "H6":
        act = FieldAttach(case["kappa"], case["form"], field=field, label="act")
    else:
        act = FieldDetach(case["kappa"], case["form"], field=field, label="act")
    return [FieldObserver(field=field, label="obs_base"),
            DetachObserver(FieldQ(field=field), label="det_pre", count_outcome=False),
            act,
            FieldObserver(field=field, label="obs_abs"),
            RelationObserver(target="dstripe2", label="obs_rel"),
            DetachObserver(FieldQ(field=field), label="det_post")]


def _cls(hist, q, k):
    h = hist.get(q)
    return h[k] if h else 0


def _ratio(log):
    return round(float(log["sum_pq"] / log["sum_p"]), 4) if log["sum_p"] else ""


def one_run(case):
    field = make_field(case["target"])
    init = replace(BASE_INIT, rng_seed=case["seed"])
    physics = replace(BASE_PHYSICS, actions=make_actions(case, field))
    output = replace(BASE_OUTPUT, output_dir=OUT_DIR, name=f"{condition_name(case)}_seed{case['seed']}")
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, physics, verbose=False)
        run(sim, output)
    cr = sim.state.crystal
    order = classify(cr)
    fractions, windows = domain_fractions(cr)
    fr = {k: fractions.get(k, 0.0) for k in ("dstripe2", "dstripe2r", "checker2", "hstripe2")}
    logs = sim.action_logs
    act = logs.get("act", {"n": 0, "n_p0": 0, "sum_mod": 0.0, "sum_dp": 0.0, "clip_hi": 0})
    n = act["n"] or 1
    n_pos = (act["n"] - act["n_p0"]) or 1
    pre, post = logs["det_pre"], logs["det_post"]
    row = {
        "condition": condition_name(case), **case,
        "crystal": int((cr != 0).sum()),
        "D": round(order["dd"] - order["du"], 3),
        "f_dd": round(fr["dstripe2"], 3), "f_du": round(fr["dstripe2r"], 3),
        "f_c2": round(fr["checker2"], 3), "f_h2": round(fr["hstripe2"], 3),
        "f_other": round(1 - sum(fr.values()), 3) if windows else "",
        "windows": windows,
        "h1": round(order["h1"], 3), "v1": round(order["v1"], 3), "v2": round(order["v2"], 3),
        "m_abs": round(field_match(cr, field, exclude=sim.state.seed), 4),
        "mod": round(act["sum_mod"] / n_pos, 4),
        "dp": round(act["sum_dp"] / n, 4),
        "clip%": round(100 * act["clip_hi"] / n, 2),
        "obs_abs0": _ratio(logs["obs_base"]), "obs_abs": _ratio(logs["obs_abs"]), "obs_q": _ratio(logs["obs_rel"]),
        "det_try": post["n"], "det_n": post["n_detached"],
        "det_q0": _ratio(pre), "det_q": _ratio(post),
    }
    for q, tag in ((1.0, "plus"), (-1.0, "minus")):
        t = _cls(post["hist"], q, 0)
        row[f"try_{tag}"] = t
        row[f"p0_{tag}"] = round(_cls(pre["hist"], q, 1) / t, 5) if t else ""
        row[f"p_{tag}"] = round(_cls(post["hist"], q, 1) / t, 5) if t else ""
        row[f"det_{tag}"] = _cls(post["hist"], q, 2)
    row["det_hist"] = json.dumps({f"{q:g}": [h[0], round(pre["hist"][q][1], 4), round(h[1], 4), h[2]]
                                  for q, h in sorted(post["hist"].items())})
    row["seconds"] = round(time.perf_counter() - start, 1)
    return row


def write_hist(rows):
    with open(OUT_DIR / "detach_hist.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["condition", "seed", "q", "n_try", "mean_p0", "mean_p", "n_detached"])
        for r in rows:
            for q, (t, s0, s1, d) in json.loads(r["det_hist"]).items():
                w.writerow([r["condition"], r["seed"], q, t, round(s0 / t, 5), round(s1 / t, 5), d])


def check_e0(rows):
    if not VER105.exists():
        print("ver1.3.05 の結果がないので E0 の一致確認は省略")
        return
    with open(VER105, encoding="utf-8-sig") as f:
        ref = {(r["condition"], int(r["seed"])): (int(r["crystal"]), float(r["D"])) for r in csv.DictReader(f)}
    same = diff = 0
    for r in rows:
        if r["exp"] != "E0":
            continue
        key = (f"Lx_k{r['kappa']:g}", r["seed"])
        if ref.get(key) == (r["crystal"], r["D"]):
            same += 1
        else:
            diff += 1
            print("  不一致:", key, ref.get(key), (r["crystal"], r["D"]))
    print(f"E0 と ver1.3.05 の一致: {same} 回一致、{diff} 回不一致")


def summarize(rows):
    keys = ("crystal", "D", "f_h2", "f_other", "h1", "m_abs", "dp", "clip%", "obs_abs", "det_q0", "det_q",
            "p0_plus", "p_plus", "p0_minus", "p_minus")
    print(f"{'condition':<16}" + "".join(f"{k:>9}" for k in keys) + f"{'det+/try+':>12}{'det-/try-':>12}")
    for cond in dict.fromkeys(r["condition"] for r in rows):
        g = [r for r in rows if r["condition"] == cond]

        def mean(k):
            vals = [r[k] for r in g if r[k] != "" and r[k] is not None and r[k] == r[k]]
            return statistics.mean(vals) if vals else float("nan")
        rp = sum(r["det_plus"] for r in g) / max(1, sum(r["try_plus"] for r in g))
        rm = sum(r["det_minus"] for r in g) / max(1, sum(r["try_minus"] for r in g))
        print(f"{cond:<16}" + "".join(f"{mean(k):>9.3f}" for k in keys) + f"{rp:>12.4f}{rm:>12.4f}")


if __name__ == "__main__":
    rows, info = run_and_save(one_run, CASES, OUT_DIR, cli_workers(RUN_CONFIG["workers"]), Path(__file__).name)
    write_hist(rows)
    summarize(rows)
    check_e0(rows)
    print(f"saved: {OUT_DIR / 'summary.csv'}  ({info['total_s']:.0f} s)")
