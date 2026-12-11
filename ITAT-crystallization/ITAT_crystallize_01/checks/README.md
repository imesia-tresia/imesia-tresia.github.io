# checks(解析手法の確かめ: 人工の盤で指標を調べる)

結晶成長は計算せず、答えの分かっている人工の盤(理想構造、乱れを入れた盤、ランダムな盤、実際の結晶の形に人工の A/B を埋めた M の盤)に解析の関数を当てて、指標がどう振る舞うかを調べます。テストと違い、合否ではなく傾向と限界を調べるためのものです。

| スクリプト | 内容 | 作った版 | 時間 |
|---|---|---|---|
| `unitcell/verify_cells.py` | ユニットセル認識の検証(基本 8 模様) | ver1.3.07.02、03.5 | 数秒 |
| `unitcell/compare_methods.py` | 盤全体方式と局所窓方式の比較 | ver1.3.07.03、03.5 | 約 1 分 |
| `unitcell/signatures_table.py` | 6 指標の理想値の基準表 | ver1.3.07.03 | 数秒 |
| `fourier/fourier_demo.py` | 2 次元フーリエ解析の動作確認 | ver1.3.07.04 | 数秒 |
| `fourier/verify_features.py` | フーリエ空間の特徴の検証 | ver1.3.07.05 | 約 10 秒 |
| `fourier/verify_disorder.py` | 乱れ・有限の大きさ・領域・形の影響(比べる相手の盤との Γ(r)、b_far、強度の配分表)。第 1 段階。盤は `make_disorder.py`、図は `plot_disorder.py` | ver1.3.07.06 | 約 1 分 |
| `fourier/verify_width.py` | ピークの幅(既存の `peak_width`)の検証: σ_peak、占有の幅 σ_occ、比 ρ と r・N・形・領域。第 2 段階。図は `plot_width.py` | ver1.3.07.06 | 約 15 秒 |
| `fourier/verify_breadth.py` | 積分幅 β・Γ_raw(r) の回復の距離 ξ・向きごとの幅の比較(`analysis/fourier_breadth.py`)。第 3 段階。図は `plot_breadth.py` | ver1.3.07.06 | 約 30 秒 |
| `fourier/verify_xi.py` | ξ_50 の終端(A: 0.25·N、B: 偶然の水準、C: 自己無撞着)の比較と、模様(5 種)・形態・点の乱れによる違い、係数 c(`analysis/fourier_xi.py`)。図は `plot_xi.py` | ver1.3.07.07 | 約 70 秒 |

- 出力は各フォルダの `output/` にできます。過去の結果は [results/](../results/README.md) の、作った版のフォルダにあります。
- M の盤は、過去の版の最終画像(ver1.3.03 T1 基準、ver1.3.06 H8 L)を `tools/audit` の `load_display` で読み戻して作ります。
