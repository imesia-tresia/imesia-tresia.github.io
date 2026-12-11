r"""bench_workers.py: ver1.3.05.5 —— 並列数ごとの速さとメモリを測る(実験の条件は固定)。

条件: T1 の作用なし(h2_t1.py の BASE_*)、10000 ステップ、画像も保存(実際の実験と同じ)。
並列数 W ごとに seed 1〜R を回す。既定では R = W(各段階とも「全プロセスが 1 回ずつ」= ほぼ 1 回分の時間)。
    R < W だと同時に動くのは R 本だけになり、W 本の測定にならないので、R ≥ W にする。
どの段階でも seed k の結果(結晶の数・D・最終状態のハッシュ)が同じかを確かめる。

実行:
    python experiments/bench/bench_workers.py                       # 予備: W = 1, 2, 4, 8, 16、R = W
    python experiments/bench/bench_workers.py --list 6,12           # 追加の段階
    python experiments/bench/bench_workers.py --list 8,12 --runs 24 # 正式測定(各段階 24 回)
出力: experiments/bench/output/bench.csv(段階ごとに追記)、run_info_W{W}_R{R}.txt
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import contextlib
import csv
import hashlib
import io
from dataclasses import replace

from simulation.analysis.order import classify
from simulation.batch import run_cases, write_run_info
from simulation.main import initialize
from simulation.runner import run

sys.path.insert(0, str(ROOT / "experiments" / "candidates"))
from h2_t1 import BASE_INIT, BASE_OUTPUT, BASE_PHYSICS  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output"


def one_run(case):
    init = replace(BASE_INIT, rng_seed=case["seed"])
    output = replace(BASE_OUTPUT, output_dir=OUT_DIR / "runs", name=f"W{case['W']}_seed{case['seed']}")
    with contextlib.redirect_stdout(io.StringIO()):
        sim = initialize(init, BASE_PHYSICS, verbose=False)
        run(sim, output)
    s = sim.state
    return {"seed": case["seed"], "crystal": int((s.crystal != 0).sum()),
            "D": round(classify(s.crystal)["dd"] - classify(s.crystal)["du"], 3),
            "hash": hashlib.sha1(s.crystal.tobytes() + s.grid.tobytes()).hexdigest()[:12]}


def arg(name, default):
    argv = sys.argv[1:]
    return argv[argv.index(name) + 1] if name in argv else default


if __name__ == "__main__":
    workers_list = [int(w) for w in arg("--list", "1,2,4,8,16").split(",")]
    runs_fixed = arg("--runs", None)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {}          # seed -> (crystal, D, hash)、段階をまたいで比べる
    ref_path = OUT_DIR / "reference.csv"
    if ref_path.exists():
        with open(ref_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                results[int(r["seed"])] = (int(r["crystal"]), float(r["D"]), r["hash"])
    bench_path = OUT_DIR / "bench.csv"
    new_file = not bench_path.exists()
    for W in workers_list:
        R = int(runs_fixed) if runs_fixed else W
        if R < W:
            print(f"W={W}: R={R} < W なので R={W} にする")
            R = W
        cases = [{"W": W, "seed": s} for s in range(1, R + 1)]
        print(f"--- W={W}, R={R}")
        rows, info = run_cases(one_run, cases, workers=W)
        write_run_info(OUT_DIR / f"run_info_W{W}_R{R}.txt", info, f"bench W={W} R={R}")
        mismatch = 0
        for r in rows:
            if r is None:
                continue
            key = (r["crystal"], r["D"], r["hash"])
            if r["seed"] in results and results[r["seed"]] != key:
                mismatch += 1
            results.setdefault(r["seed"], key)
        row = {k: info.get(k, "") for k in ("started", "workers", "cases", "ok", "failed", "total_s",
                                            "runs_per_min", "run_s_mean", "run_s_min", "run_s_max",
                                            "peak_rss_gb", "peak_system_used_gb", "mean_cpu%")}
        row["mismatch"] = mismatch
        with open(bench_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(row))
            if new_file:
                writer.writeheader()
                new_file = False
            writer.writerow(row)
        print(f"W={W:>2} R={R:>2}  total {info['total_s']:>6.1f} s  {info['runs_per_min']:>6.2f} 回/分  "
              f"1 回 {info['run_s_mean']} s  RSS 最大 {info.get('peak_rss_gb')} GB  "
              f"PC 全体 {info.get('peak_system_used_gb')} GB  CPU {info.get('mean_cpu%')}%  "
              f"失敗 {info['failed']}  不一致 {mismatch}")
    with open(ref_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["seed", "crystal", "D", "hash"])
        for seed in sorted(results):
            writer.writerow([seed, *results[seed]])
    print("saved:", bench_path)
