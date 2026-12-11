# ver1.3.03 の主な結果: H2(拡散の向き)への作用

元のファイルは同じ版の `recipes/candidates/output/h2_t1/` にあり、ここにあるのはその写しです。経緯と結論は [LOG_ver1.3.md](../../docs/history/LOG_ver1.3.md) を参照してください。

## 主な結論(画像で確認済み)
関係表 R(\)で \ の模様を選んだ(D ≈ +1.9)。対照 B は向きを選ばない。

## ファイル
- `h2_t1_summary.csv`: 全回(1 行 = 1 条件 × 1 seed)
- `condition_means.csv`: 1 行 = 1 条件(seed の平均)。計算の結果に、ver1.3.07.01 の見直しで加えた形の指標(full4、続く長さ、外接長方形の中の割合)をつないでいます。窓の判定(f_\*)は `windows` が 15 未満の条件では使えません。
- `images/T1_baseline_seed8_final.png`: 基準 T1(作用なし)の最終状態の例
