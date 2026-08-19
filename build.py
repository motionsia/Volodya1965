# -*- coding: utf-8 -*-
"""Сборка сайта Study Voyage из выгрузки WordPress + контента ТЗ."""
import json, os, re, shutil, html, collections, unicodedata
from data import *
import hero as HERO
import icons as IC
import images as IMG
import regions as RG
import mark as MK

SHIP_IVORY = MK.SHIP.replace('currentColor', '#F7F4EE')   # декоративный контурный парусник

ROOT = os.path.dirname(os.path.abspath(__file__))
# Куда складывать готовый сайт. По умолчанию — папка site рядом с исходниками;
# переопределяется переменной окружения SV_OUT (её задают BUILD.bat и build.command).
OUT  = os.path.realpath(os.environ.get('SV_OUT') or os.path.join(ROOT, 'site'))
CDB = __import__('contentdb')

def esc(s): return html.escape(s or '', quote=True)
def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    s = html.unescape(s)
    return re.sub(r'[ \t\u00a0]+', ' ', s).strip()

# ───────────────────────── учреждения ─────────────────────────
# Британские карточки читаются из content/institutions/uk-*.json,
# Европа и США — через regions.py из content/institutions/{europe,usa}-*.json.
UNI = CDB.UK_UNI
SCH = CDB.UK_SCH

# ───────────────────────── i18n ─────────────────────────
TX = {
 'ru': dict(
  home='Главная', dests='Направления', insts='Учебные заведения', services='Услуги',
  courses='Курсы', about='О нас', cases='Отзывы и кейсы', contacts='Контакты',
  unis='Университеты', schools='Школы', summer='Летние программы', pathway='Подготовительные программы',
  cta='Бесплатная консультация', menu='Меню', all='Все услуги', more='Подробнее',
  apply='Оставить заявку', assess='Оценить шансы', visit='Организовать визит',
  consult='Получить консультацию', found='Найдено', reset='Сбросить',
  search='Поиск по названию', sortName='По названию', sortLoc='По локации',
  nothing='По этим параметрам ничего не найдено. Сбросьте часть фильтров или оставьте заявку — подберём индивидуально.',
  loc='Локация', prog='Программа', stype='Тип школы', board='Проживание',
  address='Адрес', progs='Программы', alumni='Известные выпускники', gallery='Фотографии',
  back='Назад', blog='Блог', quiz='Оценить шансы', course='Курс по Польше',
  privacy='Политика конфиденциальности', terms='Условия использования',
  refund='Политика возврата', cookie='Политика cookie',
  name='Имя', contact='Телефон, email или @username', method='Как с вами связаться',
  comment='Комментарий', dest='Интересующее направление', send='Отправить заявку',
  consent='Согласен с политикой конфиденциальности', sent='Заявка принята.',
  ph_name='Ваше имя', ph_contact='Номер, email или @username',
  notfound='Страница не найдена', notfound_t='Похоже, мы сбились с курса',
 ),
 'en': dict(
  home='Home', dests='Destinations', insts='Institutions', services='Services',
  courses='Courses', about='About', cases='Stories', contacts='Contacts',
  unis='Universities', schools='Schools', summer='Summer programmes', pathway='Pathway programmes',
  cta='Free consultation', menu='Menu', all='All services', more='Read more',
  apply='Send a request', assess='Assess my chances', visit='Arrange a visit',
  consult='Get a consultation', found='Found', reset='Reset',
  search='Search by name', sortName='By name', sortLoc='By location',
  nothing='Nothing matches these filters. Clear some of them, or send a request and we will find options for you.',
  loc='Location', prog='Programme', stype='School type', board='Boarding',
  address='Address', progs='Programmes', alumni='Notable alumni', gallery='Photographs',
  back='Back', blog='Blog', quiz='Assess my chances', course='Poland course',
  privacy='Privacy Policy', terms='Terms and Conditions',
  refund='Refund Policy', cookie='Cookie Policy',
  name='Name', contact='Phone, email or @username', method='How should we contact you',
  comment='Comment', dest='Destination of interest', send='Send request',
  consent='I agree to the privacy policy', sent='Request received.',
  ph_name='Your name', ph_contact='Number, email or @username',
  notfound='Page not found', notfound_t='Looks like we drifted off course',
 )}

def U(lang, path=''):
    p = '/en/' if lang == 'en' else '/'
    return (p + path.lstrip('/')) if path else p

# ───────────────────────── каркас ─────────────────────────
def nav_links(L):
    t = TX[L]
    return [(t['dests'], U(L,'destinations/')), (t['unis'], U(L,'universities/')),
            (t['schools'], U(L,'schools/')), (t['services'], U(L,'services/')),
            (t['courses'], U(L,'courses/')), (t['about'], U(L,'about/')),
            (t['contacts'], U(L,'contacts/'))]

def head(L, title, desc, path, extra='', bodycls=''):
    t = TX[L]
    alt = path if L == 'ru' else path
    return f'''<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://studyvoyage.co.uk{U(L,path)}">
<link rel="alternate" hreflang="ru" href="https://studyvoyage.co.uk{U('ru',path)}">
<link rel="alternate" hreflang="en" href="https://studyvoyage.co.uk{U('en',path)}">
<link rel="alternate" hreflang="x-default" href="https://studyvoyage.co.uk{U('ru',path)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Study Voyage">
<meta property="og:image" content="https://studyvoyage.co.uk/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<script>document.documentElement.classList.add('js')</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" media="print" onload="this.media='all'"
      href="https://fonts.googleapis.com/css2?family=Prata&family=Manrope:wght@300;400;500;600;700&display=swap">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Prata&family=Manrope:wght@300;400;500;600;700&display=swap"></noscript>
<link rel="icon" href="/assets/img/favicon-48.png" sizes="48x48">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/img/favicon-180.png">
<link rel="stylesheet" href="/assets/app.css">
<script src="/assets/config.js"></script>
{extra}
</head>
<body class="{bodycls}">'''


# ───────────────────── направления в навигации ─────────────────────
# Отдельного переключателя в шапке нет: страна выбирается прямо в пунктах
# «Университеты» и «Школы» — на десктопе выпадающим списком, на мобильном
# аккордеоном в меню. Так шапка не перегружена, а выбор остаётся очевидным.

REGIONS = (('uk', 'Великобритания', 'United Kingdom', ''),
           ('europe', 'Европа', 'Europe', 'europe/'),
           ('usa', 'США', 'United States', 'usa/'))


def region_items(L, kind):
    """Три ссылки на каталог: Великобритания / Европа / США."""
    return [(ru if L == 'ru' else en, U(L, pre + kind)) for _k, ru, en, pre in REGIONS]


def nav_dropdown(L, label, kind):
    """Пункт навигации с выпадающим списком направлений."""
    items = ''.join('<a href="%s">%s</a>' % (h, esc(n)) for n, h in region_items(L, kind))
    return ('<div class="navdd">'
            '<a class="navtop" href="%s" aria-expanded="false" aria-haspopup="true">'
            '%s<i aria-hidden="true"></i></a>'
            '<div class="ddp"><div class="ddin">%s</div></div></div>'
            % (U(L, kind), esc(label), items))


def mobile_nav(L):
    """Аккордеон для мобильного меню: тап раскрывает три направления."""
    t = TX[L]
    out = ['<a class="mn-i" href="%s">%s</a>' % (U(L, 'destinations/'), esc(t['dests']))]
    for label, kind in ((t['unis'], 'universities/'), (t['schools'], 'schools/')):
        subs = ''.join('<a href="%s">%s</a>' % (h, esc(n)) for n, h in region_items(L, kind))
        out.append('<div class="mn-acc">'
                   '<button type="button" class="mn-i mn-b" aria-expanded="false">'
                   '%s<i aria-hidden="true"></i></button>'
                   '<div class="mn-sub" hidden>%s</div></div>' % (esc(label), subs))
    for label, href in ((t['services'], 'services/'), (t['courses'], 'courses/'),
                        (t['about'], 'about/'), (t['cases'], 'cases/'),
                        (t['contacts'], 'contacts/')):
        out.append('<a class="mn-i" href="%s">%s</a>' % (U(L, href), esc(label)))
    return ('<nav class="mnav">%s<a class="btn solid lg mn-cta" data-consult>%s</a></nav>'
            % (''.join(out), esc(t['cta'])))


def header_html(L, path):
    t = TX[L]; other = 'en' if L == 'ru' else 'ru'
    parts = []
    for n, h in nav_links(L):
        if n == t['unis']:
            parts.append(nav_dropdown(L, n, 'universities/'))
        elif n == t['schools']:
            parts.append(nav_dropdown(L, n, 'schools/'))
        else:
            parts.append(f'<a href="{h}">{esc(n)}</a>')
    links = ''.join(parts)
    return f'''
<header>
  <a class="brand" href="{U(L)}">{MK.mark()}<span>Study V<i>o</i>yage</span></a>
  <nav class="main">{links}</nav>
  <div class="hgroup">
    <div class="lang">
      <a href="{U('ru',path)}" class="{'on' if L=='ru' else ''}">RU</a>
      <a href="{U('en',path)}" class="{'on' if L=='en' else ''}">EN</a>
    </div>
    <a class="btn" href="{U(L,'contacts/')}#form" data-consult>{esc(t['cta'])}</a>
    <button class="burger" aria-label="{esc(t['menu'])}"><i></i><i></i><i></i></button>
  </div>
</header>'''

def megamenu(L):
    t = TX[L]
    ships = ''.join(f'''<a class="mm-ship" href="{U(L,'destinations/'+d['slug']+'/')}">
      <b>{esc(d[L])}</b><span>{esc(', '.join((d['cats_ru'] if L=='ru' else d['cats_en'])[:4]))}</span></a>''' for d in DESTINATIONS)
    grp = collections.defaultdict(list)
    for s in SERVICES: grp[s['group']].append(s)
    cols = ''
    for gk, (gru, gen) in SERVICE_GROUPS.items():
        if gk not in grp: continue
        items = ''.join(f'<a href="{U(L,"services/"+s["slug"]+"/")}">{esc(s[L])}</a>' for s in grp[gk])
        cols += f'<div class="mm-col"><h4>{esc(gru if L=="ru" else gen)}</h4>{items}</div>'
    cols += f'''<div class="mm-col"><h4>{esc(t['unis'])}</h4>
      <a href="{U(L,'universities/')}">{'Великобритания' if L=='ru' else 'United Kingdom'}</a>
      <a href="{U(L,'europe/universities/')}">{'Европа' if L=='ru' else 'Europe'}</a>
      <a href="{U(L,'usa/universities/')}">{'США' if L=='ru' else 'United States'}</a>
      <a href="{U(L,'pathway/')}">{esc(t['pathway'])}</a></div>'''
    cols += f'''<div class="mm-col"><h4>{esc(t['schools'])}</h4>
      <a href="{U(L,'schools/')}">{'Великобритания' if L=='ru' else 'United Kingdom'}</a>
      <a href="{U(L,'europe/schools/')}">{'Европа' if L=='ru' else 'Europe'}</a>
      <a href="{U(L,'usa/schools/')}">{'США' if L=='ru' else 'United States'}</a>
      <a href="{U(L,'summer-programmes/')}">{esc(t['summer'])}</a></div>'''
    cols += f'''<div class="mm-col"><h4>Study Voyage</h4>
      <a href="{U(L,'about/')}">{esc(t['about'])}</a>
      <a href="{U(L,'cases/')}">{esc(t['cases'])}</a>
      <a href="{U(L,'courses/poland-admissions/')}">{esc(t['course'])}</a>
      <a href="{U(L,'assessment/')}">{esc(t['quiz'])}</a>
      <a href="{U(L,'contacts/')}">{esc(t['contacts'])}</a></div>'''
    return (f'<div id="megamenu">{mobile_nav(L)}'
            f'<div class="mm-ships">{ships}</div><div class="mm-grid">{cols}</div></div>')

