# -*- coding: utf-8 -*-
"""Учреждения Европы и США.

Датасеты собраны из открытых источников и приведены к единой структуре,
совместимой с британским каталогом: фасеты, карточки, страницы учреждений.
Пустое значение означает «не удалось достоверно установить» — мы его не показываем.
"""
import json, os, collections

ROOT = os.path.dirname(os.path.abspath(__file__))


def _load(*names):
    """Каждое учреждение — отдельный файл в content/institutions/<набор>/."""
    out = []
    for n in names:
        d = os.path.join(ROOT, 'content', 'institutions', n)
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d)):
                if not fn.endswith('.json'):
                    continue
                with open(os.path.join(d, fn), encoding='utf-8') as fh:
                    rec = json.load(fh)
                rec.setdefault('slug', fn[:-5])
                out.append(rec)
            continue
        p = d + '.json'
        if os.path.exists(p):
            with open(p, encoding='utf-8') as fh:
                data = json.load(fh)
            out += data['items'] if isinstance(data, dict) else data
    return out


def _num(s):
    """42000 → 42 000; нечисловое возвращаем как есть."""
    s = (s or '').strip()
    if not s:
        return ''
    if s.replace('.', '', 1).isdigit() and '.' not in s:
        return '{:,}'.format(int(s)).replace(',', ' ')
    return s


# ─────────────────────────── словари фасетов ───────────────────────────

PROG_RU = {
    'Bachelor': 'Бакалавриат', 'Master': 'Магистратура', 'PhD': 'Докторантура',
    'MBA': 'MBA', 'Foundation': 'Foundation', 'Pathway': 'Pathway',
    'Summer school': 'Летняя школа', 'Associate': 'Associate degree',
    'Transfer pathway': 'Transfer pathway',
}
FIELD_RU = {
    'Business': 'Бизнес', 'Engineering': 'Инженерия', 'Computer Science': 'Информатика',
    'Medicine': 'Медицина', 'Law': 'Право', 'Social Sciences': 'Социальные науки',
    'Natural Sciences': 'Естественные науки', 'Arts & Design': 'Искусство и дизайн',
    'Architecture': 'Архитектура', 'Economics': 'Экономика',
}
CUR_RU = {
    'IB Diploma': 'IB Diploma', 'A Level': 'A Level', 'IGCSE': 'IGCSE',
    'American High School Diploma': 'American High School Diploma',
    'Advanced Placement': 'Advanced Placement', 'Abitur': 'Abitur',
    'Swiss Matura': 'Swiss Matura', 'French Baccalauréat': 'French Baccalauréat',
    'Italian Diploma': 'Italian Diploma', 'Spanish Bachillerato': 'Spanish Bachillerato',
    'Honors curriculum': 'Honors curriculum', 'Arts conservatory': 'Arts conservatory',
}
BOARD_RU = {
    'Full boarding': 'Полный пансион', 'Boarding & day': 'Пансион и дневное обучение',
    'Day only': 'Дневное обучение',
}
GEN_RU = {
    'Co-educational': 'Совместное обучение', 'Boys': 'Для мальчиков', 'Girls': 'Для девочек',
}
TYPE_RU = {
    'Private research university': 'Частный исследовательский университет',
    'Public research university': 'Государственный исследовательский университет',
    'Liberal arts college': 'Колледж свободных искусств',
    'Community college': 'Общественный колледж',
}
LANG_RU = {'English': 'Английский', 'German': 'Немецкий', 'French': 'Французский',
           'Spanish': 'Испанский', 'Italian': 'Итальянский'}



# короткие подписи для плашек на карточке — длинные названия ломают сетку
SHORT = {
    'American High School Diploma': 'US Diploma',
    'Advanced Placement': 'AP',
    'IB Diploma': 'IB',
    'Honors curriculum': 'Honors',
    'Arts conservatory': 'Arts',
    'Spanish Bachillerato': 'Bachillerato',
    'French Baccalauréat': 'Baccalauréat',
    'Italian Diploma': 'Diploma',
    'Пансион и дневное обучение': 'Пансион и дневное',
    'Boarding & day': 'Boarding & day',
    'Совместное обучение': 'Совместное',
}


