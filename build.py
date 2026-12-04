#!/usr/bin/env python3
"""Собирает сайт-учебник из src/book.md в папку docs/ (GitHub Pages).

Запуск:  python3 build.py
Правишь текст в src/book.md -> запускаешь build.py -> коммитишь docs/.
"""
import html
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC = ROOT / "src" / "book.md"
ASSETS = ROOT / "assets"
OUT = ROOT / "docs"

SITE_NAME = "WatchCraft"
BOOK_TITLE = "Часовое дело для новичков"
SITE_URL = "https://g2vrap-beep.github.io/watchcraft.pro/"   # при переезде на свой домен поменять здесь и в home.py
SITE_DESC = "Учебник по ремонту часов для новичков: батарейка, стрелки, циферблат, стекло, механика. Пошагово, от мастера с 12+ годами опыта."


def slugify_chapter(i: int) -> str:
    return "intro.html" if i == 0 else f"glava-{i}.html"


def split_book(text: str):
    text = text.replace("&#91;", "[")
    lines = text.splitlines()
    # отбрасываем заголовок книги и строку с датой/автором
    body = []
    for ln in lines:
        if ln.startswith("# ") or re.match(r"^[A-Z][a-z]{2} \d{1,2}, \d{4} ·", ln):
            continue
        body.append(ln)
    chapters, cur = [], None
    for ln in body:
        if ln.startswith("## "):
            if cur:
                chapters.append(cur)
            cur = {"title": ln[3:].strip(), "lines": []}
        elif cur is not None:
            cur["lines"].append(ln)
    if cur:
        chapters.append(cur)
    return chapters


MD = markdown.Markdown(extensions=["tables", "sane_lists"])


def render_md(src: str) -> str:
    MD.reset()
    out = MD.convert(src)

    # заглушки под видео и фото
    def media(m):
        kind, desc = m.group(1), m.group(2).strip()
        icon = "▶" if kind == "Видео" else "◻"
        cls = "video" if kind == "Видео" else "photo"
        return (f'<figure class="media {cls}"><div class="media-box"><span class="media-icon">{icon}</span>'
                f'<span class="media-kind">{kind}</span></div><figcaption>{desc}</figcaption></figure>')

    out = re.sub(r"<p>\\?\[(Видео|Фото):\s*(.*?)\\?\]</p>", media, out)

    # плашки «Осторожно» / «Совет» / «Неси мастеру»
    def callout(m):
        label = m.group(1)
        kind = {"Осторожно": "warn", "Совет": "tip"}.get(label.rstrip(".:"), "note")
        return f'<aside class="callout {kind}"><p><strong>{label}</strong>'

    out = re.sub(r"<p><strong>(Осторожно\.|Совет\.|Неси мастеру:|Из личного опыта\.)</strong>", callout, out)
    out = re.sub(r'(<aside class="callout[^>]*"><p>.*?</p>)', r"\1</aside>", out, flags=re.S)

    # чек-листы упражнений
    counter = {"n": 0}

    def check(m):
        counter["n"] += 1
        return (f'<li class="task"><label><input type="checkbox" data-task="{counter["n"]}">'
                f'<span>{m.group(1)}</span></label></li>')

    out = re.sub(r"<li>\[ \] (.*?)</li>", check, out, flags=re.S)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return out


def short_title(t: str) -> str:
    return re.sub(r"^Глава \d+\.\s*", "", t)


def chapter_num(t: str):
    m = re.match(r"^Глава (\d+)\.", t)
    return m.group(1) if m else None


def nav_list(chapters, active):
    items = []
    for i, ch in enumerate(chapters):
        num = chapter_num(ch["title"])
        cls = ' class="active"' if i == active else ""
        n = f'<span class="toc-num">{num}</span>' if num else '<span class="toc-num">·</span>'
        items.append(f'<li{cls}><a href="{slugify_chapter(i)}">{n}<span>{html.escape(short_title(ch["title"]))}</span></a></li>')
    return "\n".join(items)


def page(title, body, chapters, active=None, page_id="home"):
    sidebar = ""
    if active is not None:
        sidebar = f"""
<aside class="sidebar" id="sidebar">
  <a class="sidebar-home" href="index.html">← Оглавление</a>
  <ol class="toc">{nav_list(chapters, active)}</ol>
</aside>"""
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B211A">
<title>{html.escape(title)} — {SITE_NAME}</title>
<meta name="description" content="{html.escape(SITE_DESC)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{html.escape(title)} — {SITE_NAME}">
<meta property="og:description" content="{html.escape(SITE_DESC)}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
</head>
<body class="{'reader' if active is not None else 'home'}" data-page="{page_id}">
<header class="topbar">
  <a class="brand" href="index.html"><img src="assets/favicon.svg" alt="" width="26" height="26"><span>{SITE_NAME}</span></a>
  {'<button class="menu-btn" id="menuBtn" aria-label="Оглавление">☰ Главы</button>' if active is not None else ''}
</header>
<div class="layout">{sidebar}
<main class="content">
{body}
</main>
</div>
<script src="assets/app.js"></script>
</body>
</html>
"""


def build():
    chapters = split_book(SRC.read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in ASSETS.iterdir():
        shutil.copy(f, OUT / "assets" / f.name)

    total = len(chapters)
    for i, ch in enumerate(chapters):
        num = chapter_num(ch["title"])
        kicker = f'<div class="kicker">Глава {num} из {total - 1}</div>' if num else '<div class="kicker">Вступление</div>'
        prev_link = (f'<a class="pn prev" href="{slugify_chapter(i-1)}"><small>Назад</small>{html.escape(short_title(chapters[i-1]["title"]))}</a>'
                     if i > 0 else '<span></span>')
        next_link = (f'<a class="pn next" href="{slugify_chapter(i+1)}"><small>Дальше</small>{html.escape(short_title(chapters[i+1]["title"]))}</a>'
                     if i < total - 1 else '<a class="pn next" href="index.html"><small>Готово</small>К оглавлению</a>')
        body = f"""<article class="chapter">
{kicker}
<h1>{html.escape(short_title(ch['title']))}</h1>
{render_md(chr(10).join(ch['lines']))}
</article>
<nav class="prevnext">{prev_link}{next_link}</nav>"""
        (OUT / slugify_chapter(i)).write_text(page(ch["title"], body, chapters, i, f"ch{i}"), encoding="utf-8")

    # главная: тёмная «дорогая» обложка
    (OUT / "index.html").write_text(home_page(chapters), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    # страница 404 (GitHub Pages отдаёт её на любой несуществующий адрес; ссылки абсолютные)
    (OUT / "404.html").write_text(f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B211A"><meta name="robots" content="noindex">
<title>Страница не найдена — {SITE_NAME}</title>
<style>html,body{{height:100%;margin:0}}body{{background:#0B211A;color:#F7F1E4;font-family:Georgia,serif;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px}}
h1{{font-size:clamp(32px,6vw,56px);font-weight:500;margin:0 0 12px}}p{{color:#aab8ae;font-family:system-ui,sans-serif;margin:0 0 28px}}
a{{display:inline-block;background:#CDA349;color:#0B211A;text-decoration:none;font-family:system-ui,sans-serif;font-weight:600;padding:14px 28px;border-radius:999px}}</style></head>
<body><main><h1>Такой страницы нет</h1><p>Возможно, ссылка устарела.</p><a href="{SITE_URL}">На главную</a></main></body></html>""", encoding="utf-8")
    print(f"OK: {total} страниц глав + index.html в {OUT}")


from home import home_page  # noqa: E402

if __name__ == "__main__":
    build()
