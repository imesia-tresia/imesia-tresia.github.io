"""plot_summary.py: sweep の summary.csv を、条件ごとの平均 ± 標準偏差のグラフにする。

実行例:
    python recipes/sweep/plot_summary.py recipes/sweep/output/kT/summary.csv kT
    python recipes/sweep/plot_summary.py recipes/sweep/output/noise/summary.csv noise

1 つ目の引数が summary.csv、2 つ目が横軸にする列の名前(CASES のキー)。
グラフは summary.csv と同じフォルダに summary.png として保存し、画面にも表示する。
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt


def main(csv_path, key):
    csv_path = Path(csv_path)
    with open(csv_path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for r in rows:
        groups[float(r[key])].append(r)

    xs = sorted(groups)
    crystal = [[int(r["crystal"]) for r in groups[x]] for x in xs]
    dist = [[float(r["dist"]) for r in groups[x] if r["dist"]] for x in xs]

    def err(values):
        return stdev(values) if len(values) > 1 else 0.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.5))
    ax1.errorbar(xs, [mean(c) for c in crystal], yerr=[err(c) for c in crystal],
                 marker="o", capsize=3)
    ax1.set_xlabel(key)
    ax1.set_ylabel("crystal sites")
    ax2.errorbar(xs, [mean(d) for d in dist], yerr=[err(d) for d in dist],
                 marker="o", capsize=3)
    ax2.set_xlabel(key)
    ax2.set_ylabel("dist")
    fig.tight_layout()

    out = csv_path.with_name("summary.png")
    fig.savefig(out, dpi=100)
    print(f"{key:>8}  crystal(mean ± sd)   dist(mean ± sd)")
    for x, c, d in zip(xs, crystal, dist):
        print(f"{x:>8g}  {mean(c):7.1f} ± {err(c):5.1f}   {mean(d):.3f} ± {err(d):.3f}")
    print("saved:", out)
    plt.show()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