def _short(vals):
    return [SHORT.get(v, v) for v in vals]


def _map(vals, table, L):
    if L == 'en':
        return list(vals or [])
    return [table.get(v, v) for v in (vals or [])]


# ─────────────────────────── нормализация ───────────────────────────

def _initials(name):
    stop = {'of', 'the', 'and', 'de', 'du', 'la', 'le', 'für', 'am', 'auf', 'dem', 'at',
            'in', 'für', 'von', 'di', 'del', 'für'}
    words = [w for w in name.replace('-', ' ').replace('’', ' ').split()
             if w and w[0].isalpha() and w.lower() not in stop]
    ini = ''.join(w[0] for w in words)[:3].upper()
    return ini or name[:2].upper()


def _eu_uni(r):
    rec = dict(slug=r['slug'], kind='university', region='europe',
               initials=_initials(r['name_en']), website=r.get('website', ''),
               video=r.get('video', ''), images=list(r.get('images') or []))
    for L in ('ru', 'en'):
        country = r['country_ru'] if L == 'ru' else r['country_en']
        city = r['city_ru'] if L == 'ru' else r['city_en']
        facts = []
        if country: facts.append(('Страна' if L == 'ru' else 'Country', country))
        if city: facts.append(('Город' if L == 'ru' else 'City', city))
        if r['founded']: facts.append(('Основан' if L == 'ru' else 'Founded', r['founded']))
        if r['students']: facts.append(('Студентов' if L == 'ru' else 'Students', _num(r['students'])))
        if r['intl_share']: facts.append(('Иностранных студентов' if L == 'ru' else 'International students', r['intl_share'] + ' %'))
        if r['language']: facts.append(('Язык программ' if L == 'ru' else 'Language of instruction',
                                        'Английский' if L == 'ru' else 'English'))
        if r['tuition_eur']: facts.append(('Стоимость в год' if L == 'ru' else 'Tuition per year', '€ ' + _num(r['tuition_eur'])))
        if r['ranking_qs']: facts.append(('QS World Ranking', '#' + r['ranking_qs']))
        rec[L] = dict(
            title=r['name_ru'] if (L == 'ru' and r['name_ru']) else r['name_en'],
            place=', '.join(x for x in (city, country) if x),
            desc=[p for p in ((r['desc_ru'] if L == 'ru' else r['desc_en']) or '').split('\n') if p.strip()],
            facets=dict(geo=[country] if country else [],
                        prog=_map(r['programmes'], PROG_RU, L),
                        field=_map(r['fields'], FIELD_RU, L),
                        board=[], type=[]),
            facts=facts,
            tags=_short(_map(r['programmes'][:3], PROG_RU, L)),
        )
    return rec


