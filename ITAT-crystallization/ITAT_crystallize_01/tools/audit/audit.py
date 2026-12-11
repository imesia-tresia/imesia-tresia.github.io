"""過去の実験の最終画像から結晶を読み戻し、summary.csv と照合し、形の指標を計算する(見直し用)。"""
import csv
import statistics as st
import sys
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]          # ITAT_crystallize_01
DATA = ROOT / "data" / "runs_1554"                  # 計算結果(読むだけ)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))                   # order.py は ver1.3.06 と同じ内容
from simulation.analysis.order import classify, domain_fractions  # noqa: E402

EXPS = {
    "1.3.03 H2": DATA / "h2_t1",
    "1.3.04 H6": DATA / "h6_t1",
    "1.3.05 T": DATA / "h6_field_t1",
    "1.3.06 H8": DATA / "h8_t1",
}
cmap = matplotlib.colormaps["bwr"]
PALETTE = {code: (np.array(cmap((code + 2) / 4)[:3]) * 255).astype(int) for code in (-2, -1, 0, 1, 2)}


def load_display(path, size=100):
    img = np.asarray(Image.open(path).convert("RGB")).astype(int)
    scale = img.shape[0] // size
    px = img[scale // 2::scale, scale // 2::scale][:size, :size]
    codes = np.array(list(PALETTE))
    cols = np.stack([PALETTE[c] for c in codes])
    d = np.abs(px[..., None, :] - cols[None, None]).sum(-1)
    disp = codes[d.argmin(-1)]
    if d.min(-1).max() > 6:
        raise ValueError(f"色が合わない: {path}")
    return np.flipud(disp)


def runs(mask, axis):
    m = mask if axis == 1 else mask.T
    out = []
    for row in m:
        L = 0
        for v in list(row) + [False]:
            if v:
                L += 1
            elif L:
                out.append(L)
                L = 0
    return out


def morphology(cr):
    mask = cr != 0
    n = int(mask.sum())
    pad = np.pad(mask, 1)
    n4 = pad[:-2, 1:-1].astype(int) + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]
    hr, vr = runs(mask, 1), runs(mask, 0)
    ys, xs = np.nonzero(mask)
    bbox = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1) if n else 1
    f_loose, w_loose = domain_fractions(cr, min_fill=0.5)
    return {
        "full4": float((n4[mask] == 4).mean()) if n else float("nan"),     # 4 方向とも結晶の割合
        "nb_mean": float(n4[mask].mean()) if n else float("nan"),          # 結晶の隣の数の平均(0〜4)
        "hrun": st.mean(hr) if hr else 0, "vrun": st.mean(vr) if vr else 0,
        "bbox_fill": n / bbox,
        "w_loose": w_loose,
    }


def main():
    out_rows = []
    for exp, d in EXPS.items():
        with open(d / "summary.csv", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        bad = 0
        for r in rows:
            name = f"{r['condition']}_seed{r['seed']}"
            disp = load_display(d / f"{name}_final.png")
            cr = np.where(np.abs(disp) == 2, np.sign(disp), 0)
            o = classify(cr)
            Dr = round(o["dd"] - o["du"], 3)
            ok = int((cr != 0).sum()) == int(r["crystal"]) and abs(Dr - float(r["D"])) < 1e-6
            bad += not ok
            out_rows.append({"exp": exp, "condition": r["condition"], "seed": int(r["seed"]),
                             "crystal": int(r["crystal"]), "D": float(r["D"]), "match": ok, **morphology(cr)})
        print(f"{exp}: {len(rows)} 回、画像と summary の不一致 {bad}")
    with open(Path(__file__).with_name("audit_rows.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    print(f"{'exp':10}{'condition':16}{'n':>4}{'crystal':>8}{'full4':>7}{'nb':>6}{'hrun':>6}{'vrun':>6}{'bbox':>6}{'w_lo':>6}")
    for exp in EXPS:
        for cond in dict.fromkeys(r["condition"] for r in out_rows if r["exp"] == exp):
            g = [r for r in out_rows if r["exp"] == exp and r["condition"] == cond]
            m = lambda k: st.mean(r[k] for r in g)  # noqa: E731
            print(f"{exp:10}{cond:16}{len(g):>4}{m('crystal'):>8.0f}{m('full4'):>7.2f}{m('nb_mean'):>6.2f}"
                  f"{m('hrun'):>6.2f}{m('vrun'):>6.2f}{m('bbox_fill'):>6.2f}{m('w_loose'):>6.1f}")


if __name__ == "__main__":
    main()