def footer_html(L):
    t = TX[L]
    dcols = ''.join(f'<a href="{U(L,"destinations/"+d["slug"]+"/")}">{esc(d[L])}</a>' for d in DESTINATIONS)
    return f'''
<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <div class="brand" style="font-size:22px;margin-bottom:14px">{MK.badge()}<span>Study V<i style="color:var(--red);font-style:normal">o</i>yage</span></div>
        <p class="muted" style="font-size:13px;max-width:34ch">{BRAND['legal']} · Est. 2026<br>
        IČO: {BRAND['ico']} · DIČ: {BRAND['dic']}<br>{esc(BRAND['addr'])}</p>
        <p style="margin-top:14px"><a href="https://wa.me/{BRAND['wa'].replace('+','')}">WhatsApp {BRAND['wa_h']}</a>
        <a href="https://t.me/{BRAND['tg']}">Telegram @{BRAND['tg']}</a>
        <a href="mailto:{BRAND['email']}">{BRAND['email']}</a></p>
      </div>
      <div><h5>{esc(t['dests'])}</h5>{dcols}
        <a href="{U(L,'universities/')}">{esc(t['unis'])} · {'Великобритания' if L=='ru' else 'UK'}</a>
        <a href="{U(L,'schools/')}">{esc(t['schools'])} · {'Великобритания' if L=='ru' else 'UK'}</a>
        <a href="{U(L,'europe/universities/')}">{esc(t['unis'])} · {'Европа' if L=='ru' else 'Europe'}</a>
        <a href="{U(L,'europe/schools/')}">{esc(t['schools'])} · {'Европа' if L=='ru' else 'Europe'}</a>
        <a href="{U(L,'usa/universities/')}">{esc(t['unis'])} · {'США' if L=='ru' else 'US'}</a>
        <a href="{U(L,'usa/schools/')}">{esc(t['schools'])} · {'США' if L=='ru' else 'US'}</a></div>
      <div><h5>{esc(t['services'])}</h5>
        {''.join(f'<a href="{U(L,"services/"+s["slug"]+"/")}">{esc(s[L])}</a>' for s in SERVICES[:7])}
        <a href="{U(L,'services/')}">{esc(t['all'])}</a></div>
      <div><h5>Study Voyage</h5>
        <a href="{U(L,'about/')}">{esc(t['about'])}</a>
        <a href="{U(L,'cases/')}">{esc(t['cases'])}</a>
        <a href="{U(L,'courses/poland-admissions/')}">{esc(t['course'])}</a>
        <a href="{U(L,'contacts/')}">{esc(t['contacts'])}</a>
        <a href="{U(L,'legal/privacy/')}">{esc(t['privacy'])}</a>
        <a href="{U(L,'legal/terms/')}">{esc(t['terms'])}</a>
        <a href="{U(L,'legal/refund/')}">{esc(t['refund'])}</a>
        <a href="{U(L,'legal/cookie/')}">{esc(t['cookie'])}</a></div>
    </div>
    <div class="legal">
      <span>© 2026 {BRAND['legal']}</span>
      <span>RU · EN</span>
    </div>
  </div>
  <div class="fsail" aria-hidden="true"><hr>
    <img src="/assets/img/mark-light.png" width="380" height="283" alt="" loading="lazy" decoding="async">
  </div>
</footer>
<div id="cookie">
  <p>{'Мы используем cookie: необходимые — всегда, аналитические и маркетинговые — только с вашего согласия.' if L=='ru' else 'We use cookies: strictly necessary always, analytics and marketing only with your consent.'}</p>
  <div style="display:flex;gap:8px"><button class="btn ghost" data-ck="necessary">{'Только необходимые' if L=='ru' else 'Necessary only'}</button>
  <button class="btn" data-ck="all">{'Принять всё' if L=='ru' else 'Accept all'}</button></div>
</div>
<div id="lightbox"><img alt=""></div>
<div id="consult" hidden>
  <div class="cbg" data-close></div>
  <div class="cbox" role="dialog" aria-modal="true" aria-labelledby="ctitle">
    <button class="cx" data-close aria-label="{'Закрыть' if L=='ru' else 'Close'}">&#215;</button>
    <div class="cform-wrap">
      <h3 id="ctitle">{'Бесплатная консультация' if L=='ru' else 'Free consultation'}</h3>
      <p class="clede">{'Оставьте свои контакты, и мы свяжемся с вами.' if L=='ru' else 'Leave your details and we will get in touch.'}</p>
      <div class="rule" style="margin:18px 0 24px"></div>
      <form class="sv cform" data-form="consult" novalidate>
        <input type="hidden" name="subject" value="{'Бесплатная консультация' if L=='ru' else 'Free consultation'}">
        <input type="text" name="hp" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
        <div class="field"><label for="cf-name">{'Имя' if L=='ru' else 'Name'}</label>
          <input id="cf-name" name="name" autocomplete="name" placeholder="{esc(t['ph_name'])}" required></div>
        <div class="field"><label for="cf-email">Email</label>
          <input id="cf-email" name="email" type="email" inputmode="email" autocomplete="email" placeholder="name@mail.com"></div>
        <div class="field"><label for="cf-contact">{'Телефон / Telegram / WhatsApp' if L=='ru' else 'Phone / Telegram / WhatsApp'}</label>
          <input id="cf-contact" name="contact" inputmode="tel" autocomplete="tel" placeholder="+44 · @username"></div>
        <div class="field"><label for="cf-comment">{'Комментарий' if L=='ru' else 'Comment'} <i>{'необязательно' if L=='ru' else 'optional'}</i></label>
          <textarea id="cf-comment" name="comment" rows="3"></textarea></div>
        <div class="formerr" role="alert"></div>
        <button class="btn solid lg" type="submit">
          <span class="blabel">{'Отправить заявку' if L=='ru' else 'Send request'}</span>
          <span class="bspin" aria-hidden="true"></span></button>
        <p class="formnote">{esc(BRAND['reply'] if L=='ru' else BRAND['reply_en'])}</p>
      </form>
    </div>
    <div class="cdone" hidden>
      <span class="cmark" aria-hidden="true"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24"/><path d="M15 27l8 8 15-16"/></svg></span>
      <h3>{'Заявка успешно отправлена' if L=='ru' else 'Request sent'}</h3>
      <p>{'Спасибо! Мы получили ваши данные и свяжемся с вами в ближайшее время.' if L=='ru' else 'Thank you. We have received your details and will contact you shortly.'}</p>
      <button class="btn ghost" data-close type="button">{'Закрыть' if L=='ru' else 'Close'}</button>
    </div>
  </div>
</div>
<script src="/assets/app.js"></script>
</body></html>'''

def seo(path, L, title, desc):
    """SEO-заголовок и описание страницы.

    Если в content/pages.json в разделе seo есть запись для этого адреса
    и она заполнена — берём её. Пусто — остаётся то, что собрал шаблон.
    Так тексты для поиска правятся без единой строчки кода.
    """
    node = (CDB.PAGES.get('seo') or {}).get(path.strip('/') or 'home')
    if not isinstance(node, dict):
        return title, desc
    t = (node.get('title') or {}).get(L) if isinstance(node.get('title'), dict) else node.get('title')
    d = (node.get('description') or {}).get(L) if isinstance(node.get('description'), dict) else node.get('description')
    return ((t or '').strip() or title, (d or '').strip() or desc)


def page(L, path, title, desc, body, hero_js=False, bodycls=''):
    title, desc = seo(path, L, title, desc)
    h = head(L, title, desc, path, '', bodycls)
    return h + header_html(L, path) + megamenu(L) + body + footer_html(L)

REL = re.compile(r'(href|src)="/([^"]*)"')
def relativize(doc, cur_url):
    """Делаем ссылки относительными: сайт открывается и с диска, и с хостинга."""
    curdir = cur_url.strip('/')
    depth = len([x for x in curdir.split('/') if x])
    def f(m):
        attr, tgt = m.group(1), m.group(2)
        frag = ''
        for sep in ('#', '?'):
            i = tgt.find(sep)
            if i >= 0: frag = tgt[i:] + frag; tgt = tgt[:i]
        if tgt == '' or tgt.endswith('/'): tgt += 'index.html'
        up = '../' * depth if depth else './'
        return '%s="%s%s%s"' % (attr, up, tgt, frag)
    return REL.sub(f, doc)

def write(path, content):
    full = os.path.join(OUT, path.strip('/'))
    os.makedirs(full, exist_ok=True)
    open(os.path.join(full, 'index.html'), 'w', encoding='utf-8').write(
        relativize(content, path))

# ───────────────────────── блоки ─────────────────────────
def form_block(L, kind='short', title=None, subject=''):
    t = TX[L]
    dests = ''.join(f'<option>{esc(d[L])}</option>' for d in DESTINATIONS)
    ttl = title or ('Постройте свою стратегию поступления' if L == 'ru' else 'Build your admission strategy')
    lead = ('Расскажите нам о своей ситуации. Мы оценим исходную позицию и определим наиболее реалистичный путь к поступлению.'
            if L == 'ru' else
            'Tell us about your situation. We will assess your starting point and map the most realistic route.')
    return f'''
<div class="grid g2" style="align-items:start;gap:40px">
  <div>
    <h2>{esc(ttl)}</h2>
    <div class="rule" style="margin:20px 0"></div>
    <p class="lede">{esc(lead)}</p>
    <p style="margin-top:24px;display:flex;gap:10px;flex-wrap:wrap">
      <a class="btn ghost" href="https://wa.me/{BRAND['wa'].replace('+','')}">WhatsApp</a>
      <a class="btn ghost" href="https://t.me/{BRAND['tg']}">Telegram</a>
      <a class="btn ghost" href="mailto:{BRAND['email']}">Email</a>
    </p>
  </div>
  <form class="sv" id="form" data-form="{esc(kind)}" novalidate>
    <input type="hidden" name="subject" value="{esc(subject)}">
    <input type="text" name="hp" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
    <div class="f-row">
      <div class="field"><label>{esc(t['name'])}</label><input name="name" placeholder="{esc(t['ph_name'])}" required></div>
      <div class="field"><label>{esc(t['contact'])}</label><input name="contact" placeholder="{esc(t['ph_contact'])}" required></div>
    </div>
    <div class="field"><label>{esc(t['method'])}</label>
      <div class="radios">
        <label><input type="radio" name="method" value="WhatsApp" checked> WhatsApp</label>
        <label><input type="radio" name="method" value="Telegram"> Telegram</label>
        <label><input type="radio" name="method" value="Email"> Email</label>
      </div></div>
    <div class="field"><label>{esc(t['dest'])}</label><select name="destination"><option></option>{dests}</select></div>
    <div class="field"><label>{esc(t['comment'])}</label><textarea name="comment"></textarea></div>
    <label class="consent"><input type="checkbox" name="consent" required> <span>{esc(t['consent'])}</span></label>
    <div class="formerr"></div>
    <button class="btn solid lg" type="submit">{esc(t['send'])}</button>
    <p class="formnote">{esc(BRAND['reply'] if L=='ru' else BRAND['reply_en'])}</p>
    <div class="formmsg"><b>{esc(t['sent'])}</b><br>{esc(BRAND['reply'] if L=='ru' else BRAND['reply_en'])}</div>
  </form>
</div>'''

def cta_strip(L):
    t = TX[L]
    return f'''<section class="sec ink"><div class="wrap">{form_block(L)}</div></section>'''

