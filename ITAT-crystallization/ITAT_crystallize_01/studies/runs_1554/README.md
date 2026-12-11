# studies/runs_1554 — ver1.3.03〜1.3.06 の 1554 回の分析(ver1.3.07.08)

既存の計算結果(最終画像 `*_final.png` と `summary.csv`)を読んで分析します。結晶成長の計算はしません。計算結果は `data/runs_1554/` にあり、読むだけです(元は各版の `recipes/candidates/output/`)。

| 版 | 作用 | フォルダ | 回数 |
|---|---|---|---|
| 1.3.03 | H2(拡散の向き) | `data/runs_1554/h2_t1` | 270 |
| 1.3.04 | H6(付着の確率、関係表 R) | `data/runs_1554/h6_t1` | 390 |
| 1.3.05 | H6 + 絶対座標の T(L = hstripe2、D_abs = dstripe2、N = ランダム) | `data/runs_1554/h6_field_t1` | 540 |
| 1.3.06 | H8(脱離の確率) | `data/runs_1554/h8_t1` | 354 |

## 実行
    python studies/runs_1554/analyse_runs.py [--workers 12]   # 1 回ごとの表(約 35 秒)
    python studies/runs_1554/plot_runs.py                     # 条件ごとの表と図
出力は `studies/runs_1554/output/`。

## 1 回ごとの表 runs.csv の主な列
- 条件: `version`、`action`、`condition`、`seed`、`s_*`(summary.csv の列)、`m_*`(`tools/audit/results/audit_rows.csv` の形の指標。full4 = 4 方向とも結晶の粒子の割合など)
- 大きさ: `n_sites`、`sqrt_n`、`bbox_h`・`bbox_w`
- 模様の判定: `pattern`、`dist`、`o_*`(6 指標)、`D_img`(画像から計算し直した D)
- ユニットセル: `gm_{模様}_Mmax`・`Mspread`(盤全体方式)、`uc_*`(局所窓)
- フーリエ: `n_peaks`、`top_lambda`、`Q2`・`Q4`、`W_{模様}`、`B_diag`(\ と / のバランス)
- 模様ごと(基本の 8 模様すべて):
  - `{模様}_G0`・`G2`・`G5`: Γ_raw(r)
  - `{模様}_xi_B`・`why_B`・`cause_B`: ξ_50_raw(終端 B、主)
  - `{模様}_cm_*`: ξ_50_corr_mean(終端 B、補助)
  - `{模様}_xi_A`: 終端 A(参照)
  - `{模様}_r_c`・`r_cap`・`rec_ref`・`r_q80`・`chance_B`
  - `{模様}_L_min`
- 8 模様すべてを記録するのは、後で比べる模様を増やしても計算し直さずに済むようにするためです。ある模様の ξ_50 があっても、その模様の領域が実際にあるとは限りません(その模様の位置での強度の回復を測っただけ)。読むときは dstripe2(\)、dstripe2r(/)、hstripe2(L の T)を中心にします。

## 測定下限の目安 L_min(条件つきの推定)
L_min = c · k · N / r_c。厳密な検出限界でも、実際の領域の大きさでもありません。盤ごとに解析できるかの目安です。

| 記号 | 意味 | 値・求め方 | 元 |
|---|---|---|---|
| N | 盤の一辺 | 100 | |
| r_c | 偶然の水準の半径(Γ_chance が初めて 0.1 を超える直前の距離、点の単位)。結晶のマスクと模様だけで決まる | `fourier_xi.chance_radius` | この盤 |
| c | L / ξ_50 | 0.44(等方的な領域。位相ランダムの帯などでは 0.21〜0.35 で当てはまらない) | ver1.3.07.07 |
| k | r_q80 / r_50 の中央値(回復の 8 割に届く距離 / 半回復の距離) | 1.80(四分位 1.62〜2.05、1200 枚) | `data/reference/verify_xi_boards.csv`(ver1.3.07.07 の `checks/fourier/output/verify_xi/boards.csv` の写し。raw、全面の領域、タイル・ボロノイ、終端 A の判定 ok、L = 4〜25)。`output/meta.json` に記録 |

導き方: r_50 ≈ c·N / L、r_q80 ≈ k·r_50。r_q80 > r_c(chance_limit)になるのは L < c·k·N / r_c。

## 集計用の区分(plot_runs.py。読むための目安で、新しい指標ではない)

| 区分 | 条件 | 意味 |
|---|---|---|
| aligned | Γ_raw(0) ≥ 0.5(暫定)で、終端 B で回復がない | 粒子の種類の割り当てが、その模様の 1 つの位相に従う |
| domains | 終端 B の判定 ok、cause_B = ok | 位相のずれた領域があり、ξ_50 が測れた |
| chance | cause_B = chance_limit | その模様がないか、領域が L_min より小さい(区別できない) |
| weak | それ以外 | その模様は弱いか、ない |

Γ は同じ占有に完全な構造を埋めた盤と比べるので、形(樹枝状など)を打ち消します。aligned は連続した層や縞が目に見えることではありません。形は `m_full4` などと画像で見ます。

## 確認(checks.csv)
- 1554 回すべてで、画像から読み戻した結晶の数と D が summary.csv と一致(向きの確認を兼ねる)。
- 1.3.03 と 1.3.04 の基準(同じ seed の 30 回)で、画像から出したすべての列が一致。
- 1554 回すべてが audit_rows.csv と対応がつく。
- テスト: `tests/test_runs_1554.py`(読み戻しと結合だけ)。
