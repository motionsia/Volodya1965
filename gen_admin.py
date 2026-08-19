# -*- coding: utf-8 -*-
"""Генератор админки: admin/config.yml и admin/index.html.

Админка — это Sveltia CMS: один HTML-файл, который открывается по адресу
site.ru/admin/ и правит контент прямо в GitHub. Никакого сервера, базы
и обновлений безопасности; вход — через GitHub.

Конфиг собирается по фактическим данным в content/, поэтому не разъезжается
со схемой: добавили поле в карточку — перегенерировали конфиг.

    python3 gen_admin.py
"""

import json, os, collections

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')
ADMIN = os.path.join(ROOT, 'admin')

# ─────────────────────────── подписи полей ───────────────────────────

LABEL = {
    'slug': 'Адрес страницы (slug)',
    'name_ru': 'Название · RU', 'name_en': 'Название · EN',
    'city_ru': 'Город · RU', 'city_en': 'Город · EN',
    'country_ru': 'Страна · RU', 'country_en': 'Страна · EN',
    'state_ru': 'Штат · RU', 'state_en': 'Штат · EN',
    'address_ru': 'Адрес · RU', 'address_en': 'Адрес · EN',
    'desc_ru': 'Описание · RU', 'desc_en': 'Описание · EN',
    'alumni_ru': 'Известные выпускники · RU', 'alumni_en': 'Известные выпускники · EN',
    'website': 'Официальный сайт', 'video': 'YouTube-видео', 'images': 'Фотографии',
    'founded': 'Год основания', 'students': 'Число студентов', 'ages': 'Возраст',
    'grades': 'Классы', 'gender': 'Формат обучения', 'boarding': 'Проживание',
    'tuition_eur': 'Стоимость в год, €', 'tuition_usd': 'Стоимость в год, $',
    'endowment_usd': 'Целевой капитал, $', 'ranking_qs': 'QS World Ranking',
    'intl_share': 'Доля иностранцев, %', 'acceptance': 'Процент зачисления',
    'language': 'Язык программ', 'languages': 'Языки', 'type': 'Тип учреждения',
    'programmes': 'Программы', 'curricula': 'Учебные программы', 'fields': 'Направления',
    'programmes_ru': 'Программы · RU', 'programmes_en': 'Программы · EN',
    'school_type_ru': 'Тип школы · RU', 'school_type_en': 'Тип школы · EN',
    'boarding_ru': 'Проживание · RU', 'boarding_en': 'Проживание · EN',
    'title': 'Заголовок', 'lead': 'Подзаголовок', 'text': 'Текст',
    'description': 'Описание для поиска', 'name': 'Название',
    'ru': 'Русский', 'en': 'English',
}
LONG = {'desc_ru', 'desc_en', 'alumni_ru', 'alumni_en', 'text', 'lead', 'description'}

HINT = {
    'slug': 'Адрес страницы. Менять только осознанно: старая ссылка перестанет открываться.',
    'video': 'Обычная ссылка на YouTube. Пусто — блок видео на странице не показывается.',
    'images': 'Первая фотография — главная, она в шапке страницы. Остальные идут в галерею.',
    'desc_ru': 'Пустая строка между абзацами = новый абзац на сайте.',
    'desc_en': 'Пустая строка между абзацами = новый абзац на сайте.',
}

INST = [
    ('uk-universities', 'Университеты · Великобритания'),
    ('uk-schools', 'Школы · Великобритания'),
    ('europe-universities', 'Университеты · Европа'),
    ('europe-schools', 'Школы · Европа'),
    ('usa-universities', 'Университеты · США'),
    ('usa-schools', 'Школы · США'),
]

