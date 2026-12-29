# 林本丸選物手冊 — 靜態網站 v1

語言：[English](README.md) · [繁體中文](README.zh-Hant.md) · [Bahasa Indonesia](README.id.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md)

只用 Python 3 標準庫的靜態產生器。沒有額外套件、沒有網路呼叫。這份說明本身不會部署網站。

```
toddler-vehicle-handbook/
├── site.json                 共用設定：語言、base_path、繪本、聯盟網址
├── locales/<lang>.json       站名、分類、介面文字、繪本頁說明
├── build.py                  產生器（build / --prod / new / next / check）
├── assets/                   style.css、calc.js，以及 picture-books/<slug>/ 共用圖檔與 PDF
├── content/
│   ├── PLAN.md               30 頁計畫；狀態欄 todo/done
│   └── <lang>/<category>/<slug>.md
├── README*.md                五種語言的這份說明
├── deploy-templates/         GitHub Pages 流程（未啟用的範本）
└── public/                   建置輸出（git 忽略，可重建）
```

語言：`zh-Hant`（預設，沿用原本網址）、`en`、`id`、`ja`、`pt-BR`。

Pages 開啟後的網址：`https://debbyyuan0715.github.io/toddler-vehicle-handbook/`
其他語言：`/en/`、`/id/`、`/ja/`、`/pt-BR/`。

繪本圖檔與 PDF 樣張只放一份在 `assets/picture-books/`。產生器會為每種語言寫一頁說明，並讓各語言頁指向同一組圖檔。

## 每晚新增一頁（五種語言都要有）

1. `python3 build.py next` -> 印出 `content/PLAN.md` 下一個 `todo`。
2. `python3 build.py new --category <cat> --slug <slug> --title "<標題>"` -> 在五個語言資料夾各建一份草稿。
3. 先查官方來源（標準局、TCC／ttrd.org.tw、衛福部、國健署、CPSC），再查可靠的二手來源。
   - 每個數字都要能在列出的來源找到。兩個來源不一致就兩邊都寫，並說明。
   - 查不到就寫「待查證」，不要補。
   - 不要發明搜尋量、價格或使用心得。
   - 先寫繁體中文（先講結論，再講細節），再把同一組事實譯成另外四種語言。語氣白話、溫和、簡短。
4. 填每一份語言檔的 front matter：`description`、`updated`、`affiliate`，以及 `sources`（`- 標題 | 網址 | 讀取日期`）。各語言的 `slug` 與 `category` 保持相同。
5. 改 `PLAN.md`：該列改成 `done`。
6. `python3 build.py check`（缺來源、缺譯、欄位錯誤、還留著 `TODO` 都會失敗），再 `python3 build.py`，打開 `public/index.html` 看一眼。
7. 只有在同意上線之後才發布：commit 並 push 到 `main`；Pages 流程會用 `--prod` 建置。這次多語言修改本身不會發布。

支援的 Markdown 子集：`##`／`###`、段落、`- ` 清單、`|` 表格、`> ` 提示、`**粗體**`、`[文字](https://網址)`、`[文字](/站內路徑/)`，以及 `{{calc:idr-twd}}`（本站未使用）。

## 聯盟占位

`site.json -> affiliates` 的 `shopee` 網址是空的。顯示名稱放在各語言的 locale 檔。
- 開發建置：空網址會顯示紅色虛線 **[AFFILIATE PLACEHOLDER]** 框。
- `--prod` 建置：空的會隱藏；有網址的會加上 `rel="sponsored"` 與揭露文字。
- 尚未申請。擁有者自己申請後才貼追蹤連結。

## 託管

建議用 GitHub Pages。不要把本站放到 Netlify 免費方案（會和另一個專案共用額度）。
1. 建立或沿用名為 `toddler-vehicle-handbook` 的公開 repo。
2. 推送這個資料夾（`public/` 被 git 忽略；CI 會建置）。
3. `.github/workflows/pages.yml` 會跑 `python3 build.py check && python3 build.py --prod`。
4. Repo Settings -> Pages -> Source = GitHub Actions。
5. 網址為 `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`。
