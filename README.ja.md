# 林本丸セレクションハンドブック — 静的サイト v1

言語：[English](README.md) · [繁體中文](README.zh-Hant.md) · [Bahasa Indonesia](README.id.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md)

Python 3 の標準ライブラリだけで動く静的ジェネレーターです。追加パッケージもネットワーク呼び出しもありません。この README 自体はサイトを公開しません。

```
toddler-vehicle-handbook/
├── site.json                 共通設定：言語、base_path、絵本、紹介URL
├── locales/<lang>.json       サイト名、分類、画面の文言、絵本ページの説明
├── build.py                  ジェネレーター（build / --prod / new / next / check）
├── assets/                   style.css、calc.js、picture-books/<slug>/ の共有画像とPDF
├── content/
│   ├── PLAN.md               30ページ計画。状態欄は todo/done
│   └── <lang>/<category>/<slug>.md
├── README*.md                五言語のこの案内
├── deploy-templates/         GitHub Pages の流れ（未使用のテンプレート）
└── public/                   ビルド出力（git では無視。作り直せる）
```

言語：`zh-Hant`（既定。元のURLを維持）、`en`、`id`、`ja`、`pt-BR`。

Pages を開いたあとのURL：`https://debbyyuan0715.github.io/toddler-vehicle-handbook/`
ほかの言語：`/en/`、`/id/`、`/ja/`、`/pt-BR/`。

絵本の画像とPDF見本は `assets/picture-books/` に一度だけ置きます。ジェネレーターは言語ごとに説明ページを書き、どの言語ページも同じ共有ファイルを指します。

## 新しいページを1枚足す（五言語すべて）

1. `python3 build.py next` -> `content/PLAN.md` の次の `todo` 行を表示します。
2. `python3 build.py new --category <cat> --slug <slug> --title "<題名>"` -> 各言語フォルダに下書きを作ります。
3. まず公式情報（標準検験局、TCC／ttrd.org.tw、衛生福利部、国民健康署、CPSC）を調べ、そのあと信頼できる二次情報を見ます。
   - 数字は必ず掲載した出典にあるものだけ。二つの出典が食い違うときは両方書き、そう伝えます。
   - 確認できないことは、その言語で「未確認」と書き、埋めません。
   - 検索数、価格、使用感は作りません。
   - 先に繁体字中国語で書き（結論が先、詳細があと）、同じ事実をほかの四言語に訳します。口調はあたたかく、平易で、短く。
4. 各言語ファイルの front matter を埋めます：`description`、`updated`、`affiliate`、`sources`（`- 題名 | URL | 閲覧日`）。`slug` と `category` は言語をまたいで同じにします。
5. `PLAN.md` を直し、その行を `done` にします。
6. `python3 build.py check`（出典不足、訳の欠け、項目の誤り、残った `TODO` で失敗）、そのあと `python3 build.py` を実行し、`public/index.html` を開きます。
7. 公開はホスティングが承認されたあとだけです。`main` に commit して push すると、Pages の流れが `--prod` でビルドします。この多言語の変更自体は公開しません。

使える Markdown：`##`／`###`、段落、`- ` のリスト、`|` の表、`> ` の注意、`**太字**`、`[文字](https://url)`、`[文字](/サイト内のパス/)`、`{{calc:idr-twd}}`（このサイトでは未使用）。

## 紹介リンクの仮置き

`site.json -> affiliates` の `shopee` は `url` が空です。表示名は各 locale ファイルにあります。
- 開発ビルド：空のものは赤い破線の **[AFFILIATE PLACEHOLDER]** 枠で出ます。
- `--prod` ビルド：空のものは隠れ、URLがあるものは `rel="sponsored"` と開示文が付きます。
- まだ申し込んでいません。所有者が申し込んだあとで追跡リンクを貼ります。

## ホスティング

推奨は GitHub Pages です。Netlify の無料プランには置かないでください（別プロジェクトとクレジット上限を共有します）。
1. `toddler-vehicle-handbook` という公開 repo を作るか、そのまま使います。
2. このフォルダを push します（`public/` は git で無視され、CI がビルドします）。
3. `.github/workflows/pages.yml` が `python3 build.py check && python3 build.py --prod` を実行します。
4. Repo Settings -> Pages -> Source = GitHub Actions。
5. `https://debbyyuan0715.github.io/toddler-vehicle-handbook/` で配信されます。
