import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from audit import EXPS, load_display
for exp, cond, seed in [("1.3.04 H6", "Cs_k2", 2), ("1.3.03 H2", "baseline", 13), ("1.3.03 H2", "C_k1", 2)]:
    disp = load_display(EXPS[exp] / f"{cond}_seed{seed}_final.png")
    cr = np.where(np.abs(disp) == 2, np.sign(disp), 0)
    ys, xs = np.nonzero(cr); cy, cx = int(np.median(ys)), int(np.median(xs))
    print(exp, cond, seed, "(上が y の大きい側 = 画像と同じ向き)")
    sub = cr[cy-8:cy+8, cx-14:cx+14]
    for row in sub[::-1]:
        print("  " + "".join({1: "A", -1: "b", 0: "."}[v] for v in row))
