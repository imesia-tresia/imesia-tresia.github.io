# ライセンス

このリポジトリには、性質の異なるファイルが含まれています。リポジトリ全体に一つのライセンスを適用するのではなく、ファイルの種類と場所ごとに、次のライセンスを適用します。

## 適用範囲の一覧

| 対象 | 主な場所 | ライセンス |
| --- | --- | --- |
| ホームページの文章、説明文、オリジナルの図・画像などのコンテンツ | `content/` | Creative Commons Attribution 4.0 International（CC BY 4.0） |
| 自作のプログラム、スクリプト、設定、スタイルなどのソースコード | `assets/`、`layouts/`、`layouts_backup/`、`archetypes/`、`hugo.toml`、`.github/workflows/` | MIT License |
| 結晶成長シミュレーション `ITAT_crystallize_01` とその関連ファイル | `ITAT-crystallization/` | 同フォルダの README とライセンスファイルに記載された範囲に従う（下記） |
| Hugo、Hextra などの第三者ソフトウェアとその構成要素 | `themes/hextra/` など | それぞれのライセンスに従う（下記） |

## コンテンツ：CC BY 4.0

`content/` 以下の文章、説明文、表、オリジナルの図・画像などには、[Creative Commons Attribution 4.0 International（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/) を適用します。

CC BY 4.0 のもとでは、出典を表示することを条件に、改変、再配布、商用利用を含めて自由に利用できます。出典は、例えば「Imesia-Tresia、https://imesia-tresia.org」のように、著作者名とページの所在を示してください。改変した場合は、改変したことも示してください。

ライセンス本文は、`ITAT-crystallization/` に置いている [LICENSE-CC-BY-4.0.txt](ITAT-crystallization/LICENSE-CC-BY-4.0.txt)、または上記の Creative Commons の公式ページを参照してください。

コンテンツの中で引用している他者の文章や作品名などは、この CC BY 4.0 の対象ではありません。それらの権利は、それぞれの権利者に帰属します。

## ソースコード：MIT License

自作のプログラム、スクリプト、テンプレート、スタイルシート、設定ファイルなどのソースコードには、MIT License を適用します。

MIT License のもとでは、著作権表示とライセンス本文を保持することを条件に、使用、複製、改変、結合、公開、頒布、再許諾、販売を含めて自由に利用できます。

ライセンス本文は、リポジトリ直下の [LICENSE-MIT.txt](LICENSE-MIT.txt)（MIT License、Copyright (c) 2026 Imesia-Tresia）を参照してください。`ITAT-crystallization/LICENSE` は、引き続き `ITAT-crystallization/` 内のファイルに対するライセンスです。

ただし、これらのディレクトリに含まれる第三者の著作物や、他のライセンスに従う必要があるファイルは対象外とし、それぞれのライセンスに従います。

`layouts/` と `layouts_backup/` のテンプレートには、テーマ Hextra のテンプレートを元に改変したものが含まれます（例：`layouts/_partials/sidebar.html`、`layouts/_partials/utils/headings.html`）。これらのうち Hextra に由来する部分は、Hextra のライセンス（下記）に従います。本リポジトリの MIT License が適用されるのは、こちらで加えた改変部分です。改変したファイルにも Hextra の著作権表示とライセンス条件は引き継がれるため、その表示を下の「Hextra のライセンス表示」に掲載しています。

## `ITAT-crystallization/` 以下

`ITAT-crystallization/` 以下のファイルについては、同フォルダの [README](ITAT-crystallization/README.md#ライセンス) とライセンスファイル（[LICENSE](ITAT-crystallization/LICENSE)、[LICENSE-CC-BY-4.0.txt](ITAT-crystallization/LICENSE-CC-BY-4.0.txt)）に記載された適用範囲を、そのまま維持します。この `LICENSES.md` は、その内容を変更するものではありません。両者の記載が食い違うように見える場合は、同フォルダの README とライセンスファイルを優先してください。

参考として、現時点の README では、ソースコード（`*.py`）に MIT License、データ・図・文書（計算結果、画像、CSV、説明書など）に CC BY 4.0 を適用しています。

## 第三者ソフトウェア

第三者のソフトウェアとその構成要素は、それぞれのライセンスに従います。本リポジトリのライセンスによって、これらを再許諾することはありません。

- **Hextra**（`themes/hextra/`、Git サブモジュール）：同ディレクトリの [LICENSE](themes/hextra/LICENSE) によれば MIT License（Copyright (c) 2023 Xin）です。サブモジュールの参照先は、Hextra をフォークしたリポジトリ（https://github.com/imesia-tresia/hextra）です。
- **Hugo**：サイトの生成に使う静的サイトジェネレーターです。このリポジトリには含まれていません。ライセンスは Hugo の配布元で確認してください。
- **Hextra が利用するライブラリ**：KaTeX、FlexSearch、Mermaid など、Hextra がページの表示時に読み込むライブラリがあります。これらはそれぞれのライセンスに従います。個々のライブラリのライセンスは、このリポジトリでは確認していません。
- **GitHub Actions のアクション**：`.github/workflows/` のワークフローが利用するアクションは、それぞれのライセンスに従います。このリポジトリでは個々のライセンスを確認していません。

## Hextra のライセンス表示

`layouts/` と `layouts_backup/` に含まれる Hextra 由来の部分には、次のライセンスが適用されます（`themes/hextra/LICENSE` より転載）。

```text
MIT License

Copyright (c) 2023 Xin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 対象外のもの

公開リポジトリに含まれないファイル（`.gitignore` で除外している原稿やエージェント用のファイルなど）は、この `LICENSES.md` の対象ではありません。
