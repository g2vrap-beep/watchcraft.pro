"""Главная страница WatchCraft: тёмная тема, разбор часов при скролле, бенто-блоки, главы.

Тексты и цифры, которые часто меняются, вынесены наверх.
"""
import html
import re

SITE_NAME = "WatchCraft"
BOOK_TITLE = "Часовое дело для новичков"
AUTHOR_YEARS = "12+"
TG_LINK = "#community"          # заглушка: сюда ссылку на закрытую группу
TG_PRICE = "Цена скоро"         # заглушка: цена подписки в месяц

GROUPS = [("Практика", range(1, 10)), ("Теория", range(10, 12)), ("Рост", range(12, 15))]


def _slug(i):
    return "intro.html" if i == 0 else f"glava-{i}.html"


def _short(t):
    return re.sub(r"^Глава \d+\.\s*", "", t)


def _num(t):
    m = re.match(r"^Глава (\d+)\.", t)
    return m.group(1) if m else ""


# Часы в изометрии. Слои снизу вверх: механизм, циферблат, стрелки, стекло.
# Каждый слой — <g class="layer" data-k="…">, JS двигает их по вертикали при скролле.
WATCH_SVG = """<svg class="watch" viewBox="0 0 480 520" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<defs>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#CDA349" stop-opacity=".22"/><stop offset="1" stop-color="#CDA349" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="dialG" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#F7F1E4"/><stop offset="1" stop-color="#D9CDB4"/>
  </linearGradient>
  <linearGradient id="glassG" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity=".18"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".04"/><stop offset="1" stop-color="#ffffff" stop-opacity=".12"/>
  </linearGradient>
</defs>
<circle cx="200" cy="270" r="200" fill="url(#glow)"/>
<line class="axis" x1="200" y1="40" x2="200" y2="500" stroke="#CDA349" stroke-opacity=".35" stroke-dasharray="2 5"/>

<g class="layer" data-k="0">
  <ellipse cx="200" cy="300" rx="150" ry="52" fill="#0E2A21" stroke="#CDA349" stroke-width="1.5"/>
  <ellipse cx="200" cy="292" rx="150" ry="52" fill="#14342A" stroke="#CDA349" stroke-opacity=".8"/>
  <g class="gear g1"><ellipse cx="160" cy="290" rx="44" ry="15" fill="none" stroke="#CDA349" stroke-width="7" stroke-dasharray="3 4"/>
    <ellipse cx="160" cy="290" rx="38" ry="13" fill="none" stroke="#E6C77A" stroke-width="1.2"/></g>
  <g class="gear g2"><ellipse cx="238" cy="300" rx="30" ry="10" fill="none" stroke="#CDA349" stroke-width="6" stroke-dasharray="2.5 3.5"/>
    <ellipse cx="238" cy="300" rx="25" ry="8.5" fill="none" stroke="#E6C77A" stroke-width="1.1"/></g>
  <g class="gear g3"><ellipse cx="226" cy="272" rx="18" ry="6" fill="none" stroke="#CDA349" stroke-width="5" stroke-dasharray="2 3"/></g>
  <ellipse cx="160" cy="290" rx="4" ry="2" fill="#E6C77A"/><ellipse cx="238" cy="300" rx="3.5" ry="1.6" fill="#E6C77A"/>
  <ellipse cx="272" cy="282" rx="5" ry="2" fill="#7a1f2b"/><ellipse cx="128" cy="306" rx="5" ry="2" fill="#7a1f2b"/>
</g>

<g class="layer" data-k="1">
  <ellipse cx="200" cy="262" rx="138" ry="47" fill="url(#dialG)"/>
  <ellipse cx="200" cy="262" rx="120" ry="40" fill="none" stroke="#0B211A" stroke-opacity=".12"/>
  <g stroke="#0B211A" stroke-width="2.4" stroke-linecap="round">
    <line x1="200" y1="225" x2="200" y2="232"/><line x1="200" y1="292" x2="200" y2="299"/>
    <line x1="74" y1="262" x2="86" y2="262"/><line x1="314" y1="262" x2="326" y2="262"/>
  </g>
  <text x="200" y="280" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-size="11" letter-spacing="3" fill="#0B211A" fill-opacity=".6">WATCHCRAFT</text>
</g>

<g class="layer" data-k="2">
  <line x1="200" y1="234" x2="148" y2="226" stroke="#0B211A" stroke-width="5" stroke-linecap="round"/>
  <line x1="200" y1="234" x2="262" y2="214" stroke="#0B211A" stroke-width="3" stroke-linecap="round"/>
  <line x1="200" y1="234" x2="226" y2="252" stroke="#CDA349" stroke-width="1.6" stroke-linecap="round"/>
  <ellipse cx="200" cy="234" rx="5" ry="2.4" fill="#CDA349"/>
</g>

<g class="layer" data-k="3">
  <ellipse cx="200" cy="222" rx="146" ry="50" fill="url(#glassG)" stroke="#E6C77A" stroke-opacity=".7" stroke-width="1.2"/>
  <path d="M110 205 Q150 186 210 184" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width="2" stroke-linecap="round"/>
</g>

<g class="labels" font-family="Manrope, sans-serif" font-size="13" letter-spacing="1.2" fill="#CDA349">
  <g class="lbl" data-k="3"><line x1="352" y1="0" x2="372" y2="0" stroke="#CDA349" stroke-opacity=".6"/><text x="378" y="4">СТЕКЛО</text></g>
  <g class="lbl" data-k="2"><line x1="352" y1="0" x2="372" y2="0" stroke="#CDA349" stroke-opacity=".6"/><text x="378" y="4">СТРЕЛКИ</text></g>
  <g class="lbl" data-k="1"><line x1="352" y1="0" x2="372" y2="0" stroke="#CDA349" stroke-opacity=".6"/><text x="378" y="4">ЦИФЕРБЛАТ</text></g>
  <g class="lbl" data-k="0"><line x1="352" y1="0" x2="372" y2="0" stroke="#CDA349" stroke-opacity=".6"/><text x="378" y="4">МЕХАНИЗМ</text></g>
</g>
</svg>"""


