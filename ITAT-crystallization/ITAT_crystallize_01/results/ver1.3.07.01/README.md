# ver1.3.07.01 の主な結果: ユニットセル認識、ver1.3.03〜1.3.06 の見直し

元のファイルは同じ版の `tools/audit/results/` にあり、ここにあるのはその写しです。経緯と結論は [LOG_ver1.3.md](../../docs/history/LOG_ver1.3.md) を参照してください。

## 主な結論(画像で確認済み)
見直し(1554 回を画像と照合): 集計の誤りなし。模様の選択と形(詰まり方)は別々に変わる。ユニットセル認識は、セルの大きさの窓で完全 / 欠損ありを分け、位相を記録する。

## ファイル
- `audit_rows_morphology.csv`: 見直しの形の指標(1 行 = 1 回)
- `condition_means_all.csv`: ver1.3.03〜1.3.06 の全 53 条件の平均(各版の `summary/condition_means.csv` をまとめたもの)
- `images/audit_sheet1.png`・`audit_sheet2.png`: 条件 × seed の一覧、`audit_big1.png`: 代表 6 枚、`audit_Ls4_seed1_zoom.png`: H8 L κ=4 seed 1 の拡大