PAGE_NAMES = {
    'hero': 'Первый экран главной', 'hero_destinations': 'Подписи направлений на главной',
    'about': 'Страница «О нас»', 'services': 'Страница «Услуги»',
    'seo': 'SEO — заголовки и описания страниц',
    'advantages': 'Преимущества', 'founder': 'Основатель', 'team_wall': 'Где училась команда',
    'intro': 'Вступление', 'method': 'Как мы работаем',
    'full': 'Полное сопровождение', 'individual': 'Отдельные услуги',
    'eyebrow': 'Надпись над заголовком', 'h1a': 'Заголовок, первая строка',
    'h1b': 'Заголовок, вторая строка', 'sub': 'Подзаголовок',
    'cta1': 'Первая кнопка', 'cta2': 'Вторая кнопка', 'hint': 'Подсказка',
    'choose': 'Подпись выбора направления', 'kicker': 'Надпись над блоком',
    'home': 'Главная', 'destinations': 'Направления',
    'universities': 'Университеты · Великобритания', 'schools': 'Школы · Великобритания',
    'europe/universities': 'Университеты · Европа', 'europe/schools': 'Школы · Европа',
    'usa/universities': 'Университеты · США', 'usa/schools': 'Школы · США',
    'contacts': 'Контакты', 'cases': 'Отзывы', 'courses': 'Курсы',
    'assessment': 'Квиз «Оценить шансы»', 'pathway': 'Foundation и Pathway',
    'summer-programmes': 'Летние программы', 'courses/poland-admissions': 'Курс о Польше',
}

SITE_LABEL = {
    'name': 'Название компании', 'legal': 'Юридическое лицо', 'ico': 'IČO', 'dic': 'DIČ',
    'addr': 'Адрес', 'email': 'Почта', 'wa': 'WhatsApp (номер)',
    'wa_h': 'WhatsApp (как показывать)', 'tg': 'Telegram (без @)',
    'partner_phone': 'Телефон партнёра', 'reply': 'Обещание ответа · RU',
    'reply_en': 'Обещание ответа · EN', 'course_price': 'Цена курса',
}

SUMMARY = {
    'services': '{{fields.ru}}',
    'service-groups': '{{fields.ru}}',
    'destinations': '{{fields.ru}}',
    'stages': '{{fields.title_ru}}',
    'testimonials': '{{fields.name}} · {{fields.institution}}',
    'quiz': '{{fields.title_ru}}',
}

FILE_SETS = [
    ('site', 'Реквизиты и контакты', 'content/site.json'),
    ('pages', 'Тексты страниц и SEO', 'content/pages.json'),
    ('services', 'Услуги', 'content/services.json'),
    ('service-groups', 'Группы услуг', 'content/service-groups.json'),
    ('destinations', 'Направления', 'content/destinations.json'),
    ('stages', 'Этапы работы', 'content/stages.json'),
    ('testimonials', 'Отзывы', 'content/testimonials.json'),
    ('course', 'Курс', 'content/course.json'),
    ('quiz', 'Квиз «Оценить шансы»', 'content/quiz.json'),
]


def q(s):
    return '"%s"' % str(s).replace('\\', '\\\\').replace('"', '\\"')


def lbl(key, names=None):
    names = names or {}
    if key in names:
        return names[key]
    if key in LABEL:
        return LABEL[key]
    import re
    m = re.fullmatch(r'(.+)_(ru|en)', key)
    if m:
        base = names.get(m.group(1)) or LABEL.get(m.group(1)) or m.group(1).replace('_', ' ')
        return '%s · %s' % (base, m.group(2).upper())
    return key.replace('_', ' ')


# ───────────────────── поля, выведенные из данных ─────────────────────

