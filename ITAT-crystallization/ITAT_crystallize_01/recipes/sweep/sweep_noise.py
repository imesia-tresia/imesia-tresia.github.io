"""sweep_noise.py: 条件を振って計算し、結果を表(CSV)にまとめる。

sweep.md の例 2: 確率の揺らぎ(摂動)の強さを振る。
実行: python recipes/sweep/sweep_noise.py(どのフォルダからでもよい)
出力: recipes/sweep/output/noise/
書き換えるのは「共通の設定」「振る条件」と make_settings() だけ。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import csv
import io
import time
from dataclasses import replace
from multiprocessing import Pool

from simulation.analysis.order import classify, domain_fractions
from simulation.config import InitConfig, KineticsParams, OutputConfig, PhysicsConfig
from simulation.interactions.huckel import huckel_interactions, huckel_preset
from simulation.main import initialize
from simulation.runner import run

OUT_DIR = Path(__file__).resolve().parent / "output" / "noise"
PROCESSES = 4                       # 同時に走らせる計算の数(CPU のコア数より少なめに)

# ---- 共通の設定 -------------------------------------------------------------
BASE_INIT = InitConfig(size=100, mole_a=500, mole_b=500,
                       seed_size=4, seed_x=48, seed_y=48, seed_pattern="random")
BASE_PHYSICS = PhysicsConfig(interactions=huckel_interactions(huckel_preset("vstripe")),
                             kinetics=KineticsParams(kT=4.0))
BASE_OUTPUT = OutputConfig(steps=10000, show=False, save_png=True, progress_every=0,
                           output_dir=OUT_DIR)

# ---- 振る条件(1 行 = 1 回の計算) ------------------------------------------
CASES = [{"noise": sigma, "seed": seed}
         for sigma in (0.0, 0.5, 1.0)
         for seed in (1, 2, 3)]


def make_settings(case):
    """1 つの条件から (INIT, PHYSICS, OUTPUT) を作る。"""
    from simulation.perturbations import ProbabilityNoise
    init = replace(BASE_INIT, rng_seed=case["seed"])
    sigma = case["noise"]
    perturbations = [ProbabilityNoise(sigma_attach=sigma, sigma_detach=sigma)] if sigma > 0 else []
    physics = replace(BASE_PHYSICS, perturbations=perturbations)
    name = "_".join(f"{k}{v:g}" if isinstance(v, float) else f"{k}{v}" for k, v in case.items())
    output = replace(BASE_OUTPUT, name=name)
    return init, physics, output


# ---- ここから下は書き換えなくてよい ----------------------------------------
def one_run(case):
    init, physics, output = make_settings(case)
    start = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):      # 各計算の表示を抑える
        sim = initialize(init, physics, verbose=False)
        run(sim, output)
    order = classify(sim.state.crystal)
    fractions, windows = domain_fractions(sim.state.crystal)
    counts = sim.state.counts()
    return {
        **case,
        "name": output.name,
        "crystal": counts["crystal_A"] + counts["crystal_B"],
        "pattern": order["pattern"],
        "dist": None if order["distance"] is None else round(order["distance"], 3),
        "domains": " / ".join(f"{k} {v:.0%}" for k, v in fractions.items()),
        "windows": windows,
        "seconds": round(time.perf_counter() - start, 1),
    }


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with Pool(PROCESSES) as pool:
        rows = pool.map(one_run, CASES)
    with open(OUT_DIR / "summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(r)
    print("saved:", OUT_DIR / "summary.csv")
