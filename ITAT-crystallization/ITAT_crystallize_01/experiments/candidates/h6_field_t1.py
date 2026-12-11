r"""h6_field_t1.py: ver1.3.05 Stage 2 —— 絶対座標型の Imesia T(x, y) を H6(付着の確率)に作用させ、T1 で試す。

遷造 T1: h2_t1.py / h6_t1.py と同じ(checker2 + 4 体項 K<0、kT = 3。\ と / が五分五分)
Imesia(盤面の絶対座標に固定した ±1 の模様)
    L      hstripe2(2 行ごとの横縞)   主実験。T1 が自然には作らない層状の構造
    D_abs  dstripe2(\、位相まで固定)  橋渡し。ver1.3.04 の R と同じ模様を絶対座標で指定
    N      固定ランダム配列(±1 半々)   対照。周期秩序を持たない位置の情報(全試行で同じ配列)
作用 FieldAttach: q = s·T(x, y) = ±1
    scale   (増減型、主): p' = p·exp(κ q)       κ = 0.5 / 1 / 2 / 4
    suppress(抑制型、副): p' = p·exp(κ(q − 1))  κ = 0.5 / 1 / 2(N は増減型だけ)
seed 1〜30。基準(作用なし)は ver1.3.04 の h6_t1 の baseline と同じ計算なので、ここでは回さない。

観察(作用しない): T との合い具合を作用の前(obs_abs0)と後(obs_abs)に、R(\)との合い具合を後(obs_q)に記録する。
測るもの(1 回ごと)
    結晶の量、D、模様の割合(\ / / / 2×2 市松 / 横縞 hstripe2 / その他)、相関 h1・v1・v2
    m_abs  : 結晶(種を除く)の T との一致度(s·T の平均)
    mod / dp / clip%: ver1.3.04 と同じ定義(切る前の変調量 / 切った後の実際の変化 / 1 を超えて切られた割合)

実行: python experiments/candidates/h6_field_t1.py [--workers N](40 分程度)
出力: experiments/candidates/output/h6_field_t1/summary.csv、run_info.txt(並列数・時間・失敗した回・メモリ)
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
from simulation.candidates.direction import RelationObserver
from simulation.candidates.field import FieldAttach, FieldObserver, field_match, pattern_field, random_field
from simulation.batch import cli_workers, run_and_save
from simulation.main import initialize
from simulation.runner import run

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h2_t1 import BASE_INIT, BASE_OUTPUT, BASE_PHYSICS  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output" / "h6_field_t1"
RUN_CONFIG = {"workers": 12}             # 並列数(標準 12、PC 操作優先 8、PC 不使用時 16)。--workers N で上書き(1 なら順に)
SHAPE = (BASE_INIT.size, BASE_INIT.size)
RANDOM_SEED = 20261126                   # N の配列(全試行で同じ)
SEEDS = range(1, 31)
TARGETS = ("L", "D_abs", "N")
KAPPAS = {"scale": (0.5, 1.0, 2.0, 4.0), "suppress": (0.5, 1.0, 2.0)}
CONDITIONS = [{"target": t, "form": f, "kappa": k}
              for t in TARGETS for f in KAPPAS for k in KAPPAS[f]
              if not (t == "N" and f == "suppress")]
CASES = [{**c, "seed": s} for c in CONDITIONS for s in SEEDS]


def make_field(target):
    if target == "L":
        return pattern_field("hstripe2", SHAPE)
    if target == "D_abs":
        return pattern_field("dstripe2", SHAPE)
    return random_field(SHAPE, RANDOM_SEED)


def condition_name(case):
    form = "x" if case["form"] == "scale" else "s"
    return f"{case['target']}{form}_k{case['kappa']:g}"


def one_run(case):
    field = make_field(case["target"])
    actions = [FieldObserver(field=field, label="obs_base"),
               FieldAttach(case["kappa"], case["form"], field=field, label="act"),
               FieldObserver(field=field, label="obs_abs"),
               RelationObserver(target="dstripe2", label="obs_rel")]
    init = replace(BASE_INIT, rng_seed=case["seed"])
    physics = replace(BASE_PHYSICS, actions=actions)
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
    act = logs["act"]
    n = act["n"] or 1
    n_pos = (act["n"] - act["n_p0"]) or 1
    obs = lambda k: round(float(logs[k]["sum_pq"] / logs[k]["sum_p"]), 4) if logs[k]["sum_p"] else ""  # noqa: E731
    return {
        "condition": condition_name(case), **case,
        "crystal": int((cr != 0).sum()),
        "D": round(order["dd"] - order["du"], 3),
        "f_dd": round(fr["dstripe2"], 3), "f_du": round(fr["dstripe2r"], 3),
        "f_c2": round(fr["checker2"], 3), "f_h2": round(fr["hstripe2"], 3),
        "f_other": round(1 - sum(fr.values()), 3) if windows else "",
        "windows": windows,
        "h1": round(order["h1"], 3), "v1": round(order["v1"], 3), "v2": round(order["v2"], 3),
        "m_abs": round(field_match(cr, field, exclude=sim.state.seed), 4),
        "active%": round(100 * act["active"] / n, 2),
        "mod": round(act["sum_mod"] / n_pos, 4),
        "dp": round(act["sum_dp"] / n, 4),
        "clip%": round(100 * act["clip_hi"] / n, 2),
        "obs_abs0": obs("obs_base"), "obs_abs": obs("obs_abs"), "obs_q": obs("obs_rel"),
        "seconds": round(time.perf_counter() - start, 1),
    }


def summarize(rows):
    back = "f\\"
    head = (f"{'condition':<12}{'crystal':>8}{'D mean±se':>14}{back:>6}{'f/':>6}{'fC2':>6}{'fH2':>6}{'oth':>6}"
            f"{'v2':>7}{'m_abs':>7}{'dp':>7}{'clip%':>7}{'oAbs0':>7}{'oAbs':>7}{'obs_q':>7}")
    print(head)
    for cond in dict.fromkeys(r["condition"] for r in rows):
        g = [r for r in rows if r["condition"] == cond]
        d = [r["D"] for r in g]
        se = statistics.stdev(d) / len(d) ** 0.5

        def mean(k):
            vals = [r[k] for r in g if r[k] != "" and r[k] == r[k]]
            return statistics.mean(vals) if vals else float("nan")
        print(f"{cond:<12}{statistics.median(r['crystal'] for r in g):>8.0f}{statistics.mean(d):>+8.3f}±{se:.3f}"
              f"{mean('f_dd'):>6.2f}{mean('f_du'):>6.2f}{mean('f_c2'):>6.2f}{mean('f_h2'):>6.2f}{mean('f_other'):>6.2f}"
              f"{mean('v2'):>+7.2f}{mean('m_abs'):>+7.3f}{mean('dp'):>+7.3f}{mean('clip%'):>7.1f}"
              f"{mean('obs_abs0'):>+7.3f}{mean('obs_abs'):>+7.3f}{mean('obs_q'):>+7.3f}")


if __name__ == "__main__":
    rows, info = run_and_save(one_run, CASES, OUT_DIR, cli_workers(RUN_CONFIG["workers"]), Path(__file__).name)
    summarize(rows)
    print(f"saved: {OUT_DIR / 'summary.csv'}  ({info['total_s']:.0f} s)")
