# -*- coding: utf-8 -*-
"""Чтение и запись карточек учреждений.

Каждое учреждение — отдельный файл content/institutions/<набор>/<slug>.json.
Так устроено ради визуального редактора: он показывает их списком с поиском,
а правка одной школы не трогает остальные.
"""

import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
INST = os.path.join(ROOT, 'content', 'institutions')

SETS = ['uk-universities', 'uk-schools', 'europe-universities', 'europe-schools',
        'usa-universities', 'usa-schools']


def read_set(name):
    """Набор лежит либо папкой (файл на карточку), либо одним файлом."""
    d = os.path.join(INST, name)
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
    p = d + '.json'
    if not os.path.exists(p):
        return out
    with open(p, encoding='utf-8') as fh:
        data = json.load(fh)
    return data['items'] if isinstance(data, dict) else data


def write_set(name, recs):
    """Записываем в том виде, в котором набор лежит сейчас."""
    d = os.path.join(INST, name)
    if os.path.isdir(d):
        for r in recs:
            with open(os.path.join(d, r['slug'] + '.json'), 'w', encoding='utf-8') as fh:
                json.dump(r, fh, ensure_ascii=False, indent=2)
        return
    with open(d + '.json', 'w', encoding='utf-8') as fh:
        json.dump({'items': recs}, fh, ensure_ascii=False, indent=2)
