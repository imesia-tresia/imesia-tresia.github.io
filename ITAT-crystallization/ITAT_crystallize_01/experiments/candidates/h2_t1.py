r"""h2_t1.py: ver1.3.03 Stage 2 —— H2(拡散の向き)の作用 C と、対照 B を T1 で試す。

遷造 T1: checker2 プリセット(ペア)+ 4 体項 K<0、kT = 3(\ と / が五分五分。ver1.2 で 100 回確認)
作用
    C  RelationGuide  : 関係表 R = relation_from_pattern("dstripe2")(\ の関係)に合う着地先へ寄る
    B  CrystalAffinity: 結晶の多い着地先へ寄る(模様・種類によらない)
    κ = 0.5 / 1 / 2 / 4、seed 1〜30。baseline は作用なし。
どの系にも RelationObserver(作用しない)を入れ、付着する粒子の R との合い具合の期待値を記録する。

測るもの(1 回ごと)
    D = dd - du、\ / 2×2 市松 / その他 の割合、結晶の量
    active%  : 拡散で作用が働いた割合(重みが等しくなかった回数 / 呼ばれた回数)
    bias     : 作用が働いたときの、到着の偏り(q_d の期待値の、一様に選んだ場合からのずれ)の平均
    obs_q    : 付着する粒子の R(\)との合い具合の期待値(Σp·q / Σp)
B と C の κ が同じでも作用の強さは同じとは限らないので、active% と bias も並べる。

実行: python experiments/candidates/h2_t1.py [--workers N](どのフォルダからでもよい。30 分程度)
出力: experiments/candidates/output/h2_t1/summary.csv、run_info.txt(並列数・時間・失敗した回・メモリ)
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
from simulation.candidates.direction import CrystalAffinity, RelationGuide, RelationObserver
from simulation.config import InitConfig, KineticsParams, OutputConfig, PhysicsConfig
from simulation.interactions.cluster import ClusterTerm
from simulation.interactions.huckel import huckel_interactions, huckel_preset
from simulation.batch import cli_workers, run_and_save
from simulation.main import initialize
from simulation.runner import run

OUT_DIR = Path(__file__).resolve().parent / "output" / "h2_t1"
RUN_CONFIG = {"workers": 12}             # 並列数(標準 12、PC 操作優先 8、PC 不使用時 16)。--workers N で上書き(1 なら順に)

BASE_INIT = InitConfig(size=100, mole_a=500, mole_b=500,
                       seed_size=4, seed_x=48, seed_y=48, seed_pattern="random")
BASE_PHYSICS = PhysicsConfig(
    interactions=huckel_interactions(huckel_preset("checker2", C=5.0)),
    clusters=[ClusterTerm(shape=(2, 2), K=-3.0)],
    kinetics=KineticsParams(kT=3.0),
)
BASE_OUTPUT = OutputConfig(steps=10000, show=False, save_png=True, progress_every=0,
                           output_dir=OUT_DIR)
TARGET = "dstripe2"
KAPPAS = (0.5, 1.0, 2.0, 4.0)
SEEDS = range(1, 31)
CONDITIONS = [{"model": "baseline", "kappa": 0.0}]
CONDITIONS += [{"model": m, "kappa": k} for m in ("C", "B") for k in KAPPAS]
CASES = [{**c, "seed": s} for c in CONDITIONS for s in SEEDS]


def condition_name(case):
    return "baseline" if case["model"] == "baseline" else f"{case['model']}_k{case['kappa']:g}"


def make_settings(case):
    actions = []
    if case["model"] == "C":
        actions.append(RelationGuide(case["kappa"], target=TARGET, label="act"))
    elif case["model"] == "B":
        actions.append(CrystalAffinity(case["kappa"], label="act"))
    actions.append(RelationObserver(target=TARGET, label="observer"))
    physics = replace(BASE_PHYSICS, actions=actions)
    init = replace(BASE_INIT, rng_seed=case["seed"])
    output = replace(BASE_OUTPUT, name=f"{condition_name(case)}_seed{case['seed']}")
    return init, physics, output


def one_run(case):
    init, physics, output = make_settings(case)
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, physics, verbose=False)
        run(sim, output)
    order = classify(sim.state.crystal)
    fractions, windows = domain_fractions(sim.state.crystal)
    counts = sim.state.counts()
    f_dd, f_du, f_c2 = (fractions.get(k, 0.0) for k in ("dstripe2", "dstripe2r", "checker2"))
    obs = sim.action_logs["observer"]
    act = sim.action_logs.get("act", {"calls": 0, "active": 0, "sum_bias": 0.0})
    return {
        "condition": condition_name(case), **case,
        "crystal": counts["crystal_A"] + counts["crystal_B"],
        "D": round(order["dd"] - order["du"], 3),
        "f_dd": round(f_dd, 3), "f_du": round(f_du, 3), "f_c2": round(f_c2, 3),
        "f_other": round(1 - f_dd - f_du - f_c2, 3) if windows else "",
        "windows": windows,
        "active%": round(100 * act["active"] / act["calls"], 2) if act["calls"] else 0.0,
        "bias": round(act["sum_bias"] / act["active"], 4) if act["active"] else 0.0,
        "obs_q": round(float(obs["sum_pq"] / obs["sum_p"]), 4),
        "seconds": round(time.perf_counter() - start, 1),
    }


def summarize(rows):
    back = "f\\"
    print(f"{'condition':<12}{'crystal':>8}{'D mean±se':>14}{'D>0':>7}{back:>6}{'f/':>6}{'fC2':>6}"
          f"{'other':>7}{'active%':>9}{'bias':>8}{'obs_q':>8}")
    for cond in dict.fromkeys(r["condition"] for r in rows):
        g = [r for r in rows if r["condition"] == cond]
        d = [r["D"] for r in g]
        se = statistics.stdev(d) / len(d) ** 0.5
        mean = lambda k: statistics.mean(r[k] for r in g if r[k] != "")  # noqa: E731
        print(f"{cond:<12}{mean('crystal'):>8.0f}{statistics.mean(d):>+8.3f}±{se:.3f}"
              f"{sum(x > 0 for x in d):>4}/{len(d):<2}{mean('f_dd'):>6.2f}{mean('f_du'):>6.2f}"
              f"{mean('f_c2'):>6.2f}{mean('f_other'):>7.2f}{mean('active%'):>9.2f}"
              f"{mean('bias'):>+8.3f}{mean('obs_q'):>+8.3f}")


if __name__ == "__main__":
    rows, info = run_and_save(one_run, CASES, OUT_DIR, cli_workers(RUN_CONFIG["workers"]), Path(__file__).name)
    summarize(rows)
    print(f"saved: {OUT_DIR / 'summary.csv'}  ({info['total_s']:.0f} s)")