def field(key, value, ind, names=None, required=False):
    """Одно поле формы, подобранное под тип значения."""
    p = ' ' * ind
    L = []
    label = lbl(key, names)
    if key == 'images':
        return [
            '%s- label: %s' % (p, q(label)),
            '%s  name: %s' % (p, q(key)),
            '%s  widget: list' % p,
            '%s  required: false' % p,
            '%s  hint: %s' % (p, q(HINT['images'])),
            '%s  field: {label: "Фотография", name: "url", widget: "image", required: false}' % p,
        ]
    if isinstance(value, list):
        if value and isinstance(value[0], dict):
            sub = merged_sample(value)
            L += ['%s- label: %s' % (p, q(label)),
                  '%s  name: %s' % (p, q(key)),
                  '%s  widget: list' % p,
                  '%s  required: false' % p,
                  '%s  collapsed: true' % p,
                  '%s  fields:' % p]
            for k, v in sub.items():
                L += field(k, v, ind + 4, names)
            return L
        # список простых значений — вводится через запятую
        L += ['%s- {label: %s, name: %s, widget: "list", required: false}' % (p, q(label), q(key))]
        return L
    if isinstance(value, dict):
        L += ['%s- label: %s' % (p, q(label)),
              '%s  name: %s' % (p, q(key)),
              '%s  widget: object' % p,
              '%s  collapsed: true' % p,
              '%s  fields:' % p]
        for k, v in value.items():
            L += field(k, v, ind + 4, names)
        return L
    widget = 'text' if (key in LONG or (isinstance(value, str) and len(value) > 110)) else 'string'
    line = '%s- {label: %s, name: %s, widget: "%s", required: %s' % (
        p, q(label), q(key), widget, 'true' if required else 'false')
    if key in HINT:
        line += ', hint: %s' % q(HINT[key])
    L.append(line + '}')
    return L


def merged_sample(recs):
    """Объединённый набор полей по всем карточкам набора."""
    keys = collections.OrderedDict()
    for r in recs:
        if not isinstance(r, dict):
            continue
        for k in r:
            keys.setdefault(k, '')
    for k in keys:
        for r in recs:
            if isinstance(r, dict) and k in r and (r[k] or isinstance(r[k], list)):
                keys[k] = r[k]
                break
    order = ['name_ru', 'name_en', 'slug', 'country_ru', 'country_en', 'state_ru', 'state_en',
             'city_ru', 'city_en', 'address_ru', 'address_en', 'desc_ru', 'desc_en',
             'alumni_ru', 'alumni_en']
    tail = ['website', 'video', 'images']
    ordered = collections.OrderedDict()
    for k in order:
        if k in keys:
            ordered[k] = keys[k]
    for k in keys:
        if k not in order and k not in tail:
            ordered[k] = keys[k]
    for k in tail:
        if k in keys:
            ordered[k] = keys[k]
    return ordered


def read_folder(name):
    """Набор учреждений: папка с файлом на карточку или один файл."""
    d = os.path.join(CONTENT, 'institutions', name)
    out = []
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.endswith('.json'):
                out.append(json.load(open(os.path.join(d, fn), encoding='utf-8')))
        return out
    p = d + '.json'
    if os.path.exists(p):
        data = json.load(open(p, encoding='utf-8'))
        return data['items'] if isinstance(data, dict) else data
    return out


def is_folder(name):
    return os.path.isdir(os.path.join(CONTENT, 'institutions', name))


