r"""h2_drift.py: ver1.3.03 Stage 2 —— H2 の作用 A(一様な向きの偏り)の小さな実験。

遷造は T1 と同じ(checker2 + 4 体項 K<0、kT = 3)。作用 A = UniformDrift で右(+x)向き。
    same     : A も B も右へ
    opposite : A は右、B は左(電場の中の正負の電荷のような作用)
ε = 0.5 / 1.0、seed 1〜10。盤面の端は壁(周期境界ではない)ことに注意。

測るもの: 結晶の量、結晶の重心の x のずれ(種の中心から)、右・左への広がり、
結晶の A の割合、溶液の A と B の x の平均、D。
実行: python experiments/candidates/h2_drift.py [--workers N](10〜20 分)
      python experiments/candidates/h2_drift.py weak [--workers N](弱い ε = 0.005 / 0.01 / 0.02 の追加実験)
出力: experiments/candidates/output/h2_drift/summary.csv(weak は h2_drift_weak/)

最初の実験(ε = 0.5 / 1)では、偏りの速さ(約 ε/2 マス/ステップ)が強すぎ、数百ステップで溶液が壁際へ
掃き出されて結晶が育たなかった。10000 ステップでの移動が盤面の幅程度になる弱い ε を weak で試す。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import io
import statistics
from dataclasses import replace

import numpy as np

from simulation.analysis.order import classify
from simulation.candidates.direction import UniformDrift
from simulation.batch import cli_workers, run_and_save
from simulation.main import initialize
from simulation.runner import run

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h2_t1 import BASE_INIT, BASE_OUTPUT, BASE_PHYSICS  # noqa: E402

WEAK = "weak" in sys.argv[1:]
OUT_DIR = Path(__file__).resolve().parent / "output" / ("h2_drift_weak" if WEAK else "h2_drift")
RUN_CONFIG = {"workers": 12}             # 並列数(標準 12、PC 操作優先 8、PC 不使用時 16)。--workers N で上書き(1 なら順に)
CENTER = BASE_INIT.seed_x + (BASE_INIT.seed_size - 1) / 2
EPSILONS = (0.005, 0.01, 0.02) if WEAK else (0.5, 1.0)
CONDITIONS = [] if WEAK else [{"mode": "baseline", "eps": 0.0}]
CONDITIONS += [{"mode": m, "eps": e} for m in ("same", "opposite") for e in EPSILONS]
CASES = [{**c, "seed": s} for c in CONDITIONS for s in range(1, 11)]


def one_run(case):
    actions = []
    if case["mode"] != "baseline":
        sign = {"A": 1, "B": 1} if case["mode"] == "same" else {"A": 1, "B": -1}
        actions = [UniformDrift(case["eps"], angle_deg=0, species_sign=sign)]
    name = "baseline" if case["mode"] == "baseline" else f"{case['mode']}_e{case['eps']:g}"
    init = replace(BASE_INIT, rng_seed=case["seed"])
    output = replace(BASE_OUTPUT, output_dir=OUT_DIR, name=f"{name}_seed{case['seed']}")
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, replace(BASE_PHYSICS, actions=actions), verbose=False)
        run(sim, output)
    cr, grid = sim.state.crystal, sim.state.grid
    ys, xs = np.nonzero(cr)
    fy_a, fx_a = np.nonzero(grid == 1)
    fy_b, fx_b = np.nonzero(grid == -1)
    order = classify(cr)
    return {
        "condition": name, **case,
        "crystal": len(xs),
        "x_shift": round(float(xs.mean() - CENTER), 2),
        "right": int(xs.max() - CENTER), "left": int(CENTER - xs.min()),
        "A_frac": round(float((cr == 1).sum() / len(xs)), 3),
        "free_A_x": round(float(fx_a.mean()), 1) if len(fx_a) else "",
        "free_B_x": round(float(fx_b.mean()), 1) if len(fx_b) else "",
        "D": round(order["dd"] - order["du"], 3),
    }


if __name__ == "__main__":
    rows, info = run_and_save(one_run, CASES, OUT_DIR, cli_workers(RUN_CONFIG["workers"]), Path(__file__).name)
    keys = ("crystal", "x_shift", "right", "left", "A_frac", "free_A_x", "free_B_x", "D")
    print(f"{'condition':<14}" + "".join(f"{k:>10}" for k in keys))
    for cond in dict.fromkeys(r["condition"] for r in rows):
        g = [r for r in rows if r["condition"] == cond]
        vals = [statistics.mean(r[k] for r in g if r[k] != "") for k in keys]
        print(f"{cond:<14}" + "".join(f"{v:>10.2f}" for v in vals))
    print("saved:", OUT_DIR / "summary.csv")
