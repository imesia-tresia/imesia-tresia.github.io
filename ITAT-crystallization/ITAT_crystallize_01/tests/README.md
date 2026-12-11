# tests(正しく動くかの確認)

ここには「コードが約束どおりに動くか」を確かめるテストだけを置きます。傾向を調べるための計算(条件を振る、人工の盤で指標を比べる)はテストではないので、[experiments/](../experiments/README.md) と [checks/](../checks/README.md) に置きます。

## 動かし方

自動では動きません。コードを変えたあとに、版のフォルダで手で実行します(全部で 30 秒ほど)。

```powershell
python -m unittest discover tests                          # 全部
python -m unittest discover tests -p "test_fourier.py"     # ファイル単位
```

最後に `OK` と出れば全部通っています。1 つでも失敗すると `FAILED` と、失敗したテストの名前が出ます。

## 何を確かめているか

| ファイル | 対象 | 確かめること |
|---|---|---|
| `test_physics.py` | 計算本体 | 局所エネルギー = 全エネルギーの差、プリセットで最も低い模様、metropolis の確率の比、乱数シードでの再現、粒子数の保存 |
| `test_coordinates.py` | 計算本体 | 座標の約束(x 右・y 上)、種の位置と向き、画像の上下反転 |
| `test_io.py` | 保存 | TIF・JSON・PNG・実行条件ファイルの保存と読み戻し |
| `test_actions.py` | 作用点 | 作用なしで基準 Tresia(ver1.3.01)と完全に同じ結果(golden)、作用の呼ばれ方、作用の乱数が本体の乱数に触れないこと |
| `test_candidates_*.py` | H2・H6・H8・絶対座標型の作用 | 強さ 0 で golden と一致、確率の変え方の式、観察が計算を変えないこと |
| `test_batch.py` | 並列実行 | 順に実行しても並列でも結果が同じ、失敗した回の記録 |
| `test_analysis.py` | 6 指標・模様の判定 | 理想的な模様の判定、局所判定の窓 |
| `test_unitcell*.py` | ユニットセル照合 | セルの登録と向き、位相の数、理想構造で完全一致、分母、偶然の水準、隣への続き方、盤全体方式 |
| `test_fourier.py` | フーリエ解析 | Parseval の等式、対称性と向き、前処理の記録 |
| `test_fourier_features.py` | フーリエ空間の特徴 | 基本 8 模様のピークの位置、重み W、Q2・Q4、リングの半径、局所スペクトル |
| `test_fourier_disorder.py` | 比べる相手の盤との比較 | 配分表の 4 領域が重ならず和が 1、完全な構造ならどの形でも Γ_raw ≈ 1(位相の平均で厳密に 1)、ランダム空孔で Γ_raw の平均が 1 に近い、逆位相の半々で Γ(0) = 0 と予測の一致、負の値と valid の理由、b_far |
| `test_fourier_breadth.py` | 積分幅・回復の距離 | 占有で窓を全部にすると β = 1/√n、完全な全面で β = 1/N、長方形で β_x = 1/Lx・β_y = 1/Ly、β² の比 = Γ_raw(r)/Γ_raw(0)、整数の r で gamma_profile と一致、回復の距離の補間と判定 |
| `test_fourier_xi.py` | ξ_50 の終端の選び方 | r_50 の一括計算と recovery_distance の一致、Γ_chance の半径、上限、C の解(R = κ·r_50(R)、初期値によらない、2 段の曲線で 2 つの解、回復なし・上限)、原因の区分、A と旧定義の一致 |
| `test_runs_1554.py` | 1554 回の読み戻しと結合(studies/runs_1554) | 1554 回の一覧と重なりのない組、読み戻した結晶の数と D が summary と一致(向き)、ver1.3.06 がパスに残らない、形の指標との対応。過去の版の出力がなければ飛ばす |

- `helpers.py`: 理想的な模様を作るなどの共通の道具。
- `golden_cases.py`、`golden/`: 基準 Tresia の最終状態。作り直すと「基準」が変わるので、通常は作り直しません。
