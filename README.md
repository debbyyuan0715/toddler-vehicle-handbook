# Lin Benwan Selection Handbook — static site v1

Languages: [English](README.md) · [繁體中文](README.zh-Hant.md) · [Bahasa Indonesia](README.id.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md)

Python-3-stdlib static generator. No dependencies, no network calls, nothing deployed by this README.

```
toddler-vehicle-handbook/
├── site.json                 shared settings: languages, base_path, picture books, affiliate URLs
├── locales/<lang>.json       site name, categories, UI strings, picture-book chrome
├── build.py                  generator (build / --prod / new / next / check)
├── assets/                   style.css, calc.js, and picture-books/<slug>/ shared images + PDF
├── content/
│   ├── PLAN.md               30-page plan; status column todo/done
│   └── <lang>/<category>/<slug>.md
├── README*.md                this guide in five languages
├── deploy-templates/         GitHub Pages workflow (inactive template)
└── public/                   build output (git-ignored, rebuildable)
```

Languages: `zh-Hant` (default, original URLs), `en`, `id`, `ja`, `pt-BR`.

Live URL after Pages is on: `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`
Other languages: `/en/`, `/id/`, `/ja/`, `/pt-BR/`.

Picture-book images and the sample PDF live once under `assets/picture-books/`. The generator writes a language page for each locale and points every page at those shared files.

## Add one new page (all five languages)

1. `python3 build.py next` -> prints the next `todo` row of `content/PLAN.md`.
2. `python3 build.py new --category <cat> --slug <slug> --title "<title>"` -> creates a stub in every language folder.
3. Research with official sources first (BSMI, TCC/ttrd.org.tw, Ministry of Health and Welfare, Health Promotion Administration, CPSC), then reputable secondary ones.
   - Every number must appear in a listed source. If two sources disagree, show both and say so.
   - If something cannot be verified, write “not yet verified” in that language — never fill the gap.
   - Do not invent search-volume numbers, product prices, or reviews.
   - Write Traditional Chinese first (answer first, then detail), then translate the same facts into the other four languages. Keep the tone warm, plain, and short.
4. Fill the front matter in each language file: `description`, `updated`, `affiliate`, and `sources` as `- title | url | read-date`. Keep `slug` and `category` the same across languages.
5. Edit `PLAN.md`: set the row to `done`.
6. `python3 build.py check` (fails on missing sources, missing translations, bad fields, leftover `TODO`), then `python3 build.py` and open `public/index.html`.
7. Publish only after hosting is approved: commit + push to `main`; the Pages workflow builds with `--prod`. This multilingual change does not publish by itself.

Markdown subset: `##`/`###`, paragraphs, `- ` lists, `|` tables, `> ` callouts, `**bold**`, `[text](https://url)`, `[text](/site/path/)`, and `{{calc:idr-twd}}` (not used on this site).

## Affiliate placeholders

`site.json -> affiliates` has `shopee` with an empty `url`. Labels live in each locale file.
- Dev build: empty ones render as a dashed red **[AFFILIATE PLACEHOLDER]** box.
- `--prod` build: empty ones are hidden; filled ones render with `rel="sponsored"` and a disclosure line.
- Nothing is signed up. Tracking links are pasted only after the owner applies.

## Hosting

Recommended: GitHub Pages. Do not put this site on the Netlify free plan (it shares a credit cap with another project).
1. Create or keep the public repo named `toddler-vehicle-handbook`.
2. Push this folder (`public/` is git-ignored; CI builds it).
3. `.github/workflows/pages.yml` runs `python3 build.py check && python3 build.py --prod`.
4. Repo Settings -> Pages -> Source = GitHub Actions.
5. Served at `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`.
