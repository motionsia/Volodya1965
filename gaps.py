# -*- coding: utf-8 -*-
"""Отчёт о неполных карточках: что ещё предстоит заполнить.

    python3 gaps.py            коротко, в консоль
    python3 gaps.py --md       подробно, в файл ОТЧЁТ-ПО-КАРТОЧКАМ.md
"""

import json, os, sys
from contentfs import read_set, write_set

ROOT = os.path.dirname(os.path.abspath(__file__))
INST = os.path.join(ROOT, 'content', 'institutions')

SETS = [
    ('uk-universities', 'Университеты · Великобритания'),
    ('uk-schools', 'Школы · Великобритания'),
    ('europe-universities', 'Университеты · Европа'),
    ('europe-schools', 'Школы · Европа'),
    ('usa-universities', 'Университеты · США'),
    ('usa-schools', 'Школы · США'),
]

# поле → как называть его в отчёте
CHECK = [
    ('desc_ru', 'описание RU'),
    ('desc_en', 'описание EN'),
    ('images', 'фотографии'),
    ('website', 'сайт'),
    ('video', 'видео'),
]


def filled(rec, key):
    v = rec.get(key)
    return bool(v) if isinstance(v, list) else bool((v or '').strip())


def scan():
    out = []
    for name, title in SETS:
        recs = read_set(name)
        rows = []
        for r in recs:
            miss = [lab for k, lab in CHECK if not filled(r, k)]
            rows.append((r.get('name_ru') or r.get('name_en') or r['slug'], r['slug'], miss))
        out.append((name, title, recs, rows))
    return out


def main():
    data = scan()
    md = '--md' in sys.argv
    L = ['# Study Voyage — состояние базы учреждений', '',
         'Отчёт собран автоматически: он показывает, каких полей не хватает,',
         'и ничего не додумывает. Пустое поле на сайте просто не показывается.', '']
    tot = totfull = 0
    tbl = ['| Каталог | Всего | Заполнены полностью | Описание RU | Фото | Сайт | Видео |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for name, title, recs, rows in data:
        n = len(recs)
        full = sum(1 for _, _, m in rows if not m)
        tot += n
        totfull += full
        cnt = {lab: sum(1 for r in recs if filled(r, k)) for k, lab in CHECK}
        tbl.append('| %s | %d | %d | %d | %d | %d | %d |' % (
            title, n, full, cnt['описание RU'], cnt['фотографии'], cnt['сайт'], cnt['видео']))
        print('%-34s всего %3d   полных %3d   без фото %3d   без сайта %3d   без видео %3d'
              % (title, n, full, n - cnt['фотографии'], n - cnt['сайт'], n - cnt['видео']))
    tbl.append('| **Итого** | **%d** | **%d** | | | | |' % (tot, totfull))
    L += tbl + ['']
    print('\nвсего %d карточек, полностью заполнены %d' % (tot, totfull))

    if md:
        for name, title, recs, rows in data:
            bad = [r for r in rows if r[2]]
            L += ['## %s' % title, '']
            if not bad:
                L += ['Все карточки заполнены.', '']
                continue
            L += ['Не хватает данных в %d карточках из %d.' % (len(bad), len(recs)), '',
                  '| Учреждение | Чего не хватает |', '|---|---|']
            for nm, slug, miss in bad:
                L.append('| %s | %s |' % (nm, ', '.join(miss)))
            L.append('')
        p = os.path.join(ROOT, '..', 'ОТЧЁТ-ПО-КАРТОЧКАМ.md')
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(L) + '\n')
        print('отчёт:', os.path.abspath(p))


if __name__ == '__main__':
    main()