# ───────────────────────── главная ─────────────────────────
def home(L):
    t = TX[L]

    dest_cards = ''
    for i, d in enumerate(DESTINATIONS):
        cats = (d['cats_ru'] if L == 'ru' else d['cats_en'])[:8]
        dest_cards += f'''<a href="{U(L,'destinations/'+d['slug']+'/')}">
          {IMG.fig(d['slug'], esc(d[L]))}
          <span class="n">0{i+1}</span>
          <h3>{esc(d[L])}</h3>
          <p>{esc(d['lead_ru'] if L=='ru' else d['lead_en'])}</p>
          <ul>{''.join(f'<li>{esc(c)}</li>' for c in cats)}</ul>
          <span class="go">{esc(t['more'])}</span></a>'''

    stages = ''.join(f'''<div class="stage rv"><div class="no">0{i+1}</div>
        <div><h3>{esc(s['title_ru'] if L=='ru' else s['title_en'])}</h3><p>{esc(s['text_ru'] if L=='ru' else s['text_en'])}</p></div></div>'''
        for i, s in enumerate(STAGES))

    svc = ''.join(f'''<a class="card rv" href="{U(L,'services/'+s['slug']+'/')}">
        {IC.icon(s['slug'])}<h3>{esc(s[L])}</h3><p>{esc(s['lead_ru'] if L=='ru' else s['lead_en'])}</p>
        <span class="more">{esc(t['more'])}</span></a>''' for s in SERVICES[:9])

    tst = ''.join(f'''<div class="tst rv"><p>«{esc(x['text_ru'] if L=='ru' else x['text_en'])}»</p>
        <div class="who"><b>{esc(x['name'])}</b> · {esc(x['place'])} · {esc(x['institution'])}</div></div>''' for x in TESTIMONIALS[:6])

    adv = [
      ('Личный опыт', 'First-hand experience',
       'Команда состоит из людей, которые сами учились в британских школах и университетах и знают систему изнутри.',
       'Our team studied in British schools and universities themselves and know the system from the inside.'),
      ('Персональная стратегия', 'A personal strategy',
       'Стратегия строится под академические результаты, бюджет, карьерные цели, уровень английского и сроки.',
       'Strategy is built around academic results, budget, career goals, English level and timing.'),
      ('Полное сопровождение', 'End-to-end support',
       'От первого анализа ситуации до поступления, переезда и начала обучения.',
       'From the first assessment to admission, relocation and the start of term.'),
      ('Поддержка на месте', 'Support on the ground',
       'Жильё, банковский счёт, транспорт, связь, медицина и первые действия после приезда.',
       'Housing, bank account, transport, phone, healthcare and the first steps after arrival.'),
      ('Все подходящие варианты', 'Every suitable option',
       'Подбор не ограничен партнёрскими учреждениями — ищем то, что подходит вашим целям.',
       'Selection is not limited to partner institutions — we look for what fits your goals.'),
      ('Оперативная связь', 'Direct communication',
       'Личный куратор и понятный канал связи, поддержка 24/7.',
       'A personal mentor, a clear channel and 24/7 support.'),
    ]
    advc = ''.join(f'<div class="card rv"><h3>{esc(a[0] if L=="ru" else a[1])}</h3><p>{esc(a[2] if L=="ru" else a[3])}</p></div>' for a in adv)

    unis = [r['ru']['title'] if L=='ru' else r['en']['title'] for r in UNI[:16]]
    ticker = ''.join('<li>%s</li>' % esc(x) for x in unis)
    figures = ''.join(
        '<div><b>%s<i>%s</i></b><span>%s</span></div>' % (a, b, c) for a, b, c in (
          (('94', '%', 'получают оффер') if L=='ru' else ('94', '%', 'receive an offer')),
          (('101', '', 'учреждения в базе') if L=='ru' else ('101', '', 'institutions listed')),
          (('11', '', 'лет практики') if L=='ru' else ('11', '', 'years of practice')),
          (('18', '', 'направлений работы') if L=='ru' else ('18', '', 'areas of work')),
        ))
    faq = [
      ('Когда начинать подготовку?',
       'За 12–18 месяцев до начала учёбы. За полгода тоже можно, но выбор программ сужается, '
       'а на Clearing и поздние подачи остаётся меньше времени.',
       'When should preparation start?',
       'Twelve to eighteen months before term. Six months is possible, but the choice narrows.'),
      ('Сколько стоит сопровождение?',
       'Зависит от объёма: от отдельной услуги до полного сопровождения. Точную смету '
       'называем после первой консультации, когда понятен профиль и список программ.',
       'How much does support cost?',
       'It depends on scope, from a single service to end-to-end support. We quote after the first call.'),
      ('Вы работаете только с партнёрскими университетами?',
       'Нет. Подбор не ограничен партнёрами — ищем то, что подходит целям и бюджету студента.',
       'Do you only work with partner universities?',
       'No. The shortlist is not limited to partners; we look for what fits the student.'),
      ('Что если аттестат не подходит под прямое поступление?',
       'Есть Foundation и pathway — программы-мосты. Мы подбираем маршрут, который '
       'реально приводит к нужной степени, а не просто заполняет год.',
       'What if the school certificate is not enough?',
       'Foundation and pathway programmes bridge the gap; we pick a route that leads to the degree.'),
    ]
    faqh = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (
        esc(q if L=='ru' else q2), esc(a if L=='ru' else a2)) for q, a, q2, a2 in faq)

    body = HERO.hero_markup(L, lambda p='': U(L, p)) + f'''


<div class="ticker" aria-hidden="true"><ul>{ticker}{ticker}</ul></div>

<section class="sec ink">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="up">{'Результаты' if L=='ru' else 'Results'}</span>
        <h2 style="margin-top:14px">{'Цифры, за которыми стоит работа' if L=='ru' else 'Numbers behind the work'}</h2>
        <div class="rule" style="margin-top:18px"></div></div>
    </div>
    <div class="figures rv">{figures}</div>
  </div>
</section>

<section class="sec ink">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="up">{'Направления' if L=='ru' else 'Destinations'}</span>
        <h2 style="margin-top:14px">{'Три маршрута — один подход' if L=='ru' else 'Three routes, one approach'}</h2>
        <div class="rule" style="margin-top:18px"></div></div>
      <a class="btn ghost" href="{U(L,'destinations/')}">{esc(t['dests'])}</a>
    </div>
    <div class="dest rv">{dest_cards}</div>
  </div>
</section>

<section class="sec paper">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="up">{'Как проходит работа' if L=='ru' else 'How it works'}</span>
        <h2 style="margin-top:14px">{'Восемь этапов от первого разговора до первых недель на месте' if L=='ru' else 'Eight stages from the first conversation to your first weeks there'}</h2>
        <div class="rule" style="margin-top:18px"></div></div>
    </div>
    <div class="stages">{stages}</div>
    <div class="media rv" style="margin-top:clamp(44px,6vw,88px)">
      {IMG.fig('process')}
      <div class="txt">
        <span class="up">{'Наш подход' if L=='ru' else 'Our approach'}</span>
        <h2 style="margin-top:14px">{'Стратегия строится вокруг студента, а не вокруг страны' if L=='ru' else 'The strategy is built around the student, not the country'}</h2>
        <p>{'Мы начинаем с профиля: оценки, язык, бюджет, карьерные цели и сроки. Только после этого появляется список программ — с честной оценкой шансов по каждой.' if L=='ru' else 'We start with the profile: grades, language, budget, goals and timing. Only then does a list of programmes appear.'}</p>
        <p style="margin-top:22px"><a class="btn ghost" href="{U(L,'about/')}">{'О компании' if L=='ru' else 'About us'}<em>&#8594;</em></a></p>
      </div>
    </div>
  </div>
</section>

<section class="sec ink">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="up">{'Услуги' if L=='ru' else 'Services'}</span>
        <h2 style="margin-top:14px">{'Что мы делаем' if L=='ru' else 'What we do'}</h2>
        <div class="rule" style="margin-top:18px"></div></div>
      <a class="btn ghost" href="{U(L,'services/')}">{esc(t['all'])}</a>
    </div>
    <div class="grid g3">{svc}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div><span class="up">{'Почему Study Voyage' if L=='ru' else 'Why Study Voyage'}</span>
      <h2 style="margin-top:14px">{'Мы прошли этот путь сами' if L=='ru' else 'We have been through this ourselves'}</h2>
      <div class="rule" style="margin-top:18px"></div></div></div>
    <div class="grid g3">{advc}</div>
  </div>
</section>

<section class="sec paper">
  <div class="wrap">
    <div class="sec-head"><div><span class="up">{'Каталог' if L=='ru' else 'Catalogue'}</span>
      <h2 style="margin-top:14px">{'100 учреждений Великобритании' if L=='ru' else '100 institutions in the United Kingdom'}</h2>
      <div class="rule" style="margin-top:18px"></div>
      <p class="lede" style="margin-top:18px">{'50 университетов и 50 школ с программами, локациями и фотографиями. Европа и США — по запросу, подбираем индивидуально.' if L=='ru' else '50 universities and 50 schools with programmes, locations and photographs. Europe and the US on request.'}</p></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn" href="{U(L,'universities/')}">{esc(t['unis'])}</a>
        <a class="btn ghost" href="{U(L,'schools/')}">{esc(t['schools'])}</a></div>
    </div>
  </div>
</section>

<section class="sec ink">
  <div class="wrap">
    <div class="sec-head"><div><span class="up">{'Отзывы' if L=='ru' else 'Stories'}</span>
      <h2 style="margin-top:14px">{'Клиенты Study Voyage' if L=='ru' else 'Study Voyage clients'}</h2>
      <div class="rule" style="margin-top:18px"></div></div>
      <a class="btn ghost" href="{U(L,'cases/')}">{esc(t['cases'])}</a></div>
    <div class="grid g3">{tst}</div>
  </div>
</section>

<section class="sec paper">
  <div class="wrap grid g2" style="align-items:center;gap:44px">
    <div>
      <span class="badge">{'Предварительный заказ' if L=='ru' else 'Pre-order'}</span>
      <h2 style="margin:16px 0 12px">{esc(COURSE[L])}</h2>
      <p class="lede">{esc(COURSE['lead_ru'] if L=='ru' else COURSE['lead_en'])}</p>
      <div class="price" style="margin-top:22px"><b>€{BRAND['course_price']}</b>
        <span class="muted">{'цена окончательная' if L=='ru' else 'final price'}</span></div>
      <p style="margin-top:22px;display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn solid" href="{U(L,'courses/poland-admissions/')}">{esc(t['more'])}</a></p>
    </div>
    <div class="routeline">
      {''.join(f'<div style="position:relative;padding:9px 0"><span class="dot" style="top:15px"></span>{esc(x)}</div>' for x in (COURSE['includes_ru'] if L=='ru' else COURSE['includes_en'])[:8])}
    </div>
  </div>
</section>

<section class="sec paper">
  <div class="wrap narrow">
    <div class="sec-head"><div><span class="up">{'Частые вопросы' if L=='ru' else 'FAQ'}</span>
      <h2 style="margin-top:14px">{'Коротко о главном' if L=='ru' else 'The short answers'}</h2>
      <div class="rule" style="margin-top:18px"></div></div></div>
    <div class="acc rv">{faqh}</div>
  </div>
</section>

<section class="closing">
  <div class="wrap">
    <span class="up">{'Первый шаг' if L=='ru' else 'First step'}</span>
    <h2 style="margin-top:16px">{'Расскажите о себе — вернёмся с честной оценкой шансов' if L=='ru' else 'Tell us about yourself and we will come back with an honest assessment'}</h2>
    <p>{'Пятнадцать минут разговора обычно экономят месяцы подготовки не в ту сторону.' if L=='ru' else 'Fifteen minutes of conversation usually saves months spent preparing in the wrong direction.'}</p>
    <div class="acts">
      <a class="btn solid" href="{U(L,'assessment/')}">{'Оценить шансы' if L=='ru' else 'Assess my chances'}<em>&#8594;</em></a>
      <a class="btn" href="{U(L,'contacts/')}#form" data-consult="{'Бесплатная консультация' if L=='ru' else 'Free consultation'}">{'Связаться' if L=='ru' else 'Get in touch'}<em>&#8594;</em></a>
    </div>
  </div>
  <svg class="rose" viewBox="0 0 200 200" fill="none" aria-hidden="true">
    <circle cx="100" cy="100" r="96" stroke="#F7F4EE" stroke-width="1"/>
    <circle cx="100" cy="100" r="78" stroke="#F7F4EE" stroke-width="1"/>
    <circle cx="100" cy="100" r="30" stroke="#F7F4EE" stroke-width="1"/>
    <path d="M100 8 L110 90 L100 100 L90 90 Z" fill="#F7F4EE"/>
    <path d="M100 192 L110 110 L100 100 L90 110 Z" stroke="#F7F4EE" stroke-width="1"/>
    <path d="M8 100 L90 110 L100 100 L90 90 Z" stroke="#F7F4EE" stroke-width="1"/>
    <path d="M192 100 L110 110 L100 100 L110 90 Z" stroke="#F7F4EE" stroke-width="1"/>
    <path d="M35 35 L98 98 M165 35 L102 98 M35 165 L98 102 M165 165 L102 102"
          stroke="#F7F4EE" stroke-width="1"/></svg>
  <svg class="swell" viewBox="0 0 960 46" preserveAspectRatio="none" aria-hidden="true">
    <path d="M-240 26 q 60 -9 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0 t 120 0"/>
    <path d="M-240 38 q 80 -7 160 0 t 160 0 t 160 0 t 160 0 t 160 0 t 160 0 t 160 0 t 160 0"/></svg>
  <div class="line"></div>
  <img class="sail" src="/assets/img/mark-light.png" width="380" height="283" alt="" loading="lazy" decoding="async">
</section>

<section class="sec ink"><div class="wrap">{form_block(L,'short')}</div></section>'''
    return page(L, '', 'Study Voyage — ' + ('образование за границей' if L == 'ru' else 'education abroad'),
                HERO.COPY[L]['sub'], body)

