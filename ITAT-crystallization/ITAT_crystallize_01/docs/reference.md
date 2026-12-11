# リファレンス

設定項目・プリセット・指標の索引です。説明は各説明書にあり、この資料からリンクしています。ヒュッケル則のプリセットの定義は、この資料にまとめています。

- [座標系の早見表](#座標系の早見表)
- [設定項目の索引](#設定項目の索引)
- [関数](#関数)
- [ヒュッケル則のプリセット](#ヒュッケル則のプリセット)
- [表のプリセット](#表のプリセット)
- [シェルのベクトル](#シェルのベクトル)
- [種の模様](#種の模様)
- [判定の模様と指標](#判定の模様と指標)
- [名前と値の一覧](#名前と値の一覧)
- [用語集](#用語集)
- [付録: ver1.1.04 からの変更](#付録-ver1104-からの変更)

「既定値」は、設定を省略したときの値です(`run.py` に書いてある値とは限りません)。「—」は既定値がない(必ず指定する)ことを表します。

---

## 座標系の早見表

| 項目 | 約束 |
|---|---|
| x / y | 横(右が +)/ 縦(上が +)。原点は左下 |
| 内部の配列 | `arr[y, x]`(行 = y、列 = x) |
| ベクトル | (dx, dy)。(1, 0) は右、(0, 1) は上、(1, 1) は `/`、(1, −1) は `\` |
| 角度 `angle_deg` | 右から反時計回り。0° は横、90° は縦、+45° は `/`、−45° は `\` |
| `seed_x`, `seed_y` | 種結晶の左下の角 |
| `region_a`, `region_b` | `((x0, x1), (y0, y1))` |
| `ClusterTerm.shape` / `offsets` | (横, 縦)/ (dx, dy) |
| 判定の指標 | h: 横、v: 縦、du: `/`、dd: `\` |
| 画面・保存画像 | 上が y の大きい側。画像ファイルの 1 行目は y の最大値 |

説明: [usage.md 座標系](usage.md#座標系)、内部の変換: [development.md 内部の座標](development.md#内部の座標)

---

## 設定項目の索引

### InitConfig(初期状態)

`simulation/config.py`。説明: [usage.md 初期状態](usage.md#初期状態)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `size` | int | 100 | 格子の一辺 | [格子と境界](usage.md#格子と境界) |
| `mole_a` | int | 500 | 自由粒子 A の数 | [初期状態](usage.md#初期状態) |
| `mole_b` | int | 500 | 自由粒子 B の数 | [初期状態](usage.md#初期状態) |
| `seed_size` | int | 3 | 種結晶の一辺 | [種結晶](usage.md#種結晶) |
| `seed_x` | int | 50 | 種結晶の左下の x | [種結晶](usage.md#種結晶) |
| `seed_y` | int | 50 | 種結晶の左下の y | [種結晶](usage.md#種結晶) |
| `seed_pattern` | str | `"checker"` | 種結晶の並び([種の模様](#種の模様)) | [種結晶](usage.md#種結晶) |
| `particle_layout` | str | `"mix"` | `"mix"` / `"separated"` | [自由粒子の置き方](usage.md#自由粒子の置き方) |
| `region_a` | tuple \| None | None | separated の A の領域。None で上半分 | [自由粒子の置き方](usage.md#自由粒子の置き方) |
| `region_b` | tuple \| None | None | separated の B の領域。None で下半分 | [自由粒子の置き方](usage.md#自由粒子の置き方) |
| `rng_seed` | int \| None | None | 乱数シード。None で自動生成 | [乱数シード](usage.md#乱数シード) |

### PhysicsConfig(物理)

`simulation/config.py`。説明: [usage.md 物理の設定](usage.md#物理の設定)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `processes` | list | `["diffusion", "adsorption", "growth", "dissolution"]` | 毎ステップ実行するプロセス | [プロセス](usage.md#プロセス) |
| `interactions` | dict | `select_interactions(["first"])` | ペアの相互作用表 | [相互作用](usage.md#相互作用) |
| `clusters` | list | `[]` | 多体項(`ClusterTerm` のリスト) | [(d) 多体項](usage.md#d-多体項) |
| `kinetics` | KineticsParams | `KineticsParams()` | 確率のモデルと温度 | [確率のモデルと温度](usage.md#確率のモデルと温度) |
| `perturbations` | list | `[]` | 摂動のリスト | [摂動](usage.md#摂動) |
| `diffusion` | DiffusionParams | `DiffusionParams()` | 拡散の設定 | [拡散と溶解の細かい設定](usage.md#拡散と溶解の細かい設定) |
| `dissolution` | DissolutionParams | `DissolutionParams()` | 溶解の設定 | [拡散と溶解の細かい設定](usage.md#拡散と溶解の細かい設定) |
| `growth` | GrowthParams | `GrowthParams()` | legacy の付着の設定 | [legacy モデル](usage.md#legacy-モデル) |

### KineticsParams(確率のモデル)

`simulation/config.py`。原理: [model.md 付着と脱離の確率](model.md#付着と脱離の確率)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `model` | str | `"metropolis"` | `"metropolis"` / `"legacy"` | [確率のモデルと温度](usage.md#確率のモデルと温度) |
| `kT` | float | 2.0 | 温度(エネルギーと同じ単位、> 0) | [確率のモデルと温度](usage.md#確率のモデルと温度) |
| `delta_mu` | dict | `{"A": 0.0, "B": 0.0}` | 結晶化の駆動力。A と B の両方が必要 | [確率のモデルと温度](usage.md#確率のモデルと温度) |
| `nu_attach` | float | 1.0 | 付着の試行頻度の倍率 | [確率のモデルと温度](usage.md#確率のモデルと温度) |
| `nu_detach` | float | 1.0 | 脱離の試行頻度の倍率 | [確率のモデルと温度](usage.md#確率のモデルと温度) |

### DiffusionParams(拡散)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `adsorbed_mobile` | bool | True | False で ADSORBED の粒子を動かさない | [拡散と溶解の細かい設定](usage.md#拡散と溶解の細かい設定) |

### DissolutionParams(溶解)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `every` | int | 1 | 何ステップごとに溶解するか | [拡散と溶解の細かい設定](usage.md#拡散と溶解の細かい設定) |
| `return_to_solution` | bool | True | 溶けた粒子を自由粒子に戻す(False で消える) | [拡散と溶解の細かい設定](usage.md#拡散と溶解の細かい設定) |
| `beta` | float | 0.5 | legacy: シグモイドの傾き | [legacy モデル](model.md#legacy-モデル) |
| `e0` | float | 0.0 | legacy: シグモイドの中心 | [legacy モデル](model.md#legacy-モデル) |
| `exposed_gamma` | float | 1.5 | legacy: 露出面の数の指数 | [legacy モデル](model.md#legacy-モデル) |
| `contact_alpha` | float | 0.5 | legacy: 接触数による抑制 | [legacy モデル](model.md#legacy-モデル) |
| `attempts_per_step` | int | 5 | legacy: 1 ステップの溶解の試行回数 | [legacy モデル](model.md#legacy-モデル) |
| `per_surface` | int \| None | None | legacy: 指定すると試行回数 = 表面の粒子数 // per_surface | [legacy モデル](model.md#legacy-モデル) |

### GrowthParams(legacy の付着)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `beta` | float | 0.1 | シグモイドの傾き | [legacy モデル](model.md#legacy-モデル) |
| `e0` | float | 0.0 | シグモイドの中心 | [legacy モデル](model.md#legacy-モデル) |
| `contact_alpha` | float | 0.3 | 接触数による促進 | [legacy モデル](model.md#legacy-モデル) |

### OutputConfig(描画と保存)

`simulation/config.py`。説明: [usage.md 描画と保存](usage.md#描画と保存)

| 項目 | 型 | 既定値 | 内容 | 説明 |
|---|---|---|---|---|
| `steps` | int | 5000 | 計算するステップ数 | [計算と画面表示](usage.md#計算と画面表示) |
| `show` | bool | True | 画面に表示しながら計算 | [計算と画面表示](usage.md#計算と画面表示) |
| `show_initial` | bool | False | 開始前に初期状態を表示 | [計算と画面表示](usage.md#計算と画面表示) |
| `interval` | int | 1 | 表示の更新間隔 [ms] | [計算と画面表示](usage.md#計算と画面表示) |
| `cmap` | str | `"bwr"` | カラーマップ | [色](analysis.md#色) |
| `progress_every` | int | 500 | 表示なしのとき途中経過を出す間隔。0 で出さない | [計算と画面表示](usage.md#計算と画面表示) |
| `save_png` | bool | False | 初期・最終の PNG | [保存](usage.md#保存) |
| `save_gif` | bool | False | GIF | [保存](usage.md#保存) |
| `save_mp4` | bool | False | MP4(`imageio[ffmpeg]` が必要) | [保存](usage.md#保存) |
| `save_tif` | bool | False | 全フレームの TIF + JSON | [保存](usage.md#保存) |
| `tif_mode` | str | `"raw"` | `"raw"`(状態コード)/ `"rgb"`(色付き) | [TIF と JSON を読む](analysis.md#tif-と-json-を読む) |
| `record_every` | int | 10 | フレームを記録する間隔 [ステップ] | [保存](usage.md#保存) |
| `fps` | int | 20 | GIF / MP4 の再生速度 | [保存](usage.md#保存) |
| `scale` | int | 4 | PNG / GIF / MP4 の拡大倍率 | [保存](usage.md#保存) |
| `mp4_quality` | int | 9 | MP4 の画質(0〜10) | [保存](usage.md#保存) |
| `output_dir` | Path | `Path("output")` | 保存先(実行時のフォルダからの相対パス) | [保存](usage.md#保存) |
| `name` | str | `"run"` | ファイル名の先頭 | [出力ファイル](analysis.md#出力ファイル) |
| `save_conditions` | bool | True | 実行条件ファイルを保存 | [実行条件の記録](usage.md#実行条件の記録) |
| `add_timestamp` | bool | False | `name` に日時を付ける | [実行条件の記録](usage.md#実行条件の記録) |
| `domain_window` | int | 8 | 局所判定の窓の大きさ。0 で省略 | [局所判定](analysis.md#局所判定domains) |

### HuckelParams(ヒュッケル則)

`simulation/interactions/huckel.py`。説明: [usage.md (b)](usage.md#b-ヒュッケル則のパラメータを書く)、原理: [model.md 擬似拡張ヒュッケル則](model.md#擬似拡張ヒュッケル則)

| 項目 | 型 | 既定値 | 内容 |
|---|---|---|---|
| `shells` | list | `["first"]` | 使うシェル([シェルのベクトル](#シェルのベクトル)) |
| `alpha` | dict | `{"A": -2.5, "B": -2.5}` | 粒子種ごとの結合の強さ |
| `K` | float | 1.0 | 共有結合的な項の倍率 |
| `decay` | float | 1.0 | 距離による減衰の長さ |
| `charge` | dict | `{"A": 1.0, "B": -1.0}` | 電荷 |
| `C` | float | 7.5 | イオン的な項の強さ |
| `angle_deg` | float | 0.0 | 軌道軸の向き(数学の角度) |
| `sigma` | dict | `{"first": 1.0}` | シェルごとの、軸に沿った方向の係数。ないシェルは 0 |
| `pi` | dict | `{"first": 1.0}` | シェルごとの、軸に垂直な方向の係数。ないシェルは 0 |

### ClusterTerm(多体項)

`simulation/interactions/cluster.py`。説明: [usage.md (d)](usage.md#d-多体項)、原理: [model.md 多体項](model.md#多体項)、実装: [development.md](development.md#多体項の形を変える)

| 項目 | 型 | 既定値 | 内容 |
|---|---|---|---|
| `shape` | tuple | (2, 2) | 長方形のクラスターの (横, 縦) |
| `K` | float | 1.0 | 強さ。$E = -K\prod s_i$ |
| `offsets` | tuple \| None | None | 任意の形を (dx, dy) の組で。指定すると `shape` より優先。2 マス以上 |
| `name` | str | `""` | 表示用の名前 |

### 摂動

`simulation/perturbations.py`。説明: [usage.md 摂動](usage.md#摂動)、原理: [model.md 摂動](model.md#摂動)、追加: [development.md](development.md#摂動を追加する)

| クラス | 引数 | 既定値 | 内容 |
|---|---|---|---|
| `ProbabilityNoise` | `sigma_attach` | 0.0 | 付着の確率の揺らぎの強さ |
| | `sigma_detach` | 0.0 | 脱離の確率の揺らぎの強さ |
| `PeriodicModulation` | `amplitude` | — | 変調の振幅 |
| | `period` | — | 周期 [ステップ] |
| | `targets` | `("attach", "detach")` | 掛ける対象 |
| | `phase` | 0.0 | 位相 [rad] |
| | `phase_detach` | π | 脱離の位相のずれ [rad] |

---

## 関数

`run.py` で使う関数です。

| 関数 | 場所 | 内容 | 説明 |
|---|---|---|---|
| `huckel_preset(name, **overrides)` | `interactions/huckel.py` | プリセットの `HuckelParams` を返す。キーワードで項目を上書き | [(a)](usage.md#a-プリセットから選ぶ) |
| `huckel_interactions(params)` | `interactions/huckel.py` | `HuckelParams` から相互作用表を作る | [(b)](usage.md#b-ヒュッケル則のパラメータを書く) |
| `select_interactions(names, overrides=None)` | `config.py` | [表のプリセット](#表のプリセット) から選び、値を上書き | [(c)](usage.md#c-表を直接書く) |
| `initialize(init, physics, verbose=True)` | `main.py` | 状態と `Simulation` を作る | [処理の流れ](development.md#処理の流れ) |
| `run(sim, output)` | `runner.py` | 計算・表示・保存・記録 | [処理の流れ](development.md#処理の流れ) |

---

## ヒュッケル則のプリセット

`HUCKEL_PRESETS`(`simulation/interactions/huckel.py`)の定義です。表にない項目は `HuckelParams` の既定値(`alpha` = −2.5、`K` = 1、`decay` = 1、`charge` = ±1、`C` = 7.5)です。

選び方と変え方: [usage.md (a)](usage.md#a-プリセットから選ぶ)、模様ができる理由: [model.md 模様ができる仕組み](model.md#模様ができる仕組み)

### パラメータ

| プリセット | `shells` | `angle_deg` | `sigma` | `pi` | 目指す模様 |
|---|---|---|---|---|---|
| `checker` | first | 0 | first: 1 | first: 1 | 市松 |
| `vstripe` | first | 90 | first: −1 | first: 1 | 1 列の縦縞 |
| `hstripe` | first | 0 | first: −1 | first: 1 | 1 行の横縞 |
| `vstripe2` | first, second | 90 | first: −1, second: 0 | first: 0, second: 1 | 2 列の縦縞 |
| `hstripe2` | first, second | 0 | first: −1, second: 0 | first: 0, second: 1 | 2 行の横縞 |
| `checker2` | first, second | 0 | first: 0, second: 1 | first: 0, second: 1 | 2×2 市松(ペアだけでは斜め縞と縮退) |
| `dstripe2` | first, second, diagonal | −45 | first: 0, second: 1, diagonal: −1 | first: 0, second: 1, diagonal: 1 | 幅 2 の斜め縞 `\` |
| `dstripe2r` | first, second, diagonal | 45 | first: 0, second: 1, diagonal: −1 | first: 0, second: 1, diagonal: 1 | 幅 2 の斜め縞 `/` |

### できる相互作用表

方向ごとの「AA(= BB)/ AB」の値です(既定の `C` = 7.5)。負ほど安定で、AA が AB より低い方向は同種が、AB が低い方向は異種が並びます。「—」はそのシェルを使っていない方向です。

| プリセット | 横の隣 | 縦の隣 | 横 2 つ先 | 縦 2 つ先 | `/` の隣 | `\` の隣 |
|---|---|---|---|---|---|---|
| `checker` | 5 / −10 | 5 / −10 | — | — | — | — |
| `vstripe` | 5 / −10 | −10 / 5 | — | — | — | — |
| `hstripe` | −10 / 5 | 5 / −10 | — | — | — | — |
| `vstripe2` | −2.5 / −2.5 | −10 / 5 | 6.58 / −8.42 | −0.92 / −0.92 | — | — |
| `hstripe2` | −10 / 5 | −2.5 / −2.5 | −0.92 / −0.92 | 6.58 / −8.42 | — | — |
| `checker2` | −2.5 / −2.5 | −2.5 / −2.5 | 6.58 / −8.42 | 6.58 / −8.42 | — | — |
| `dstripe2` | −2.5 / −2.5 | −2.5 / −2.5 | 6.58 / −8.42 | 6.58 / −8.42 | 5.85 / −9.15 | −9.15 / 5.85 |
| `dstripe2r` | −2.5 / −2.5 | −2.5 / −2.5 | 6.58 / −8.42 | 6.58 / −8.42 | −9.15 / 5.85 | 5.85 / −9.15 |

逆向きのベクトル(左、下など)も同じ値です。

---

## 表のプリセット

`select_interactions` で選べる表(`INTERACTION_PRESETS`、`simulation/config.py`)です。どれも方向によらず同じ値です。説明: [usage.md (c)](usage.md#c-表を直接書く)

| 名前 | AA | AB | BB |
|---|---|---|---|
| `first` | 5 | −10 | 5 |
| `second` | 3 | −2 | 1 |
| `diagonal` | 1 | −1 | 2 |

---

## シェルのベクトル

`SHELL_VECTORS`(`simulation/config.py`)。ベクトルは (dx, dy) です。

| シェル | 方向名とベクトル |
|---|---|
| `first` | up (0, 1)、down (0, −1)、left (−1, 0)、right (1, 0) |
| `second` | up2 (0, 2)、down2 (0, −2)、left2 (−2, 0)、right2 (2, 0) |
| `diagonal` | up_left (−1, 1)、up_right (1, 1)、down_left (−1, −1)、down_right (1, −1) |

---

## 種の模様

`SEED_PATTERNS`(`simulation/core/state.py`)。i, j は種結晶の中の (x, y) で、条件が真のマスが A です。説明: [usage.md 種結晶](usage.md#種結晶)

| 名前 | A になる条件 | 模様 |
|---|---|---|
| `"checker"` | (i + j) % 2 == 0 | 市松 |
| `"vstripe"` | i % 2 == 0 | 1 列の縦縞 |
| `"hstripe"` | j % 2 == 0 | 1 行の横縞 |
| `"vstripe2"` | i % 4 < 2 | 2 列の縦縞 |
| `"hstripe2"` | j % 4 < 2 | 2 行の横縞 |
| `"checker2"` | (i // 2 + j // 2) % 2 == 0 | 2×2 市松 |
| `"checker3"` | (i // 3 + j // 3) % 2 == 0 | 3×3 市松 |
| `"dstripe2"` | (i + j) % 4 < 2 | 幅 2 の斜め縞 `\` |
| `"dstripe2r"` | (i − j) % 4 < 2 | 幅 2 の斜め縞 `/` |
| `"random"` | 乱数 | ランダム |

旧名: `"layer"` = `"hstripe2"`、`"aabb"` = `"vstripe2"`

画面での見た目(■ = A、□ = B、上が y の大きい側):

```
checker   vstripe   hstripe   vstripe2  hstripe2
□■□■□■    ■□■□■□    □□□□□□    ■■□□■■    ■■■■■■
■□■□■□    ■□■□■□    ■■■■■■    ■■□□■■    ■■■■■■
□■□■□■    ■□■□■□    □□□□□□    ■■□□■■    □□□□□□
■□■□■□    ■□■□■□    ■■■■■■    ■■□□■■    □□□□□□
□■□■□■    ■□■□■□    □□□□□□    ■■□□■■    ■■■■■■
■□■□■□    ■□■□■□    ■■■■■■    ■■□□■■    ■■■■■■

checker2  checker3  dstripe2  dstripe2r
■■□□■■    □□□■■■    ■□□■■□    □■■□□■
■■□□■■    □□□■■■    ■■□□■■    ■■□□■■
□□■■□□    □□□■■■    □■■□□■    ■□□■■□
□□■■□□    ■■■□□□    □□■■□□    □□■■□□
■■□□■■    ■■■□□□    ■□□■■□    □■■□□■
■■□□■■    ■■■□□□    ■■□□■■    ■■□□■■
```

---

## 判定の模様と指標

`SIGNATURES`, `KEYS`, `VECTORS`(`simulation/analysis/order.py`)。説明: [analysis.md 模様の判定](analysis.md#模様の判定)

### 指標

| 指標 | ベクトル (dx, dy) | 方向 |
|---|---|---|
| `h1` | (1, 0) | 横の隣 |
| `v1` | (0, 1) | 縦の隣 |
| `h2` | (2, 0) | 横 2 つ先 |
| `v2` | (0, 2) | 縦 2 つ先 |
| `du` | (1, 1) | `/` の隣 |
| `dd` | (1, −1) | `\` の隣 |

### 理想値

| 模様 | h1 | v1 | h2 | v2 | du | dd |
|---|---|---|---|---|---|---|
| `checker` | −1 | −1 | +1 | +1 | +1 | +1 |
| `vstripe` | −1 | +1 | +1 | +1 | −1 | −1 |
| `hstripe` | +1 | −1 | +1 | +1 | −1 | −1 |
| `vstripe2` | 0 | +1 | −1 | +1 | 0 | 0 |
| `hstripe2` | +1 | 0 | +1 | −1 | 0 | 0 |
| `checker2` | 0 | 0 | −1 | −1 | 0 | 0 |
| `checker3` | 1/3 | 1/3 | −1/3 | −1/3 | 1/9 | 1/9 |
| `dstripe2` | 0 | 0 | −1 | −1 | −1 | +1 |
| `dstripe2r` | 0 | 0 | −1 | −1 | +1 | −1 |
| `segregated` | +1 | +1 | +1 | +1 | +1 | +1 |
| `disordered` | 0 | 0 | 0 | 0 | 0 | 0 |

---

## 名前と値の一覧

### プロセス(`processes`)

| 名前 | 処理 | 前提 |
|---|---|---|
| `"diffusion"` | 拡散 | |
| `"adsorption"` | 吸着状態の更新 | |
| `"growth"` | 付着 | `"adsorption"` |
| `"dissolution"` | 脱離 | |

説明: [usage.md プロセス](usage.md#プロセス)、原理: [model.md 1 ステップの流れ](model.md#1-ステップの流れ)

### 粒子の状態(`particle_state`)

| 値 | 名前 | 意味 |
|---|---|---|
| 0 | FREE | 自由粒子(空きマスもこの値) |
| 1 | ADSORBED | 結晶の上下左右に接している自由粒子 |
| 2 | CRYSTAL | 結晶 |

### 表示の値と状態コード

| 状態 | 表示の値(`display()`) | raw TIF のコード |
|---|---|---|
| 結晶の B | −2 | 0 |
| 自由粒子の B | −1 | 1 |
| 空き | 0 | 2 |
| 自由粒子の A | +1 | 3 |
| 結晶の A | +2 | 4 |

説明: [analysis.md 画像の見方](analysis.md#画像の見方)

### 出力ファイル

`{name}_conditions.txt`、`{name}_initial.png`、`{name}_final.png`、`{name}.gif`、`{name}.mp4`、`{name}_raw.tif` / `{name}_rgb.tif`、`{name}_raw.json` / `{name}_rgb.json`

説明: [analysis.md 出力ファイル](analysis.md#出力ファイル)

---

## 用語集

| 用語 | 意味 |
|---|---|
| 自由粒子 | 結晶になっていない粒子。拡散で動く |
| 吸着(ADSORBED) | 自由粒子が結晶の上下左右に接している状態。付着の候補 |
| 付着 / 脱離 | 粒子が結晶になること / 結晶から離れること |
| 種結晶(seed) | 最初に置く、溶けない結晶 |
| 表面の粒子 | 上下左右のどれかが結晶でない結晶粒子。脱離の候補 |
| 露出面 | 結晶粒子の上下左右のうち、結晶でない方向。格子の外も含む |
| 局所エネルギー | あるマスに粒子を置いたときの、周りの結晶とのエネルギーの和(多体項を含む) |
| シェル | 相互作用する相手の組(first、second、diagonal) |
| σ / π | 軌道軸に沿った方向 / 垂直な方向の係数 |
| 軌道軸 | 相互作用の方向依存性の基準になる向き(`angle_deg`) |
| 多体項(クラスター項) | 3 個以上(または任意の組)のマスにかかるエネルギー |
| kT | 温度。エネルギーの差がどれだけ確率に効くかを決める |
| Δμ(`delta_mu`) | 結晶化の駆動力(過飽和度に相当) |
| 詳細つり合い | 付着と脱離の確率の比が、エネルギー差だけで決まる関係 |
| 摂動 | 確率そのものを書き換える仕組み(エネルギーは変えない) |
| 相関 Γ | ある方向の結晶ペアの、同種(+1)・異種(−1)の平均。判定の指標 |
| ドメイン | 同じ模様・同じ向きの領域 |
| 局所判定 | 結晶を窓に区切って窓ごとに模様を判定し、割合を出すこと |
| 縮退 | 違う模様が同じエネルギーになること |

---

## 付録: ver1.1.04 からの変更

ver1.1.04 の設定を ver1.1.05 で使うときに、意味が変わる項目です。

| 項目 | ver1.1.04 | ver1.1.05 |
|---|---|---|
| x / y | x = 縦(下が +)、y = 横(右が +) | x = 横(右が +)、y = 縦(上が +) |
| 軌道軸 | `axis_deg`(0 = 縦、+45 = `\`) | `angle_deg`(0 = 横、+45 = `/`)。換算: `angle_deg = axis_deg − 90`。`axis_deg` を渡すとエラー |
| `seed_x`, `seed_y` | 種の左上 | 種の左下 |
| `region_a`, `region_b` | ((行), (列))、既定は中央の狭い領域 | ((x0, x1), (y0, y1))、既定は上半分 / 下半分 |
| `ClusterTerm.shape` | (縦, 横) | (横, 縦) |
| 判定の指標 | cx1, cy1, cx2, cy2, d1, d2 | h1, v1, h2, v2, du, dd |
| 画面・画像の向き | 上が行 0 | 上が y の大きい側 |
| 実行条件ファイル | なし | `{name}_conditions.txt` |
| 局所判定、`checker3` の判定 | なし | あり |

プリセット名(`vstripe`、`dstripe2` など)は画面上の模様の名前なので、同じ名前で同じ見た目になります。