def _chapter_cards(chapters):
    out = []
    for name, rng in GROUPS:
        cards = []
        for i in rng:
            if i >= len(chapters):
                continue
            t = chapters[i]["title"]
            cards.append(
                f'<a class="ch reveal" href="{_slug(i)}">'
                f'<span class="ch-num">{int(_num(t)):02d}</span>'
                f'<span class="ch-title">{html.escape(_short(t))}</span>'
                f'<span class="ch-arrow" aria-hidden="true">→</span></a>')
        out.append(f'<div class="ch-group"><h3 class="eyebrow">{name}</h3><div class="ch-grid">{"".join(cards)}</div></div>')
    return "\n".join(out)


def home_page(chapters):
    n = len(chapters) - 1
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0B211A">
<title>{BOOK_TITLE} — {SITE_NAME}</title>
<meta name="description" content="Учебник по ремонту часов для новичков от мастера с {AUTHOR_YEARS} годами опыта: батарейка, стрелки, циферблат, стекло, механика.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Manrope:wght@400;500;600&display=swap&subset=cyrillic" rel="stylesheet">
<link rel="stylesheet" href="assets/home.css">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<header class="nav" id="nav">
  <a class="logo" href="index.html">{SITE_NAME}</a>
  <nav class="links" id="links">
    <a href="#chapters">Учебник</a><a href="#courses">Курсы</a><a href="#author">Автор</a><a href="#community">Сообщество</a>
  </nav>
  <a class="btn-line login" href="{TG_LINK}">Войти<span class="hide-sm"> через Telegram</span></a>
  <button class="burger" id="burger" aria-label="Меню" aria-expanded="false"><span></span><span></span><span></span></button>
</header>

