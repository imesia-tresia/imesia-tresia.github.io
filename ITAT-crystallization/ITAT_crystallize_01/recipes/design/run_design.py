"""run_design.py: check_design.py で設計した相互作用で、実際に結晶を育てて判定する。

実行: python recipes/design/run_design.py(どのフォルダからでもよい)
相互作用は check_design.py の make_interactions() をそのまま使う。
出力: recipes/design/output/(各計算の画像と実行条件ファイル)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import io
from multiprocessing import Pool

from check_design import TARGET_NAME, make_interactions  # noqa: E402
from simulation.analysis.order import (  # noqa: E402
    classify, domain_fractions, format_domains, format_order,
)
from simulation.config import InitConfig, KineticsParams, OutputConfig, PhysicsConfig  # noqa: E402
from simulation.main import initialize  # noqa: E402
from simulation.runner import run  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output"
PROCESSES = 4

# 1 行 = 1 回の計算。seed_pattern は "random" か、SEED_PATTERNS にある模様の名前
CASES = [
    {"kT": 4.0, "seed_pattern": "random", "seed": 1},
    {"kT": 5.0, "seed_pattern": "random", "seed": 1},
    {"kT": 4.0, "seed_pattern": "random", "seed": 2},
    {"kT": 4.0, "seed_pattern": TARGET_NAME, "seed": 1},
]
STEPS = 10000


def one_run(case):
    seed_size = 6 if case["seed_pattern"] != "random" else 4
    init = InitConfig(size=100, mole_a=500, mole_b=500, seed_size=seed_size,
                      seed_x=50 - seed_size // 2, seed_y=50 - seed_size // 2,
                      seed_pattern=case["seed_pattern"], rng_seed=case["seed"])
    physics = PhysicsConfig(interactions=make_interactions(),
                            kinetics=KineticsParams(kT=case["kT"]))
    name = f"{TARGET_NAME}_kT{case['kT']:g}_{case['seed_pattern']}_seed{case['seed']}"
    output = OutputConfig(steps=STEPS, show=False, save_png=True, progress_every=0,
                          output_dir=OUT_DIR, name=name)
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, physics, verbose=False)
        run(sim, output)
    c = sim.state.counts()
    return (f"{name}\n  crystal={c['crystal_A'] + c['crystal_B']}  "
            f"{format_order(classify(sim.state.crystal))}\n"
            f"  {format_domains(*domain_fractions(sim.state.crystal))}")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with Pool(PROCESSES) as pool:
        for line in pool.map(one_run, CASES):
            print(line)
    print("saved:", OUT_DIR)