def build():
    os.makedirs(ADMIN, exist_ok=True)
    # если репозиторий уже прописан в конфиге — не затираем его
    repo = os.environ.get('SV_REPO', '')
    branch = os.environ.get('SV_BRANCH', '')
    old = os.path.join(ADMIN, 'config.yml')
    if os.path.exists(old):
        import re as _re
        txt = open(old, encoding='utf-8').read()
        m = _re.search(r'^\s*repo:\s*(\S+)', txt, _re.M)
        if m and not repo:
            repo = m.group(1)
        m = _re.search(r'^\s*branch:\s*(\S+)', txt, _re.M)
        if m and not branch:
            branch = m.group(1)
    repo = repo or 'ВАШ-ЛОГИН/studyvoyage'
    branch = branch or 'main'

    L = [
        '# Админка Study Voyage — конфигурация Sveltia CMS.',
        '# Файл собран скриптом gen_admin.py по фактическим данным в content/.',
        '# Правится не руками: поменяли схему данных — перегенерировали.',
        '',
        'backend:',
        '  name: github',
        '  repo: %s' % repo,
        '  branch: %s' % branch,
        '',
        '# Куда админка кладёт загруженные фотографии.',
        'media_folder: "assets/img/uploads"',
        'public_folder: "/assets/img/uploads"',
        '',
        'locale: ru',
        'publish_mode: simple',
        '',
        'collections:',
    ]

    # ── учреждения ──
    # Если набор лежит папкой — это отдельная коллекция с поиском.
    # Если одним файлом — список внутри файла: так проект помещается
    # в один заход при загрузке через браузер.
    folder_sets = [(n, t) for n, t in INST if is_folder(n)]
    file_sets = [(n, t) for n, t in INST if not is_folder(n)]

    for name, title in folder_sets:
        recs = read_folder(name)
        sample = merged_sample(recs)
        L += [
            '  - name: %s' % q(name),
            '    label: %s' % q(title),
            '    label_singular: %s' % q('учреждение'),
            '    folder: %s' % q('content/institutions/' + name),
            '    extension: "json"',
            '    format: "json"',
            '    create: true',
            '    slug: "{{fields.slug}}"',
            '    identifier_field: "name_ru"',
            '    summary: "{{name_ru}} · {{city_ru}}"',
            '    sortable_fields: [%s]' % ', '.join(
                q(k) for k in ('name_ru', 'city_ru', 'country_ru', 'founded') if k in sample),
            '    fields:',
        ]
        for k, v in sample.items():
            L += field(k, v, 6, required=(k in ('name_ru', 'slug')))

    if file_sets:
        L += ['  - name: "institutions"',
              '    label: "Учреждения"',
              '    files:']
        for name, title in file_sets:
            recs = read_folder(name)
            sample = merged_sample(recs)
            L += ['      - name: %s' % q(name),
                  '        label: %s' % q('%s (%d)' % (title, len(recs))),
                  '        file: %s' % q('content/institutions/%s.json' % name),
                  '        fields:',
                  '          - label: %s' % q(title),
                  '            name: "items"',
                  '            widget: "list"',
                  '            label_singular: %s' % q('учреждение'),
                  '            collapsed: true',
                  '            summary: "{{fields.name_ru}} · {{fields.city_ru}}"',
                  '            fields:']
            for k, v in sample.items():
                L += field(k, v, 14, required=(k in ('name_ru', 'slug')))

    # ── тексты сайта: один файл = одна запись формы ──
    L += ['  - name: "site"',
          '    label: "Тексты сайта"',
          '    files:']
    for key, title, path in FILE_SETS:
        data = json.load(open(os.path.join(ROOT, path), encoding='utf-8'))
        L += ['      - name: %s' % q(key),
              '        label: %s' % q(title),
              '        file: %s' % q(path),
              '        fields:']
        if isinstance(data, dict) and set(data) == {'items'}:
            items = data['items']
            sample = merged_sample(items) if items else {}
            L += ['          - label: %s' % q(title),
                  '            name: "items"',
                  '            widget: "list"',
                  '            label_singular: %s' % q('запись'),
                  '            collapsed: true',
                  '            summary: %s' % q(SUMMARY.get(key, '{{fields.name}}')),
                  '            fields:']
            for k, v in sample.items():
                L += field(k, v, 14, PAGE_NAMES)
        else:
            names = dict(PAGE_NAMES)
            if key == 'site':
                names.update(SITE_LABEL)
            for k, v in data.items():
                L += field(k, v, 10, names)

    with open(os.path.join(ADMIN, 'config.yml'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L) + '\n')

    index = '''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Study Voyage — редактор сайта</title>
<link rel="icon" href="../assets/img/favicon-32.png">
<link href="config.yml" type="text/yaml" rel="cms-config-url">
</head>
<body>
<script src="https://unpkg.com/@sveltia/cms/dist/sveltia-cms.js" type="module"></script>
</body>
</html>
'''
    with open(os.path.join(ADMIN, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(index)

    print('admin/config.yml — коллекций: %d' % (len(INST) + 1))
    print('admin/index.html — готов')
    print('репозиторий в конфиге: %s (меняется переменной SV_REPO)' % repo)


if __name__ == '__main__':
    build()
