# ver1.3.06 の主な結果: H8(脱離の確率)への作用、絶対座標型 T

元のファイルは同じ版の `recipes/candidates/output/h8_t1/` にあり、ここにあるのはその写しです。経緯と結論は [LOG_ver1.3.md](../../docs/history/LOG_ver1.3.md) を参照してください。

## 主な結論(画像で確認済み)
L で粒子ごとの割り当ては T に従ったが、結晶は樹枝状で横しまはない(「横しま」は取り消し済み)。

## ファイル
- `h8_t1_summary.csv`: 全回
- `h8_t1_detach_hist.csv`: 脱離の記録(1 回 × q ごとに 1 行)
- `condition_means.csv`: 1 行 = 1 条件(seed の平均)。計算の結果に、ver1.3.07.01 の見直しで加えた形の指標(full4、続く長さ、外接長方形の中の割合)をつないでいます。窓の判定(f_\*)は `windows` が 15 未満の条件では使えません。
- `images/H8_L_scale_k4_seed1_final.png`: L 増減型 κ=4 seed 1 の最終状態