<section class="scrolly" id="top">
  <div class="stage">
    <div class="hero-text">
      <p class="eyebrow">Учебник для новичков · {n} глав</p>
      <h1>Открой часы.<br>Пойми <em>механизм.</em></h1>
      <p class="lead">От батарейки до сборки механики. Каждый шаг с фото и коротким видео от мастера с {AUTHOR_YEARS} годами опыта.</p>
      <div class="cta">
        <a class="btn-gold" href="intro.html">Начать учиться</a>
        <a class="btn-text" href="#chapters">Оглавление ↓</a>
      </div>
    </div>
    <div class="hero-art">{WATCH_SVG}</div>
    <p class="hint" id="hint">Листай — часы разберутся на слои</p>
  </div>
</section>

<section class="bento wrap">
  <div class="tile big reveal">
    <p class="eyebrow">Внутри курса</p>
    <div class="num">{n}<span>глав</span></div>
    <p class="muted">практика, теория, упражнения</p>
  </div>
  <div class="tile cream reveal">
    <svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>
    <p><strong>Видео на каждом шаге</strong><br><span>3–10 секунд, без воды</span></p>
  </div>
  <div class="tile reveal">
    <svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M21 4 3 11l6 2 2 6 3-4 5 4z" fill="none" stroke="#CDA349" stroke-width="1.6" stroke-linejoin="round"/></svg>
    <p>Вход через<br>Telegram</p>
  </div>
  <div class="tile gold reveal">
    <div class="num sm">{AUTHOR_YEARS}</div>
    <p>лет у верстака</p>
  </div>
</section>

<section class="chapters wrap" id="chapters">
  <div class="section-head reveal">
    <p class="eyebrow">Оглавление</p>
    <h2>Иди по порядку. <em>Каждая глава</em> опирается на предыдущую.</h2>
    <a class="btn-text" href="intro.html">Как пользоваться книгой →</a>
  </div>
  {_chapter_cards(chapters)}
</section>

<section class="path wrap" id="courses">
  <div class="section-head reveal">
    <p class="eyebrow">Путь</p>
    <h2>Начинаем с <em>будильника</em>, а не с кварца.</h2>
  </div>
  <ol class="steps">
    <li class="reveal"><span>01</span><strong>Настольный будильник «Слава»</strong><p>Крупные детали, трудно сломать. Разобрать и собрать раз 20.</p></li>
    <li class="reveal"><span>02</span><strong>Карманные «Молния»</strong><p>Тот же принцип, меньше размер. Через месяц после будильника.</p></li>
    <li class="reveal"><span>03</span><strong>Наручная механика</strong><p>Советские калибры, потом японский автоподзавод.</p></li>
    <li class="reveal"><span>04</span><strong>Кварц и швейцарцы</strong><p>Когда рука уже чувствует нажим и порядок сборки.</p></li>
  </ol>
  <div class="soon reveal"><p class="eyebrow">Курсы</p><p>Видеокурсы с полной разборкой и картой смазки — скоро. Участникам группы — скидка за стаж.</p></div>
</section>

<section class="author wrap" id="author">
  <div class="author-photo reveal" aria-label="Здесь будет фото автора"><span>Фото автора</span></div>
  <div class="author-text reveal">
    <p class="eyebrow">Автор</p>
    <h2>Мастер с <em>{AUTHOR_YEARS}</em> годами за верстаком.</h2>
    <p class="muted">Мастерская Chasovshik.uz, Ташкент. В учебнике только то, что реально пригодится новичку: без теории ради теории и без советов, после которых часы несут в ремонт.</p>
  </div>
</section>

<section class="community wrap" id="community">
  <div class="community-card reveal">
    <p class="eyebrow">Закрытая группа</p>
    <h2>Telegram-сообщество</h2>
    <ul>
      <li>Разборы твоих ошибок по фото и видео</li>
      <li>Вопросы автору и другим ученикам</li>
      <li>Скидка на курсы растёт со стажем в группе</li>
    </ul>
    <div class="community-foot"><span class="price">{TG_PRICE}</span><a class="btn-gold" href="{TG_LINK}">Вступить</a></div>
  </div>
</section>

<footer class="foot wrap">
  <span class="logo">{SITE_NAME}</span>
  <span class="muted">© 2026 · Chasovshik.uz · Ташкент</span>
</footer>

<script src="assets/home.js"></script>
</body>
</html>
"""