# ───────────────────────── направления ─────────────────────────
def destinations_index(L):
    t = TX[L]
    cards = ''
    for i, d in enumerate(DESTINATIONS):
        cats = (d['cats_ru'] if L == 'ru' else d['cats_en'])
        cards += f'''<a href="{U(L,'destinations/'+d['slug']+'/')}">
          {IMG.fig(d['slug'], esc(d[L]))}
          <span class="n">0{i+1}</span><h3>{esc(d[L])}</h3>
          <p>{esc(d['lead_ru'] if L=='ru' else d['lead_en'])}</p>
          <ul>{''.join(f'<li>{esc(c)}</li>' for c in cats)}</ul>
          <span class="go">{esc(t['more'])}</span></a>'''
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <span class="up">{esc(t['dests'])}</span>
      <h1 style="margin:18px 0 0;max-width:16ch">{'Три направления, один подход' if L=='ru' else 'Three destinations, one approach'}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{'Мы сопровождаем поступление в Великобританию, Европу и США. Маршрут и стратегия строятся под ваш профиль, а не под страну.' if L=='ru' else 'We support admission to the United Kingdom, Europe and the United States. The route is built around your profile, not around a country.'}</p>
      <div class="dest" style="margin-top:44px">{cards}</div></div></section>
      {IMG.band('uk')}
      <section class="sec ink"><div class="wrap">{form_block(L,'short')}</div></section>'''
    return page(L, 'destinations/', ('Направления' if L=='ru' else 'Destinations') + ' — Study Voyage',
                'Великобритания, Европа, США' if L=='ru' else 'United Kingdom, Europe, United States', body)

def destination(L, d):
    t = TX[L]
    cats = d['cats_ru'] if L == 'ru' else d['cats_en']
    expl = d['explain_ru'] if L == 'ru' else d['explain_en']
    catalog_link = U(L, 'universities/') if d['slug'] == 'uk' else None
    chips = ''.join(f'<li>{esc(c)}</li>' for c in cats)
    blocks = ''.join(f'''<div class="rv" style="padding:26px 0;border-bottom:1px solid rgba(10,22,38,.12)">
        <div class="grid g2" style="gap:26px;align-items:start">
          <h3>{esc(a)}</h3><p style="color:#5d7284">{esc(b)}</p></div></div>''' for a, b in expl)
    if d['slug'] == 'uk':
        acts = f'''<a class="btn solid" href="{U(L,'universities/')}">{'Найти университет' if L=='ru' else 'Find a university'}</a>
        <a class="btn ghost" href="{U(L,'schools/')}">{'Найти школу' if L=='ru' else 'Find a school'}</a>
        <a class="btn ghost" href="{U(L,'services/clearing/')}">{'Поступить через Clearing' if L=='ru' else 'Apply through Clearing'}</a>'''
        note = ''
    elif d['slug'] in ('europe', 'usa'):
        nu = len(RG.SETS[(d['slug'], 'university')])
        ns = len(RG.SETS[(d['slug'], 'school')])
        acts = f'''<a class="btn solid" href="{U(L,region_path(d['slug'],'university'))}">{'Найти университет' if L=='ru' else 'Find a university'}</a>
        <a class="btn ghost" href="{U(L,region_path(d['slug'],'school'))}">{'Найти школу' if L=='ru' else 'Find a school'}</a>
        <a class="btn ghost" href="{U(L,'services/')}">{esc(t['all'])}</a>'''
        note = f'''<div class="grid g2" style="margin-top:30px;gap:18px">
          <a class="card" href="{U(L,region_path(d['slug'],'university'))}">
            <span class="up">{esc(t['unis'])}</span>
            <h3 style="margin-top:10px">{nu}</h3>
            <p>{'Университеты и колледжи с программами, стоимостью и ключевыми показателями.' if L=='ru' else 'Universities and colleges with programmes, fees and key figures.'}</p>
            <span class="more">{esc(t['more'])}</span></a>
          <a class="card" href="{U(L,region_path(d['slug'],'school'))}">
            <span class="up">{esc(t['schools'])}</span>
            <h3 style="margin-top:10px">{ns}</h3>
            <p>{'Школы-пансионы и международные школы с программами и условиями проживания.' if L=='ru' else 'Boarding and international schools with curricula and boarding options.'}</p>
            <span class="more">{esc(t['more'])}</span></a>
          </div>'''
    else:
        acts = f'''<a class="btn solid" href="#form">{'Получить подборку' if L=='ru' else 'Get a shortlist'}</a>
        <a class="btn ghost" href="{U(L,'services/')}">{esc(t['all'])}</a>'''
        note = f'''<div class="card" style="margin-top:30px">
          <h3>{'Подбираем индивидуально' if L=='ru' else 'Selected individually'}</h3>
          <p>{'Каталог учреждений этого направления мы формируем под конкретный профиль: специальность, бюджет, язык программы и год поступления. Оставьте заявку — пришлём подборку с обоснованием по каждому варианту.' if L=='ru' else 'For this destination we build the shortlist around a specific profile: subject, budget, language of instruction and year of entry. Send a request and we will come back with options and the reasoning behind each.'}</p>
          </div>'''
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <span class="up">{esc(t['dests'])}</span>
      <h1 style="margin:18px 0 0">{esc(d[L])}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{esc(d['lead_ru'] if L=='ru' else d['lead_en'])}</p>
      <ul class="taglist">{chips}</ul>
      <p style="margin-top:28px;display:flex;gap:10px;flex-wrap:wrap">{acts}</p>
      {note}
      </div></section>
      <section class="sec paper"><div class="wrap">
        <div class="sec-head"><div><span class="up">{'Как устроено поступление' if L=='ru' else 'How admission works'}</span>
        <h2 style="margin-top:14px">{'Что нужно понимать до подачи' if L=='ru' else 'What to understand before applying'}</h2>
        <div class="rule" style="margin-top:18px"></div></div></div>
        {blocks}</div></section>
      <section class="sec ink"><div class="wrap">{form_block(L,'short',subject=d[L])}</div></section>'''
    return page(L, 'destinations/' + d['slug'] + '/', d[L] + ' — Study Voyage',
                clean(d['lead_ru'] if L == 'ru' else d['lead_en']), body)

# ───────────────────────── каталоги ─────────────────────────
def facet_values(recs, L, key):
    c = collections.Counter()
    for r in recs:
        d = r.get(L)
        if d:
            for v in d[key]: c[v] += 1
    return [v for v, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))]

def catalog(L, kind):
    t = TX[L]
    recs = UNI if kind == 'university' else SCH
    path = ('universities/' if kind == 'university' else 'schools/')
    title = t['unis'] if kind == 'university' else t['schools']
    facets = [('loc', t['loc'], 'location'), ('prog', t['prog'], 'programmes')]
    if kind == 'school':
        facets += [('stype', t['stype'], 'school_type'), ('board', t['board'], 'boarding')]
    fhtml = f'<input class="search" id="q" placeholder="{esc(t["search"])}">'
    for fkey, flab, attr in facets:
        vals = facet_values(recs, L, attr)
        if not vals: continue
        fhtml += f'<h4>{esc(flab)}</h4>'
        for v in vals[:26]:
            fhtml += (f'<label><input type="checkbox" data-facet="{fkey}" value="{esc(v)}">'
                      f'<span>{esc(v)}</span></label>')
    fhtml += f'<button class="btn ghost" id="reset" style="margin-top:18px;width:100%;justify-content:center">{esc(t["reset"])}</button>'

    cards = ''
    for r in recs:
        d = r.get(L) or r.get('en') or r.get('ru')
        if not d: continue
        img = d['images'][0] if d['images'] else ''
        loc = ', '.join(d['location'])
        tags = ''.join(f'<span>{esc(x)}</span>' for x in (d['programmes'][:3] + d['boarding'][:1]))
        search = (d['title'] + ' ' + loc + ' ' + ' '.join(d['programmes'])).lower()
        cards += f'''<a class="inst" href="{U(L,path+r['slug']+'/')}"
          data-name="{esc(d['title'])}" data-loc="{esc(loc)}"
          data-loc-f="{esc('|'.join(d['location']))}"
          data-prog="{esc('|'.join(d['programmes']))}"
          data-stype="{esc('|'.join(d['school_type']))}"
          data-board="{esc('|'.join(d['boarding']))}"
          data-search="{esc(search)}">
          <div class="ph">{f'<img src="{esc(img)}" alt="{esc(d["title"])}" loading="lazy">' if img else ''}</div>
          <div class="bd"><h3>{esc(d['title'])}</h3>
            <div class="loc">{esc(loc)}</div>
            <div class="tags">{tags}</div></div></a>'''

    body = f'''<section class="sec ink" style="padding-top:140px"><div class="wrap">
      <span class="up">{esc(t['insts'])}</span>
      <h1 style="margin:16px 0 0">{esc(title)}</h1>
      <div class="rule" style="margin:22px 0"></div>
      <p class="lede">{('Действующая база Study Voyage: ' if L=='ru' else 'The current Study Voyage database: ')}{len(recs)}
        {('учреждений Великобритании с программами, локациями и фотографиями.' if L=='ru' else 'institutions in the United Kingdom with programmes, locations and photographs.')}</p>
      </div></section>
      {IMG.band('universities' if kind=='university' else 'schools')}
      <section class="sec" style="padding-top:0"><div class="wrap" id="catalog">
        <div class="cat-layout">
          <aside class="filters">{fhtml}</aside>
          <div>
            <div class="catbar">
              <span>{esc(t['found'])}: <b id="count">{len(recs)}</b></span>
              <div class="chips" id="chips"></div>
              <select id="sort" class="search" style="width:auto;padding:8px 10px">
                <option value="name">{esc(t['sortName'])}</option>
                <option value="loc">{esc(t['sortLoc'])}</option></select>
            </div>
            <div class="results" id="results">{cards}</div>
            <div class="empty" id="empty" style="display:none">{esc(t['nothing'])}
              <p style="margin-top:16px"><a class="btn" href="{U(L,'contacts/')}#form">{esc(t['apply'])}</a></p></div>
          </div>
        </div></div></section>
      <section class="sec ink"><div class="wrap">{form_block(L,'short',subject=title)}</div></section>'''
    return page(L, path, title + ' — Study Voyage', clean(title), body)