def _eu_school(r):
    rec = dict(slug=r['slug'], kind='school', region='europe',
               initials=_initials(r['name_en']), website=r.get('website', ''),
               video=r.get('video', ''), images=list(r.get('images') or []))
    for L in ('ru', 'en'):
        country = r['country_ru'] if L == 'ru' else r['country_en']
        city = r['city_ru'] if L == 'ru' else r['city_en']
        board = BOARD_RU.get(r['boarding'], r['boarding']) if L == 'ru' else r['boarding']
        gen = GEN_RU.get(r['gender'], r['gender']) if L == 'ru' else r['gender']
        facts = []
        if country: facts.append(('Страна' if L == 'ru' else 'Country', country))
        if city: facts.append(('Город' if L == 'ru' else 'City', city))
        if r['founded']: facts.append(('Основана' if L == 'ru' else 'Founded', r['founded']))
        if r['students']: facts.append(('Учеников' if L == 'ru' else 'Students', _num(r['students'])))
        if r['ages']: facts.append(('Возраст' if L == 'ru' else 'Ages', r['ages']))
        if board: facts.append(('Проживание' if L == 'ru' else 'Boarding', board))
        if gen: facts.append(('Формат' if L == 'ru' else 'Gender', gen))
        if r['tuition_eur']: facts.append(('Стоимость в год' if L == 'ru' else 'Fees per year', '€ ' + _num(r['tuition_eur'])))
        if r['languages']: facts.append(('Языки' if L == 'ru' else 'Languages',
                                         ', '.join(_map(r['languages'], LANG_RU, L))))
        rec[L] = dict(
            title=r['name_ru'] if (L == 'ru' and r['name_ru']) else r['name_en'],
            place=', '.join(x for x in (city, country) if x),
            desc=[p for p in ((r['desc_ru'] if L == 'ru' else r['desc_en']) or '').split('\n') if p.strip()],
            facets=dict(geo=[country] if country else [],
                        prog=_map(r['curricula'], CUR_RU, L),
                        board=[board] if board else [],
                        type=[gen] if gen else [], field=[]),
            facts=facts,
            tags=_short(_map(r['curricula'][:2], CUR_RU, L) + ([board] if board else [])),
        )
    return rec


def _us_uni(r):
    rec = dict(slug=r['slug'], kind='university', region='usa',
               initials=_initials(r['name_en']), website=r.get('website', ''),
               video=r.get('video', ''), images=list(r.get('images') or []))
    for L in ('ru', 'en'):
        state = r['state_ru'] if L == 'ru' else r['state_en']
        city = r['city_ru'] if L == 'ru' else r['city_en']
        typ = TYPE_RU.get(r['type'], r['type']) if L == 'ru' else r['type']
        facts = []
        if state: facts.append(('Штат' if L == 'ru' else 'State', state))
        if city: facts.append(('Город' if L == 'ru' else 'City', city))
        if r['founded']: facts.append(('Основан' if L == 'ru' else 'Founded', r['founded']))
        if typ: facts.append(('Тип' if L == 'ru' else 'Type', typ))
        if r['students']: facts.append(('Студентов' if L == 'ru' else 'Students', _num(r['students'])))
        if r['intl_share']: facts.append(('Иностранных студентов' if L == 'ru' else 'International students', r['intl_share'] + ' %'))
        if r['acceptance']: facts.append(('Процент зачисления' if L == 'ru' else 'Acceptance rate', r['acceptance'] + ' %'))
        if r['tuition_usd']: facts.append(('Стоимость в год' if L == 'ru' else 'Tuition per year', '$ ' + _num(r['tuition_usd'])))
        if r['ranking_qs']: facts.append(('QS World Ranking', '#' + r['ranking_qs']))
        rec[L] = dict(
            title=r['name_ru'] if (L == 'ru' and r['name_ru']) else r['name_en'],
            place=', '.join(x for x in (city, state) if x),
            desc=[p for p in ((r['desc_ru'] if L == 'ru' else r['desc_en']) or '').split('\n') if p.strip()],
            facets=dict(geo=[state] if state else [],
                        prog=_map(r['programmes'], PROG_RU, L),
                        field=_map(r['fields'], FIELD_RU, L),
                        type=[typ] if typ else [], board=[]),
            facts=facts,
            tags=_short(_map(r['programmes'][:3], PROG_RU, L)),
        )
    return rec


