# -*- coding: utf-8 -*-
"""Собрать карточки учреждений обратно в шесть файлов.

Зачем: GitHub через браузер принимает не больше 100 файлов за раз, а когда
каждое учреждение лежит отдельным файлом, их получается 309. Свёрнутые
в шесть наборов, они дают проект на ~60 файлов — его можно залить одним
перетаскиванием, без установки программ.

Сборщик и админка понимают оба вида, так что при желании можно вернуться
к раздельным файлам (restructure.py) — например, когда появится доступ
к обычному git.

    python3 merge_content.py
"""

import json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
INST = os.path.join(ROOT, 'content', 'institutions')

SETS = ['uk-universities', 'uk-schools', 'europe-universities', 'europe-schools',
        'usa-universities', 'usa-schools']


def main():
    for name in SETS:
        d = os.path.join(INST, name)
        if not os.path.isdir(d):
            print('%-22s уже собран' % name)
            continue
        recs = []
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.json'):
                continue
            with open(os.path.join(d, fn), encoding='utf-8') as fh:
                rec = json.load(fh)
            rec.setdefault('slug', fn[:-5])
            recs.append(rec)
        recs.sort(key=lambda r: (r.get('name_en') or r.get('name_ru') or r['slug']))
        with open(os.path.join(INST, name + '.json'), 'w', encoding='utf-8') as fh:
            json.dump({'items': recs}, fh, ensure_ascii=False, indent=2)
        shutil.rmtree(d)
        print('%-22s %3d карточек в одном файле' % (name, len(recs)))
    print('\nготово.')


if __name__ == '__main__':
    main()
