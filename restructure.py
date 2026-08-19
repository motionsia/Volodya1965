# -*- coding: utf-8 -*-
"""Разовая перестройка content/ под визуальный редактор.

Что меняется и зачем:

1. Каждое учреждение переезжает в отдельный файл
   content/institutions/uk-schools/harrow-school.json и т.д.
   Так админка показывает их списком с поиском, а не одним гигантским полем,
   и правка одной школы не трогает остальные 50.

2. Файлы, которые были списком в корне (услуги, отзывы, этапы, квиз),
   заворачиваются в объект {"items": [...]}. Это требование редактора:
   он умеет работать с объектами, но не с массивом в корне файла.

Запускается один раз. Повторный запуск ничего не ломает.
"""
import json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')
INST = os.path.join(CONTENT, 'institutions')

SETS = ['uk-universities', 'uk-schools', 'europe-universities', 'europe-schools',
        'usa-universities', 'usa-schools']
WRAP = ['services.json', 'service-groups.json', 'destinations.json',
        'stages.json', 'testimonials.json', 'quiz.json']


def main():
    for name in SETS:
        src = os.path.join(INST, name + '.json')
        dst = os.path.join(INST, name)
        if not os.path.exists(src):
            print('%-22s уже перестроен' % name)
            continue
        os.makedirs(dst, exist_ok=True)
        recs = json.load(open(src, encoding='utf-8'))
        for r in recs:
            p = os.path.join(dst, r['slug'] + '.json')
            with open(p, 'w', encoding='utf-8') as fh:
                json.dump(r, fh, ensure_ascii=False, indent=2)
        os.remove(src)
        print('%-22s %3d файлов' % (name, len(recs)))

    for fn in WRAP:
        p = os.path.join(CONTENT, fn)
        if not os.path.exists(p):
            continue
        data = json.load(open(p, encoding='utf-8'))
        if isinstance(data, dict) and 'items' in data:
            print('%-22s уже обёрнут' % fn)
            continue
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump({'items': data}, fh, ensure_ascii=False, indent=2)
        print('%-22s обёрнут, записей: %d' % (fn, len(data)))

    print('\nготово.')


if __name__ == '__main__':
    main()
