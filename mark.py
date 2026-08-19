# -*- coding: utf-8 -*-
"""Фирменный знак Study Voyage.

Клипер под всеми парусами: наполненные ветром полотнища на трёх мачтах,
красные вымпелы на топах, корпус с подзором кормы и поднятым форштевнем,
волна под килем. Без национальной символики — знак одинаково работает
для Великобритании, Европы и США.

Палитра: navy #16334F, красный #B4223A, слоновая кость #F7F4EE.
Геометрия параметрическая, система 0 0 48 48, нос — вправо.
Между парусами оставлены просветы, чтобы на 24 px знак не слипался.
"""

# ─────────────────────── рангоут и паруса ───────────────────────

MASTS = (
    # x, топ мачты, верх парусов, низ парусов, полуширина верх/низ, число
    (13.4,  8.6, 11.6, 21.8, 2.6, 3.5, 2),   # бизань: два марселя, ниже косой
    (23.0,  3.8,  6.8, 26.4, 3.2, 4.8, 3),   # грот
    (32.6,  9.2, 12.2, 26.0, 2.7, 3.6, 3),   # фок
)

DECK = 27.8


def _sail(x, ya, yb, wt, wb, bow=0.55, foot=1.05):
    """Полотнище: рей сверху, слегка выпуклые шкаторины, пузо снизу."""
    mid = ya + (yb - ya) * 0.5
    return (
        'M%.1f %.1f H%.1f '
        'C%.1f %.1f %.1f %.1f %.1f %.1f '
        'Q%.1f %.1f %.1f %.1f '
        'C%.1f %.1f %.1f %.1f %.1f %.1f Z'
    ) % (
        x - wt, ya, x + wt,
        x + wt + bow, mid, x + wb, yb - 1.0, x + wb, yb,
        x, yb + foot, x - wb, yb,
        x - wb, yb - 1.0, x - wt - bow, mid, x - wt, ya,
    )


def _sails():
    cloth, yards = [], []
    for x, _top, ya, yb, wt, wb, n in MASTS:
        span = (yb - ya) / n
        for i in range(n):
            a_ = ya + i * span + (0.6 if i else 0.0)
            b_ = ya + (i + 1) * span - 0.6
            t, u = i / float(n), (i + 1) / float(n)
            w1 = wt + (wb - wt) * t
            w2 = wt + (wb - wt) * u
            cloth.append('<path d="%s"/>' % _sail(x, a_, b_, w1, w2))
            yards.append('M%.1f %.1f H%.1f' % (x - w1 - 1.15, a_, x + w1 + 1.15))
    return ''.join(cloth), ' '.join(yards)


def _rig(yards):
    masts = ' '.join('M%.1f %.1f V%.1f' % (x, top, DECK)
                     for x, top, *_r in MASTS)
    return ('<g stroke="currentColor" stroke-linecap="round" fill="none">'
            '<path d="%s" stroke-width=".95"/>'
            '<path d="%s" stroke-width=".62"/></g>' % (masts, yards))


def _pennants(color=None):
    """Три вымпела на топах — единственное цветное пятно знака."""
    c = ' fill="%s"' % color if color else ''
    p = ''.join(
        '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z"/>'
        % (x + 0.34, top - 0.2, x + 4.6, top + 0.75, x + 0.34, top + 1.8)
        for x, top, *_r in MASTS)
    return '<g%s>%s</g>' % (c, p)


# ─────────────────────────── корпус ───────────────────────────

def _hull():
    return (
        # борт: короткий подзор кормы слева, поднятый форштевень справа
        '<path d="M6.6 26.4 Q24 29.2 43.2 25.0 L44.0 26.7 '
        'C42.8 29.4 39.4 31.4 34.6 32.4 '
        'C29.8 33.4 22.6 33.5 16.8 32.5 '
        'C12.4 31.7 9.0 30.0 7.6 28.2 Z"/>'
        # ватерлиния
        '<path d="M9.6 29.6 C16.6 31.4 26.8 31.2 37.0 28.6" '
        'stroke="currentColor" stroke-width=".62" fill="none" opacity=".4"/>'
        # бушприт
        '<path d="M43.6 25.5 46.8 22.8" stroke="currentColor" stroke-width=".95" '
        'stroke-linecap="round" fill="none"/>'
    )


def _jib():
    """Кливер между фок-мачтой и бушпритом."""
    return ('<path d="M36.8 14.6 C39.6 17.6 41.9 20.4 43.4 22.8 '
            'C41.5 23.7 39.2 24.4 36.8 24.8 Z"/>')


def _spanker():
    """Косой парус на бизани — силуэт кормы."""
    return ('<path d="M13.4 22.1 L13.4 26.8 C10.8 26.9 8.8 26.5 7.4 25.8 '
            'C8.8 24.4 10.9 23.1 13.4 22.1 Z"/>')


def _wave(color=None):
    c = color or 'currentColor'
    return ('<g stroke="%s" stroke-linecap="round" fill="none">'
            '<path d="M6.8 35.2 C14.2 38.2 24.8 38.4 32.8 36.2 '
            'C37.0 35.0 40.6 33.4 43.0 31.4" stroke-width="1.7"/>'
            '<path d="M13.2 38.9 C19.0 40.3 25.6 40.2 31.2 38.9" '
            'stroke-width="1.1" opacity=".5"/>'
            '</g>' % c)


def ship_svg(red=None, wave=False, wave_color=None):
    cloth, yards = _sails()
    return (_rig(yards) + _hull() + cloth + _jib() + _spanker()
            + _pennants(red) + (_wave(wave_color) if wave else ''))


SHIP = ship_svg()


# ─────────── растровый знак: эмблема, сгенерированная по референсу ───────────

def mark(cls='mk', title=''):
    """Знак Study Voyage для светлого фона."""
    alt = esc_attr(title) if title else ''
    return ('<img class="%s" src="/assets/img/mark.png" width="160" height="119" '
            'alt="%s" decoding="async">' % (cls, alt))


def badge(cls='mkb', title=''):
    """Светлый знак для тёмных подложек — тот же корабль, без подложки."""
    alt = esc_attr(title) if title else ''
    return ('<img class="%s" src="/assets/img/mark-light.png" width="380" height="283" '
            'alt="%s" decoding="async">' % (cls, alt))


def esc_attr(t):
    return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def emblem(ink='#16334F', red='#B4223A', wave='#2E6C9E'):
    """Цветная версия: синий корпус и паруса, красные вымпелы, синяя волна."""
    return ship_svg(red=red, wave=True, wave_color=wave).replace('currentColor', ink)


def avatar(bg='#16334F', ink='#F7F4EE', red='#B4223A', wave=None, ring=True):
    """Круглая версия — аватарка, favicon, og-картинка."""
    wave = wave or ink
    r = ('<circle cx="24" cy="24" r="21.6" fill="none" stroke="%s" stroke-width=".7" '
         'opacity=".3"/>' % ink) if ring else ''
    body = ship_svg(red=red, wave=True, wave_color=wave).replace('currentColor', ink)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">'
        f'<circle cx="24" cy="24" r="24" fill="{bg}"/>'
        f'{r}'
        f'<g transform="translate(24 24.6) scale(.82) translate(-24 -24.4)" fill="{ink}">'
        f'{body}</g>'
        '</svg>')


def favicon(bg='#F7F4EE', ink='#16334F', red='#B4223A'):
    body = ship_svg(red=red).replace('currentColor', ink)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
        f'<rect width="48" height="48" fill="{bg}"/>'
        f'<g fill="{ink}">{body}</g></svg>')
