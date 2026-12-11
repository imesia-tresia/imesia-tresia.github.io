# recipes(説明書の使い方の例)

[docs/recipes/](../docs/recipes/) の各レシピで使っているコードです。説明は docs 側にあり、ここにはそのまま実行できるスクリプトを置いています。

研究の本計算(作用 H2・H6・H8)は [experiments/](../experiments/README.md)、解析手法の確かめ(ユニットセル・フーリエ)は [checks/](../checks/README.md) に移しました(ver1.3.07.06)。

どのスクリプトも、どのフォルダから実行してもかまいません(自分で版のフォルダを `sys.path` に加えます)。出力は、各フォルダの `output/` にまとまります。

| スクリプト | 内容 | 説明 |
|---|---|---|
| `patterns/patterns_all.py` | 9 種類の模様 × kT 2 通りを計算し、表と比較画像を作る | [patterns.md](../docs/recipes/patterns.md) |
| `patterns/one_pattern.py` | 模様を 1 つ選び、画面で見ながら育てる | [patterns.md](../docs/recipes/patterns.md) |
| `sweep/sweep_kT.py` | kT を振って比較する | [sweep.md 例 1](../docs/recipes/sweep.md#例-1-kt-を振る) |
| `sweep/sweep_noise.py` | 確率の揺らぎ(摂動)の強さを振って比較する | [sweep.md 例 2](../docs/recipes/sweep.md#例-2-摂動を入れて比べる) |
| `sweep/plot_summary.py` | `summary.csv` を、条件ごとの平均 ± 標準偏差のグラフにする | [sweep.md](../docs/recipes/sweep.md#結果をグラフにする) |
| `design/check_design.py` | 設計した相互作用で、目的の模様が最も低いエネルギーになるかを確かめる | [design.md](../docs/recipes/design.md#4-走らせる前に確かめる) |
| `design/run_design.py` | 設計した相互作用で結晶を育てて判定する | [design.md](../docs/recipes/design.md#5-育てて判定する) |

## 実行例

版のフォルダで実行する場合:

```powershell
python recipes/patterns/one_pattern.py checker2              # 2×2 市松を画面で見る
python recipes/patterns/one_pattern.py dstripe2r --kT 3      # kT を変える
python recipes/patterns/patterns_all.py                      # patterns.md の表を再現(数分)

python recipes/sweep/sweep_kT.py                             # kT を振る(数分)
python recipes/sweep/plot_summary.py recipes/sweep/output/kT/summary.csv kT

python recipes/design/check_design.py                     # 設計を確かめる(数秒)
python recipes/design/run_design.py                       # 設計で育てる(数分)
```

## 自分の比較を作る

`sweep/sweep_kT.py` をコピーして、新しい名前で保存し、次の 3 か所を書き換えます。

1. `OUT_DIR`: 出力先のフォルダ名(ほかと混ざらない名前に)
2. 「共通の設定」と「振る条件」`CASES`
3. `make_settings()`: 条件を設定に反映する

詳しくは [sweep.md](../docs/recipes/sweep.md#書き換えのポイント) を参照してください。
