# レシピ: 決まった模様を育てる

プリセットごとに、実際にきれいに育った設定です。そのまま `run.py` に写せば、同じ結果になります。

設定項目の意味は [usage.md](../usage.md)、模様ができる理由は [model.md](../model.md#模様ができる仕組み)、判定の読み方は [analysis.md](../analysis.md#模様の判定) にあります。

---

## スクリプトで確かめる

このページの結果は、[recipes/patterns/](../../recipes/patterns/) のスクリプトで再現できます。

```powershell
python recipes/patterns/patterns_all.py                  # 表の 18 通りと比較画像(数分)
python recipes/patterns/one_pattern.py checker2          # 1 つの模様を画面で見ながら育てる
python recipes/patterns/one_pattern.py mixed --kT 3 --seed 5
```

`one_pattern.py` で選べる名前は、下の表の `checker`, `vstripe`, `hstripe`, `vstripe2`, `hstripe2`, `checker2`, `dstripe2`, `dstripe2r`, `mixed`(斜め縞の混在)です。`--kT`, `--seed`, `--steps`, `--no-show` を指定できます。

`run.py` に写して使う場合は、次の「共通の設定」と、表の相互作用を書き込みます。

---

## 共通の設定

以下の結果は、すべてこの設定で計算しました。違うのは相互作用(`INTERACTIONS`, `CLUSTERS`)と `kT` だけです。

```python
INIT = InitConfig(
    size=100, mole_a=500, mole_b=500,
    seed_size=4, seed_x=48, seed_y=48,
    seed_pattern="random",       # 種結晶の並びに頼らず、相互作用だけで模様を作る
    particle_layout="mix",
    rng_seed=1,
)

PHYSICS = PhysicsConfig(
    processes=["diffusion", "adsorption", "growth", "dissolution"],
    interactions=INTERACTIONS,
    clusters=CLUSTERS,
    kinetics=KineticsParams(model="metropolis", kT=4.0, delta_mu={"A": 0.0, "B": 0.0}),
)

OUTPUT = OutputConfig(steps=10000, show=False, save_png=True, name="checker")
```

相互作用の `C` は、プリセットの既定値の 7.5 のままです。

---

## 設定と結果

| 模様 | `INTERACTIONS` | `CLUSTERS` | 判定(kT=4) | 判定(kT=3) |
|---|---|---|---|---|
| 市松 | `huckel_interactions(huckel_preset("checker"))` | `[]` | checker、0.04 | checker、0.06 |
| 縦縞 | `huckel_interactions(huckel_preset("vstripe"))` | `[]` | vstripe、0.06 | vstripe、0.05 |
| 横縞 | `huckel_interactions(huckel_preset("hstripe"))` | `[]` | hstripe、0.08 | hstripe、0.06 |
| 2 列の縦縞 | `huckel_interactions(huckel_preset("vstripe2"))` | `[]` | vstripe2、0.13 | vstripe2、0.11 |
| 2 行の横縞 | `huckel_interactions(huckel_preset("hstripe2"))` | `[]` | hstripe2、0.15 | hstripe2、0.10 |
| 2×2 市松 | `huckel_interactions(huckel_preset("checker2"))` | `[ClusterTerm((2, 2), K=3.0)]` | checker2、0.04 | checker2、0.07 |
| 斜め縞 `\` | `huckel_interactions(huckel_preset("dstripe2"))` | `[]` | dstripe2、0.05 | dstripe2、0.07 |
| 斜め縞 `/` | `huckel_interactions(huckel_preset("dstripe2r"))` | `[]` | dstripe2r、0.04 | dstripe2r、0.07 |
| 斜め縞 `\` と `/` の混在 | `huckel_interactions(huckel_preset("checker2"))` | `[ClusterTerm((2, 2), K=-3.0)]` | checker2(※)、0.11 | checker2(※)、0.13 |

判定の欄は、終了時の `pattern` と `dist` です。※ 混在は全体の判定では `checker2` になります([下の説明](#斜め縞の混在))。

最終状態(上段 kT=4、下段 kT=3、中央部分を拡大):

![各模様の最終状態](img/patterns.png)

### 局所判定と結晶の量

| 模様 | kT=4: 局所判定 | kT=4: 結晶 | kT=3: 局所判定 | kT=3: 結晶 |
|---|---|---|---|---|
| 市松 | checker 100%(23 窓) | 723 | checker 100%(17 窓) | 892 |
| 縦縞 | vstripe 100%(24 窓) | 715 | vstripe 100%(15 窓) | 915 |
| 横縞 | hstripe 95%(22 窓) | 780 | hstripe 100%(6 窓) | 934 |
| 2 列の縦縞 | vstripe2 96%(27 窓) | 776 | vstripe2 80%(5 窓) | 904 |
| 2 行の横縞 | hstripe2 96%(23 窓) | 741 | hstripe2 86%(7 窓) | 926 |
| 2×2 市松 | checker2 100%(27 窓) | 779 | checker2 100%(17 窓) | 868 |
| 斜め縞 `\` | dstripe2 100%(11 窓) | 946 | dstripe2 100%(2 窓) | 980 |
| 斜め縞 `/` | dstripe2r 100%(16 窓) | 912 | dstripe2r 100%(2 窓) | 968 |
| 混在 | `/` 53% / `\` 44% / checker2 3%(32 窓) | 721 | `/` 53% / `\` 35% / checker2 12%(17 窓) | 868 |

結晶の数は種結晶(16 個)を含みます。粒子は全部で 1016 個です。

計算時間は、10000 ステップで 1 回あたり 20〜55 秒でした(6 つを並列に計算したときの値)。多体項や斜めのシェルがある模様ほど遅くなります。

---

## kT の選び方

この設定の範囲では、どの模様も kT=3 と kT=4 の両方で、目的の模様が育ちました。違いは形と量です。

| | kT=4 | kT=3 |
|---|---|---|
| 形 | 詰まった塊 | 枝分かれした形(樹枝状) |
| 結晶の量(10000 ステップ) | 少なめ(720〜950) | 多め(870〜980) |
| 局所判定の窓 | 多い(判定しやすい) | 少ない(数個のこともある) |

- **模様をきれいに見たい、判定を確かめたい**ときは kT=4 がおすすめです。
- **早く大きく育てたい**ときは kT=3 にします。ただし枝が細く、局所判定の窓が少なくなります。
- 斜め縞は、ほかの模様より結合が強いため(1 マスあたりのエネルギーが低い)、同じ kT でもよく育ちます。

これは乱数シード 1 での結果です。シードを変えると、形や細かい数値は変わります。傾向を確かめるときは、複数のシードで比べてください([sweep.md](sweep.md))。

---

## パラメータの解釈(現段階の考察)

定義は各説明書にあります。ここでは、物理的にどう読めるかを、現段階の考察として一言ずつまとめます。実験や理論との対応を確かめたものではありません。

| パラメータ | 解釈 |
|---|---|
| `kT` | 熱エネルギーの大きさ。結合エネルギー $\lvert E\rvert$ との比 $\lvert E\rvert/kT$ が、付いた粒子がどれだけ離れにくいかを決める。小さいと拡散律速の成長(樹枝状)に、大きいと表面で組み替えが起きる平衡に近い成長(緻密)に近づく |
| `C` | 並び方の好み(秩序化エネルギー)の強さ。合金の規則化エネルギーや Ising 模型の相互作用 $J$ に当たり、$C/kT$ が大きいほど模様が整いやすい |
| `alpha`, `K`(ヒュッケル則) | 並び方によらない結合の強さ(凝集エネルギー)。結晶がどれだけ育ちやすいかを決める |
| `delta_mu` | 溶液の過飽和度。成長の駆動力 |
| `K`(多体項) | ペアの和では表せない、複数の原子の協同的な効果の強さ。実際の物質では、電子状態による多体相互作用や局所的なひずみなどに当たりうる。合金のクラスター展開の多体項(有効クラスター相互作用)と同じ形 |
| `dist` | 理想的な模様からのずれの大きさ。秩序の不完全さ(欠陥、表面の乱れ、ドメイン境界)をまとめて表す。0 に近いほど、1 種類の模様がよくそろった単一の領域に近い |
| 局所判定の割合 | 同じ構造の向きや位相の違う領域(バリアント、双晶のようなもの)が、どれだけの比率で混ざっているか |

---

## 模様ごとの注意

### 2×2 市松
ペアの相互作用だけ(`CLUSTERS = []`)では、2×2 市松と 2 つの斜め縞が同じエネルギーになり、混ざって育ちます。2×2 の多体項を `K>0` で入れて、斜め縞を不利にします([model.md](../model.md#ペア相互作用だけでは-22-市松を選べない))。

### 斜め縞の混在
`K<0` にすると斜め縞が有利になりますが、`\` と `/` の間には差がないので、両方の向きの領域が混ざって育ちます。全体の判定は `\` と `/` が打ち消し合って `checker2` になるので、局所判定と画像で確かめてください([analysis.md](../analysis.md#斜め縞の両向きが混ざると22-市松と区別できない))。

局所判定の `checker2` の数%は、`\` と `/` の境界の窓です。

### 斜め縞を 1 方向だけにする
`dstripe2` / `dstripe2r` を使います。縦横の模様のプリセット(`vstripe2` など)の `angle_deg` を 45° にしても、斜めの模様にはなりません([model.md](../model.md#45-で方向の区別が消える))。

### 2 列・2 行の縞
1 列の縞より dist がやや大きく(0.1〜0.15)、局所判定に `disordered` などが少し混ざります。表面の乱れや、1 列ずれた領域の境界が原因と考えられます。

---

## 用意されていない模様

`checker3`(3×3 市松)のように、種の模様や判定の候補にはあっても、プリセットがない模様があります。自分で相互作用を設計する手順は [design.md](design.md) にあります。