def empty_catalog(L, slug, title, lead):
    t = TX[L]
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap narrow">
      <span class="up">{esc(t['insts'])}</span>
      <h1 style="margin:16px 0 0">{esc(title)}</h1>
      <div class="rule" style="margin:22px 0"></div>
      <p class="lede">{esc(lead)}</p>
      <div class="card" style="margin-top:34px">
        <h3>{'Подберём под ваш профиль' if L=='ru' else 'Selected for your profile'}</h3>
        <p>{'Мы формируем подборку под специальность, бюджет, уровень английского и год поступления, а не выдаём общий список. Оставьте заявку — вернёмся с вариантами и обоснованием по каждому.' if L=='ru' else 'We build a shortlist around your subject, budget, English level and year of entry rather than handing over a generic list.'}</p>
      </div></div></section>
      <section class="sec ink"><div class="wrap">{form_block(L,'short',subject=title)}</div></section>'''
    return page(L, slug, title + ' — Study Voyage', clean(lead), body)

# ───────────────────── каталоги Европы и США ─────────────────────
def region_path(region, kind):
    return RG.REGION[region]['path'] + ('universities/' if kind == 'university' else 'schools/')


def region_title(L, region, kind):
    t = TX[L]
    reg = RG.REGION[region][L]
    return (t['unis'] if kind == 'university' else t['schools']) + ' · ' + reg


def region_catalog(L, region, kind):
    t = TX[L]
    recs = RG.SETS[(region, kind)]
    path = region_path(region, kind)
    title = region_title(L, region, kind)
    reg = RG.REGION[region][L]

    fhtml = '<input class="search" id="q" placeholder="%s">' % esc(t['search'])
    for fkey, ru, en in RG.FACETS[(region, kind)]:
        vals = RG.facet_values(recs, L, fkey)
        if not vals:
            continue
        fhtml += '<h4>%s</h4>' % esc(ru if L == 'ru' else en)
        for v in vals[:30]:
            fhtml += ('<label><input type="checkbox" data-facet="%s" value="%s">'
                      '<span>%s</span></label>' % (fkey, esc(v), esc(v)))
    fhtml += ('<button class="btn ghost" id="reset" style="margin-top:18px;width:100%%;'
              'justify-content:center">%s</button>' % esc(t['reset']))

    cards = ''
    for r in recs:
        d = r[L]
        fc = d['facets']
        tags = ''.join('<span>%s</span>' % esc(x) for x in d['tags'][:3])
        search = (d['title'] + ' ' + d['place'] + ' ' + ' '.join(fc['prog']) +
                  ' ' + ' '.join(fc['field'])).lower()
        cards += ('<a class="inst" href="%s" data-name="%s" data-loc="%s" '
                  'data-geo="%s" data-prog="%s" data-field="%s" data-board="%s" '
                  'data-type="%s" data-search="%s">'
                  '<div class="ph mono"><span>%s</span></div>'
                  '<div class="bd"><h3>%s</h3><div class="loc">%s</div>'
                  '<div class="tags">%s</div></div></a>') % (
            U(L, path + r['slug'] + '/'), esc(d['title']), esc(d['place']),
            esc('|'.join(fc['geo'])), esc('|'.join(fc['prog'])), esc('|'.join(fc['field'])),
            esc('|'.join(fc['board'])), esc('|'.join(fc['type'])), esc(search),
            esc(r['initials']), esc(d['title']), esc(d['place']), tags)

    if L == 'ru':
        lead = ('База Study Voyage по направлению «%s»: %d %s с программами, '
                'стоимостью и ключевыми показателями.' % (
                    reg, len(recs),
                    'университетов и колледжей' if kind == 'university' else 'школ'))
    else:
        lead = ('The Study Voyage database for %s: %d %s with programmes, fees '
                'and key figures.' % (
                    reg, len(recs),
                    'universities and colleges' if kind == 'university' else 'schools'))

    other_kind = 'school' if kind == 'university' else 'university'
    band_key = region + '-' + ('uni' if kind == 'university' else 'school')

    body = ('<section class="sec ink" style="padding-top:140px"><div class="wrap">'
            '<a href="%s" class="up">&larr; %s</a>'
            '<h1 style="margin:16px 0 0">%s</h1>'
            '<div class="rule" style="margin:22px 0"></div>'
            '<p class="lede">%s</p>'
            '<p style="margin-top:22px;display:flex;gap:10px;flex-wrap:wrap">'
            '<a class="btn ghost" href="%s">%s &middot; %s</a></p>'
            '</div></section>'
            '%s'
            '<section class="sec" style="padding-top:0"><div class="wrap" id="catalog">'
            '<div class="cat-layout"><aside class="filters">%s</aside><div>'
            '<div class="catbar"><span>%s: <b id="count">%d</b></span>'
            '<div class="chips" id="chips"></div>'
            '<select id="sort" class="search" style="width:auto;padding:8px 10px">'
            '<option value="name">%s</option><option value="loc">%s</option></select></div>'
            '<div class="results" id="results">%s</div>'
            '<div class="empty" id="empty" style="display:none">%s'
            '<p style="margin-top:16px"><a class="btn" href="%s">%s</a></p></div>'
            '</div></div></div></section>'
            '<section class="sec ink"><div class="wrap">%s</div></section>') % (
        U(L, 'destinations/' + region + '/'), esc(reg),
        esc(t['unis'] if kind == 'university' else t['schools']),
        esc(lead),
        U(L, region_path(region, other_kind)),
        esc(t['schools'] if kind == 'university' else t['unis']), esc(reg),
        IMG.band(band_key),
        fhtml, esc(t['found']), len(recs), esc(t['sortName']), esc(t['sortLoc']),
        cards, esc(t['nothing']), U(L, 'contacts/') + '#form', esc(t['apply']),
        form_block(L, 'short', subject=title))
    return page(L, path, title + ' — Study Voyage', clean(lead), body)


def region_institution(L, r):
    t = TX[L]
    d = r[L]
    region, kind = r['region'], r['kind']
    path = region_path(region, kind) + r['slug'] + '/'
    back = U(L, region_path(region, kind))
    reg = RG.REGION[region][L]
    fh = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(a), esc(b)) for a, b in d['facts'])
    desc = ''.join('<p style="margin-bottom:14px">%s</p>' % esc(p) for p in d['desc'])
    site = ''
    if r['website']:
        site = ('<p style="margin-top:22px"><a class="btn ghost" href="%s" target="_blank" '
                'rel="noopener">%s &#8599;</a></p>' % (
                    esc(r['website']), 'Официальный сайт' if L == 'ru' else 'Official website'))
    chipl = (d['facets']['prog'] + d['facets']['field'])[:10]
    chips = ('<ul class="taglist" style="margin-top:22px">%s</ul>'
             % ''.join('<li>%s</li>' % esc(x) for x in chipl)) if chipl else ''
    visit = ('<a class="btn ghost lg" href="%s" data-consult="%s">%s</a>'
             % (U(L, 'contacts/') + '#form', esc(d['title']), esc(t['visit']))
             if kind == 'school' else '')
    gal, vid = media_blocks(L, r, d['title'])
    schema = json.dumps({"@context": "https://schema.org",
                         "@type": "CollegeOrUniversity" if kind == 'university' else "School",
                         "name": d['title'],
                         "url": "https://studyvoyage.co.uk" + U(L, path),
                         "address": d['place']}, ensure_ascii=False)
    note = ('Сведения приведены справочно и собраны из открытых источников. Актуальные требования, '
            'стоимость и сроки подтверждает учебное заведение.' if L == 'ru' else
            'Information is provided for reference and collected from public sources. Current '
            'requirements, fees and deadlines are confirmed by the institution.')
    # Если у карточки есть фотография — шапка такая же, как у британских
    # страниц. Если нет — прежняя монограмма, чтобы страница не выглядела пустой.
    main_img = next((u for u in (r.get('images') or []) if u), '')
    if main_img:
        hero_open = ('<div class="hero-inst"><img src="%s" alt="%s">'
                     % (esc(main_img), esc(d['title'])))
    else:
        hero_open = ('<div class="hero-inst mono">'
                     '<div class="crest" aria-hidden="true"><span>%s</span></div>'
                     % esc(r['initials']))
    body = ('%s'
            '<div class="in wrap">'
            '<a href="%s" class="up" style="display:inline-block;margin-bottom:14px">&larr; %s &middot; %s</a>'
            '<h1>%s</h1><p class="lede" style="margin-top:12px">%s</p></div></div>'
            '<section class="sec ink" style="padding-top:44px"><div class="wrap">'
            '<dl class="facts">%s</dl>'
            '<div class="grid g2" style="gap:44px;align-items:start">'
            '<div>%s%s%s</div>'
            '<aside class="card"><h3>%s</h3><p>%s</p>'
            '<p style="margin-top:20px;display:flex;flex-direction:column;gap:10px">'
            '<a class="btn solid lg" href="%s">%s</a>%s'
            '<a class="btn ghost lg" href="%s" data-consult="%s">%s</a></p>'
            '<p class="formnote" style="margin-top:14px">%s</p></aside>'
            '</div>%s%s</div></section>'
            '<script type="application/ld+json">%s</script>') % (
        hero_open, back,
        esc(t['unis'] if kind == 'university' else t['schools']), esc(reg),
        esc(d['title']), esc(d['place']), fh, desc, chips, site,
        'Подходит ли вам это учреждение' if L == 'ru' else 'Is this the right fit',
        ('Оценим ваш профиль относительно требований и вернёмся с честным ответом о шансах и о том, '
         'что можно усилить.' if L == 'ru' else
         'We will assess your profile against the requirements and come back with an honest answer '
         'about your chances.'),
        U(L, 'assessment/') + '?institution=' + esc(d['title']), esc(t['assess']), visit,
        U(L, 'contacts/') + '#form', esc(d['title']), esc(t['consult']), note, gal, vid, schema)
    return page(L, path, d['title'] + ' — Study Voyage', clean(' '.join(d['desc'])[:180]), body,
                bodycls='darktop')


# ───────────────────────── карточка учреждения ─────────────────────────

# ───────────────────────── медиа учреждения ─────────────────────────

def media_blocks(L, rec, title):
    """Галерея и видео.

    Вместо тяжёлого плеера страница отдаёт превью-картинку. Настоящий
    YouTube подключается только после клика — и через официальный API,
    чтобы поймать случай «владелец запретил встраивание» и показать
    аккуратную ссылку вместо чёрного прямоугольника с ошибкой.
    """
    imgs = [u for u in (rec.get('images') or []) if u]
    gal = ''
    if len(imgs) > 1:
        gal = ('<h3 style="margin:44px 0 16px">%s</h3><div class="gal">%s</div>' % (
            esc('Фотографии' if L == 'ru' else 'Photographs'),
            ''.join('<img src="%s" alt="%s" loading="lazy" decoding="async">' % (esc(u), esc(title))
                    for u in imgs[1:13])))
    vid = ''
    vid_id = CDB.youtube_id(rec.get('video'))
    if vid_id:
        watch = 'https://www.youtube.com/watch?v=' + vid_id
        vid = (
            '<h3 style="margin:44px 0 16px">%s</h3>'
            '<div class="ytbox" data-yt="%s" data-href="%s">'
            '<button class="yt" type="button" aria-label="%s">'
            '<img src="https://i.ytimg.com/vi/%s/maxresdefault.jpg" '
            'data-fb="https://i.ytimg.com/vi/%s/hqdefault.jpg" alt="%s" '
            'loading="lazy" decoding="async">'
            '<span class="play" aria-hidden="true"></span></button>'
            '<div class="ytload" aria-hidden="true"><span></span></div>'
            '<div class="ytfail"><p>%s</p>'
            '<a class="btn ghost" href="%s" target="_blank" rel="noopener">%s &#8599;</a></div>'
            '</div>') % (
            esc('Видео' if L == 'ru' else 'Video'),
            esc(vid_id), esc(watch),
            esc(('Смотреть видео о ' if L == 'ru' else 'Watch a video about ') + title),
            esc(vid_id), esc(vid_id), esc(title),
            esc('Ролик нельзя показать прямо на сайте — его владелец разрешил просмотр '
                'только на YouTube.' if L == 'ru' else
                'This video cannot be played here — the owner allows viewing on YouTube only.'),
            esc(watch),
            esc('Смотреть на YouTube' if L == 'ru' else 'Watch on YouTube'))
    return gal, vid


def institution(L, r):
    t = TX[L]
    d = r.get(L) or r.get('en') or r.get('ru')
    path = ('universities/' if r['kind'] == 'university' else 'schools/') + r['slug'] + '/'
    img = d['images'][0] if d['images'] else ''
    facts = []
    if d['location']: facts.append((t['loc'], ', '.join(d['location'])))
    if d['programmes']: facts.append((t['progs'], ', '.join(d['programmes'])))
    if d['school_type']: facts.append((t['stype'], ', '.join(d['school_type'])))
    if d['boarding']: facts.append((t['board'], ', '.join(d['boarding'])))
    if d['address']: facts.append((t['address'], d['address']))
    fh = ''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in facts)
    desc = ''.join(f'<p style="margin-bottom:14px">{esc(p)}</p>' for p in d['desc'])
    alum = ''
    if d['alumni']:
        alum = (f'<h3 style="margin:36px 0 14px">{esc(t["alumni"])}</h3>'
                + ''.join(f'<p style="margin-bottom:10px;color:var(--mist)">{esc(p)}</p>' for p in d['alumni']))
    gal, vid = media_blocks(L, r, d['title'])
    site = ''
    if r.get('website'):
        site = ('<p style="margin-top:22px"><a class="btn ghost" href="%s" target="_blank" '
                'rel="noopener">%s &#8599;</a></p>' % (
                    esc(r['website']), 'Официальный сайт' if L == 'ru' else 'Official website'))
    other = 'Университеты' if r['kind'] == 'university' else 'Школы'
    back = U(L, 'universities/' if r['kind'] == 'university' else 'schools/')
    visit = (f'<a class="btn ghost lg" href="{U(L,"contacts/")}#form" data-consult="{esc(d["title"])}">{esc(t["visit"])}</a>'
             if r['kind'] == 'school' else '')
    schema = json.dumps({"@context":"https://schema.org","@type":"CollegeOrUniversity" if r['kind']=='university' else "School",
        "name": d['title'], "address": d['address'], "image": d['images'][:3],
        "url": "https://studyvoyage.co.uk" + U(L, path)}, ensure_ascii=False)
    body = f'''<div class="hero-inst">
      {f'<img src="{esc(img)}" alt="{esc(d["title"])}">' if img else ''}
      <div class="in wrap">
        <a href="{back}" class="up" style="display:inline-block;margin-bottom:14px">← {esc(t['back'])}</a>
        <h1>{esc(d['title'])}</h1>
        <p class="lede" style="margin-top:12px">{esc(', '.join(d['location']))}</p>
      </div></div>
      <section class="sec ink" style="padding-top:44px"><div class="wrap">
        <dl class="facts">{fh}</dl>
        <div class="grid g2" style="gap:44px;align-items:start">
          <div>{desc}{site}{alum}</div>
          <aside class="card">
            <h3>{'Подходит ли вам это учреждение' if L=='ru' else 'Is this the right fit'}</h3>
            <p>{'Оценим ваш профиль относительно требований и вернёмся с честным ответом о шансах и о том, что можно усилить.' if L=='ru' else 'We will assess your profile against the requirements and come back with an honest answer about your chances.'}</p>
            <p style="margin-top:20px;display:flex;flex-direction:column;gap:10px">
              <a class="btn solid lg" href="{U(L,'assessment/')}?institution={esc(d['title'])}">{esc(t['assess'])}</a>
              {visit}
              <a class="btn ghost lg" href="{U(L,'contacts/')}#form" data-consult="{esc(d['title'])}">{esc(t['consult'])}</a></p>
            <p class="formnote" style="margin-top:14px">{'Сведения приведены справочно. Актуальные требования, стоимость и сроки подтверждает учебное заведение.' if L=='ru' else 'Information is provided for reference. Current requirements, fees and deadlines are confirmed by the institution.'}</p>
          </aside>
        </div>
        {gal}{vid}
      </div></section>
      <script type="application/ld+json">{schema}</script>'''
    return page(L, path, d['title'] + ' — Study Voyage', clean(' '.join(d['desc'])[:180]), body,
                bodycls='darktop')

# ───────────────────────── услуги ─────────────────────────
def services_index(L):
    t = TX[L]
    full = next((x for x in SERVICES if x['slug'] == 'full-admission-support'), None)
    rest = [x for x in SERVICES if x['slug'] != 'full-admission-support']

    grp = collections.defaultdict(list)
    for s in rest:
        grp[s['group']].append(s)
    out = ''
    for gk, (gru, gen) in SERVICE_GROUPS.items():
        if gk not in grp:
            continue
        cards = ''.join(
            '<a class="card rv" href="%s">%s<h3>%s</h3><p>%s</p>'
            '<span class="more">%s</span></a>' % (
                U(L, 'services/' + s['slug'] + '/'), IC.icon(s['slug']), esc(s[L]),
                esc(s['lead_ru'] if L == 'ru' else s['lead_en']), esc(t['more']))
            for s in grp[gk])
        out += ('<div style="margin-top:52px"><span class="up">%s</span>'
                '<div class="grid g3" style="margin-top:18px">%s</div></div>'
                % (esc(gru if L == 'ru' else gen), cards))

    steps = (('01', 'Стратегия'), ('02', 'Учреждения'), ('03', 'Документы'),
             ('04', 'Подача'), ('05', 'Оффер')) if L == 'ru' else (
            ('01', 'Strategy'), ('02', 'Institutions'), ('03', 'Documents'),
            ('04', 'Applications'), ('05', 'Offer'))
    steph = ''.join('<div><b>%s</b><span>%s</span></div>' % (a, esc(b)) for a, b in steps)

    fullblock = ''
    if full:
        fullblock = (
            '<div class="fullsvc rv">'
            '<span class="up">%s</span>'
            '<h2>%s</h2>'
            '<p class="big">%s</p>'
            '<div class="steps">%s</div>'
            '<div class="acts">'
            '<a class="btn solid lg" href="%s">%s<em>&#8594;</em></a>'
            '<a class="btn lg" data-consult>%s</a>'
            '</div>'
            '<img class="ship" src="%s" width="600" height="600" alt="" '
            'loading="lazy" decoding="async">'
            '</div>') % (
            'Главное предложение' if L == 'ru' else 'The core offer',
            CDB.PAGES['services']['full']['kicker'][L],
            CDB.PAGES['services']['full']['text'][L],
            steph,
            U(L, 'services/full-admission-support/'),
            'Что входит' if L == 'ru' else 'What is included',
            'Бесплатная консультация' if L == 'ru' else 'Free consultation',
            '/assets/img/mark-light.png')

    body = ('<section class="sec ink" style="padding-top:150px"><div class="wrap">'
            '<span class="up">%s</span>'
            '<h1 style="margin:16px 0 0;max-width:18ch">%s</h1>'
            '<div class="rule" style="margin:24px 0"></div>'
            '<p class="lede">%s</p>'
            '%s'
            '<p class="up" style="margin-top:58px;color:var(--ink-45)">%s</p>'
            '%s</div></section>'
            '<section class="sec ink"><div class="wrap">%s</div></section>') % (
        esc(t['services']),
        CDB.PAGES['services']['title'][L],
        CDB.PAGES['services']['lead'][L],
        fullblock,
        CDB.PAGES['services']['individual'][L],
        out,
        form_block(L, 'short'))
    return page(L, 'services/', CDB.PAGES['services']['seo']['title'][L],
                CDB.PAGES['services']['seo']['description'][L], body)

def service(L, s):
    t = TX[L]
    inc = s['inc_ru'] if L == 'ru' else s['inc_en']
    items = ''.join(f'<div style="position:relative;padding:10px 0;border-bottom:1px solid rgba(10,22,38,.1)">'
                    f'<span class="dot" style="top:16px"></span>{esc(x)}</div>' for x in inc)
    rel = [x for x in SERVICES if x['group'] == s['group'] and x['slug'] != s['slug']][:3]
    relh = ''.join(f'<a class="card" href="{U(L,"services/"+x["slug"]+"/")}"><h3>{esc(x[L])}</h3>'
                   f'<p>{esc(x["lead_ru"] if L=="ru" else x["lead_en"])}</p></a>' for x in rel)
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <a href="{U(L,'services/')}" class="up">← {esc(t['services'])}</a>
      <h1 style="margin:18px 0 0;max-width:18ch">{esc(s[L])}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{esc(s['lead_ru'] if L=='ru' else s['lead_en'])}</p>
      <div class="card" style="margin-top:34px;max-width:640px">
        <span class="up">{'Результат' if L=='ru' else 'Outcome'}</span>
        <p style="margin-top:10px;font-size:17px">{esc(s['res_ru'] if L=='ru' else s['res_en'])}</p></div>
      </div></section>
      <section class="sec paper"><div class="wrap">
        <div class="sec-head"><div><span class="up">{'Что входит' if L=='ru' else 'What is included'}</span>
          <h2 style="margin-top:14px">{'Состав услуги' if L=='ru' else 'Scope of work'}</h2>
          <div class="rule" style="margin-top:18px"></div></div></div>
        <div class="grid g2" style="gap:0 44px"><div class="routeline">{items}</div>
        <div><h3>{'Как проходит' if L=='ru' else 'How it runs'}</h3>
          <p style="color:#5d7284;margin-top:12px">{'Начинаем с разговора о ситуации и целях. Дальше фиксируем объём работ, сроки и порядок взаимодействия, чтобы вы понимали, что происходит на каждом этапе и что требуется от вас.' if L=='ru' else 'We start with a conversation about your situation and goals. Then we agree the scope, timing and how we will work together, so you know what happens at each stage.'}</p>
          <p style="margin-top:22px"><a class="btn solid" href="#form">{esc(t['apply'])}</a></p>
          <p class="formnote" style="margin-top:16px;color:#5d7284">{'Мы не гарантируем поступление, визу или стипендию: эти решения принимают учебные заведения и государственные органы.' if L=='ru' else 'We do not guarantee admission, a visa or a scholarship: those decisions are made by institutions and public authorities.'}</p>
        </div></div></div></section>
      {f'<section class="sec ink"><div class="wrap"><h2>{"Смежные услуги" if L=="ru" else "Related services"}</h2><div class="rule" style="margin:20px 0 30px"></div><div class="grid g3">{relh}</div></div></section>' if relh else ''}
      <section class="sec ink"><div class="wrap">{form_block(L,'short',subject=s[L])}</div></section>'''
    return page(L, 'services/' + s['slug'] + '/', s[L] + ' — Study Voyage',
                clean(s['lead_ru'] if L == 'ru' else s['lead_en']), body)

