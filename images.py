# -*- coding: utf-8 -*-
"""Изображения сайта.

Лежат на постоянном CDN Higgsfield. При выкладке сайта их стоит скачать
в assets/img/ и заменить пути — тогда сайт станет полностью автономным.
"""

_R = 'https://d8j0ntlcm91z4.cloudfront.net/user_3HoZAQpKNbXXLYKhZG7VqQfjCRD/'
_B = _R + 'hf_20260817_210952_'
_C = _R + 'hf_20260817_213435_'

IMG = {
  'uk':          _C + 'f634df91-2f30-4c03-810c-4d8aee28322f.png',
  'europe':      _B + '85dcc19c-9bff-4029-9954-2edb2c682908.png',
  'usa':         _B + 'b909354f-b784-4c6a-811d-2b8500dcc75d.png',
  'universities':_B + '2f09ccee-9021-44cc-bc60-7fae6a8f2aab.png',
  'schools':     _B + 'fd77df47-b82d-4a18-b92f-fbbcfe16500f.png',
  'services':    _B + 'ea570938-93f1-40d4-834b-7d01fdee2b79.png',
  'about':       _B + '46cd0a3a-7f7b-44bf-ab35-d83439878ed6.png',
  'process':     _B + '6373edb4-ba56-4be1-ae23-acf93c944045.png',
  'cases':       _B + '690567b9-111d-490b-aa24-aa505bd752de.png',
  'course':      _B + 'faff0848-9efa-48a7-acf0-cd8a4ce68e72.png',
  'assessment':  _B + '79810637-b0b4-4a4e-a7a5-d73ba2e92da9.png',
  'contacts':    _B + '300b6a48-cb19-4ace-832d-c88511bd4b65.png',
}


def fig(key, alt='', cls=''):
    """Кадр в рамке — с ленивой загрузкой."""
    u = IMG.get(key)
    if not u:
        return ''
    return ('<div class="fig %s"><img src="%s" alt="%s" loading="lazy" '
            'decoding="async"></div>' % (cls, u, alt))


def band(key, inner='', alt=''):
    """Широкая полоса с фотографией и подписью поверх."""
    u = IMG.get(key)
    if not u:
        return ''
    return ('<div class="figband"><img src="%s" alt="%s" loading="lazy" '
            'decoding="async"><div class="cap wrap">%s</div></div>' % (u, alt, inner))

# новая партия: британские школы, Европа, США, библиотека
_D = _R + 'hf_20260818_002209_'
IMG['schools']       = _D + 'b6307c68-51be-4edc-b52e-399e6f70df5a.png'   # британская школа, замена
IMG['europe-uni']    = _D + '3dbe839b-4d4b-467c-9769-aaa160faa2bb.png'
IMG['europe-school'] = _D + 'd7f9b09a-e8f6-4972-9c19-faecc4a76705.png'
IMG['usa-uni']       = _D + '9f698cbc-6e70-474b-a05a-c10b790b8125.png'
IMG['usa-school']    = _D + 'ca0d221d-141c-4969-bbb0-e82c74253688.png'
IMG['library']       = _D + 'd015d2cc-4602-4654-847d-8b95fd038ce4.png'   # замена кресел в «О нас»


# логотипы школ и университетов команды — файлы принадлежат Study Voyage
_W = 'https://studyvoyage.co.uk/wp-content/uploads/2025/09/'
TEAM_LOGOS = [
    ('Harrow School',                'frame-294.jpg'),
    ('Millfield',                    'frame-295.jpg'),
    ('Winchester College',           'frame-296.jpg'),
    ('Concord College',              'frame-298.jpg'),
    ('University of Warwick',        'frame-299.jpg'),
    ('Imperial College London',      'frame-300.jpg'),
    ('Bromsgrove School',            'frame-301.jpg'),
    ('London School of Economics',   'frame-302.jpg'),
]


def team_logos():
    return [(name, _W + f) for name, f in TEAM_LOGOS]
