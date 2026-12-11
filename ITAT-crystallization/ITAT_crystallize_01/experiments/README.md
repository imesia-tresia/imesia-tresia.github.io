# experiments(研究の本計算: 結晶を育てる)

実際に結晶成長を計算し、結果を `summary.csv` にまとめるスクリプトです。たくさんの条件 × seed を並列で回します(1 回の実行で 30 分ほど)。

| スクリプト | 内容 | 結果を出した版 |
|---|---|---|
| `candidates/h2_t1.py` | H2(拡散の向き)への作用 | ver1.3.03 |
| `candidates/h2_drift.py` | H2 の一様な偏り(対照) | ver1.3.03 |
| `candidates/h6_t1.py` | H6(付着の確率)への作用、関係表 R | ver1.3.04 |
| `candidates/h6_field_t1.py` | H6 への絶対座標型 T | ver1.3.05 |
| `candidates/h8_t1.py` | H8(脱離の確率)への作用 | ver1.3.06 |
| `bench/bench_workers.py` | 並列数ごとの速さの測定 | ver1.3.05.5 |

- 並列数は `--workers N`(標準 12、PC 操作中は 8、使っていないときは 16)。
- 出力は各フォルダの `output/` にできます。1554 回の計算結果は [data/runs_1554/](../data/README.md)、版ごとの主な結果は [results/](../results/README.md) にあります。

## run.py との違い

| | `run.py` | `experiments/` |
|---|---|---|
| 目的 | 1 回だけ計算して様子を見る | 条件 × seed を並べて比べる |
| 条件 | ファイルを書き換える | スクリプトの中の表 |
| 既定の設定 | checker2 プリセット、kT = 3.5、多体項なし | 基準の設定 T1: checker2 プリセット + 4 体項 K = −3、kT = 3 |
| Imesia の作用 | `actions=[]` に書けば使える(既定はなし) | 条件ごとに作用を組み立てる |
| 並列 | なし | あり(`simulation/batch.py`) |
| 結果 | 画像・動画・実行条件ファイル | `summary.csv`(結晶の数、D、窓の判定、6 指標など)と最終画像 |