# ───────────────────────── курс ─────────────────────────
def course_page(L):
    t = TX[L]
    inc = COURSE['includes_ru'] if L == 'ru' else COURSE['includes_en']
    fit = COURSE['fit_ru'] if L == 'ru' else COURSE['fit_en']
    nofit = COURSE['nofit_ru'] if L == 'ru' else COURSE['nofit_en']
    li = lambda arr: ''.join(f'<div style="position:relative;padding:9px 0"><span class="dot" style="top:15px"></span>{esc(x)}</div>' for x in arr)
    faq = [
      ('Когда откроется доступ', 'When does access open',
       'Курс находится в подготовке. Доступ открывается автоматически после готовности — уведомление придёт на указанную почту.',
       'The course is in preparation. Access opens automatically once it is ready — a notification will be sent to the email you provide.'),
      ('Можно ли вернуть деньги', 'Can I get a refund',
       'Да. Пока доступ не выдан, возврат производится в полном объёме по первому запросу, без объяснения причин. Если доступ не будет открыт в течение 12 месяцев с даты оплаты, оплата возвращается автоматически.',
       'Yes. Until access is granted, a full refund is made on request without giving reasons. If access is not opened within 12 months of payment, the amount is refunded automatically.'),
      ('Кому курс не подходит', 'Who the course is not for',
       'Сложным академическим ситуациям, срочному поступлению и тем, кому нужно полностью делегировать процесс.',
       'Complex academic situations, urgent admission, and those who need to delegate the process entirely.'),
    ]
    faqh = ''.join(f'''<div style="padding:20px 0;border-bottom:1px solid rgba(245,242,236,.1)">
      <h3>{esc(a if L=='ru' else b)}</h3><p class="muted" style="margin-top:8px">{esc(c if L=='ru' else d)}</p></div>'''
      for a, b, c, d in faq)
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <a href="{U(L,'courses/')}" class="up">← {esc(t['courses'])}</a>
      <span class="badge" style="display:inline-block;margin:18px 0 0">{'Предварительный заказ' if L=='ru' else 'Pre-order'}</span>
      <h1 style="margin:16px 0 0;max-width:16ch">{esc(COURSE[L])}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{esc(COURSE['lead_ru'] if L=='ru' else COURSE['lead_en'])}</p>
      <div class="grid g2" style="margin-top:40px;gap:40px;align-items:start">
        <div class="card">
          <span class="up">{'Главный результат' if L=='ru' else 'The outcome'}</span>
          <p style="margin-top:10px;font-size:17px">{esc(COURSE['result_ru'] if L=='ru' else COURSE['result_en'])}</p>
          <div class="price" style="margin-top:26px"><b>€{BRAND['course_price']}</b>
            <span class="muted">{'цена окончательная, НДС не начисляется' if L=='ru' else 'final price, no VAT added'}</span></div>
          <p style="margin-top:22px"><button class="btn solid lg" data-stripe>{'Купить курс' if L=='ru' else 'Buy the course'}</button></p>
          <p class="formnote" style="margin-top:12px">{'Это предварительный заказ: курс находится в подготовке, доступ откроется автоматически после готовности. Возврат в полном объёме по запросу в любой момент до выдачи доступа.' if L=='ru' else 'This is a pre-order: the course is in preparation and access opens automatically once ready. Full refund on request at any time before access is granted.'}</p>
          <div id="preorder-demo" style="display:none;margin-top:18px;border:1px solid var(--gold);padding:16px">
            <b>{'Оплата не подключена в этой сборке.' if L=='ru' else 'Payment is not connected in this build.'}</b>
            <p class="formnote" style="margin-top:8px">{'Укажите ссылку Stripe Checkout или ключ в assets/config.js — кнопка начнёт вести на оплату без изменений кода.' if L=='ru' else 'Add a Stripe Checkout link or key in assets/config.js and the button will lead to payment with no code changes.'}</p>
          </div>
        </div>
        <div class="routeline"><span class="up">{'Что входит' if L=='ru' else 'What is included'}</span>{li(inc)}</div>
      </div></div></section>
      {IMG.band('course')}
      <section class="sec paper"><div class="wrap grid g2" style="gap:44px">
        <div><h2>{'Кому подходит' if L=='ru' else 'Who it suits'}</h2><div class="rule" style="margin:18px 0"></div>
          <div class="routeline">{li(fit)}</div></div>
        <div><h2>{'Кому не подходит' if L=='ru' else 'Who it does not suit'}</h2><div class="rule" style="margin:18px 0"></div>
          <div class="routeline">{li(nofit)}</div></div>
      </div></section>
      <section class="sec ink"><div class="wrap narrow"><h2>{'Частые вопросы' if L=='ru' else 'Frequently asked'}</h2>
        <div class="rule" style="margin:20px 0 20px"></div>{faqh}</div></section>
      <section class="sec ink"><div class="wrap">{form_block(L,'short',subject=COURSE[L])}</div></section>'''
    return page(L, 'courses/poland-admissions/', COURSE[L] + ' — Study Voyage',
                clean(COURSE['lead_ru'] if L == 'ru' else COURSE['lead_en']), body)

def courses_index(L):
    t = TX[L]
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <span class="up">{esc(t['courses'])}</span>
      <h1 style="margin:16px 0 0">{'Автономные курсы' if L=='ru' else 'Self-guided courses'}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{'Цифровые продукты для тех, кто готов пройти путь самостоятельно по понятной инструкции.' if L=='ru' else 'Digital products for those ready to do it themselves, following a clear system.'}</p>
      <div class="grid g2" style="margin-top:40px">
        <a class="card" href="{U(L,'courses/poland-admissions/')}">
          <span class="badge">{'Предварительный заказ' if L=='ru' else 'Pre-order'}</span>
          <h3 style="margin-top:14px">{esc(COURSE[L])}</h3>
          <p>{esc(COURSE['lead_ru'] if L=='ru' else COURSE['lead_en'])}</p>
          <div class="price" style="margin-top:18px"><b style="font-size:34px">€{BRAND['course_price']}</b></div>
          <span class="more">{esc(t['more'])}</span></a>
      </div></div></section>'''
    return page(L, 'courses/', ('Курсы' if L=='ru' else 'Courses') + ' — Study Voyage', '', body)

