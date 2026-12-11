# ITAT-crystallization

**English summary**

This folder collects crystal growth simulations that apply ITAT (Imesia–Tresia Action Theory, 象造遷造作用論) to a model of crystal growth. Each version is kept in its own folder (`ITAT_crystallize_01`, `ITAT_crystallize_02`, ...). A new version is derived from an earlier one, and earlier versions are kept unchanged together with their code, data and results. It is part of the repository of the project website; the theory and an overview of the simulations are on the website: https://imesia-tresia.org/en/

The documentation is written in Japanese.

---

## これは何か

象造遷造作用論(ITAT)を結晶成長のモデルに当てはめ、象造作用を確率の変調として実装して、結晶成長にどのような変化が生じるかを探るための計算コードとデータです。このフォルダは、ホームページのリポジトリ(imesia-tresia/imesia-tresia.github.io)の一部として公開しています。

理論の説明と、シミュレーションの概要・主な結果は、ホームページにあります。

- 理論: https://imesia-tresia.org/theory/
- モデル: https://imesia-tresia.org/applications/models/
- シミュレーション: https://imesia-tresia.org/applications/simulations/

## バージョンの構成

バージョンごとに独立したフォルダを置きます。新しいバージョンは前のバージョンから派生させて作り、前のバージョンのコード・データ・結果はそのまま残します。各フォルダは単独で動き、使い方はそれぞれの README にあります。

| フォルダ | 内容 | 状態 |
|---|---|---|
| [ITAT_crystallize_01](ITAT_crystallize_01/README.md) | 正方格子の上の 2 種類の粒子 A・B による結晶成長モデルと、象造作用の試験的な実装(作用点 H2・H6・H8、関係表 R と絶対座標 T)。1554 回の計算結果と、その分析を含む | 公開 |

## 位置付け

ここにある計算は、ITAT の作用機構を実証するものでも、作用の分類を確立するものでもありません。特定の結晶模様が形成されやすい結晶成長モデルを整え、そこに象造作用を試験的に組み込んで、結晶成長への影響を探索している段階の記録です。

## ライセンス

このフォルダ(`ITAT-crystallization/`)の中のすべてのバージョンに、次のライセンスを適用します。ホームページのほかのファイルには適用しません。

| 対象 | ライセンス | ファイル |
|---|---|---|
| ソースコード(`*.py`) | MIT License | [LICENSE](LICENSE) |
| データ、図、文書(計算結果、画像、CSV、説明書など) | Creative Commons Attribution 4.0 International(CC BY 4.0) | [LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt) |

CC BY 4.0 のもとでは、出典を表示すれば、改変・再配布・商用利用を含めて再利用できます。出典の表示は、例えば「ITAT-crystallization(Imesia-Tresia)、https://github.com/imesia-tresia/imesia-tresia.github.io/tree/main/ITAT-crystallization」のようにしてください。

バージョンごとに利用条件を変える場合は、この表とそのバージョンの README に明記します。
