import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from audit import EXPS, load_display
SP = Path(__file__).parent
def crystal_img(exp, cond, seed, half=26):
    disp = load_display(EXPS[exp] / f"{cond}_seed{seed}_final.png")
    cr = np.where(np.abs(disp) == 2, np.sign(disp), 0)
    ys, xs = np.nonzero(cr)
    cy, cx = int(np.median(ys)), int(np.median(xs))
    sub = cr[max(0, cy-half):cy+half, max(0, cx-half):cx+half]
    img = np.ones(sub.shape + (3,))
    img[sub == 1] = (0.85, 0.1, 0.1); img[sub == -1] = (0.1, 0.2, 0.9)
    return img
def sheet(spec, seeds, out):
    fig, axes = plt.subplots(len(spec), len(seeds), figsize=(2.6*len(seeds), 2.7*len(spec)))
    for i, (exp, cond) in enumerate(spec):
        for j, s in enumerate(seeds):
            ax = axes[i, j]; ax.imshow(crystal_img(exp, cond, s), origin="lower", interpolation="nearest")
            ax.set_xticks([]); ax.set_yticks([]); ax.set_title(f"{exp.split()[1]} {cond} s{s}", fontsize=8)
    plt.tight_layout(); plt.savefig(SP / out, dpi=55); plt.close()
sheet([("1.3.03 H2", "baseline"), ("1.3.03 H2", "C_k1"), ("1.3.03 H2", "B_k4"), ("1.3.04 H6", "Cx_k2"), ("1.3.04 H6", "Cs_k2")], [1, 2, 3, 8], "sheet1.png")
sheet([("1.3.05 T", "D_absx_k2"), ("1.3.05 T", "Lx_k2"), ("1.3.05 T", "Lx_k4"), ("1.3.05 T", "Nx_k2"), ("1.3.06 H8", "L_protect_k2")], [1, 2, 3, 8], "sheet2.png")