# ───────────────────────── квиз ─────────────────────────
def quiz_page(L):
    t = TX[L]
    steps = ''
    for i, st in enumerate(QUIZ):
        fields = ''
        for key, ru, en, kind, opts_ru, opts_en in st['fields']:
            lab = ru if L == 'ru' else en
            opts = opts_ru if L == 'ru' else opts_en
            if kind == 'text':
                fields += f'<div class="field"><label>{esc(lab)}</label><input name="{key}"></div>'
            elif kind == 'textarea':
                fields += f'<div class="field"><label>{esc(lab)}</label><textarea name="{key}"></textarea></div>'
            elif kind == 'select':
                o = ''.join(f'<option>{esc(x)}</option>' for x in opts)
                fields += f'<div class="field"><label>{esc(lab)}</label><select name="{key}"><option></option>{o}</select></div>'
            elif kind == 'radio':
                r = ''.join(f'<label><input type="radio" name="{key}" value="{esc(x)}"> {esc(x)}</label>' for x in opts)
                fields += f'<div class="field"><label>{esc(lab)}</label><div class="radios">{r}</div></div>'
        lead = st.get('lead_ru' if L == 'ru' else 'lead_en', '')
        steps += f'''<div class="qstep"><span class="up">{esc(st['title_ru'] if L=='ru' else st['title_en'])}</span>
          {f'<p class="qhint" style="margin:8px 0 6px">{esc(lead)}</p>' if lead else ''}
          <div class="f-row">{fields}</div></div>'''
    bars = ''.join('<i></i>' for _ in QUIZ)
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap narrow">
      <span class="up">{esc(t['quiz'])}</span>
      <h1 style="margin:16px 0 0">{'Оценим ваши шансы' if L=='ru' else 'Let us assess your chances'}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{'Пять коротких шагов. Мы не показываем автоматическую вероятность поступления — вместо этого специалист разбирает профиль и возвращается с честной оценкой и планом.' if L=='ru' else 'Five short steps. We do not show an automated probability — a specialist reviews your profile and comes back with an honest assessment and a plan.'}</p>
      <form class="quiz sv" id="quiz" data-form="assessment" style="margin-top:34px" novalidate>
        <input type="text" name="hp" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
        <div class="qbar">{bars}</div>
        <div id="qbody">{steps}</div>
        <div class="formerr" id="qerr"></div>
        <div class="qnav">
          <button type="button" class="btn ghost" id="qback">{'Назад' if L=='ru' else 'Back'}</button>
          <div style="display:flex;gap:14px;align-items:center">
            <a href="#" class="qhint" id="qskip">{'Пропустить' if L=='ru' else 'Skip'}</a>
            <button type="button" class="btn solid" id="qnext">{'Дальше' if L=='ru' else 'Next'}</button></div>
        </div>
        <div id="qdone" style="display:none">
          <h2>{'Профиль получен' if L=='ru' else 'Profile received'}</h2>
          <div class="rule in" style="margin:18px 0"></div>
          <p class="lede">{esc(BRAND['reply'] if L=='ru' else BRAND['reply_en'])}.</p>
          <p style="margin-top:22px;display:flex;gap:10px;flex-wrap:wrap">
            <a class="btn ghost" href="https://wa.me/{BRAND['wa'].replace('+','')}">WhatsApp</a>
            <a class="btn ghost" href="https://t.me/{BRAND['tg']}">Telegram</a>
            <a class="btn" href="{U(L,'universities/')}">{esc(t['unis'])}</a></p>
        </div>
      </form>
      <p class="formnote" style="margin-top:18px">{'Обязательны только имя и контакт на втором шаге — остальное можно пропустить.' if L=='ru' else 'Only the name and contact on step two are required — the rest is optional.'}</p>
      </div></section>
      {IMG.band('assessment')}'''
    return page(L, 'assessment/', ('Оценить шансы' if L=='ru' else 'Assess my chances') + ' — Study Voyage', '', body)

# ───────────────────────── о нас / кейсы / контакты ─────────────────────────
def about(L):
    """Все тексты страницы берутся из content/pages.json → about."""
    t = TX[L]
    A = CDB.PAGES['about']
    tr = lambda node: (node or {}).get(L, '')

    cards = ''.join(
        '<div class="adv rv"><span class="no">%s</span>'
        '<div class="big"><b>%s</b><span>%s</span></div>'
        '<h3>%s</h3><p>%s</p></div>' % (
            esc(v['no']), esc(v['figure']), esc(tr(v['caption'])),
            esc(tr(v['title'])), esc(tr(v['text'])))
        for v in A['advantages'])

    F = A['founder']
    credh = ''.join(
        '<li><b>%s</b>%s</li>' % (esc(tr(c['title'])),
                                  ('<span>%s</span>' % esc(tr(c['note']))) if tr(c['note']) else '')
        for c in F['credentials'])
    f_body = ''.join('<p>%s</p>' % esc(p.strip())
                     for p in re.split(r'\n\s*\n', tr(F['text'])) if p.strip())
    founder = ('<section class="sec founder"><div class="wrap">'
               '<div class="fgrid2">'
               '<figure class="fphoto rv">'
               '<img src="%s" alt="%s" width="900" height="1125" loading="lazy" decoding="async">'
               '</figure>'
               '<div class="fbody rv">'
               '<span class="up">%s</span>'
               '<h2>%s</h2><div class="rule" style="margin:20px 0 24px"></div>'
               '%s'
               '<ul class="creds">%s</ul>'
               '</div></div></div></section>') % (
        esc(F.get('photo') or '/assets/img/founder.jpg'), esc(tr(F['name'])),
        esc(tr(F['kicker'])), esc(tr(F['name'])), f_body, credh)

    W = A['team_wall']
    logos = ''.join(
        '<div class="lg"><img src="%s" alt="%s" loading="lazy" decoding="async"></div>'
        % (esc(u), esc(n)) for n, u in IMG.team_logos())
    wall = ('<section class="sec paper"><div class="wrap">'
            '<div class="sec-head"><div><span class="up">%s</span>'
            '<h2 style="margin-top:14px">%s</h2>'
            '<div class="rule" style="margin-top:18px"></div></div></div>'
            '<p class="lede" style="max-width:56ch;margin-top:6px">%s</p>'
            '<div class="logowall rv">%s</div></div></section>') % (
        esc(tr(W['kicker'])), esc(tr(W['title'])), esc(tr(W['text'])), logos)

    I, M, S = A['intro'], A['method'], A['seo']
    body = ('<section class="sec ink" style="padding-top:150px"><div class="wrap">'
            '<span class="up">%s</span>'
            '<h1 style="margin:16px 0 0;max-width:18ch">%s</h1>'
            '<div class="rule" style="margin:24px 0"></div>'
            '<p class="lede">%s</p>'
            '<div class="advgrid" style="margin-top:46px">%s</div>'
            '</div></section>%s%s%s'
            '<section class="sec paper"><div class="wrap narrow">'
            '<span class="up">%s</span>'
            '<h2 style="margin:14px 0 18px">%s</h2><div class="rule"></div>'
            '<p class="lede" style="margin-top:22px">%s</p>'
            '<p class="lede" style="margin-top:16px">%s</p>'
            '</div></section>'
            '<section class="sec ink"><div class="wrap">%s</div></section>') % (
        esc(t['about']), esc(tr(I['title'])), esc(tr(I['text'])), cards,
        founder, wall, IMG.band('library'),
        esc(tr(M['kicker'])), esc(tr(M['title'])), esc(tr(M['p1'])), esc(tr(M['p2'])),
        form_block(L, 'short'))
    return page(L, 'about/', tr(S['title']), tr(S['description']), body)

def cases(L):
    t = TX[L]
    tst = ''.join(f'''<div class="tst rv" style="margin-bottom:34px"><p>«{esc(x['text_ru'] if L=='ru' else x['text_en'])}»</p>
        <div class="who"><b>{esc(x['name'])}</b> · {esc(x['place'])} · {esc(x['institution'])}</div></div>''' for x in TESTIMONIALS)
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <span class="up">{esc(t['cases'])}</span>
      <h1 style="margin:16px 0 0">{'Клиенты и результаты' if L=='ru' else 'Clients and outcomes'}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <p class="lede">{'Отзывы клиентов, поступивших с нами в британские школы и университеты. Развёрнутые кейсы добавляются по мере получения согласия клиентов на публикацию.' if L=='ru' else 'Reviews from clients admitted to British schools and universities. Detailed case studies are added as clients consent to publication.'}</p>
      <div class="grid g2" style="margin-top:44px;gap:34px">{tst}</div>
      </div></section>
      {IMG.band('cases')}
      <section class="sec ink"><div class="wrap">{form_block(L,'short')}</div></section>'''
    return page(L, 'cases/', ('Отзывы' if L=='ru' else 'Stories') + ' — Study Voyage', '', body)

