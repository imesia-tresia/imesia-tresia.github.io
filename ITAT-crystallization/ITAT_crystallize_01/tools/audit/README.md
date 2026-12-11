# tools/audit — ver1.3.03〜1.3.06 の見直しに使ったスクリプト

2026-11-26 の見直し(LOG_ver1.3.md「ver1.3.03〜1.3.06 の結果の見直し」)で使ったものを、セッションの一時フォルダからそのまま移した。
計算本体やユニットセル認識とは独立した、既存の結果を再検証するための道具。移すときに中身は変えていない。

| ファイル | 何をするか |
|---|---|
| `audit.py` | 最終画像(`*_final.png`)から結晶を読み戻し、結晶の数と D を `summary.csv` と照合する。形の指標(full4、隣の数、横・縦に続く長さ、外接長方形の中の割合、窓の数)を計算し `audit_rows.csv` に書く。`load_display` は画像の読み戻し |
| `montage.py` | 条件 × seed の一覧画像(sheet1.png、sheet2.png) |
| `big.py` | 代表 6 枚の拡大画像(big1.png) |
| `ascii.py` | 結晶の配置を文字(A / b / .)で並べ、縞の向きを確かめる |
| `smoke8.py` | `experiments/candidates/h8_t1.py` を短く(300 ステップ)動かす確認(ルートで実行) |
| `xver.py` | ver1.3.06 の attach.py 整理の前後で、同じ条件の盤面が一致するかをハッシュで比べる(`python xver.py <版のフォルダ>`) |

`results/` には、見直しのときの出力(`audit_rows.csv`、一覧画像、`Ls4_seed1.npy`)を置いた。

ITAT_crystallize_01 にまとめたときの変更
- `audit.py` は `data/runs_1554/` を相対パスで読み、このパッケージの `simulation/` を使う。以前は過去の版の `output/` を絶対パスで読み、`ver1.3.06` の `order.py` を使っていた。`order.py` は ver1.3.06 と同じ内容で、出力の `audit_rows.csv` は `results/audit_rows.csv` と 1 バイトも違わないことを確かめた。
- `inspect8.py`・`zoom8.py` は入れていない。当時の一時フォルダの絶対パスを読み書きする、使い捨てのスクリプトだったため。その出力(`results/Ls4_seed1.npy`、`Ls4_seed1_zoom.png`)は残している。
- `audit.py`・`montage.py`・`big.py` は、出力をスクリプトと同じフォルダに書く(`results/` ではない)。
- `xver.py` は `python tools/audit/xver.py <フォルダ>` で、そのフォルダのコードで計算した盤面のハッシュを出す。2 つのフォルダで出して比べる。
