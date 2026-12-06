# 林本丸選物手冊 — static site v1

Python-3-stdlib static generator. No dependencies, no network calls, nothing deployed.

```
niche-site-parenting/
├── site.json            site name, categories, base_path, affiliate placeholders
├── build.py             generator (build / --prod / new / next / check)
├── assets/              style.css, calc.js (unused on this site; kept so the generator stays identical)
├── content/
│   ├── PLAN.md          30-page plan; status column todo/done
│   └── <category>/<slug>.md   one file per page
├── deploy-templates/    GitHub Pages workflow (inactive template)
└── public/              build output (git-ignored, rebuildable)
```

Proposed public repo name: `toddler-vehicle-handbook`
Live URL after Pages is on: `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`

## Add one new page per night (routine recipe)

1. `python3 build.py next` -> prints the next `todo` row of `content/PLAN.md`.
2. `python3 build.py new --category <cat> --slug <slug> --title "<title>"` -> creates a stub.
3. Research with WebSearch/WebFetch. Prefer official sources (BSMI, TCC/ttrd.org.tw, 衛福部, 國健署, CPSC), then reputable secondary ones.
   - Every number must appear in a listed source. If two sources disagree, show both and say so.
   - If something cannot be verified, write "待查證" — never fill the gap.
   - Do not invent search-volume numbers, product prices, or reviews.
   - Write in Traditional Chinese, answer first (結論), then detail.
4. Fill the front matter: `description` (<=120 chars), `updated` (today), `affiliate:` (comma list of keys from `site.json`, or empty), and `sources:` as `- title | url | read-date`.
5. Edit `PLAN.md`: set the row to `done`.
6. `python3 build.py check` (fails on missing sources, bad fields, leftover `TODO`), then `python3 build.py` and open `public/index.html` to eyeball it.
7. Publish step (only after Rock approved hosting): commit + push to `main`; the Pages workflow builds with `--prod`.

Markdown subset supported: `##`/`###`, paragraphs, `- ` lists, `|` tables, `> ` callouts, `**bold**`, `[text](https://url)`, and `{{calc:idr-twd}}` (not used on this site).

## Affiliate placeholders

`site.json -> affiliates` has `shopee` with an empty `url`.
- Dev build: empty ones render as a dashed red **[AFFILIATE PLACEHOLDER]** box so you can see where they go.
- `--prod` build: empty ones are hidden; filled ones render with `rel="sponsored"` and a disclosure line. The footer already carries a general disclosure.
- Nothing is signed up. Rock must apply himself (Shopee Affiliate) and paste the tracking links. Note Shopee does not pay on some categories — see the Shopee seller help centre.

## Hosting

Recommended: GitHub Pages (free for public repos), same as 印尼台灣人生活手冊. Do not put this site on the Netlify free plan (it shares the 300-credit cap with `stl-mechanic-feedback`).
1. Rock OKs creating a public repo named `toddler-vehicle-handbook`.
2. Create an empty public repo, push this folder (the `public/` folder is git-ignored; CI builds it).
3. `deploy-templates/github-pages.yml` is already copied to `.github/workflows/pages.yml`.
4. Repo Settings -> Pages -> Source = GitHub Actions.
5. Served at `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`: `site.json` already has `"base_path": "/toddler-vehicle-handbook"` and `"site_url": "https://debbyyuan0715.github.io"`.
6. Push; the site goes live at the Pages URL.