def contacts(L):
    t = TX[L]
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap">
      <span class="up">{esc(t['contacts'])}</span>
      <h1 style="margin:16px 0 0">{'Свяжитесь с нами' if L=='ru' else 'Get in touch'}</h1>
      <div class="rule" style="margin:24px 0"></div>
      <div class="grid g3" style="margin-top:34px">
        <div class="card"><h3>WhatsApp</h3><p>{BRAND['wa_h']}</p>
          <p style="margin-top:14px"><a class="btn ghost" href="https://wa.me/{BRAND['wa'].replace('+','')}">{'Написать' if L=='ru' else 'Message'}</a></p></div>
        <div class="card"><h3>Telegram</h3><p>@{BRAND['tg']}</p>
          <p style="margin-top:14px"><a class="btn ghost" href="https://t.me/{BRAND['tg']}">{'Написать' if L=='ru' else 'Message'}</a></p></div>
        <div class="card"><h3>Email</h3><p>{BRAND['email']}</p>
          <p style="margin-top:14px"><a class="btn ghost" href="mailto:{BRAND['email']}">{'Написать' if L=='ru' else 'Message'}</a></p></div>
      </div>
      <div class="grid g2" style="margin-top:34px;gap:34px">
        <div class="card"><h3>{'Юридические данные' if L=='ru' else 'Legal details'}</h3>
          <p>{BRAND['legal']}<br>IČO: {BRAND['ico']}<br>DIČ: {BRAND['dic']}<br>{esc(BRAND['addr'])}</p></div>
        <div class="card"><h3>{'Партнёрам' if L=='ru' else 'For partners'}</h3>
          <p>{BRAND['partner_phone']}<br>{BRAND['email']}</p>
          <p style="margin-top:10px" class="muted">{'Учебным заведениям, агентствам и представителям — по вопросам сотрудничества.' if L=='ru' else 'For institutions, agencies and representatives regarding partnerships.'}</p></div>
      </div>
      </div></section>
      {IMG.band('contacts')}
      <section class="sec ink"><div class="wrap">{form_block(L,'detailed')}</div></section>'''
    return page(L, 'contacts/', ('Контакты' if L=='ru' else 'Contacts') + ' — Study Voyage',
                BRAND['addr'], body)

# ───────────────────────── юридические ─────────────────────────
LEGAL_SRC = os.path.join(ROOT, '..', 'legal.md')
def legal(L, slug, title, marker_ru, marker_en):
    txt = ''
    try:
        raw = open(LEGAL_SRC, encoding='utf-8').read()
        part = raw.split('# Part 2. English version')
        src = part[1] if (L == 'en' and len(part) > 1) else part[0]
        m = marker_en if L == 'en' else marker_ru
        i = src.find(m)
        if i >= 0:
            j = len(src)
            for nxt in ['\n# ', '\n---']:
                k = src.find(nxt, i + len(m))
                if k > 0: j = min(j, k)
            txt = src[i:j]
    except Exception:
        pass
    htmlout = []
    for line in txt.split('\n'):
        s = line.strip()
        if not s: continue
        if s.startswith('```'): continue
        if s.startswith('<w:'): continue
        if s.startswith('# '):   htmlout.append(f'<h1 style="margin-bottom:18px">{esc(s[2:])}</h1><div class="rule in" style="margin-bottom:26px"></div>')
        elif s.startswith('## '): htmlout.append(f'<h2 style="margin:34px 0 14px">{esc(s[3:])}</h2>')
        elif s.startswith('| '):  continue
        elif s.startswith('> '):  htmlout.append(f'<p class="muted">{esc(s[2:])}</p>')
        else:
            s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', esc(s)).replace('&lt;b&gt;', '<b>').replace('&lt;/b&gt;', '</b>')
            s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
            htmlout.append(f'<p style="margin-bottom:12px">{s}</p>')
    body = f'''<section class="sec ink" style="padding-top:150px"><div class="wrap narrow">
      {''.join(htmlout) or f'<h1>{esc(title)}</h1>'}
      <p class="formnote" style="margin-top:34px">{BRAND['legal']} · IČO {BRAND['ico']} · DIČ {BRAND['dic']} · {esc(BRAND['addr'])}</p>
      </div></section>'''
    return page(L, 'legal/' + slug + '/', title + ' — Study Voyage', '', body)

def notfound(L):
    t = TX[L]
    body = f'''<section class="sec ink" style="padding-top:170px;min-height:70vh"><div class="wrap narrow">
      <span class="up">404</span>
      <h1 style="margin:16px 0 0">{esc(t['notfound_t'])}</h1>
      <div class="rule in" style="margin:24px 0"></div>
      <p class="lede">{'Страница не найдена. Вернитесь к направлениям или воспользуйтесь каталогом.' if L=='ru' else 'This page does not exist. Go back to the destinations or use the catalogue.'}</p>
      <p style="margin-top:26px;display:flex;gap:10px;flex-wrap:wrap">
        <a class="btn" href="{U(L)}">{esc(t['home'])}</a>
        <a class="btn ghost" href="{U(L,'universities/')}">{esc(t['unis'])}</a>
        <a class="btn ghost" href="{U(L,'schools/')}">{esc(t['schools'])}</a></p>
      </div></section>'''
    return page(L, '404/', t['notfound'], '', body)

# ───────────────────────── сборка ─────────────────────────
def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'),
                    ignore=shutil.ignore_patterns('_*'))
    # Админка едет вместе с сайтом: она открывается по адресу /admin/
    adm = os.path.join(ROOT, 'admin')
    if os.path.isdir(adm):
        shutil.copytree(adm, os.path.join(OUT, 'admin'))
    n = 0
    urls = []
    def W(L, path, content):
        nonlocal n
        write(U(L, path), content); n += 1
        urls.append('https://studyvoyage.co.uk' + U(L, path))

    for L in ('ru', 'en'):
        W(L, '', home(L))
        W(L, 'destinations/', destinations_index(L))
        for d in DESTINATIONS: W(L, 'destinations/' + d['slug'] + '/', destination(L, d))
        W(L, 'universities/', catalog(L, 'university'))
        W(L, 'schools/', catalog(L, 'school'))
        for r in UNI: W(L, 'universities/' + r['slug'] + '/', institution(L, r))
        for r in SCH: W(L, 'schools/' + r['slug'] + '/', institution(L, r))
        for region in ('europe', 'usa'):
            for kind in ('university', 'school'):
                W(L, region_path(region, kind), region_catalog(L, region, kind))
                for r in RG.SETS[(region, kind)]:
                    W(L, region_path(region, kind) + r['slug'] + '/', region_institution(L, r))
        W(L, 'summer-programmes/', empty_catalog(L, 'summer-programmes/', TX[L]['summer'],
            'Летние школы при университетах и школах, языковые и академические программы. Подбираем под возраст, тему и бюджет.' if L=='ru'
            else 'Summer schools at universities and schools, language and academic programmes, selected by age, subject and budget.'))
        W(L, 'pathway/', empty_catalog(L, 'pathway/', TX[L]['pathway'],
            'Foundation и pathway — программы-мосты для тех, чей аттестат не соответствует требованиям прямого поступления.' if L=='ru'
            else 'Foundation and pathway programmes for those whose school certificate does not meet direct entry requirements.'))
        W(L, 'services/', services_index(L))
        for s in SERVICES: W(L, 'services/' + s['slug'] + '/', service(L, s))
        W(L, 'courses/', courses_index(L))
        W(L, 'courses/poland-admissions/', course_page(L))
        W(L, 'assessment/', quiz_page(L))
        W(L, 'about/', about(L))
        W(L, 'cases/', cases(L))
        W(L, 'contacts/', contacts(L))
        W(L, 'legal/terms/', legal(L, 'terms', TX[L]['terms'], '# Условия использования', '# Terms and Conditions'))
        W(L, 'legal/refund/', legal(L, 'refund', TX[L]['refund'], '# Политика возврата', '# Refund Policy'))
        W(L, 'legal/cookie/', legal(L, 'cookie', TX[L]['cookie'], '# Политика использования cookie', '# Cookie Policy'))
        W(L, 'legal/privacy/', legal(L, 'privacy', TX[L]['privacy'], '###НЕТ', '###NO'))
        W(L, '404/', notfound(L))

    # sitemap + robots
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        if u.endswith('/404/'): continue
        sm += f'  <url><loc>{u}</loc></url>\n'
    sm += '</urlset>\n'
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8').write(
        'User-agent: *\nAllow: /\nSitemap: https://studyvoyage.co.uk/sitemap.xml\n')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(relativize(notfound('ru'), '/'))
    print('страниц собрано:', n)
    print('Великобритания — университетов:', len(UNI), '· школ:', len(SCH))
    print('Европа — университетов:', len(RG.EU_UNI), '· школ:', len(RG.EU_SCH))
    print('США — университетов:', len(RG.US_UNI), '· школ:', len(RG.US_SCH))

if __name__ == '__main__':
    main()
