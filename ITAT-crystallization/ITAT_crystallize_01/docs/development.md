# 開発者向け資料

コードの構造と、改修・機能追加の方法です。各機能の使い方は [usage.md](usage.md)、計算の原理は [model.md](model.md) にあります。

- [ディレクトリ構成](#ディレクトリ構成)
- [依存関係](#依存関係)
- [処理の流れ](#処理の流れ)
- [内部の座標](#内部の座標)
- [機能別の変更箇所](#機能別の変更箇所)
- [変更時の注意点](#変更時の注意点)
- [検証の方法](#検証の方法)

---

## ディレクトリ構成

```
ITAT_crystallize_01/
├── run.py                  設定を書いて 1 回だけ実行する入口
├── view.py                 保存した TIF のビューア(単体で動く)
├── requirements.txt
├── docs/
├── tests/                  正しく動くかの確認(検証の方法を参照、tests/README.md)
├── experiments/            研究の本計算(作用の条件 × seed、並列。experiments/README.md)
├── checks/                 解析手法を人工の盤で確かめる(checks/README.md)
├── recipes/                説明書の使い方の例(docs/recipes/ と対応。recipes/README.md)
├── studies/                既存の計算結果の分析(runs_1554/)
├── tools/audit/            過去の結果の見直しのスクリプト
├── data/                   計算結果(1554 回など、読むだけ)
├── results/                各版の主な結果の写し
└── simulation/
    ├── config.py           定数、シェルのベクトル、表のプリセット、設定クラス
    ├── main.py             設定から状態と Simulation を組み立てる(initialize)
    ├── runner.py           計算の実行、表示、保存、記録の取りまとめ(run)
    ├── conditions.py       実行条件ファイルの作成
    ├── perturbations.py    摂動(Event, Perturbation と実装 2 種)
    ├── core/
    │   ├── state.py        状態の配列、種結晶と自由粒子の配置
    │   └── engine.py       Simulation(プロセスの登録、1 ステップの実行、局所エネルギー)
    ├── processes/
    │   ├── diffusion.py    拡散
    │   ├── growth.py       吸着と成長
    │   └── dissolution.py  溶解(metropolis / legacy)
    ├── interactions/
    │   ├── energy.py       相互作用表のコンパイル、ペアの局所エネルギー、legacy の確率関数
    │   ├── huckel.py       擬似拡張ヒュッケル則とプリセット
    │   ├── cluster.py      多体項
    │   ├── kinetics.py     metropolis の付着・脱離確率
    │   └── contact.py      上下左右の結晶の数、露出面の数
    ├── actions.py          O|Imesia⟩ の作用点(Action)
    ├── batch.py            条件 × seed の並列実行
    ├── candidates/         作用の候補(H2: direction.py、H6: attach.py、H8: detach.py、絶対座標型: field.py、関係表: relation.py)
    ├── analysis/
    │   ├── order.py        模様の判定(全体、局所)
    │   ├── unitcell.py     ユニットセル照合
    │   ├── fourier.py      2 次元フーリエ解析
    │   ├── fourier_features.py  フーリエ空間の特徴
    │   ├── fourier_disorder.py  比べる相手の盤との比較(Γ(r)、b_far、配分表)
    │   ├── fourier_breadth.py   積分幅 β、Γ(r) の回復の距離、向きごとの幅(検証中)
    │   └── fourier_xi.py        ξ_50 の終端の選び方と原因の区分(検証中)
    └── visualization/
        ├── render.py       状態 → 画像配列の変換(上下反転を含む)
        ├── animation.py    画面表示
        └── output.py       フレームの記録と PNG / GIF / MP4 / TIF の保存
```

- `simulation/` には `__init__.py` がなく、名前空間パッケージとして読み込まれます。`run.py` が自分のフォルダを `sys.path` に加えるので、どこから実行しても `simulation` が見つかります。ほかのスクリプトから使うときも、版のフォルダを `sys.path` に入れてください。
- バージョンはフォルダごとに分けています(`codes/ver1.1.04/`, `codes/ver1.3.07.06/` …)。大きな変更をするときは、フォルダをコピーして新しいバージョンにします。

---

## 依存関係

矢印は「import している」を表します。

```
run.py ──→ config, main, runner, huckel, cluster, perturbations

main ──→ config, core.state, core.engine, energy, cluster, growth(adsorb)
runner ──→ analysis.order, conditions, visualization.output
           └─(show=True のときだけ)→ visualization.animation

core.engine ──→ energy, cluster, diffusion, growth, dissolution
processes.growth      ──→ config, contact, energy, kinetics, perturbations(Event)
processes.dissolution ──→ config, contact, energy, kinetics, perturbations(Event)
processes.diffusion   ──→ config

interactions.huckel ──→ config(SHELL_VECTORS)
interactions.energy, contact, kinetics ──→ config(定数)
interactions.cluster   (依存なし)
analysis.order         (依存なし)
conditions ──→ energy, cluster(表示用の関数)

visualization.output ──→ analysis.order, visualization.render
visualization.animation ──→ visualization.render
view.py ──→ visualization.render(VMIN, VMAX のみ)
```

- 物理の処理(core, processes, interactions)は、描画(visualization)に依存しません。
- `config.py` はどこにも依存せず、多くのモジュールから定数を読まれます。

---

## 処理の流れ

```
run.py
 │  INIT, PHYSICS, OUTPUT を作る
 ▼
main.initialize(INIT, PHYSICS)
 │  乱数シードを決める(None なら生成)→ rng
 │  state = initialize_state()      種結晶 → 自由粒子の配置
 │  sim = Simulation(state, physics, rng)
 │      ├ _validate()               プロセス名・依存・モデル名の確認
 │      ├ energy_table  = compile_interactions(interactions)
 │      └ cluster_table = compile_clusters(clusters)
 │  sim.init, sim.rng_seed を記録用に保存
 │  adsorb(sim)                     初期状態で結晶に接している粒子を ADSORBED に
 │  state.check_consistency()
 ▼
runner.run(sim, OUTPUT)
 │  (add_timestamp なら name を変更)
 │  write_conditions()              条件ファイル(結果なし)
 │  FrameRecorder.record_initial()
 │  show=True:  animation.run_live() が 1 フレームごとに sim.step()
 │  show=False: sim.run(steps, callback)
 │      毎ステップ: Simulation.step() → PROCESS_REGISTRY[name](sim) を順に
 │                  callback: maybe_record(), 途中経過の表示
 │  classify(), domain_fractions()  終了時の判定
 │  FrameRecorder.record_final(), save()
 │  write_conditions(result)        条件ファイル(結果あり)で上書き
 ▼
終了
```

付着・脱離 1 回の流れ(`growth.crystallize`, `dissolution._try_detach`):

```
energy, contact = sim.local_energy(r, c, particle)   ペア + 多体項
p = attach_probability(...) / detach_probability(...)   (legacy なら別の関数)
p = sim.perturb(p, Event(...))                        摂動を順に適用し、0〜1 に切り詰め
if sim.rng.random() < p: 配列を更新
```

---

## 内部の座標

利用者向けの約束(x 右、y 上、角度は反時計回り)は [usage.md](usage.md#座標系) にあります。ここではコードの中の扱いを説明します。

### 配列は arr[r, c] = arr[y, x]

状態の配列は、行 `r` = y、列 `c` = x の順に持ちます。行 0 は y = 0(下端)です。

コードの中では、配列の添字に `r, c`(と、ずれ量に `dr, dc`)、数学の座標に `x, y`(と `dx, dy`)を使い分けています。

### 変換している場所

数学の (dx, dy) と配列の (dr, dc) = (dy, dx) の変換は、入口だけで行います。

| 場所 | 変換 |
|---|---|
| `energy.compile_interactions` | 表の `vector` (dx, dy) → (dr, dc) |
| `cluster.compile_clusters` | `ClusterTerm.sites()` の (dx, dy) → (dr, dc)。`shape` は (横, 縦) |
| `order.bond_correlations` | 指標のベクトル (dx, dy) → `_corr(crystal, dr=dy, dc=dx)` |
| `state.place_seed` | 種の中の位置 (i, j) = (x, y) → `crystal[seed_y + j, seed_x + i]`。`SEED_PATTERNS` の引数も (i, j) = (x, y) |
| `state.free_positions` | `region` の ((x0, x1), (y0, y1)) → `limit[y0:y1, x0:x1]` |
| `growth`, `dissolution` | `Event(x=c, y=r)`。摂動には数学の座標で渡す |
| `render.to_raw`, `to_rgb` | `np.flipud` で上下反転(画像は 1 行目が上) |
| `animation` | `imshow(origin="lower")`(画面は反転せずに下を行 0 に) |

この表にない場所(`energy.local_energy`, `cluster.cluster_energy`, `contact`, `diffusion`, `order._corr`)は、配列の (r, c) だけで計算します。

`DIRECTIONS`(上下左右)は (dr, dc) で書かれていますが、上下左右で対称なので、向きの約束には影響しません。

### 角度

`huckel.overlap_T` は、数学の (dx, dy) と `angle_deg` から $\cos\theta$ を計算します。表を作る段階では数学の座標のままで、配列への変換は `compile_interactions` で行います。

---

## 機能別の変更箇所

### プロセスを追加する

1. `f(sim)` の形の関数を書きます(`processes/` に新しいファイルを作る)。状態は `sim.state` の配列を直接書き換えます。
2. `core/engine.py` の `PROCESS_REGISTRY` に名前を登録します。
3. ほかのプロセスが前提なら、`REQUIRES` に追加します。

`particle_state` の整合性(結晶のマスは CRYSTAL、自由粒子は FREE か ADSORBED、空きは FREE)を保ってください。`state.check_consistency()` で確かめられます。

### ヒュッケル則のプリセットを追加する

`interactions/huckel.py` の `HUCKEL_PRESETS` に `HuckelParams` を追加します。角度は数学の約束(`angle_deg`)で書きます。追加したら、reference.md のプリセット一覧と、usage.md の選択肢も更新します。

### 種の模様を追加する

`core/state.py` の `SEED_PATTERNS` に、`lambda i, j: ...`(i = x、j = y、True のとき A)を追加します。

### 判定の模様を追加する

`analysis/order.py` の `SIGNATURES` に、`KEYS` の順(h1, v1, h2, v2, du, dd)の理想値を追加します。理想値は、無限に広い理想的な模様の相関です。[検証の方法](#検証の方法) のスクリプトで計算できます。

指標(ベクトル)そのものを追加するときは、`KEYS` と `VECTORS` に加え、**すべての** `SIGNATURES` に値を足す必要があります。`format_order` は `KEYS` から自動で作られます。

### シェルを追加する

1. `config.py` の `SHELL_VECTORS` に、数学の (dx, dy) でベクトルを追加します。逆向きのベクトルも入れます。
2. `select_interactions` で使えるようにするなら、`INTERACTION_PRESETS` にも表を追加します。

ヒュッケル則は `SHELL_VECTORS` を読むので、`sigma` と `pi` にシェル名を書けばそのまま使えます。付着の条件(上下左右に結晶があること)は、シェルを追加しても変わりません。

### 摂動を追加する

`perturbations.py` の `Perturbation` を継承して、`__call__(self, p, event, sim)` を書き、新しい確率を返します。

```python
from simulation.perturbations import Perturbation

class EdgeBoost(Perturbation):
    """格子の左半分だけ付着しやすくする例。"""
    targets = ("attach",)

    def __init__(self, factor=2.0):
        self.factor = factor

    def __call__(self, p, event, sim):
        if not self.applies_to(event):
            return p
        return p * self.factor if event.x < sim.state.size // 2 else p
```

- `event` の中身は `kind`("attach" / "detach")、`species`、`x`, `y`(数学の座標)、`energy`、`same`, `diff`(上下左右の同種・異種の結晶の数)、`step` です。
- 乱数が必要なら `sim.rng` を使います。`np.random` を直接使うと、乱数シードで再現できなくなります。
- 返した値は、すべての摂動のあとで 0〜1 に切り詰められます。
- 実行条件ファイルには、`vars(self)` の中身がそのまま書かれます。パラメータは属性として持ってください。

### 多体項の形を変える

形(どのマスの組か)だけなら、`ClusterTerm(offsets=...)` で指定でき、コードの変更は要りません。

積 $\prod s_i$ 以外のエネルギー(たとえば特定の配置だけに掛かる項)にしたいときは、`cluster.py` の `compile_clusters` と `cluster_energy` を変えます。その場合も、局所エネルギーが全エネルギーの差と一致するようにしてください([検証の方法](#検証の方法))。

### 確率のモデルを追加する

1. `core/engine.py` の `KINETIC_MODELS` に名前を追加します。
2. 付着: `processes/growth.py` の `attach_base_probability` に分岐を追加します。
3. 脱離: `processes/dissolution.py` の `dissolve` に分岐を追加します。候補の選び方(全表面か、重み付きで選ぶか)もここで決まります。
4. 必要なパラメータは `KineticsParams`(または新しい設定クラス)に追加します。

### 出力形式を追加する

1. `config.py` の `OutputConfig` に `save_xxx` を追加します。
2. 途中のフレームが必要なら、`visualization/output.py` の `wants_frames` に含めます。
3. `FrameRecorder.save` から呼ぶ保存関数を書きます。画像にするときは `render.to_rgb` / `to_raw` を使います(上下反転済み)。

### 設定項目を追加する

設定クラス(`config.py`)に項目を足すだけで、実行条件ファイルにも自動で書き出されます(`dataclasses.fields` で全項目を出力しているため)。`run.py` と usage.md、reference.md も更新してください。

---

## 変更時の注意点

- **座標の変換は入口だけで行います。** 計算の内側で (dx, dy) と (dr, dc) を混ぜないでください。新しく (dx, dy) を受け取る機能を作るときは、[変換している場所](#変換している場所) と同じように、入口で変換します。
- **付着と脱離は同じ局所エネルギーを使います。** `Simulation.local_energy` 以外の方法でエネルギーを計算すると、metropolis の確率の比が崩れます。
- **局所エネルギーは全エネルギーの差と一致させます。** 多体項のような新しい項を足すときは、そのマスを含むすべての配置の寄与を足します。
- **乱数は `sim.rng` だけを使います。** 乱数を作っているのは `main.initialize` だけです。
- **更新は逐次です。** プロセスの中で配列を書き換えると、同じステップの後の粒子に影響します。候補の一覧は処理の最初に作っているので、途中で状態が変わった粒子は、処理の前に確認し直してください(`growth` と `dissolution` は確認し直しています)。
- **`Simulation` を直接作ると、記録が欠けます。** `sim.init` と `sim.rng_seed` は `initialize` が入れるので、`Simulation(...)` を直接作ると、実行条件ファイルの初期状態と乱数シードが記録されません。
- **速度。** 局所エネルギーは Python のループで計算しているので、シェルや多体項を増やすほど遅くなります(2×2 の多体項 1 つで約 2 割増し)。
- **docstring に `\` を書くときは `r"""` にします。** `\` を含む通常の文字列は、Python 3.12 以降で警告になります。
- **文字コード。** ファイルは UTF-8 です。Windows のコンソールによっては、日本語の表示が文字化けすることがあります(ファイルの中身は正しく保存されます)。

---

## 検証の方法

### テスト

`tests/` に、標準ライブラリの `unittest` で書いたテストがあります(追加のインストールは不要)。版のフォルダで実行します。自動では動かないので、コードを変えたら手で実行します。

```powershell
python -m unittest discover tests                          # 全部(30 秒ほど)
python -m unittest discover tests -p "test_physics.py"     # ファイル単位
```

テストは「約束どおりに動くか」の合否だけを確かめます。傾向を調べる計算は `experiments/`(成長の計算)と `checks/`(人工の盤での解析の確かめ)に置き、テストには入れません。ファイルごとの内容は [tests/README.md](../tests/README.md) にあります。

`tests/helpers.py` には、理想的な模様を作る `ideal_pattern` と、1 マスあたりのエネルギーを計算する `energy_per_site` があります。新しいプリセットや模様の確認に使えます。

テストを追加するときの目安:
- 新しいプリセットや種の模様は、`SEED_PATTERNS` と `HUCKEL_PRESETS` を全部回すテストに自動で含まれます。プリセットと同じ名前の種の模様と判定の模様を用意すると、「そのプリセットで最も低い模様が名前どおりか」まで確かめられます。
- 新しいエネルギーの項は、`TestLocalEnergy` と同じ形で、全エネルギーの差と比べるテストを足します。
- 新しく (dx, dy) を受け取る機能は、`test_coordinates.py` に向きのテストを足します。

### 構文と警告

テストとは別に、`\` を含む文字列などの警告がないかを確かめます。

```powershell
python -W error::SyntaxWarning -c "import glob; [compile(open(f, encoding='utf-8').read(), f, 'exec') for f in glob.glob('**/*.py', recursive=True)]; print('ok')"
```

### 見た目

テストでは画像の向きの数値までしか確かめていません。座標や表示に関わる変更をしたときは、PNG(`save_png=True`)を出して、模様の向きを目で確かめてください。特に `dstripe2`(`\`)と `dstripe2r`(`/`)の向きを確認します。
