#!/usr/bin/env python3
"""Tiny static-site generator (Python 3 stdlib only).

  python3 build.py                 build the site into ./public (placeholders visible)
  python3 build.py --prod          build for publishing (hides empty affiliate placeholders)
  python3 build.py new --category visa --slug my-slug --title "標題"   create page stubs in every language
  python3 build.py next            print the next 'todo' row of content/PLAN.md
  python3 build.py check           validate all pages (sources, fields, translations) without writing

Pages live in content/<lang>/<category>/<slug>.md  (front matter + Markdown subset).
UI strings live in locales/<lang>.json. Traditional Chinese keeps the original URLs;
other languages are published under /<lang>/.
"""
import html, json, re, shutil, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
LANGS = SITE["languages"]
DEFAULT_LANG = SITE["default_lang"]
LOCALES = {
    lang: json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
    for lang in LANGS
}
REQUIRED = ["title", "slug", "category", "description", "updated"]
GA_MEASUREMENT_ID = "G-FJLZJDHT61"
USED = {}  # lang -> set of category keys that have pages


def locale(lang):
    return LOCALES[lang]


def ui(lang, key):
    return locale(lang)["ui"][key]


def parse_page(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    meta, sources, in_src = {}, [], False
    for line in m.group(1).splitlines():
        if line.startswith("sources:"):
            in_src = True
            continue
        if in_src and line.strip().startswith("- "):
            parts = [p.strip() for p in line.strip()[2:].split("|")]
            sources.append({"title": parts[0], "url": parts[1] if len(parts) > 1 else "",
                            "read": parts[2] if len(parts) > 2 else ""})
            continue
        in_src = False
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["sources"] = sources
    meta["body"] = m.group(2)
    meta["path"] = path
    return meta


def inline(t, lang):
    t = html.escape(t, quote=False)

    def site_link(m):
        label, target = m.group(1), m.group(2)
        if target.startswith("http://") or target.startswith("https://"):
            return f'<a href="{target}" rel="noopener nofollow">{label}</a>'
        path = target.lstrip("/")
        return f'<a href="{href(lang_url(lang, path))}">{label}</a>'

    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", site_link, t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def md(body, lang):
    loc = locale(lang)
    strings = loc["ui"]
    out, lines, i = [], body.strip().split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.startswith("{{calc:idr-twd}}"):
            out.append(
                f'<div class="calc" data-calc="idr-twd" data-empty="{html.escape(strings["calc_empty"])}">'
                f'<b>{html.escape(strings["calc_title"])}</b>'
                f'<label>{html.escape(strings["calc_amount"])}</label>'
                f'<input name="idr" inputmode="numeric" placeholder="{html.escape(strings["calc_amount_ph"])}">'
                f'<label>{html.escape(strings["calc_rate"])}</label>'
                f'<input name="rate" inputmode="decimal" placeholder="{html.escape(strings["calc_rate_ph"])}">'
                f'<output>{html.escape(strings["calc_empty"])}</output></div>'
            )
            i += 1
        elif ln.startswith("### "):
            out.append(f"<h3>{inline(ln[4:], lang)}</h3>"); i += 1
        elif ln.startswith("## "):
            out.append(f"<h2>{inline(ln[3:], lang)}</h2>"); i += 1
        elif ln.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(f"<p>{inline(lines[i][2:], lang)}</p>"); i += 1
            out.append("<blockquote>" + "".join(buf) + "</blockquote>")
        elif ln.startswith("- "):
            buf = []
            while i < len(lines) and lines[i].startswith("- "):
                buf.append(f"<li>{inline(lines[i][2:], lang)}</li>"); i += 1
            out.append("<ul>" + "".join(buf) + "</ul>")
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body_rows = rows[0], [r for r in rows[2:]]
            t = "<div class='tablewrap'><table><thead><tr>" + "".join(f"<th>{inline(c, lang)}</th>" for c in head) + "</tr></thead><tbody>"
            for r in body_rows:
                t += "<tr>" + "".join(f"<td>{inline(c, lang)}</td>" for c in r) + "</tr>"
            out.append(t + "</tbody></table></div>")
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{2,3} |> |- |\||\{\{)", lines[i]):
                buf.append(lines[i]); i += 1
            out.append(f"<p>{inline(' '.join(buf), lang)}</p>")
    return "\n".join(out)


def href(p):
    return SITE["base_path"] + "/" + p.lstrip("/")


def lang_url(lang, path=""):
    path = path.lstrip("/")
    if lang == DEFAULT_LANG:
        return path
    return f"{lang}/{path}" if path else f"{lang}/"


def ga_snippet():
    gid = GA_MEASUREMENT_ID
    return (
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>\n'
        "<script>\n"
        "window.dataLayer = window.dataLayer || [];\n"
        "function gtag(){dataLayer.push(arguments);}\n"
        "gtag('js', new Date());\n"
        f"gtag('config', '{gid}');\n"
        "</script>\n"
    )


def hreflang_tags(path):
    tags = []
    for lang in LANGS:
        loc = locale(lang)
        url = SITE["site_url"] + href(lang_url(lang, path))
        tags.append(f'<link rel="alternate" hreflang="{html.escape(loc["html_lang"])}" href="{html.escape(url)}">')
    default_url = SITE["site_url"] + href(lang_url(DEFAULT_LANG, path))
    tags.append(f'<link rel="alternate" hreflang="x-default" href="{html.escape(default_url)}">')
    return "\n".join(tags)


def lang_switcher(lang, path):
    links = []
    for other in LANGS:
        loc = locale(other)
        current = ' aria-current="page"' if other == lang else ""
        links.append(
            f'<a href="{href(lang_url(other, path))}" hreflang="{html.escape(loc["html_lang"])}" '
            f'lang="{html.escape(loc["html_lang"])}"{current}>{html.escape(loc["native_name"])}</a>'
        )
    return (
        f'<nav class="langs" aria-label="{html.escape(ui(lang, "lang_switch"))}">'
        + "".join(links)
        + "</nav>"
    )


def layout(lang, title, desc, body, canonical_path):
    loc = locale(lang)
    name = html.escape(loc["name"])
    used = USED.get(lang, set())
    nav = "".join(
        f'<a href="{href(lang_url(lang, "c/"+k+"/"))}">{html.escape(loc["categories"][k]["name"])}</a>'
        for k in SITE["categories"] if k in used
    )
    if SITE.get("picture_books"):
        nav += f'<a href="{href(lang_url(lang, "picture-books/" + SITE["picture_books"][0]["slug"] + "/"))}">{html.escape(ui(lang, "picture_books"))}</a>'
    home = href(lang_url(lang, ""))
    return f"""<!doctype html>
<html lang="{html.escape(loc['html_lang'])}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{ga_snippet()}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE['site_url']}{href(lang_url(lang, canonical_path))}">
{hreflang_tags(canonical_path)}
<link rel="stylesheet" href="{href('assets/style.css')}">
</head><body>
<header class="site"><div class="wrap"><a class="brand" href="{home}">{name}</a><nav class="top">{nav}</nav>{lang_switcher(lang, canonical_path)}</div></header>
<main class="wrap">{body}</main>
<footer class="site"><div class="wrap">
<p>{ui(lang, "footer_disclaimer")}</p>
<p>{html.escape(ui(lang, "footer_affiliate"))}</p>
</div></footer>
<script src="{href('assets/calc.js')}" defer></script>
</body></html>"""


def affil_box(lang, keys, prod):
    loc = locale(lang)
    out = []
    for k in [x.strip() for x in keys.split(",") if x.strip()]:
        a = SITE["affiliates"].get(k)
        labels = loc["affiliates"].get(k)
        if not a or not labels:
            continue
        if a["url"]:
            out.append(
                f'<div class="affil"><b>{html.escape(labels["label"])}</b>{html.escape(ui(lang, "label_sep"))}'
                f'<a href="{html.escape(a["url"])}" rel="sponsored noopener">{html.escape(ui(lang, "affil_go"))}</a>'
                f'<small>{html.escape(ui(lang, "affil_note"))}</small></div>'
            )
        elif not prod and SITE.get("show_placeholders"):
            out.append(
                f'<div class="affil placeholder"><b>[AFFILIATE PLACEHOLDER: {k}]</b> {html.escape(labels["label"])}'
                f'<small>{html.escape(labels["note"])}{html.escape(ui(lang, "read_wrap_before"))}'
                f'{html.escape(ui(lang, "affil_placeholder"))}{html.escape(ui(lang, "read_wrap_after"))}</small></div>'
            )
    return "".join(out)


def load_pages():
    pages = []
    for lang in LANGS:
        lang_root = ROOT / "content" / lang
        if not lang_root.is_dir():
            continue
        for p in sorted(lang_root.glob("*/*.md")):
            meta = parse_page(p)
            meta["lang"] = lang
            pages.append(meta)
    return pages


def validate(pages):
    errs = []
    by_lang = {lang: [] for lang in LANGS}
    for pg in pages:
        by_lang.setdefault(pg["lang"], []).append(pg)
        label = f"{pg['lang']}/{pg['path'].name}"
        for k in REQUIRED:
            if not pg.get(k):
                errs.append(f"{label}: missing '{k}'")
        if pg.get("category") not in SITE["categories"]:
            errs.append(f"{label}: unknown category {pg.get('category')}")
        folder_lang = pg["path"].parent.parent.name
        if folder_lang != pg["lang"]:
            errs.append(f"{label}: folder language {folder_lang} does not match")
        declared = pg.get("lang")
        # parse_page may store front-matter lang before load_pages overwrites it with the folder.
        # Re-read the declared value from the file when present.
        declared_in_file = None
        raw = pg["path"].read_text(encoding="utf-8")
        m = re.search(r"^lang:\s*(\S+)\s*$", raw, re.M)
        if m:
            declared_in_file = m.group(1)
        if declared_in_file and declared_in_file != folder_lang:
            errs.append(f"{label}: lang field {declared_in_file} does not match folder {folder_lang}")
        if not pg["sources"]:
            errs.append(f"{label}: no sources (every page needs at least one)")
        for s in pg["sources"]:
            if not s["url"].startswith("http") or not s["read"]:
                errs.append(f"{label}: source needs 'title | url | read-date': {s['title']}")
        if "TODO" in pg["body"] or str(pg.get("description", "")).startswith("TODO"):
            errs.append(f"{label}: still contains TODO")
        if pg["path"].parent.name != pg.get("category"):
            errs.append(f"{label}: category folder {pg['path'].parent.name} does not match {pg.get('category')}")

    default_slugs = {(p["category"], p["slug"]) for p in by_lang.get(DEFAULT_LANG, [])}
    if not default_slugs:
        errs.append(f"no pages found in content/{DEFAULT_LANG}/")
    for lang in LANGS:
        slugs = set()
        found = {(p["category"], p["slug"]) for p in by_lang.get(lang, [])}
        for pg in by_lang.get(lang, []):
            key = pg.get("slug")
            if key in slugs:
                errs.append(f"{lang}: duplicate slug {key}")
            slugs.add(key)
        missing = default_slugs - found
        extra = found - default_slugs
        for cat, slug in sorted(missing):
            errs.append(f"{lang}: missing translation for {cat}/{slug}")
        for cat, slug in sorted(extra):
            errs.append(f"{lang}: extra page {cat}/{slug} has no {DEFAULT_LANG} source")
        locale_path = ROOT / "locales" / f"{lang}.json"
        if not locale_path.is_file():
            errs.append(f"missing locale file {locale_path.name}")
    return errs


def copy_picture_books():
    src_books = ROOT / "assets" / "picture-books"
    dest_books = OUT / "picture-books"
    if not src_books.is_dir():
        return
    dest_books.mkdir(parents=True, exist_ok=True)
    for book in sorted(p for p in src_books.iterdir() if p.is_dir()):
        dest = dest_books / book.name
        dest.mkdir(parents=True, exist_ok=True)
        for item in book.iterdir():
            if item.name == "index.html":
                continue
            target = dest / item.name
            if item.is_dir():
                shutil.copytree(item, target)
            else:
                shutil.copy2(item, target)


def picture_book_html(lang, book):
    loc = locale(lang)["picture_book"]
    slug = book["slug"]
    asset = href(f"picture-books/{slug}/")
    figures = [
        f'<figure><img src="{asset}pages/cover.jpg" alt="{html.escape(loc["cover_alt"])}">'
        f'<figcaption>{html.escape(loc["cover"])}</figcaption></figure>'
    ]
    for n in range(1, int(book["pages"]) + 1):
        caption = loc["page"].replace("{n}", str(n))
        figures.append(
            f'<figure><img src="{asset}pages/p{n}.jpg" alt="{html.escape(caption)}" loading="lazy"></figure>'
        )
    body = (
        f'<div class="picture-book">'
        f'<p><a href="{href(lang_url(lang, ""))}">{html.escape(loc["back"])}</a></p>'
        f'<h1>{html.escape(loc["title"])}<br><small>{html.escape(loc["subtitle"])}</small></h1>'
        f'<p>{html.escape(loc["intro"])}</p>'
        f'<p>{html.escape(loc["shared_note"])}</p>'
        f'<p><a class="btn" href="{asset}{slug}-sample.pdf">{html.escape(loc["download"])}</a></p>'
        + "".join(figures)
        + "</div>"
    )
    return layout(lang, f'{loc["title"]}｜{locale(lang)["name"]}', loc["description"], body,
                  f"picture-books/{slug}/")


def write_page(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_lang(lang, pages, prod):
    loc = locale(lang)
    pages = sorted(pages, key=lambda p: (p["updated"], p["slug"]), reverse=True)
    USED[lang] = {p["category"] for p in pages}

    def li(p):
        return (
            f'<li><a href="{href(lang_url(lang, p["category"]+"/"+p["slug"]+"/"))}">'
            f'{html.escape(p["title"])}</a><small>{html.escape(p["description"])}</small></li>'
        )

    for pg in pages:
        cat = loc["categories"][pg["category"]]
        related = [x for x in pages if x["category"] == pg["category"] and x["slug"] != pg["slug"]][:5]
        rel = (
            f"<h2 class='sec'>{html.escape(ui(lang, 'related'))}</h2><ul class='plain'>"
            + "".join(li(x) for x in related) + "</ul>"
        ) if related else ""
        src = "".join(
            f'<li><a href="{html.escape(s["url"])}" rel="noopener nofollow">{html.escape(s["title"])}</a>'
            f'{html.escape(ui(lang, "read_wrap_before"))}{html.escape(ui(lang, "read"))}'
            f'{html.escape(ui(lang, "label_sep"))}{html.escape(s["read"])}'
            f'{html.escape(ui(lang, "read_wrap_after"))}</li>'
            for s in pg["sources"]
        )
        body = (
            f'<div class="crumb"><a href="{href(lang_url(lang, ""))}">{html.escape(ui(lang, "home"))}</a> › '
            f'<a href="{href(lang_url(lang, "c/"+pg["category"]+"/"))}">{html.escape(cat["name"])}</a></div>'
            f'<article><h1>{html.escape(pg["title"])}</h1>'
            f'<div class="meta">{html.escape(ui(lang, "updated"))}{html.escape(ui(lang, "label_sep"))}{html.escape(pg["updated"])}</div>'
            f'{md(pg["body"], lang)}{affil_box(lang, pg.get("affiliate", ""), prod)}'
            f'<section class="sources"><h2>{html.escape(ui(lang, "sources"))}</h2><ol>{src}</ol></section>'
            f'</article>{rel}'
        )
        write_page(
            OUT / lang_url(lang, f'{pg["category"]}/{pg["slug"]}/index.html'),
            layout(lang, f'{pg["title"]}｜{loc["name"]}', pg["description"], body,
                   f'{pg["category"]}/{pg["slug"]}/'),
        )

    for k in SITE["categories"]:
        if k not in USED[lang]:
            continue
        v = loc["categories"][k]
        items = "".join(li(p) for p in pages if p["category"] == k)
        body = (
            f'<div class="hero"><h1>{html.escape(v["name"])}</h1>'
            f'<p>{html.escape(v["desc"])}</p></div><ul class="plain">{items}</ul>'
        )
        write_page(
            OUT / lang_url(lang, f"c/{k}/index.html"),
            layout(lang, f'{v["name"]}｜{loc["name"]}', v["desc"], body, f"c/{k}/"),
        )

    cards = "".join(
        f'<a class="card" href="{href(lang_url(lang, "c/"+k+"/"))}">'
        f'<b>{html.escape(loc["categories"][k]["name"])}</b>'
        f'<span>{html.escape(loc["categories"][k]["desc"])}</span></a>'
        for k in SITE["categories"] if k in USED[lang]
    )
    latest = "".join(li(p) for p in pages[:8])
    book_cards = ""
    for book in SITE.get("picture_books", []):
        pb = loc["picture_book"]
        book_cards += (
            f'<a class="card" href="{href(lang_url(lang, "picture-books/"+book["slug"]+"/"))}">'
            f'<b>{html.escape(pb["title"])}</b><span>{html.escape(pb["description"])}</span></a>'
        )
    books_block = (
        f'<h2 class="sec">{html.escape(ui(lang, "picture_books"))}</h2><div class="grid">{book_cards}</div>'
        if book_cards else ""
    )
    body = (
        f'<div class="hero"><h1>{html.escape(loc["name"])}</h1><p>{html.escape(loc["tagline"])}</p></div>'
        f'<div class="grid">{cards}</div>{books_block}'
        f'<h2 class="sec">{html.escape(ui(lang, "latest"))}</h2><ul class="plain">{latest}</ul>'
    )
    home_name = "index.html" if lang == DEFAULT_LANG else f"{lang}/index.html"
    write_page(OUT / home_name, layout(lang, loc["name"], loc["tagline"], body, ""))

    not_found = (
        f'<div class="hero"><h1>{html.escape(ui(lang, "not_found_heading"))}</h1>'
        f'<p><a href="{href(lang_url(lang, ""))}">{html.escape(ui(lang, "back_home"))}</a></p></div>'
    )
    nf_name = "404.html" if lang == DEFAULT_LANG else f"{lang}/404.html"
    write_page(
        OUT / nf_name,
        layout(lang, ui(lang, "not_found_title"), ui(lang, "not_found_title"), not_found, "404.html"),
    )

    for book in SITE.get("picture_books", []):
        write_page(
            OUT / lang_url(lang, f'picture-books/{book["slug"]}/index.html'),
            picture_book_html(lang, book),
        )
    return pages


def build(prod=False):
    global USED
    pages = load_pages()
    errs = validate(pages)
    if errs:
        print("VALIDATION FAILED:\n  " + "\n  ".join(errs)); sys.exit(1)
    USED = {}
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").iterdir():
        if f.is_file():
            shutil.copy(f, OUT / "assets" / f.name)
    copy_picture_books()

    built = {}
    for lang in LANGS:
        built[lang] = build_lang(lang, [p for p in pages if p["lang"] == lang], prod)

    def url_el(path, lastmod):
        return f'<url><loc>{SITE["site_url"]}{href(path)}</loc><lastmod>{lastmod}</lastmod></url>'

    sm_parts = []
    default_pages = built[DEFAULT_LANG]
    home_last = max(p["updated"] for p in default_pages)
    for lang in LANGS:
        lang_pages = built[lang]
        lang_last = max(p["updated"] for p in lang_pages)
        sm_parts.append(url_el(lang_url(lang, ""), lang_last))
        for k in SITE["categories"]:
            if k not in USED.get(lang, set()):
                continue
            cat_pages = [p for p in lang_pages if p["category"] == k]
            sm_parts.append(url_el(lang_url(lang, f"c/{k}/"), max(p["updated"] for p in cat_pages)))
        for p in lang_pages:
            sm_parts.append(url_el(lang_url(lang, f'{p["category"]}/{p["slug"]}/'), p["updated"]))
        for book in SITE.get("picture_books", []):
            sm_parts.append(url_el(lang_url(lang, f'picture-books/{book["slug"]}/'), book.get("updated", home_last)))
    sm = "".join(sm_parts)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f'{sm}</urlset>\n',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE['site_url']}{href('sitemap.xml')}\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    total = sum(len(v) for v in built.values())
    print(f"built {total} pages in {len(LANGS)} languages -> {OUT}  ({'prod' if prod else 'dev, placeholders visible'})")


STUBS = {
    "zh-Hant": {
        "description": "TODO 一句話說明這頁能解決什麼問題（120 字內）",
        "source": "TODO 來源名稱",
        "body": "TODO 先給結論（2-3 句），再展開細節。每個數字都要能在來源中找到。\n\n## TODO 小標題\n",
    },
    "en": {
        "description": "TODO one sentence on what this page helps a parent decide (under 120 characters)",
        "source": "TODO source name",
        "body": "TODO Give the conclusion first (2-3 sentences), then the details. Every number must appear in a listed source.\n\n## TODO heading\n",
    },
    "id": {
        "description": "TODO satu kalimat tentang apa yang dibantu halaman ini (maks. 120 karakter)",
        "source": "TODO nama sumber",
        "body": "TODO Tulis kesimpulan dulu (2-3 kalimat), lalu rinciannya. Setiap angka harus ada di sumber yang tercantum.\n\n## TODO judul\n",
    },
    "ja": {
        "description": "TODO このページで何が判断できるかを一文で（120字以内）",
        "source": "TODO 出典名",
        "body": "TODO 先に結論（2〜3文）、そのあと詳細。数字は必ず出典にあるものだけ。\n\n## TODO 見出し\n",
    },
    "pt-BR": {
        "description": "TODO uma frase sobre o que esta página ajuda a decidir (até 120 caracteres)",
        "source": "TODO nome da fonte",
        "body": "TODO Dê a conclusão primeiro (2-3 frases) e depois os detalhes. Cada número precisa aparecer numa fonte listada.\n\n## TODO título\n",
    },
}


def new_page(argv):
    a = dict(zip(argv[::2], argv[1::2]))
    cat, slug, title = a.get("--category"), a.get("--slug"), a.get("--title")
    if not (cat and slug and title) or cat not in SITE["categories"]:
        sys.exit("usage: build.py new --category <%s> --slug <slug> --title <title>" % "|".join(SITE["categories"]))
    created = []
    today = datetime.date.today().isoformat()
    for lang in LANGS:
        p = ROOT / "content" / lang / cat / f"{slug}.md"
        if p.exists():
            sys.exit(f"exists: {p}")
        stub = STUBS[lang]
        page_title = title if lang == DEFAULT_LANG else f"TODO {title}"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"""---
title: {page_title}
slug: {slug}
category: {cat}
lang: {lang}
description: {stub["description"]}
updated: {today}
affiliate:
sources:
  - {stub["source"]} | https://example.com | {today}
---
{stub["body"]}""", encoding="utf-8")
        created.append(str(p))
    print("created:\n  " + "\n  ".join(created) + "\n(replace every TODO; `build.py check` fails while TODO remains)")


def next_row():
    for ln in (ROOT / "content" / "PLAN.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("|") and "| todo" in ln:
            print(ln); return
    print("no todo rows left")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "new":
        new_page(sys.argv[2:])
    elif cmd == "next":
        next_row()
    elif cmd == "check":
        e = validate(load_pages()); print("OK" if not e else "\n".join(e)); sys.exit(1 if e else 0)
    else:
        build(prod="--prod" in sys.argv)
