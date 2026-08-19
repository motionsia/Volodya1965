# -*- coding: utf-8 -*-
"""Скачать фотографии учреждений к себе и перестать зависеть от чужих серверов.

Сейчас часть снимков подключена ссылками: британские — со старого сайта
studyvoyage.co.uk, часть европейских и американских — с Викисклада. Пока эти
адреса живы, всё работает. Но старый сайт когда-нибудь выключат, а картинку
на Викискладе могут переименовать — и на странице появится пустая рамка.

Скрипт скачивает все внешние фотографии в assets/img/inst/ и заменяет ссылки
в content/ на локальные пути. Запускать при подключённом интернете:

    python3 fetch_images.py            посмотреть, сколько будет скачано
    python3 fetch_images.py --write    скачать и переписать ссылки

Файл, который не скачался, остаётся внешней ссылкой — данные не теряются.
"""

import json, os, re, sys, hashlib, urllib.parse, urllib.request
from contentfs import read_set, write_set

ROOT = os.path.dirname(os.path.abspath(__file__))
INST = os.path.join(ROOT, 'content', 'institutions')
DEST = os.path.join(ROOT, 'assets', 'img', 'inst')
SETS = ['uk-universities', 'uk-schools', 'europe-universities', 'europe-schools',
        'usa-universities', 'usa-schools']
UA = {'User-Agent': 'StudyVoyage/1.0 (site build)'}


def filename(url, slug, i):
    """Понятное имя файла: slug-1.jpg, slug-2.jpg…"""
    path = urllib.parse.urlparse(url).path
    ext = os.path.splitext(urllib.parse.unquote(path))[1].lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.webp', '.avif'):
        ext = '.jpg'
    return '%s-%d%s' % (slug, i + 1, ext)


def main():
    write = '--write' in sys.argv
    if write:
        os.makedirs(DEST, exist_ok=True)
    total = ok = fail = local = 0
    for name in SETS:
        recs = read_set(name)
        changed = False
        for r in recs:
            for i, url in enumerate(r.get('images') or []):
                if not url.startswith('http'):
                    local += 1
                    continue
                total += 1
                fn = filename(url, r['slug'], i)
                out = os.path.join(DEST, fn)
                if not write:
                    continue
                if not os.path.exists(out):
                    try:
                        req = urllib.request.Request(url, headers=UA)
                        data = urllib.request.urlopen(req, timeout=40).read()
                        if len(data) < 4000:
                            raise ValueError('слишком маленький файл')
                        open(out, 'wb').write(data)
                    except Exception as e:
                        fail += 1
                        print('   не скачалось: %-30s %s' % (r['slug'], str(e)[:60]))
                        continue
                r['images'][i] = '/assets/img/inst/' + fn
                changed = True
                ok += 1
        if write and changed:
            write_set(name, recs)
        print('%-22s готово' % name)

    print('\nвнешних ссылок: %d, уже локальных: %d' % (total, local))
    if write:
        print('скачано: %d, не удалось: %d' % (ok, fail))
        print('после этого пересоберите сайт: BUILD.bat или build.command')
    else:
        print('это был пробный прогон. Скачает только  python3 fetch_images.py --write')


if __name__ == '__main__':
    main()