def _us_school(r):
    rec = dict(slug=r['slug'], kind='school', region='usa',
               initials=_initials(r['name_en']), website=r.get('website', ''),
               video=r.get('video', ''), images=list(r.get('images') or []))
    for L in ('ru', 'en'):
        state = r['state_ru'] if L == 'ru' else r['state_en']
        city = r['city_ru'] if L == 'ru' else r['city_en']
        board = BOARD_RU.get(r['boarding'], r['boarding']) if L == 'ru' else r['boarding']
        gen = GEN_RU.get(r['gender'], r['gender']) if L == 'ru' else r['gender']
        facts = []
        if state: facts.append(('Штат' if L == 'ru' else 'State', state))
        if city: facts.append(('Город' if L == 'ru' else 'City', city))
        if r['founded']: facts.append(('Основана' if L == 'ru' else 'Founded', r['founded']))
        if r['students']: facts.append(('Учеников' if L == 'ru' else 'Students', _num(r['students'])))
        if r['grades']: facts.append(('Классы' if L == 'ru' else 'Grades', r['grades']))
        if board: facts.append(('Проживание' if L == 'ru' else 'Boarding', board))
        if gen: facts.append(('Формат' if L == 'ru' else 'Gender', gen))
        if r['tuition_usd']: facts.append(('Стоимость в год' if L == 'ru' else 'Fees per year', '$ ' + _num(r['tuition_usd'])))
        if r['acceptance']: facts.append(('Процент зачисления' if L == 'ru' else 'Acceptance rate', r['acceptance'] + ' %'))
        if r['endowment_usd']: facts.append(('Эндаумент' if L == 'ru' else 'Endowment', '$ ' + _num(r['endowment_usd'])))
        rec[L] = dict(
            title=r['name_ru'] if (L == 'ru' and r['name_ru']) else r['name_en'],
            place=', '.join(x for x in (city, state) if x),
            desc=[p for p in ((r['desc_ru'] if L == 'ru' else r['desc_en']) or '').split('\n') if p.strip()],
            facets=dict(geo=[state] if state else [],
                        prog=_map(r['curricula'], CUR_RU, L),
                        board=[board] if board else [],
                        type=[gen] if gen else [], field=[]),
            facts=facts,
            tags=_short(_map(r['curricula'][:2], CUR_RU, L) + ([board] if board else [])),
        )
    return rec


EU_UNI = sorted([_eu_uni(r) for r in _load('europe-universities')],
                key=lambda r: r['en']['title'])
EU_SCH = sorted([_eu_school(r) for r in _load('europe-schools')],
                key=lambda r: r['en']['title'])
US_UNI = sorted([_us_uni(r) for r in _load('usa-universities')],
                key=lambda r: r['en']['title'])
US_SCH = sorted([_us_school(r) for r in _load('usa-schools')],
                key=lambda r: r['en']['title'])

SETS = {
    ('europe', 'university'): EU_UNI,
    ('europe', 'school'):     EU_SCH,
    ('usa', 'university'):    US_UNI,
    ('usa', 'school'):        US_SCH,
}

# какие фасеты показывать и как их назвать
FACETS = {
    ('europe', 'university'): [('geo', 'Страна', 'Country'), ('prog', 'Программа', 'Programme'),
                               ('field', 'Направление', 'Field')],
    ('europe', 'school'):     [('geo', 'Страна', 'Country'), ('prog', 'Программа', 'Curriculum'),
                               ('board', 'Проживание', 'Boarding'), ('type', 'Формат', 'Gender')],
    ('usa', 'university'):    [('geo', 'Штат', 'State'), ('type', 'Тип', 'Type'),
                               ('prog', 'Программа', 'Programme'), ('field', 'Направление', 'Field')],
    ('usa', 'school'):        [('geo', 'Штат', 'State'), ('prog', 'Программа', 'Curriculum'),
                               ('board', 'Проживание', 'Boarding'), ('type', 'Формат', 'Gender')],
}

REGION = {
    'europe': dict(ru='Европа', en='Europe', path='europe/'),
    'usa':    dict(ru='США',    en='United States', path='usa/'),
}


def facet_values(recs, L, key):
    c = collections.Counter()
    for r in recs:
        for v in r[L]['facets'][key]:
            c[v] += 1
    return [v for v, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))]


def by_slug(region, kind, slug):
    for r in SETS[(region, kind)]:
        if r['slug'] == slug:
            return r
    return None
