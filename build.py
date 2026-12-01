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
<title>{html.escape(title)} — {SITE_NAME}</title>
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

    # главная: обложка + оглавление
    groups = [("Практика", range(1, 10)), ("Теория", range(10, 12)), ("Рост", range(12, total))]
    toc_html = ""
    for name, rng in groups:
        cards = []
        for i in rng:
            if i >= total:
                continue
            ch = chapters[i]
            cards.append(f'<a class="card" href="{slugify_chapter(i)}"><span class="card-num">{chapter_num(ch["title"])}</span>'
                         f'<span class="card-title">{html.escape(short_title(ch["title"]))}</span></a>')
        toc_html += f'<section class="group"><h2>{name}</h2><div class="cards">{"".join(cards)}</div></section>'

    home = f"""<section class="hero">
  <div class="hero-text">
    <div class="kicker">Учебник · {total - 1} глав</div>
    <h1>{BOOK_TITLE}</h1>
    <p class="lead">Для тех, кто ни разу не открывал часы. Батарейка, стрелки, циферблат, стекло, ремешок — и как устроены кварц и механика. Каждый шаг с фото и коротким видео.</p>
    <p class="author">Автор — мастер с 16+ годами в часовом деле</p>
    <a class="btn" href="intro.html">Начать читать →</a>
  </div>
  <div class="hero-art" aria-hidden="true">{HERO_SVG}</div>
</section>
{toc_html}"""
    (OUT / "index.html").write_text(page(BOOK_TITLE, home, chapters, None, "home"), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    print(f"OK: {total} страниц глав + index.html в {OUT}")


HERO_SVG = """<svg viewBox="0 0 320 320" xmlns="http://www.w3.org/2000/svg">
<defs><radialGradient id="dial" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#fbf7ef"/><stop offset="1" stop-color="#e9dfcc"/></radialGradient></defs>
<circle cx="160" cy="160" r="150" fill="none" stroke="var(--brass)" stroke-width="6"/>
<circle cx="160" cy="160" r="138" fill="url(#dial)" stroke="var(--ink)" stroke-opacity=".15"/>
<g stroke="var(--ink)" stroke-linecap="round">
<g id="ticks">
<line x1="160" y1="30" x2="160" y2="50" stroke-width="5"/>
<line x1="160" y1="270" x2="160" y2="290" stroke-width="5"/>
<line x1="30" y1="160" x2="50" y2="160" stroke-width="5"/>
<line x1="270" y1="160" x2="290" y2="160" stroke-width="5"/>
</g>
<g stroke-width="2.5" stroke-opacity=".7">
<line x1="225" y1="47.4" x2="219" y2="57.8"/><line x1="272.6" y1="95" x2="262.2" y2="101"/>
<line x1="272.6" y1="225" x2="262.2" y2="219"/><line x1="225" y1="272.6" x2="219" y2="262.2"/>
<line x1="95" y1="272.6" x2="101" y2="262.2"/><line x1="47.4" y1="225" x2="57.8" y2="219"/>
<line x1="47.4" y1="95" x2="57.8" y2="101"/><line x1="95" y1="47.4" x2="101" y2="57.8"/>
</g></g>
<g class="hand-h"><line x1="160" y1="160" x2="160" y2="92" stroke="var(--ink)" stroke-width="8" stroke-linecap="round"/></g>
<g class="hand-m"><line x1="160" y1="160" x2="160" y2="56" stroke="var(--ink)" stroke-width="5" stroke-linecap="round"/></g>
<g class="hand-s"><line x1="160" y1="180" x2="160" y2="44" stroke="var(--brass)" stroke-width="2" stroke-linecap="round"/></g>
<circle cx="160" cy="160" r="7" fill="var(--brass)"/>
</svg>"""

if __name__ == "__main__":
    build()
