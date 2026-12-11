# 使い方

`run.py` で実験条件を決めて実行するための説明です。計算の原理は [model.md](model.md)、出力の読み方は [analysis.md](analysis.md)、全設定項目の索引は [reference.md](reference.md) にあります。

- [run.py の構成](#runpy-の構成)
- [座標系](#座標系)
- [初期状態](#初期状態)
- [相互作用](#相互作用)
- [物理の設定](#物理の設定)
- [描画と保存](#描画と保存)
- [実行時の表示](#実行時の表示)
- [条件の記録と再現](#条件の記録と再現)
- [よくあるエラー](#よくあるエラー)

---

## run.py の構成

`run.py` は 4 つの設定オブジェクトを作り、最後に計算を実行します。

```python
INIT = InitConfig(...)            # 1. 初期状態
INTERACTIONS = ...                # 2. 相互作用(ペア)
CLUSTERS = [...]                  #    相互作用(多体項)
PHYSICS = PhysicsConfig(...)      # 3. 物理
OUTPUT = OutputConfig(...)        # 4. 描画と保存

if __name__ == "__main__":
    sim = initialize(INIT, PHYSICS)
    run(sim, OUTPUT)
```

各オブジェクトで書かなかった項目には既定値が使われます。この説明書の「既定値」は、`simulation/config.py` などに書かれている、省略したときの値のことです。`run.py` に書いてある値とは限りません。

`run.py` はどのフォルダから実行しても動きます。出力先は `run.py` と同じ階層の `output/` です。

---

## 座標系

入力・画面表示・保存画像はすべて数学の座標で扱います。

| 項目 | 約束 |
|---|---|
| x | 横。右が + |
| y | 縦。上が + |
| 原点 | 左下。格子の大きさが `size` なら、x と y はどちらも 0 〜 `size`−1 |
| ベクトル (dx, dy) | (1, 0) は右、(0, 1) は上、(1, 1) は `/`、(1, −1) は `\` |
| 角度 `angle_deg` | 右向きから反時計回り。0° は横、90° は縦、+45° は `/`、−45° は `\` |

```
y
↑   (0,1)  (1,1)
│     ↑   ／
│     ● → (1,0)
│         ＼
│          (1,-1)
└──────────→ x
原点(0, 0)は左下
```

この約束は、次の設定すべてに共通です。

| 設定 | 座標の意味 |
|---|---|
| `seed_x`, `seed_y` | 種結晶の左下の角の位置 |
| `region_a`, `region_b` | `((x0, x1), (y0, y1))`。x0 ≤ x < x1、y0 ≤ y < y1 の範囲 |
| `HuckelParams.angle_deg` | 軌道軸の向き(上の角度の約束) |
| 相互作用表の `vector` | (dx, dy) |
| `ClusterTerm.shape` | (横, 縦) |
| `ClusterTerm.offsets` | (dx, dy) の組 |
| 模様判定の指標 | h は横、v は縦、du は `/`、dd は `\` の方向 |

プログラム内部の配列は `arr[y, x]` の順で持っていますが、`run.py` を使う範囲では意識する必要はありません。保存した TIF のデータを自分で読む場合は、[analysis.md](analysis.md) を参照してください。

---

## 初期状態

`InitConfig` で格子・粒子・種結晶を決めます。

```python
INIT = InitConfig(
    size=100,
    mole_a=500,
    mole_b=500,
    seed_size=4,
    seed_x=48,
    seed_y=48,
    seed_pattern="random",
    particle_layout="mix",
    rng_seed=None,
)
```

| 項目 | 既定値 | 意味 |
|---|---|---|
| `size` | 100 | 格子の一辺。正方格子 `size` × `size` |
| `mole_a`, `mole_b` | 500, 500 | 最初に置く自由粒子 A・B の数 |
| `seed_size` | 3 | 種結晶の一辺 |
| `seed_x`, `seed_y` | 50, 50 | 種結晶の左下の角の位置 |
| `seed_pattern` | `"checker"` | 種結晶の中の A・B の並び |
| `particle_layout` | `"mix"` | 自由粒子の置き方 |
| `region_a`, `region_b` | None | `separated` のときの配置領域 |
| `rng_seed` | None | 乱数シード |

### 格子と境界
- 格子の端は周期境界ではありません。端の外には移動できず、相互作用も端で切れます。
- 粒子は 1 マスに 1 個までです。`mole_a + mole_b` が、種結晶以外の空きマスの数を超えるとエラーになります。

### 種結晶
- 種結晶は `seed_size` × `seed_size` の正方形で、溶けません。
- 位置の範囲はチェックされません。`seed_x + seed_size` が `size` を超えるとエラーになります。負の値を入れると、エラーにならずに反対側の端へ回り込みます。0 ≤ `seed_x` かつ `seed_x + seed_size` ≤ `size` の範囲で指定してください(`seed_y` も同じ)。
- `seed_pattern` で種結晶の中の並びを選びます。

| `seed_pattern` | 並び |
|---|---|
| `"random"` | A・B をランダムに(乱数シードに従う) |
| `"checker"` | 市松 |
| `"vstripe"`, `"hstripe"` | 1 列の縦縞、1 行の横縞 |
| `"vstripe2"`, `"hstripe2"` | 2 列の縦縞、2 行の横縞 |
| `"checker2"`, `"checker3"` | 2×2、3×3 のブロックの市松 |
| `"dstripe2"`, `"dstripe2r"` | 幅 2 の斜め縞。`\` 向き、`/` 向き |

旧名の `"layer"` と `"aabb"` も、それぞれ `"hstripe2"` と `"vstripe2"` として使えます。

相互作用だけで模様が決まるかを見たいときは `"random"`、特定の模様を種結晶から引き継がせたいときはその模様を選びます。

### 自由粒子の置き方
- `"mix"`: 空いているマス全体に、A・B をランダムに置きます。
- `"separated"`: A と B を別々の領域に置きます。`region_a`, `region_b` を省略すると、A は上半分(y ≥ `size` // 2)、B は下半分の全幅に置かれます。領域を自分で決めるときは次のように書きます。

```python
INIT = InitConfig(
    particle_layout="separated",
    region_a=((0, 100), (70, 100)),   # 上の帯 70 ≤ y < 100
    region_b=((0, 100), (0, 30)),     # 下の帯 0 ≤ y < 30
)
```

領域の中の空きマスが粒子数より少ないとエラーになります。

### 乱数シード
- `rng_seed=None` にすると、毎回違う乱数で計算します。そのとき使ったシードは自動で作られ、[実行条件ファイル](#条件の記録と再現) に記録されます。
- 整数を入れると、同じ設定なら毎回まったく同じ結果になります。

---

## 相互作用

粒子同士のエネルギーを決めます。エネルギーは**負ほど安定**です。ペアの相互作用 `INTERACTIONS` は次の (a)〜(c) のどれか 1 つで作り、それとは別に (d) の多体項 `CLUSTERS` を足せます。

| 方法 | 使いどころ |
|---|---|
| (a) プリセット | 決まった模様を作る。一部の値だけ変える |
| (b) ヒュッケル則のパラメータ | 模様の原理に沿って自分で設計する |
| (c) 表を直接書く | 方向ごとのエネルギーを数値で指定する |
| (d) 多体項 | ペアだけでは区別できない模様を作り分ける |

実行すると、最初に相互作用表(方向ごとの AA・AB・BB のエネルギー)が表示されます。設定が意図どおりか、まずこの表で確認してください。

### (a) プリセットから選ぶ

```python
INTERACTIONS = huckel_interactions(huckel_preset("vstripe"))
```

| プリセット | 目指す模様 |
|---|---|
| `"checker"` | 市松 |
| `"vstripe"`, `"hstripe"` | 1 列の縦縞、1 行の横縞 |
| `"vstripe2"`, `"hstripe2"` | 2 列の縦縞、2 行の横縞 |
| `"checker2"` | 2×2 市松。ペアだけでは斜め縞と区別できないため、多体項と組み合わせる([(d)](#d-多体項)) |
| `"dstripe2"`, `"dstripe2r"` | 幅 2 の斜め縞。`\` 向き、`/` 向き |

各プリセットのパラメータは [reference.md](reference.md#ヒュッケル則のプリセット) に、その模様ができる理由は [model.md](model.md) にあります。

**一部だけ変える**: `huckel_preset` にキーワードを渡すと、その項目だけが上書きされます。上書きできる項目は、[(b)](#b-ヒュッケル則のパラメータを書く) の `HuckelParams` の項目です。

```python
INTERACTIONS = huckel_interactions(huckel_preset("vstripe", C=5.0))
INTERACTIONS = huckel_interactions(huckel_preset("vstripe", alpha={"A": -3.0, "B": -2.0}))
```

注意:
- `sigma`, `pi`, `alpha`, `charge` のような辞書を上書きすると、辞書が**まるごと置き換わります**。書かなかったシェルの値は、`sigma` と `pi` では 0 になり、`alpha` と `charge` では A・B のどちらかが欠けるとエラーになります。プリセットが使っているシェルは全部書いてください。

  ```python
  # vstripe2 は first と second を使うので、両方書く
  huckel_preset("vstripe2", sigma={"first": -0.5, "second": 0.0})
  ```
- 縦横の模様のプリセット(`checker` から `hstripe2` まで)の `angle_deg` を ±45° にしても、斜めの模様にはなりません。これらのプリセットは縦横方向の結合しか持たないので、45° では縦と横の区別がなくなります。斜めの模様には `dstripe2` 系を使ってください。
- 旧バージョンの `axis_deg` を渡すとエラーになり、`angle_deg` への換算値が表示されます。

### (b) ヒュッケル則のパラメータを書く

```python
INTERACTIONS = huckel_interactions(HuckelParams(
    shells=["first", "second"],
    alpha={"A": -2.5, "B": -2.5}, K=1.0, decay=1.0,
    charge={"A": 1.0, "B": -1.0}, C=7.5,
    angle_deg=90,
    sigma={"first": -1.0, "second": 0.0},
    pi={"first": 0.0, "second": 1.0},
))
```

| 項目 | 既定値 | 意味 |
|---|---|---|
| `shells` | `["first"]` | 使うシェル。`"first"`(上下左右の隣)、`"second"`(2 つ先の上下左右)、`"diagonal"`(斜めの隣) |
| `alpha` | A, B とも −2.5 | 粒子種ごとの結合の強さ。負で結合的 |
| `K` | 1.0 | 共有結合的な項の倍率 |
| `decay` | 1.0 | 距離による減衰の長さ |
| `charge` | A: +1, B: −1 | 粒子種の電荷 |
| `C` | 7.5 | イオン的な項の強さ。並び方の好みの強さ |
| `angle_deg` | 0.0 | 軌道軸の向き([座標系](#座標系) の角度) |
| `sigma` | `{"first": 1.0}` | シェルごとの、軌道軸に沿った方向の係数 |
| `pi` | `{"first": 1.0}` | シェルごとの、軌道軸に垂直な方向の係数 |

`sigma` と `pi` の符号で並び方の好みが決まります。この方向について、正なら A と B が交互に並び、負なら同種が並び、0 なら並び方を気にしません。

設計の目安:
- 並び方を決めるのは `C`・`sigma`・`pi`・`angle_deg` です。`alpha`・`K`・`decay` は結合全体の強さを決め、並び方には効きません。
- 斜めの方向を区別したいときは、`shells` に `"diagonal"` を入れます。

数式と原理は [model.md](model.md) にあります。

### (c) 表を直接書く

用意されたシェルの表を選び、値を上書きします。

```python
INTERACTIONS = select_interactions(["first"], {"first": {"AB": -8}})
```

`select_interactions(names, overrides)` は、`"first"`, `"second"`, `"diagonal"` の表から `names` を選びます。`overrides` は、そのシェルの**全方向**の値を上書きします。上書きしなかった値は、用意された表の値になります(値は [reference.md](reference.md) を参照)。

方向ごとに違う値を入れたいときは、表を辞書で直接書きます。

```python
INTERACTIONS = {
    "first": {
        "up":    {"vector": (0, 1),  "AA": -6, "AB": 2,  "BB": -6},
        "down":  {"vector": (0, -1), "AA": -6, "AB": 2,  "BB": -6},
        "left":  {"vector": (-1, 0), "AA": 2,  "AB": -6, "BB": 2},
        "right": {"vector": (1, 0),  "AA": 2,  "AB": -6, "BB": 2},
    },
}
```

- 外側のキー(シェル名)と方向名は表示用の名前で、自由に付けられます。計算に使うのは `vector` と `AA`, `AB`, `BB` です。
- `vector` は (dx, dy) です。逆向きのベクトルも別の行として書きます。片方だけ書くと、左右や上下で非対称な相互作用になります。

### (d) 多体項

ペアのエネルギーに加えて、複数のマスの組(クラスター)にかかるエネルギーを足します。クラスターのマスがすべて結晶になったときだけ、次のエネルギーが加わります。

$$E = -K \prod_i s_i \qquad (s_i = +1:\ \mathrm{A},\ -1:\ \mathrm{B})$$

```python
CLUSTERS = [
    ClusterTerm(shape=(2, 2), K=3.0),
]
```

| 項目 | 既定値 | 意味 |
|---|---|---|
| `shape` | (2, 2) | 長方形のクラスターの (横, 縦) の大きさ |
| `K` | 1.0 | 強さ。正なら積が +1 の並び、負なら積が −1 の並びが安定 |
| `offsets` | None | 任意の形を (dx, dy) の組で指定する。指定すると `shape` より優先 |
| `name` | `""` | 表示用の名前 |

例:

```python
CLUSTERS = [
    ClusterTerm(shape=(2, 2), K=3.0),                       # 4 体: 2×2 市松を選ぶ
    ClusterTerm(shape=(2, 2), K=-3.0),                      # 4 体: 斜め縞を選ぶ
    ClusterTerm(shape=(3, 1), K=1.0),                       # 横に 3 つ並んだ 3 体
    ClusterTerm(offsets=((0, 0), (1, 0), (0, 1)), K=1.0),   # L 字の 3 体(原点・右・上)
]
```

- 多体項を使わないときは `CLUSTERS = []` にします。
- 1 マスだけのクラスターは指定できません(2 マス以上が必要です)。
- 奇数個のマスのクラスター(3 体、9 体など)は、A と B を入れ替えると符号が反転します。そのため A と B を対等に扱わない項になります。
- クラスターが大きいほど、また数が多いほど計算が遅くなります。2×2 の項が 1 つで、およそ 2 割増しです。

`checker2` のプリセットとの組み合わせ方:

| 組み合わせ | 育つ模様 |
|---|---|
| `checker2` + `ClusterTerm((2, 2), K>0)` | 2×2 市松 |
| `checker2` + `ClusterTerm((2, 2), K<0)` | 斜め縞(`\` と `/` が混在) |
| `checker2` のみ | 2×2 市松と斜め縞が混在 |

原理は [model.md](model.md) にあります。

---

## 物理の設定

```python
PHYSICS = PhysicsConfig(
    processes=["diffusion", "adsorption", "growth", "dissolution"],
    interactions=INTERACTIONS,
    clusters=CLUSTERS,
    kinetics=KineticsParams(model="metropolis", kT=3.0, delta_mu={"A": 0.0, "B": 0.0}),
    perturbations=[],
    diffusion=DiffusionParams(adsorbed_mobile=True),
    dissolution=DissolutionParams(every=1, return_to_solution=True),
    growth=GrowthParams(),
)
```

`interactions` を省略すると、`select_interactions(["first"])` の表が使われます。

### プロセス

`processes` に書いた順に、毎ステップ実行されます。

| 名前 | 処理 |
|---|---|
| `"diffusion"` | 自由粒子が上下左右のどれかに 1 マス動く(行き先が空いていれば) |
| `"adsorption"` | 結晶に隣接した自由粒子を「吸着」状態にする |
| `"growth"` | 吸着状態の粒子が、確率で結晶になる |
| `"dissolution"` | 表面の結晶粒子が、確率で溶ける |

- `"growth"` を使うには `"adsorption"` も必要です(ないとエラーになります)。
- プロセスを外すと、その処理だけが止まります。たとえば `"dissolution"` を外すと、一度付いた粒子は離れません。

### 確率のモデルと温度

`KineticsParams` で、付着・脱離の確率をエネルギーから決める方法を選びます。

| 項目 | 既定値 | 意味 |
|---|---|---|
| `model` | `"metropolis"` | `"metropolis"`(推奨)か `"legacy"`(ver1.1.02 までの方式) |
| `kT` | 2.0 | 温度。エネルギーと同じ単位。0 より大きい値が必要 |
| `delta_mu` | A, B とも 0.0 | 結晶化の駆動力(過飽和度に相当)。正で付きやすい。A と B の両方を書く |
| `nu_attach`, `nu_detach` | 1.0, 1.0 | 付着・脱離の試行頻度の倍率 |

metropolis では、ある場所のエネルギーを $E$ として、付着と脱離の確率を次のように決めます。

$$P_\text{付着} = \nu_\text{attach}\min\!\left(1,\ e^{-(E-\Delta\mu)/kT}\right),\qquad P_\text{脱離} = \nu_\text{detach}\min\!\left(1,\ e^{-(\Delta\mu - E)/kT}\right)$$

確率は最後に 0〜1 に切り詰められます。

kT の調整の目安(このプロジェクトで観察された傾向):
- kT を下げると、結合が相対的に強くなり、結晶がよく育ちます。ただし形は枝分かれしやすく(樹枝状)、並びの乱れも残りやすくなります。
- kT を上げると、表面で付いたり離れたりを繰り返して並びが整い、形も詰まりやすくなります。ただし上げすぎると結晶が育たなくなります。
- 結合が弱い相互作用(斜め縞など)は、結晶が育つように kT を下げ気味にします。

`delta_mu` を A と B で違う値にすると、片方の粒子が付きやすくなります。

### 拡散と溶解の細かい設定

| 設定 | 項目 | 既定値 | 意味 |
|---|---|---|---|
| `DiffusionParams` | `adsorbed_mobile` | True | False にすると、吸着状態の粒子は動かずに表面に留まる |
| `DissolutionParams` | `every` | 1 | 何ステップごとに溶解の処理をするか |
| | `return_to_solution` | True | True なら溶けた粒子は自由粒子に戻る(粒子数が保存される)。False なら系から消える |

### 摂動

付着・脱離の確率そのものを書き換える仕組みです。エネルギーには触れません。`perturbations` に並べた順に掛かります。

```python
perturbations=[
    ProbabilityNoise(sigma_attach=0.5, sigma_detach=0.5),
    PeriodicModulation(amplitude=0.5, period=200, targets=("detach",)),
],
```

| 摂動 | 項目 | 意味 |
|---|---|---|
| `ProbabilityNoise` | `sigma_attach`, `sigma_detach`(既定 0.0) | 確率に、平均を変えないランダムな揺らぎを掛ける。大きいほど揺らぎが強い |
| `PeriodicModulation` | `amplitude` | 確率を (1 + amplitude·sin) 倍する変調の振幅 |
| | `period` | 周期(ステップ数) |
| | `targets`(既定 両方) | `"attach"`, `"detach"` のどちらに掛けるか |
| | `phase`(既定 0)、`phase_detach`(既定 π) | 位相。脱離の位相は付着から `phase_detach` だけずれる(既定は逆位相) |

摂動を入れると、metropolis モデルが満たしていた詳細つり合いが一般に破れます(非平衡な駆動になります)。新しい摂動の作り方は [development.md](development.md) にあります。

### legacy モデル

`model="legacy"` のときだけ、`GrowthParams` と `DissolutionParams` の legacy 用の項目が使われます。ver1.1.02 までの結果と比べる用途を想定しています。

| 設定 | 項目 | 既定値 |
|---|---|---|
| `GrowthParams` | `beta`, `e0`, `contact_alpha` | 0.1, 0.0, 0.3 |
| `DissolutionParams` | `beta`, `e0`, `exposed_gamma`, `contact_alpha` | 0.5, 0.0, 1.5, 0.5 |
| | `attempts_per_step` | 5(1 ステップの溶解の試行回数) |
| | `per_surface` | None(整数にすると、試行回数が 表面の粒子数 // per_surface になる) |

式の意味は [model.md](model.md) にあります。

---

## 描画と保存

```python
OUTPUT = OutputConfig(
    steps=10000,
    show=False,
    save_png=True,
    save_mp4=True,
    name="run",
)
```

### 計算と画面表示

| 項目 | 既定値 | 意味 |
|---|---|---|
| `steps` | 5000 | 計算するステップ数 |
| `show` | True | True ならウィンドウに表示しながら計算する。False なら表示せずに速く計算する |
| `show_initial` | False | 計算を始める前に初期状態を静止画で表示する(閉じると始まる) |
| `interval` | 1 | 表示の更新間隔 [ms] |
| `cmap` | `"bwr"` | 色の付け方。matplotlib のカラーマップ名 |
| `progress_every` | 500 | 表示しないとき、何ステップごとに途中経過を出すか。0 で出さない |

表示中にウィンドウを閉じると、その時点で計算が終わります。終わった時点の状態は、保存や記録の対象になります。

### 保存

| 項目 | 既定値 | 意味 |
|---|---|---|
| `save_png` | False | 初期配置と最終配置を PNG で保存 |
| `save_gif` | False | 成長の様子を GIF で保存(繰り返し再生される) |
| `save_mp4` | False | MP4 で保存。動画プレーヤーで一時停止・シークができる。`imageio[ffmpeg]` が必要 |
| `save_tif` | False | 全フレームを TIF で保存(+ 各フレームの情報を書いた JSON) |
| `tif_mode` | `"raw"` | `"raw"` は状態コード(解析用)、`"rgb"` は色を付けた画像 |
| `record_every` | 10 | GIF・MP4・TIF に何ステップごとにフレームを記録するか |
| `fps` | 20 | GIF・MP4 の再生速度(1 秒あたりのフレーム数) |
| `scale` | 4 | PNG・GIF・MP4 の拡大倍率(1 マス = scale × scale ピクセル) |
| `mp4_quality` | 9 | MP4 の画質(0〜10)。高いほどきれいで、ファイルが大きい |
| `output_dir` | `Path("output")` | 保存先。`run.py` では `run.py` と同じ階層の `output/` |
| `name` | `"run"` | ファイル名の先頭 |

- 最初のフレームと最後のフレームは必ず記録されます(最後のステップ数が `record_every` で割り切れなくても記録されます)。
- 動画系の保存では、記録したフレームをメモリに溜めてから最後に書き出します。ステップ数が多いときは `record_every` を大きくしてください。
- MP4 用のライブラリがない場合、MP4 だけを飛ばして、インストール方法を表示します。
- MP4 は圧縮のため、マスの境目がわずかににじみます。正確な値を見るなら TIF を使ってください。

ファイル名と中身の読み方は [analysis.md](analysis.md) にあります。

### 実行条件の記録

| 項目 | 既定値 | 意味 |
|---|---|---|
| `save_conditions` | True | 設定・乱数シード・環境・結果を `{name}_conditions.txt` に保存 |
| `add_timestamp` | False | True なら `name` の後ろに日時を付ける(例: `run_20261125-202622`)。前回の出力を上書きしない |
| `domain_window` | 8 | 終了時の局所判定(模様ごとの割合)の窓の大きさ。0 で省略 |

### TIF ビューア

`save_tif=True` で保存した TIF は、`view.py` で見られます。

```powershell
python view.py output/run_raw.tif        # 20 fps で再生
python view.py output/run_raw.tif 5      # 再生速度を 5 fps に
```

| 操作 | 動作 |
|---|---|
| スライダー | 好きなフレームへ移動 |
| スペース / Play ボタン | 再生・停止(最後まで行くと止まる) |
| ← / → | 1 フレーム戻る / 進む |
| Home / End | 最初 / 最後へ |

同じフォルダに JSON があれば、各フレームのステップ数と、結晶になった A・B の数も表示されます。

---

## 実行時の表示

開始時:

```
Python: C:\...\python.exe           使っている Python
kinetics: metropolis (kT=3.0, ...)  確率のモデル
shell  direction  (dx, dy)  AA AB BB  相互作用表
clusters: 4-body (2x2) K=+3         多体項
perturbations: [...]                摂動(あるときだけ)
```

途中経過(`show=False` のとき、`progress_every` ステップごと):

```
step   2500  crystal=  320  pattern=dstripe2r  dist=0.10 h1=... du=+0.97 dd=-0.97
```

終了時:

```
10000 steps, 40.2 s, final: {'free_A': ..., 'crystal_A': ..., ...}
order: pattern=dstripe2r  dist=0.05 h1=... v1=... h2=... v2=... du=... dd=...
domains (8x8, 30 窓): dstripe2r 40% / dstripe2 33% / checker2 27%
saved: ...
```

`pattern` や `domains` の数値の意味は [analysis.md](analysis.md) にあります。

---

## 条件の記録と再現

実行のたびに、`output/{name}_conditions.txt` に次の内容が保存されます。

- 開始日時、プログラムの場所、Python とライブラリのバージョン
- 実際に使った乱数シード(自動生成か指定か)
- `InitConfig`, `PhysicsConfig`, `OutputConfig` の全項目
- 相互作用表と多体項
- 結果(ステップ数、経過時間、最終的な粒子数、模様の判定、局所判定、保存したファイル)

このファイルは開始時に一度書かれ、終了時に結果を足して書き直されます。途中で止まった場合も、条件までは残ります。

**同じ結果を再現するには**、ファイルの「乱数シード」の値を `rng_seed` に入れ、ほかの設定も同じにして実行します。同じバージョンのプログラムなら、まったく同じ結果になります。

注意:
- 相互作用はプリセット名ではなく、計算に使った表として記録されます。表が同じなら、結果も同じです。
- 同じ `name` で実行すると、出力も条件ファイルも上書きされます。比較したい結果は `name` を変えるか、`add_timestamp=True` にしてください。
- `show=True` で途中でウィンドウを閉じた場合は、閉じた時点までのステップ数が記録されます。

---

## よくあるエラー

| 表示 | 原因と対処 |
|---|---|
| `粒子数が空きサイト数を超えている` | `mole_a + mole_b` が空きマスより多い。粒子数を減らすか `size` を大きくする |
| `A を N 個置く場所がない` | `separated` の領域が狭い。`region_a/b` を広げる |
| `IndexError: index ... is out of bounds` | 種結晶が格子からはみ出している。`seed_x/y` と `seed_size` を見直す |
| `未知の seed_pattern` / `未知の particle_layout` / `未知のプロセス` / `未知のプリセット` / `未知の shell` / `未知の相互作用` | 名前の綴りを確認する(候補が表示される) |
| `'growth' を使うには ['adsorption'] も必要` | `processes` に `"adsorption"` を入れる |
| `axis_deg は ver1.1.05 で angle_deg に変わった` | 表示された換算値を `angle_deg` に入れる |
| `ZeroDivisionError` | `kT=0` になっている。0 より大きい値にする |
| `KeyError: 'A'` など | `delta_mu`, `alpha`, `charge` に A と B の両方を書く |
| `MP4 を保存するには: pip install "imageio[ffmpeg]"` | MP4 用のライブラリがない(MP4 以外は保存される) |
| 結晶がほとんど育たない | 結合が弱いか kT が高い。kT を下げる、`delta_mu` を正にする、`C` や `alpha` を強くする |
