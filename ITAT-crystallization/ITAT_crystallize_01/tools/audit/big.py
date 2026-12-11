import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from montage import crystal_img
SP = Path(__file__).parent
spec = [("1.3.03 H2", "baseline", 8, "base s8 D=+1.74"), ("1.3.03 H2", "baseline", 13, "base s13 D=-1.53"),
        ("1.3.03 H2", "C_k1", 2, "H2 C k1 s2"), ("1.3.04 H6", "Cx_k2", 2, "H6 Cx k2 s2"),
        ("1.3.04 H6", "Cs_k2", 2, "H6 Cs k2 s2"), ("1.3.05 T", "D_absx_k2", 2, "T D_abs x k2 s2")]
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
for ax, (e, c, s, t) in zip(axes.flat, spec):
    ax.imshow(crystal_img(e, c, s, half=16), origin="lower", interpolation="nearest")
    ax.set_title(t); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig(SP / "big1.png", dpi=60)
