# ver1.3.07.03.5 の主な結果: 基本 8 模様の登録とユニットセル照合の再検証

元のファイルは同じ版の `recipes/unitcell/output/` にあり、ここにあるのはその写しです。経緯と結論は [LOG_ver1.3.md](../../docs/history/LOG_ver1.3.md) を参照してください。

## 主な結論(画像で確認済み)
幅 1 のセルは列の中しか見ない。横のつながりは向きごとの `cont_c` に出る。盤全体方式は逆位相の領域で打ち消し合う。H8 L の見た目は「樹枝状の形 + 行ごとの割り当て」で再現できた。

## ファイル
- `cross_table_frac_exact.csv`: 理想構造(行)にセル(列)を当てたときの完全一致の割合(8×8)
- `verify_cells/A〜H.csv`: verify_cells.py の検証の表
- `compare_methods_rows.csv`: 盤全体方式と局所窓方式の比較(I〜M の盤)
- `signatures_6indices.csv`: 6 指標の理想値の基準表
- `images/`: 認識の図(位相ごとに色分け)。`compare_sheet_M.png` は実際の結晶の形に理想構造を埋めた対照
