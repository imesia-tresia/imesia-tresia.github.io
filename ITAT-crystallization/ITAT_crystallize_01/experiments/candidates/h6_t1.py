r"""h6_t1.py: ver1.3.04 Stage 2 —— H6(付着の確率)に関係表 R を作用させ、T1 で試す。

遷造 T1: ver1.3.03 の h2_t1.py と同じ(checker2 + 4 体項 K<0、kT = 3。\ と / が五分五分)
作用(R = relation_from_pattern("dstripe2")、\ の関係)
    Cs  RelationAttach suppress: p' = p·exp(κ(q-1))   主実験。p' ≤ p
    Cx  RelationAttach scale   : p' = p·exp(κ q)      副実験。1 を超えた分は切られる
    Bs  ContactAttach  suppress: q = 結晶の隣の数/8   H6 の中での対照(H2 の B とは別の作用)
    κ = 0.5 / 1 / 2 / 4、seed 1〜30。baseline は作用なし(ver1.3.03 の baseline と同じ計算)。
観察用の RelationObserver を作用の前(obs_base: 作用前の確率)と後(observer: 実際に使われる確率)に置く。

測るもの(1 回ごと)
    D、\ / 2×2 市松 / その他 の割合、結晶の量
    active%  : 係数が 1 でなかった付着の試行の割合
    mod      : 切る前の変調量 ln(p_raw/p) の平均(p > 0 の試行)
    dp       : 実際の確率の変化 p' − p の平均(切った後)
    clip%    : 1 を超えて切られた試行の割合
    q_mean, q0% : 試行した場所の q の平均、q = 0 の割合
    obs_q0 / obs_q : 付着する粒子の R(\)との合い具合の期待値(作用前の確率 / 実際の確率で重み付け)

実行: python experiments/candidates/h6_t1.py [--workers N](30 分程度)
出力: experiments/candidates/output/h6_t1/summary.csv、run_info.txt(並列数・時間・失敗した回・メモリ)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import io
import statistics
import time
from dataclasses import replace

from simulation.analysis.order import classify, domain_fractions
from simulation.candidates.attach import ContactAttach, RelationAttach
from simulation.candidates.direction import RelationObserver
from simulation.batch import cli_workers, run_and_save
from simulation.main import initialize
from simulation.runner import run

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h2_t1 import BASE_INIT, BASE_OUTPUT, BASE_PHYSICS  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output" / "h6_t1"
RUN_CONFIG = {"workers": 12}             # 並列数(標準 12、PC 操作優先 8、PC 不使用時 16)。--workers N で上書き(1 なら順に)
TARGET = "dstripe2"
KAPPAS = (0.5, 1.0, 2.0, 4.0)
SEEDS = range(1, 31)
MODELS = {"Cs": (RelationAttach, "suppress"), "Cx": (RelationAttach, "scale"), "Bs": (ContactAttach, "suppress")}
CONDITIONS = [{"model": "baseline", "kappa": 0.0}]
CONDITIONS += [{"model": m, "kappa": k} for m in MODELS for k in KAPPAS]
CASES = [{**c, "seed": s} for c in CONDITIONS for s in SEEDS]
EMPTY_LOG = {"n": 0, "n_p0": 0, "active": 0, "sum_q": 0.0, "n_q0": 0,
             "sum_mod": 0.0, "sum_dp": 0.0, "clip_hi": 0, "clip_lo": 0}


def condition_name(case):
    return "baseline" if case["model"] == "baseline" else f"{case['model']}_k{case['kappa']:g}"


def make_actions(case):
    actions = [RelationObserver(target=TARGET, label="obs_base")]
    if case["model"] != "baseline":
        cls, form = MODELS[case["model"]]
        kw = {"target": TARGET} if cls is RelationAttach else {}
        actions.append(cls(case["kappa"], form, label="act", **kw))
    actions.append(RelationObserver(target=TARGET, label="observer"))
    return actions


def one_run(case):
    init = replace(BASE_INIT, rng_seed=case["seed"])
    physics = replace(BASE_PHYSICS, actions=make_actions(case))
    output = replace(BASE_OUTPUT, output_dir=OUT_DIR, name=f"{condition_name(case)}_seed{case['seed']}")
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, physics, verbose=False)
        run(sim, output)
    order = classify(sim.state.crystal)
    fractions, windows = domain_fractions(sim.state.crystal)
    counts = sim.state.counts()
    f_dd, f_du, f_c2 = (fractions.get(k, 0.0) for k in ("dstripe2", "dstripe2r", "checker2"))
    base, obs = sim.action_logs["obs_base"], sim.action_logs["observer"]
    act = sim.action_logs.get("act", EMPTY_LOG)
    n = act["n"] or 1
    n_pos = (act["n"] - act["n_p0"]) or 1
    return {
        "condition": condition_name(case), **case,
        "crystal": counts["crystal_A"] + counts["crystal_B"],
        "D": round(order["dd"] - order["du"], 3),
        "f_dd": round(f_dd, 3), "f_du": round(f_du, 3), "f_c2": round(f_c2, 3),
        "f_other": round(1 - f_dd - f_du - f_c2, 3) if windows else "",
        "windows": windows,
        "attempts": base["n"],
        "active%": round(100 * act["active"] / n, 2),
        "mod": round(act["sum_mod"] / n_pos, 4),
        "dp": round(act["sum_dp"] / n, 4),
        "clip%": round(100 * act["clip_hi"] / n, 2),
        "q_mean": round(act["sum_q"] / n, 4),
        "q0%": round(100 * act["n_q0"] / n, 2),
        "obs_q0": round(float(base["sum_pq"] / base["sum_p"]), 4),
        "obs_q": round(float(obs["sum_pq"] / obs["sum_p"]), 4),
        "seconds": round(time.perf_counter() - start, 1),
    }


def summarize(rows):
    back = "f\\"
    print(f"{'condition':<11}{'crystal':>8}{'D mean±se':>14}{'D>0':>7}{back:>6}{'f/':>6}{'fC2':>6}"
          f"{'active%':>8}{'mod':>8}{'dp':>8}{'clip%':>7}{'q0%':>6}{'obs_q0':>8}{'obs_q':>8}")
    for cond in dict.fromkeys(r["condition"] for r in rows):
        g = [r for r in rows if r["condition"] == cond]
        d = [r["D"] for r in g]
        se = statistics.stdev(d) / len(d) ** 0.5
        mean = lambda k: statistics.mean(r[k] for r in g if r[k] != "")  # noqa: E731
        print(f"{cond:<11}{mean('crystal'):>8.0f}{statistics.mean(d):>+8.3f}±{se:.3f}"
              f"{sum(x > 0 for x in d):>4}/{len(d):<2}{mean('f_dd'):>6.2f}{mean('f_du'):>6.2f}"
              f"{mean('f_c2'):>6.2f}{mean('active%'):>8.1f}{mean('mod'):>+8.3f}{mean('dp'):>+8.3f}"
              f"{mean('clip%'):>7.1f}{mean('q0%'):>6.1f}{mean('obs_q0'):>+8.3f}{mean('obs_q'):>+8.3f}")


if __name__ == "__main__":
    rows, info = run_and_save(one_run, CASES, OUT_DIR, cli_workers(RUN_CONFIG["workers"]), Path(__file__).name)
    summarize(rows)
    print(f"saved: {OUT_DIR / 'summary.csv'}  ({info['total_s']:.0f} s)")
