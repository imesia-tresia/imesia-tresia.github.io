---
title: "擬似拡張ヒュッケル則"
weight: 5
---

## 位置づけ

相互作用表は手で書くこともできますが、方向とシェルの数だけ値が必要で、模様との関係も見えにくくなります。そこで、少数のパラメータから相互作用表を作る規則を用意しました。分子軌道法の拡張ヒュッケル法（重なりに比例する結合の項）と、p 軌道の向きによる結合の強さの違い（Slater–Koster 型の $\sigma$・$\pi$ の分け方）を、形だけ借りたものです。量子化学の計算をしているわけではないので、「擬似」と呼んでいます。

## 式

**実装**（`simulation/interactions/huckel.py`）

方向 $\mathbf{d}$（長さ $r$）にある種類 $i$ と $j$ のペアのエネルギーを、次の式で決めます。

$$
\varepsilon_{ij}(\mathbf{d}) = R(r)\, K_{\mathrm{H}}\, \frac{\alpha_i + \alpha_j}{2} + C\, z_i z_j\, \tau(\mathbf{d})
$$

$$
R(r) = e^{-(r-1)/r_0}, \qquad
\tau(\mathbf{d}) = \cos^2\theta\ \sigma_{\mathrm{shell}} + \sin^2\theta\ \pi_{\mathrm{shell}}
$$

| 記号 | コードでの名前 | 意味 | 既定値 |
| --- | --- | --- | --- |
| $\alpha_i$ | `alpha` | 種類ごとのサイトエネルギー（負で結合的） | A, B とも $-2.5$ |
| $K_{\mathrm{H}}$ | `K` | 共有結合的な項の係数 | 1 |
| $r_0$ | `decay` | 重なりが距離で減る長さ（減衰長） | 1 |
| $z_i$ | `charge` | 種類ごとの電荷 | A $= +1$、B $= -1$ |
| $C$ | `C` | イオン的な項の強さ | 7.5 |
| $\theta$ | （`angle_deg` から計算） | 方向 $\mathbf{d}$ と軌道の軸のなす角 | |
| `angle_deg` | `angle_deg` | 軌道の軸の向き（$+x$ から反時計回り。0 = 横、90 = 縦、45 = /、$-45$ = \） | 0 |
| $\sigma$, $\pi$ | `sigma`, `pi` | シェルごとの、軸に沿った方向と垂直な方向の重み | |

$K_{\mathrm{H}}$ は、多体の項の $K$ とは別のものです。

### 二つの項の役割

第1項（共有結合的な項）は、AB の値がいつも AA と BB の平均になります。A と B のサイトエネルギーが同じなら、相手の種類によりません。そのため、[ペアの相互作用の分解]({{< relref "/applications/models/interactions" >}}) の $J$ には効かず、結晶全体の結合の強さと、A と B のどちらが付きやすいかだけを決めます。

第2項（イオン的な項）が並び方を決めます。電荷が $\pm 1$ のとき、

$$
J = \frac{\varepsilon_{\mathrm{AA}} + \varepsilon_{\mathrm{BB}} - 2\varepsilon_{\mathrm{AB}}}{4} = \frac{C\,\tau\,(z_{\mathrm{A}} - z_{\mathrm{B}})^2}{4} = C\,\tau
$$

となります。$\tau > 0$ の方向では異種が隣り合うことを好み、$\tau < 0$ の方向では同種が並ぶことを好み、$\tau = 0$ の方向では並び方を気にしません（符号の約束は [相互作用と模様]({{< relref "/applications/models/interactions" >}}) の NOTE を参照）。

### パラメータの効き方

- $\sigma$ と $\pi$ の符号を変えると、軸に沿った方向と垂直な方向で好む関係を変えられます。たとえば第1近接で $\sigma = -1$、$\pi = +1$、軸を縦にすると、縦には同種、横には異種が並ぶ縦縞になります。
- 軸の向きを $\pm 45^\circ$ にしても、第1近接と第2シェルは縦と横の方向しか持たないので、$\cos^2\theta = \sin^2\theta = 1/2$ となり、方向の区別が消えます。斜めの模様の向き（\ と /）を区別できるのは、斜めのシェルだけです。
- $C$ は、並び方を選ぶ強さです。$C$ を大きくするか温度 $kT$ を小さくすると、模様の選択が厳しくなります。

## プリセット

模様ごとに、パラメータの組をプリセットとして用意しています。どれも $\alpha$、$K_{\mathrm{H}}$、電荷は既定値です。

| プリセット | シェル | 軸 | $\sigma$ | $\pi$ | できる模様 |
| --- | --- | --- | --- | --- | --- |
| checker | first | 0 | first: 1 | first: 1 | 市松 |
| vstripe | first | 90 | first: $-1$ | first: 1 | 縦縞 |
| hstripe | first | 0 | first: $-1$ | first: 1 | 横縞 |
| vstripe2 | first, second | 90 | first: $-1$, second: 0 | first: 0, second: 1 | 二列縦縞 |
| hstripe2 | first, second | 0 | first: $-1$, second: 0 | first: 0, second: 1 | 二列横縞 |
| checker2 | first, second | 0 | first: 0, second: 1 | first: 0, second: 1 | 2 × 2 市松（多体の項が必要） |
| dstripe2 | first, second, diagonal | $-45$ | first: 0, second: 1, diagonal: $-1$ | first: 0, second: 1, diagonal: 1 | \ 向きの斜め二列縞 |
| dstripe2r | first, second, diagonal | 45 | 同上 | 同上 | / 向きの斜め二列縞 |

checker2 のプリセットは、ペアの相互作用だけでは 2 × 2 市松と斜め二列縞のエネルギーが同じになります（[相互作用と模様]({{< relref "/applications/models/interactions" >}})）。2 × 2 市松を選ぶには $K > 0$ の、斜め二列縞を選ぶには $K < 0$ の 2 × 2 の多体の項を足します。

> [!NOTE]
> 既定の $C$ は 7.5 ですが、すべての実験に共通の基準の設定 T1（[初期条件]({{< relref "/applications/experiments/initial-conditions" >}})）は checker2 のプリセットを $C = 5$ に変えて使っています。開発用の資料（`docs/model.md`）にある数値の例には $C = 7.5$ のものがあるので、T1 の数値と比べるときは注意してください。

## T1 の値の計算

T1（checker2、$C = 5$）では、第1近接は $\sigma = \pi = 0$ なので $\tau = 0$ で、共有結合的な項だけが残ります。$\varepsilon = R(1) \cdot 1 \cdot (-2.5) = -2.5$ です。第2シェル（距離 2）では $R(2) = e^{-1} \approx 0.368$ なので、共有結合的な項は $-0.92$ です。$\tau = 1$ なので、イオン的な項は同種で $+5$、異種で $-5$ です。合わせて、AA と BB は $+4.08$、AB は $-5.92$ になります。

**解釈**

パラメータの物理的な意味づけは、模様を作るための見立てにとどまります。$\alpha$ や $C$ の値を、実在の物質の値と対応させることはしていません。
