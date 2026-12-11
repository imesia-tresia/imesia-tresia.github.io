# data — 計算結果の原データ

ここにあるのは、開発の各版で計算した結果の写しです。**原データとして読むだけにし、スクリプトからは書き込みません。** 計算をやり直すときの出力は `experiments/candidates/output/` にできます。

## runs_1554/ — 結晶成長の計算結果

### 本解析の対象(計 1554 回)

`studies/runs_1554/` の分析と、ver1.3 の結論に使ったものです。

| フォルダ | 元の場所 | 作用 | 条件 × seed | 回数 |
|---|---|---|---|---|
| `h2_t1/` | `ver1.3.03/recipes/candidates/output/h2_t1/` | H2(拡散の向き): 関係表 R(C)、対照(B)、基準。κ = 0.5〜4 | 9 条件 × 30 seed | 270 |
| `h6_t1/` | `ver1.3.04/recipes/candidates/output/h6_t1/` | H6(付着の確率): 関係表 R(Cs・Cx)、対照(Bs)、基準。κ = 0.5〜4 | 13 条件 × 30 seed | 390 |
| `h6_field_t1/` | `ver1.3.05/recipes/candidates/output/h6_field_t1/` | H6 + 絶対座標 T(D_abs、L、N)。基準は h6_t1 と同じ計算なので含めない | 18 条件 × 30 seed | 540 |
| `h8_t1/` | `ver1.3.06/recipes/candidates/output/h8_t1/` | H8(脱離の確率): E0(観察だけ。2 条件 × 12 seed)、L 保護型・L 増減型・N 増減型(11 条件 × 30 seed) | 13 条件 | 354 |

### 追加の参考実験(1554 回には含めない)

| フォルダ | 元の場所 | 内容 | 回数 |
|---|---|---|---|
| `h2_drift/` | `ver1.3.03/recipes/candidates/output/h2_drift/` | H2 A(一様な向きの偏り)。same / opposite × ε = 0.5、1 と基準(各 10 seed) | 50 |
| `h2_drift_weak/` | `ver1.3.03/recipes/candidates/output/h2_drift_weak/` | H2 A の弱い偏り。same / opposite × ε = 0.005、0.01、0.02(各 10 seed) | 60 |

### 各フォルダの中身

| ファイル | 内容 |
|---|---|
| `summary.csv` | 1 行 = 1 回。結晶の数、D、窓の判定、6 指標など |
| `<条件>_seed<N>_final.png` | 最終の盤面(4×4 ピクセル = 1 マス。`tools/audit/audit.py` の `load_display` で盤面に読み戻せる) |
| `<条件>_seed<N>_initial.png` | 初期の盤面 |
| `<条件>_seed<N>_conditions.txt` | 設定・乱数シード・環境・結果の記録。同じ設定と seed で計算し直すと同じ結果になる |
| `run_info.txt`、`detach_hist.csv` | `h8_t1/` だけ。実行の記録(並列数・時間など)と、脱離の記録の分布 |

記録の「プログラム」の行には、計算した当時のフォルダ(`C:\vscodes\imesia\codes\ver1.3.0X`)が書かれています。記録としてそのまま残しています。

## reference/ — 解析が参照する表

| ファイル | 元の場所 | 使う所 |
|---|---|---|
| `verify_xi_boards.csv` | `ver1.3.07.07/checks/fourier/output/verify_xi/boards.csv` | `studies/runs_1554/analyse_runs.py`(測定下限 L_min の係数 k) |
| `stage3_boards.csv` | `ver1.3.07.06/checks/fourier/output/verify_disorder/stage3/boards.csv` | `checks/fourier/verify_xi.py`(以前の段階との一致の確認) |
