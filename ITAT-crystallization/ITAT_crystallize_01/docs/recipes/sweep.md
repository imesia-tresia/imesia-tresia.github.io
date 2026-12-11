# レシピ: 条件を振って比較する

kT や摂動などの条件を何通りも変えて計算し、結果を 1 つの表(CSV)にまとめる手順です。乱数シードも何通りか振ると、偶然の違いと条件による違いを見分けられます。

1 回の計算の設定方法は [usage.md](../usage.md)、判定の読み方は [analysis.md](../analysis.md#模様の判定) にあります。

---

## スクリプト

このスクリプトは [recipes/sweep/sweep_kT.py](../../recipes/sweep/sweep_kT.py) にあります。どのフォルダからでも、次のように実行できます。

```powershell
python recipes/sweep/sweep_kT.py
```

書き換えるのは「共通の設定」「振る条件」と `make_settings()` だけです。自分の比較を作るときは、このファイルをコピーして別の名前で保存してください([recipes/README.md](../../recipes/README.md))。

```python
"""sweep_kT.py: 条件を振って計算し、結果を表(CSV)にまとめる。

sweep.md の例 1: kT を振る。
実行: python recipes/sweep/sweep_kT.py(どのフォルダからでもよい)
出力: recipes/sweep/output/kT/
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

OUT_DIR = Path(__file__).resolve().parent / "output" / "kT"
PROCESSES = 4                       # 同時に走らせる計算の数(CPU のコア数より少なめに)

# ---- 共通の設定 -------------------------------------------------------------
BASE_INIT = InitConfig(size=100, mole_a=500, mole_b=500,
                       seed_size=4, seed_x=48, seed_y=48, seed_pattern="random")
BASE_PHYSICS = PhysicsConfig(interactions=huckel_interactions(huckel_preset("vstripe")),
                             kinetics=KineticsParams(kT=4.0))
BASE_OUTPUT = OutputConfig(steps=10000, show=False, save_png=True, progress_every=0,
                           output_dir=OUT_DIR)

# ---- 振る条件(1 行 = 1 回の計算) ------------------------------------------
CASES = [{"kT": kT, "seed": seed}
         for kT in (2.0, 3.0, 4.0, 5.0, 6.0)
         for seed in (1, 2, 3)]


def make_settings(case):
    """1 つの条件から (INIT, PHYSICS, OUTPUT) を作る。"""
    init = replace(BASE_INIT, rng_seed=case["seed"])
    physics = replace(BASE_PHYSICS, kinetics=replace(BASE_PHYSICS.kinetics, kT=case["kT"]))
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
```

### 出力

`recipes/sweep/output/kT/` に次のファイルができます。

| ファイル | 中身 |
|---|---|
| `summary.csv` | 1 行 = 1 回の計算。条件、結晶の数、判定(`pattern`, `dist`)、局所判定、窓の数、計算時間 |
| `kT4_seed1_initial.png` など | 各計算の初期・最終の画像 |
| `kT4_seed1_conditions.txt` など | 各計算の実行条件(乱数シードを含む) |

ファイル名は `CASES` の中身から自動で付きます(`kT4_seed1` など)。CSV は Excel でもそのまま開けます(文字コードは BOM 付き UTF-8)。

### 書き換えのポイント

- **`OUT_DIR`** は出力先です。コピーして別の比較を作るときは、ほかと混ざらない名前にします。
- **共通の設定**は、[patterns.md](patterns.md#共通の設定) と同じ形です。`run.py` から写してもかまいません。
- **振る条件** `CASES` は、辞書のリストです。キーは自由に決められ、`make_settings()` の中で使います。
- **`make_settings()`** で、条件を設定に反映します。`dataclasses.replace` を使うと、共通の設定の一部だけを変えたコピーが作れます。入れ子になっている設定(`kinetics` の中の `kT` など)は、`replace` を 2 重にします。
- **`PROCESSES`** は同時に走らせる計算の数です。1 回の計算は 10000 ステップで 15〜40 秒ほどかかり(縦縞の場合、4 並列のとき)、`CASES` の数 ÷ `PROCESSES` 回分の時間がかかります。

注意:
- Windows で並列計算をするため、`if __name__ == "__main__":` の行と、`one_run`, `make_settings` を関数として一番外側に置く形は崩さないでください。
- 設定のオブジェクト(摂動など)は、`CASES` に直接入れずに、`make_settings()` の中で作ります。`CASES` には数値や文字列だけを入れます。
- 各計算は表示なし(`show=False`)で走らせます。

---

## 例 1: kT を振る

上のスクリプトそのままの例です。縦縞のプリセットで、kT を 2〜6 の 5 通り、乱数シードを 3 つ、計 15 回計算しました。

| kT | 結晶の数(平均 ± 標準偏差) | dist(平均 ± 標準偏差) | 局所判定の窓 | 判定 |
|---|---|---|---|---|
| 2 | 990 ± 9 | 0.057 ± 0.006 | 0〜1 | vstripe |
| 3 | 911 ± 6 | 0.054 ± 0.005 | 13〜15 | vstripe |
| 4 | 724 ± 8 | 0.070 ± 0.016 | 16〜28 | vstripe |
| 5 | 517 ± 15 | 0.089 ± 0.020 | 15〜18 | vstripe |
| 6 | 166 ± 19 | 0.345 ± 0.117 | 0〜1 | vstripe |

全部で 1016 個(種結晶 16 個を含む)の粒子のうち、10000 ステップ後に結晶になった数です。

![kT と結晶の数・dist](img/sweep_kT.png)

読み取れる傾向:
- **結晶の量**は、kT が上がるほど減ります。
- **dist** は kT=2〜3 で最も小さく、kT=5 まではゆっくり増え、kT=6 で急に大きくなります。
- **局所判定の窓**は、kT=2 ではほぼ 0 です(枝が細く、窓が埋まらない)。kT=3〜5 で多くなります。
- **縦縞をきれいに大きく育てるには、kT=3〜4 が扱いやすい範囲**です。

現段階の考察:
- kT が上がると結晶が減るのは、付着と脱離のつり合いで、溶液に残る粒子が増えるため(温度とともに溶解度が上がることに相当)と考えられます。kT=6 では、結晶がほとんど育たない限界に近いようです。
- kT=6 の dist が大きいのは、模様が崩れたためというより、結晶が小さく(150〜180 個)、種結晶や表面の影響が大きいためと考えられます。[analysis.md](../analysis.md#結晶が小さい) の注意に当たります。
- kT=2 では dist は小さい(枝の中の並びは整っている)一方、形は樹枝状です。並びの整い方と形の詰まり方は、別の量として見る必要があります。
- 10000 ステップの時点で結晶の量が落ち着いているかは、確かめていません。特に kT の高い条件では、まだ変化している可能性があります。時間変化は `save_tif=True` の JSON で確かめられます([analysis.md](../analysis.md#時間変化を見る))。

---

## 例 2: 摂動を入れて比べる

確率の揺らぎ(`ProbabilityNoise`)の強さ σ を 0、0.5、1.0 と振ります(kT=4、縦縞、乱数シード 3 つ)。[recipes/sweep/sweep_noise.py](../../recipes/sweep/sweep_noise.py) にあります。`sweep_kT.py` との違いは、出力先 `OUT_DIR` と、「振る条件」と `make_settings()` だけです。

```python
OUT_DIR = Path(__file__).resolve().parent / "output" / "noise"
```

```python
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
```

| σ | 結晶の数(シード 1, 2, 3) | dist(シード 1, 2, 3) | 判定 |
|---|---|---|---|
| 0(摂動なし) | 715, 729, 727 | 0.059, 0.088, 0.063 | vstripe |
| 0.5 | 686, 700, 698 | 0.071, 0.067, 0.068 | vstripe |
| 1.0 | 594, 585, 640 | 0.065, 0.091, 0.086 | vstripe |

読み取れる傾向:
- **揺らぎを強くするほど、結晶の量が減ります**(σ=1.0 で約 15% 減)。
- **dist の違いは、シードによるばらつき(0.06〜0.09)の範囲内**で、この範囲の揺らぎでは模様の整い方ははっきり変わりません。

現段階の考察:
- `ProbabilityNoise` は、切り詰める前の確率の平均を変えないように作られています。それでも結晶が減るのは、0〜1 への切り詰めのためと考えられます。付着の確率はエネルギーの低い場所では 1 に張り付いているので、揺らぎで 1 を超えた分は切り捨てられ、下がった分だけが効いて、実質的な付着の確率が下がります。脱離の確率は小さく、切り詰めにかかりにくいので、平均がほぼ保たれます。
- つまり、この摂動は「詳細つり合いを破る」と同時に、「付着だけを実質的に弱める」効果も持っています。結果を解釈するときは、この 2 つを分けて考える必要があります。

---

## 結果をグラフにする

[recipes/sweep/plot_summary.py](../../recipes/sweep/plot_summary.py) で、`summary.csv` を条件ごとにまとめ、結晶の数と dist の平均 ± 標準偏差を描きます(上の kT の図はこのスクリプトで描きました)。

```powershell
python recipes/sweep/plot_summary.py recipes/sweep/output/kT/summary.csv kT
python recipes/sweep/plot_summary.py recipes/sweep/output/noise/summary.csv noise
```

1 つ目の引数が `summary.csv`、2 つ目が横軸にする列の名前(`CASES` のキー)です。グラフは `summary.csv` と同じフォルダに `summary.png` として保存され、画面にも表示されます。平均と標準偏差の表もコンソールに出ます。

標準偏差は、同じ条件の計算が 2 つ以上あるときだけ描かれます(乱数シードを 2 つ以上振ってください)。

---

## 比べるときの目安

- **乱数シードは 3 つ以上**振ると、条件による違いとシードによるばらつきを見分けやすくなります。上の例では、同じ条件でも dist が 0.03 ほどばらつきました。
- **一度に振る条件は 1 つか 2 つ**にします。全部の組み合わせは、条件の数の掛け算で増えます。
- **画像も見ます。** `summary.csv` の数値だけでは、形(詰まっているか、樹枝状か)や、ドメインの混ざり方は分かりません。
- **再計算**は、各計算の `_conditions.txt` に書かれた乱数シードと設定で、1 回分だけ `run.py` で再現できます。
