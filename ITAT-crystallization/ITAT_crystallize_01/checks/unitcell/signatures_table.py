r"""signatures_table.py: ver1.3.07.03 —— 6 指標(h1, v1, h2, v2, du, dd)の理想値の基準表を csv に書き出す。

値は simulation/analysis/order.py の SIGNATURES(classify の分類基準と同じもの)をそのまま使う。order.py は変えない。
    source = "理想盤で確認": 周期のある模様(SEED_PATTERNS にあるもの)。60×60 の理想の盤を周期的につないで 6 指標を計算し、
                            SIGNATURES と一致することを確かめた(列 max_diff)。
    source = "定義値"      : segregated(A と B が別々に固まる)と disordered(並びがない)。周期構造ではなく、定義として決めた値。
    unit_cell              : unitcell.py にユニットセルを登録しているか。
出力: checks/unitcell/output/signatures/signatures.csv
実行: python checks/unitcell/signatures_table.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 版のフォルダ
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import csv

import numpy as np

from simulation.analysis.order import KEYS, SIGNATURES, VECTORS
from simulation.analysis.unitcell import CELLS_IMAGE
from simulation.core.state import SEED_PATTERNS

OUT_DIR = Path(__file__).resolve().parent / "output" / "signatures"
SIZE = 60          # 2・3・4 の倍数(周期的につないだときに模様がとぎれない)


def ideal_correlations(name):
    y, x = np.indices((SIZE, SIZE))
    p = np.where(SEED_PATTERNS[name](x, y), 1, -1)
    return {k: float((p * np.roll(p, (-dy, -dx), (0, 1))).mean()) for k, (dx, dy) in VECTORS.items()}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, sig in SIGNATURES.items():
        row = {"pattern": name, **{k: round(float(v), 6) for k, v in zip(KEYS, sig)}}
        if name in SEED_PATTERNS:
            calc = ideal_correlations(name)
            row["source"] = "理想盤で確認"
            row["max_diff"] = f"{max(abs(calc[k] - v) for k, v in zip(KEYS, sig)):.1e}"
        else:
            row["source"] = "定義値"
            row["max_diff"] = ""
        row["unit_cell"] = "登録あり" if name in CELLS_IMAGE else ""
        rows.append(row)
    with open(OUT_DIR / "signatures.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{'pattern':12}" + "".join(f"{k:>9}" for k in KEYS) + f"{'source':>10}{'max_diff':>10}  unit_cell")
    for r in rows:
        print(f"{r['pattern']:12}" + "".join(f"{r[k]:>9.4f}" for k in KEYS) + f"  {r['source']:<8}{r['max_diff']:>10}  {r['unit_cell']}")
    print(f"saved: {OUT_DIR / 'signatures.csv'}")


if __name__ == "__main__":
    main()
