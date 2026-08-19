# -*- coding: utf-8 -*-
"""Единственный источник данных сборщика — папка content/.

Британские учреждения читаются из content/institutions/uk-*.json,
Европа и США — из europe-*.json и usa-*.json (этим занимается regions.py).
Здесь же — тексты страниц, услуги, отзывы, квиз и реквизиты.

Формат британской карточки (то, что правится руками или в редакторе):

    {
      "slug": "harrow-school",
      "name_ru": "...", "name_en": "...",
      "city_ru": "...", "city_en": "...",
      "address_ru": "...", "address_en": "...",
      "desc_ru": "абзац\\n\\nабзац", "desc_en": "...",
      "alumni_ru": "...", "alumni_en": "...",
      "programmes_ru": [], "programmes_en": [],
      "school_type_ru": [], "school_type_en": [],
      "boarding_ru": [], "boarding_en": [],
      "website": "https://...",
      "video": "https://www.youtube.com/watch?v=...",
      "images": ["https://...", "..."]
    }

Пустая строка или пустой список означают «нет данных» — на странице
такое поле просто не показывается. Придумывать значения нельзя.
"""

import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')


def load(name, default=None):
    """Читает файл из content/. Списки хранятся как {"items": [...]} —
    так их понимает визуальный редактор; наружу отдаётся обычный список."""
    p = os.path.join(CONTENT, name)
    if not os.path.exists(p):
        return default if default is not None else {}
    with open(p, encoding='utf-8') as fh:
        data = json.load(fh)
    if isinstance(data, dict) and set(data) == {'items'}:
        return data['items']
    return data


def load_folder(name):
    """Набор учреждений: либо папка с файлом на карточку, либо один файл."""
    d = os.path.join(CONTENT, name)
    out = []
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.json'):
                continue
            with open(os.path.join(d, fn), encoding='utf-8') as fh:
                rec = json.load(fh)
            rec.setdefault('slug', fn[:-5])
            out.append(rec)
        return out
    return load(name + '.json', [])


# ─────────────────────────── видео ───────────────────────────

_YT = re.compile(
    r'(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/))([A-Za-z0-9_-]{11})')


def youtube_id(url):
    """ID ролика из любой формы ссылки. Пустая строка, если ссылки нет."""
    u = (url or '').strip()
    if not u:
        return ''
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', u):
        return u
    m = _YT.search(u)
    return m.group(1) if m else ''


# ─────────────────────── британские учреждения ───────────────────────

def _split(text):
    return [p.strip() for p in re.split(r'\n\s*\n', (text or '').strip()) if p.strip()]


def _uk_record(r, kind):
    rec = dict(slug=r['slug'], kind=kind, region='uk',
               website=r.get('website', ''), video=r.get('video', ''),
               images=list(r.get('images') or []))
    for L in ('ru', 'en'):
        other = 'en' if L == 'ru' else 'ru'
        title = r.get('name_' + L) or r.get('name_' + other) or ''
        rec[L] = dict(
            title=title,
            desc=_split(r.get('desc_' + L)),
            alumni=_split(r.get('alumni_' + L)),
            address=r.get('address_' + L) or '',
            images=list(r.get('images') or []),
            programmes=list(r.get('programmes_' + L) or []),
            location=[x.strip() for x in (r.get('city_' + L) or '').split(',') if x.strip()],
            school_type=list(r.get('school_type_' + L) or []),
            boarding=list(r.get('boarding_' + L) or []),
        )
    return rec


UK_UNI = sorted([_uk_record(r, 'university') for r in load_folder('institutions/uk-universities')],
                key=lambda r: r['en']['title'] or r['ru']['title'])
UK_SCH = sorted([_uk_record(r, 'school') for r in load_folder('institutions/uk-schools')],
                key=lambda r: r['en']['title'] or r['ru']['title'])


# ─────────────────────── тексты и справочники ───────────────────────

BRAND         = load('site.json', {})
DESTINATIONS  = load('destinations.json', [])
SERVICES      = load('services.json', [])
SERVICE_GROUPS_RAW = load('service-groups.json', [])
STAGES        = load('stages.json', [])
TESTIMONIALS  = load('testimonials.json', [])
COURSE        = load('course.json', {})
QUIZ          = load('quiz.json', [])
PAGES         = load('pages.json', {})

SERVICE_GROUPS = {g['key']: (g['ru'], g['en']) for g in SERVICE_GROUPS_RAW}


def txt(key, L, default=''):
    """Текст со страницы: pages.json → ключ → язык."""
    node = PAGES
    for part in key.split('.'):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    if isinstance(node, dict):
        return node.get(L, default)
    return node
