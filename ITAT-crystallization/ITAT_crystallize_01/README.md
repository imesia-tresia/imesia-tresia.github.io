# ITAT_crystallize_01

**English summary**

ITAT_crystallize_01 is the first stage of a research platform. It applies ITAT (Imesia–Tresia Action Theory, 象造遷造作用論) to a model of crystal growth. Two particle species, A and B, diffuse on a square lattice. They attach to a seed crystal and detach from it, and the crystal grows ordered patterns such as checkerboards and stripes. On top of this baseline model (*Tresia*), the code adds *actions*: information structures (*Imesia*) that act on diffusion, attachment and detachment probabilities without changing the interaction energies.

This package contains:
- the simulation code
- the action framework
- the pattern-analysis tools (unit-cell matching, 2D Fourier analysis, domain-size estimates)
- the raw results of the 1554 main runs, and the analysis that reproduces their summary tables byte for byte

The documentation is written in Japanese. An overview of the model and results is on the project website: https://imesia-tresia.org/en/applications/simulations/

---

## これは何か

ITAT(象造遷造作用論)を結晶成長のモデルに当てはめ、象造の情報による作用を実装して探るための研究基盤の第一段階です。

理論の説明と、このバージョンのモデル・結果の概要は、ホームページの [モデル](https://imesia-tresia.org/applications/models/) と [シミュレーション](https://imesia-tresia.org/applications/simulations/) のページにあります。

- **Tresia**(遷造)は現実の側です。正方格子の上で 2 種類の粒子 A・B が拡散し、種結晶に付いたり離れたりしながら、市松・縞・斜め縞などの模様をもつ結晶が育ちます。
- **Imesia**(象造)は、術者の内部に保持される情報構造です。作用演算子 O を適用した **O|Imesia⟩** を、Tresia の決まった場所(拡散の向き、付着の確率、脱離の確率など)に作用させます。
- 実験系の約束として、相互作用のエネルギーは直接変えません。作用は確率や向きに働きます。

ここまでの研究は、ver1.0〜ver1.3 の開発版で進めました。この 01 は、ver1.3 の最後の版(ver1.3.07.08)のコードに、1554 回の計算結果と各版の主な結果を加えてまとめたものです。経緯は [docs/history/overview.md](docs/history/overview.md) にあります。

## できること

| 区分 | 内容 |
|---|---|
| 結晶成長の計算 | 拡散 → 吸着 → 付着 → 溶解 を 1 ステップとして繰り返す。付着・脱離の確率はエネルギーから Metropolis 則で決める |
| 相互作用 | 擬似拡張ヒュッケル則によるペアエネルギーのプリセット 8 種(checker、vstripe、hstripe、vstripe2、hstripe2、checker2、dstripe2、dstripe2r)と多体項(4 体項など) |
| 再現性 | 実行のたびに設定・乱数シード・環境・結果をテキストに記録し、同じ結果を出し直せる |
| 出力 | 画面表示、PNG / GIF / MP4 / TIF、TIF のビューア |
| O\|Imesia⟩ の作用 | 作用点 5 か所(拡散の向き、吸着、付着の確率、脱離の確率、脱離した粒子の行き先)。作用がなければ基準とまったく同じ計算になることをテストで確かめている |
| 作用の実装 | H2(拡散の向き)、H6(付着の確率)、H8(脱離の確率)。参照する情報は、関係表 R(隣との関係)と絶対座標 T(盤の上の位置) |
| 並列実行 | 条件 × seed をまとめて回し、`summary.csv` に記録する |
| 解析 | 6 指標による模様の判定、ユニットセル照合、2 次元フーリエ解析、Γ_raw(r)(完全な構造との一致の、距離による変化)、ξ_50(位相のずれた領域の大きさの目安。条件つき) |
| 検証 | テスト 175 件。解析手法は、答えの分かっている人工の盤で限界を確かめた(`checks/`) |

## 計算結果(1554 回)

基準の設定 T1(checker2 + 4 体項 K = −3、kT = 3)の上で、作用の条件 × seed を計 1554 回計算しました。この 1554 回が本解析の対象です。

| 版 | 作用 | 回数 | データ |
|---|---|---|---|
| ver1.3.03 | H2(拡散の向き): 関係表 R(C)と対照(B) | 270 | `data/runs_1554/h2_t1/` |
| ver1.3.04 | H6(付着の確率): 関係表 R(Cs・Cx)と対照(Bs) | 390 | `data/runs_1554/h6_t1/` |
| ver1.3.05 | H6 + 絶対座標 T(D_abs、L、N) | 540 | `data/runs_1554/h6_field_t1/` |
| ver1.3.06 | H8(脱離の確率) | 354 | `data/runs_1554/h8_t1/` |

**追加の参考実験**(1554 回には含めない): ver1.3.03 の H2 A(一様な向きの偏り)110 回。`data/runs_1554/h2_drift/` と `h2_drift_weak/` にあります。

詳しくは [data/README.md](data/README.md) を見てください。

### 主な結果

- **作用なし**: \ と / の両方の向きの斜め縞ができ、位相のずれた領域もある。
- **関係型の作用**(H2 C、H6 Cs・Cx): / がほぼ消え、\ が中心になる。位相のずれた \ の領域は残ることが多い。位相までそろった回の割合は、多くの条件で 3〜37% だった。ただし H6 Cs κ = 2 では 70% だった。
- **絶対座標型の作用**(T の D_abs): 97〜100% の回で、結晶全体が 1 つの \ の領域になった。
- **H8**: 結晶の形が大きく変わる(樹枝状)。その中では \ / の秩序がほぼ消える。
- 模様の選択(向き・位相)と、領域の大きさ・結晶の形は、別々に変わった。

**現時点の解釈(仮説)**: 作用が参照する情報の形(粒子どうしの関係か、盤の上の位置か)が、選ばれる秩序の階層(向きだけか、位相までか)に影響している可能性があります。ただし二分法ではありません。また、比べた作用どうしは強さなども違うので、交絡が残っています。

図と表は [results/ver1.3.07.08/](results/ver1.3.07.08/README.md)、分析の方法は [studies/runs_1554/README.md](studies/runs_1554/README.md) にあります。

## フォルダ構成

| 置き場所 | 何のためか |
|---|---|
| `run.py` | 1 回だけ計算して、画面や動画で様子を見る(条件はこのファイルに書く) |
| `view.py` | 保存した TIF のビューア |
| `simulation/` | 計算本体、作用、解析の関数。ほかのスクリプトはすべてここを使う |
| `experiments/` | 研究の本計算。作用の条件 × seed を並列で回す([説明](experiments/README.md)) |
| `checks/` | 解析手法を、答えの分かっている人工の盤で確かめる。成長は計算しない([説明](checks/README.md)) |
| `studies/runs_1554/` | 1554 回の結果を読んで分析する。計算はしない([説明](studies/runs_1554/README.md)) |
| `recipes/` | 使い方の例(模様を育てる、条件を振る、相互作用を設計する)([説明](recipes/README.md)) |
| `tests/` | コードが約束どおりに動くかの確認(合否だけ)([説明](tests/README.md)) |
| `tools/audit/` | 画像から盤面を読み戻す関数と、過去の結果の見直しに使ったスクリプト([説明](tools/audit/README.md)) |
| `data/` | 計算結果の原データ。**読むだけで、スクリプトは書き込まない**([説明](data/README.md)) |
| `results/` | 開発の各版で出した主な結果の写し([説明](results/README.md)) |
| `docs/` | 説明書と、開発の経緯(`docs/history/`) |

## 必要な環境

- Python 3.10 以上
- numpy、matplotlib、pillow
- MP4 で保存する場合だけ `imageio[ffmpeg]`

動作を確かめたバージョンは [requirements.txt](requirements.txt) にあります。

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux では、2 行目を `source .venv/bin/activate` に置き換えます。

## 使い方

**1 回だけ計算する**

```powershell
python run.py
```

条件はすべて [run.py](run.py) の中で決めます。ファイルは 4 つの欄(初期状態、相互作用、物理、描画と保存)に分かれています。編集して保存し、もう一度実行してください。

- 出力は `output/` にできます。
- `run_conditions.txt` に、使った乱数シードと設定が記録されます。`rng_seed` にその値を入れて同じ設定で実行すると、まったく同じ結果になります。
- 保存した TIF は `python view.py output/run_raw.tif` で、好きなステップに移動して見られます。

**テスト**

```powershell
python -m unittest discover tests
```

**1554 回の分析を再現する**(計算結果は `data/` にあるので、結晶成長の計算はしません)

```powershell
python studies/runs_1554/analyse_runs.py    # 1 回ごとの表(12 並列で約 40 秒)
python studies/runs_1554/plot_runs.py       # 条件ごとの表と図
```

出力の `runs.csv`・`checks.csv`・`cond_means.csv` は、ver1.3.07.08 で出した表と 1 バイトも違わないことを確かめてあります。

**1554 回の計算そのものをやり直す**ときは、`experiments/candidates/` のスクリプトを使います。結果は `experiments/candidates/output/` にでき、`data/` は上書きしません。

## 座標の約束

入力・表示・保存画像はすべて数学の座標です。x が横(右が +)、y が縦(上が +)で、原点は左下です。角度は右向きから反時計回りに測り、+45° が `/`、−45° が `\` です。

## 説明書

| 説明書 | 内容 |
|---|---|
| [docs/usage.md](docs/usage.md) | `run.py` の設定項目と、実験条件の変え方 |
| [docs/analysis.md](docs/analysis.md) | 出力の読み方、模様判定の指標と注意点 |
| [docs/model.md](docs/model.md) | 計算の原理(エネルギー、動力学、多体項、摂動) |
| [docs/development.md](docs/development.md) | コードの構造と、改修・機能追加の方法 |
| [docs/reference.md](docs/reference.md) | 設定項目・プリセット・指標の索引 |
| [docs/recipes/](docs/recipes/) | 目的別の手順: [模様を育てる](docs/recipes/patterns.md)、[条件を振って比べる](docs/recipes/sweep.md)、[新しい模様を設計する](docs/recipes/design.md) |
| [docs/history/](docs/history/overview.md) | 開発の経緯と、各版の記録(LOG_ver1.2.md、LOG_ver1.3.md) |

## ライセンス

ソースコードは MIT License、データ・図・文書は CC BY 4.0 です。詳しくは、親フォルダ `ITAT-crystallization` の [README](../README.md#ライセンス) を見てください。
