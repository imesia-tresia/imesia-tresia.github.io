"""patterns_all.py: patterns.md の表(9 種類の模様 × kT 2 通り)を再現する。

実行: python recipes/patterns/patterns_all.py(どのフォルダからでもよい)
出力: recipes/patterns/output/
    summary.csv      1 行 = 1 回の計算(判定、局所判定、結晶の数、計算時間)
    montage.png      最終状態の比較画像(上段 kT=4、下段 kT=3)
    *_final.png など 各計算の画像と実行条件ファイル
18 回の計算に、4 並列で数分かかる。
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

from PIL import Image, ImageDraw

from simulation.analysis.order import classify, domain_fractions
from simulation.config import InitConfig, KineticsParams, OutputConfig, PhysicsConfig
from simulation.interactions.cluster import ClusterTerm
from simulation.interactions.huckel import huckel_interactions, huckel_preset
from simulation.main import initialize
from simulation.runner import run

OUT_DIR = Path(__file__).resolve().parent / "output"
PROCESSES = 4                       # 同時に走らせる計算の数(CPU のコア数より少なめに)

# ---- 共通の設定(patterns.md の「共通の設定」) ------------------------------
BASE_INIT = InitConfig(size=100, mole_a=500, mole_b=500,
                       seed_size=4, seed_x=48, seed_y=48, seed_pattern="random",
                       particle_layout="mix", rng_seed=1)
BASE_PHYSICS = PhysicsConfig(kinetics=KineticsParams(model="metropolis", kT=4.0,
                                                     delta_mu={"A": 0.0, "B": 0.0}))
BASE_OUTPUT = OutputConfig(steps=10000, show=False, save_png=True, progress_every=0,
                           output_dir=OUT_DIR)

# 模様の名前 → (プリセット, 多体項の K のリスト)
PATTERNS = {
    "checker": ("checker", []),
    "vstripe": ("vstripe", []),
    "hstripe": ("hstripe", []),
    "vstripe2": ("vstripe2", []),
    "hstripe2": ("hstripe2", []),
    "checker2": ("checker2", [3.0]),       # 2×2 市松: 4 体項 K>0
    "dstripe2": ("dstripe2", []),
    "dstripe2r": ("dstripe2r", []),
    "mixed": ("checker2", [-3.0]),         # 斜め縞の混在: 4 体項 K<0
}

# ---- 振る条件(1 行 = 1 回の計算) ------------------------------------------
CASES = [{"pattern": p, "kT": kT} for p in PATTERNS for kT in (4.0, 3.0)]


def make_settings(case):
    """1 つの条件から (INIT, PHYSICS, OUTPUT) を作る。"""
    preset, ks = PATTERNS[case["pattern"]]
    physics = replace(
        BASE_PHYSICS,
        interactions=huckel_interactions(huckel_preset(preset)),
        clusters=[ClusterTerm((2, 2), K=k) for k in ks],
        kinetics=replace(BASE_PHYSICS.kinetics, kT=case["kT"]),
    )
    output = replace(BASE_OUTPUT, name=f"{case['pattern']}_kT{case['kT']:g}")
    return BASE_INIT, physics, output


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
        "pattern_judged": order["pattern"],
        "dist": None if order["distance"] is None else round(order["distance"], 3),
        "domains": " / ".join(f"{k} {v:.0%}" for k, v in fractions.items()),
        "windows": windows,
        "seconds": round(time.perf_counter() - start, 1),
    }


def make_montage(rows):
    """最終状態の中央部分を並べた比較画像(上段 kT=4、下段 kT=3)。"""
    names = list(PATTERNS)
    kts = sorted({r["kT"] for r in rows}, reverse=True)
    tile, pad = 160, 10
    sheet = Image.new("RGB", (len(names) * (tile + pad), len(kts) * (tile + 25)), "white")
    draw = ImageDraw.Draw(sheet)
    for row, kT in enumerate(kts):
        for col, name in enumerate(names):
            path = OUT_DIR / f"{name}_kT{kT:g}_final.png"
            if not path.exists():
                continue
            im = Image.open(path)
            w, h = im.size
            im = im.crop((w // 5, h // 5, w - w // 5, h - h // 5)).resize((tile, tile), Image.NEAREST)
            x, y = col * (tile + pad) + pad // 2, row * (tile + 25) + 20
            sheet.paste(im, (x, y))
            draw.text((x, y - 15), f"{name} kT{kT:g}", fill="black")
    out = OUT_DIR / "montage.png"
    sheet.save(out)
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with Pool(PROCESSES) as pool:
        rows = pool.map(one_run, CASES)
    with open(OUT_DIR / "summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"{r['pattern']:10} kT={r['kT']:g}  {r['pattern_judged']:10} dist={r['dist']}"
              f"  crystal={r['crystal']}  {r['domains']} ({r['windows']} 窓)")
    print("saved:", OUT_DIR / "summary.csv")
    print("saved:", make_montage(rows))
