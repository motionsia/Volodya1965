# -*- coding: utf-8 -*-
"""Море и морские артефакты первого экрана.

Вода живёт только вокруг корабля: дальше она гаснет, и страница остаётся
спокойной. Волны — настоящие гребни с переменной амплитудой; часть из них
проходит перед корпусом, поэтому корабль читается как разрезающий воду.
Артефакты по углам — чёткая гравюрная линия глубокого синего цвета,
целиком в кадре, с отступом от краёв.
"""
import math


# ═══════════════════════════════ вода ═══════════════════════════════

HALF = 620.0          # половина ширины волнового поля в единицах viewBox


def _wave(y0, amp, wl, phase, hull=0.0, hullw=230.0, step=14.0):
    """Гребень с органично меняющейся амплитудой.

    hull > 0 — вода у корпуса отжимается вниз: корабль раздвигает волну.
    Путь строится с запасом в одну длину волны, чтобы сдвиг зациклился без шва.
    """
    x0, x1 = -HALF - wl, HALF + wl
    pts, x = [], x0
    while x <= x1:
        a = amp * (0.58 + 0.42 * math.sin(x / 380.0 + phase * 1.7))
        y = y0 + a * math.sin(2 * math.pi * x / wl + phase)
        if hull:
            y += hull * math.exp(-(x * x) / (2 * hullw * hullw))
        pts.append((x, y))
        x += step
    d = 'M %.1f %.2f' % pts[0]
    for i in range(1, len(pts)):
        px, py = pts[i - 1]
        cx, cy = pts[i]
        mx = (px + cx) / 2.0
        d += ' C %.1f %.2f, %.1f %.2f, %.1f %.2f' % (mx, py, mx, cy, cx, cy)
    return d


def _wave_field(layers, cls):
    paths = ''
    for y0, amp, wl, ph, op, sp, hull, sw in layers:
        paths += ('<path class="wvl" style="--o:%.2f;--sp:%ds;--wl:%dpx" '
                  'stroke-width="%.2f" d="%s"/>'
                  % (op, sp, wl, sw, _wave(y0, amp, wl, ph, hull)))
    return ('<svg class="waves %s" viewBox="-620 -30 1240 86" fill="none" '
            'preserveAspectRatio="none" aria-hidden="true" '
            'xmlns="http://www.w3.org/2000/svg">'
            '<g stroke="var(--ink)" stroke-linecap="round" fill="none">%s</g>'
            '</svg>' % (cls, paths))


def waves_back_svg():
    """Волны позади корпуса — глубина и дальний план."""
    #  y0,  амп,  длина, фаза,  прозр., период, отжим у корпуса, толщина
    layers = [
        (5.0, 5.0, 244, 0.0, .13, 26, 2.4, 1.20),
        (14.0, 4.0, 186, 1.9, .10, 19, 1.8, 1.05),
        (26.0, 3.2, 312, 3.4, .07, 34, 1.2, 1.00),
        (38.0, 2.4, 226, 5.1, .05, 23, 0.0, 0.95),
    ]
    return _wave_field(layers, 'back')


def waves_front_svg():
    """Волны перед корпусом — именно они дают ощущение разрезаемой воды."""
    layers = [
        (0.0, 4.8, 198, 2.6, .13, 17, -2.2, 1.25),
    ]
    return _wave_field(layers, 'front')


def wake_svg():
    """Залп при загрузке: корабль выходит на место и раздвигает воду."""
    def crest(x0, x1, y, lift):
        cx1 = x0 + (x1 - x0) * 0.28
        cx2 = x1 - (x1 - x0) * 0.30
        return ('M %.1f %.1f C %.1f %.1f, %.1f %.1f, %.1f %.1f'
                % (x0, y, cx1, y - lift, cx2, y - lift * 0.34, x1, y + 0.6))

    burst = ''
    for i in range(6):
        near = 40 + i * 26
        span = 150 + i * 46
        lift = 7.0 - i * 0.75
        y = i * 3.0
        delay = 0.38 + i * 0.14
        op = 0.95 - i * 0.12
        for sign in (1, -1):
            burst += ('<path class="wk" style="--d:%.2fs;--o:%.2f;--tx:%dpx" d="%s"/>'
                      % (delay, op, sign * (120 + i * 22),
                         crest(sign * near, sign * (near + span), y, lift)))
    rings = ''.join(
        '<ellipse class="wkr" style="--d:%.2fs;--o:%.2f" cx="0" cy="%d" '
        'rx="%d" ry="%d"/>' % (0.40 + i * 0.24, 0.66 - i * 0.13, i * 2,
                               52 + i * 26, 5.0 + i * 1.7) for i in range(4))
    return (
        '<svg class="wake" viewBox="-620 -30 1240 86" fill="none" '
        'preserveAspectRatio="none" aria-hidden="true" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<g stroke="var(--ink)" stroke-linecap="round" fill="none">'
        + rings + burst + '</g></svg>')


# ─────────────────── завивающиеся волны с пеной ───────────────────

def _rnd(seed, k, a, b):
    v = math.sin((seed + 1.7) * 127.1 + (k + 0.3) * 311.7) * 43758.5453
    return a + (b - a) * (v - math.floor(v))


def _bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / float(n); m = 1 - t
        out.append((m*m*m*p0[0] + 3*m*m*t*p1[0] + 3*m*t*t*p2[0] + t*t*t*p3[0],
                    m*m*m*p0[1] + 3*m*m*t*p1[1] + 3*m*t*t*p2[1] + t*t*t*p3[1]))
    return out


def _normals(pts):
    out, n = [], len(pts)
    for i in range(n):
        j, k = min(i + 1, n - 1), max(i - 1, 0)
        dx, dy = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]
        L = math.hypot(dx, dy) or 1.0
        out.append((-dy / L, dx / L))
    return out


def _smooth(pts):
    """Гладкая ломаная квадратичными сегментами через середины."""
    if len(pts) < 3:
        return 'M %.2f %.2f L %.2f %.2f' % (pts[0][0], pts[0][1], pts[-1][0], pts[-1][1])
    d = 'M %.2f %.2f' % pts[0]
    for i in range(1, len(pts) - 1):
        mx = (pts[i][0] + pts[i + 1][0]) / 2.0
        my = (pts[i][1] + pts[i + 1][1]) / 2.0
        d += ' Q %.2f %.2f, %.2f %.2f' % (pts[i][0], pts[i][1], mx, my)
    d += ' L %.2f %.2f' % pts[-1]
    return d


def _foam_band(pts, radii, inner=0.5):
    """Пенная масса вдоль линии: неровный верх, спокойный низ."""
    nrm = _normals(pts)
    up = [(p[0] + nrm[i][0] * radii[i], p[1] + nrm[i][1] * radii[i]) for i, p in enumerate(pts)]
    dn = [(p[0] - nrm[i][0] * radii[i] * inner, p[1] - nrm[i][1] * radii[i] * inner)
          for i, p in enumerate(pts)]
    a = _smooth(up)
    b = _smooth(list(reversed(dn)))
    return a + ' L' + b[1:] + ' Z'


def _cluster(items, grow=1.8):
    """Пена = плотно налегающие кружки. Снизу тень, сверху белая масса."""
    back = ''.join('<circle cx="%.2f" cy="%.2f" r="%.2f"/>' % (x, y, r + grow)
                   for x, y, r in items)
    front = ''.join('<circle cx="%.2f" cy="%.2f" r="%.2f"/>' % (x, y, r)
                    for x, y, r in items)
    return back, front


def _ell_cluster(items, grow=1.5):
    back = ''.join('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f"/>'
                   % (x, y, rx + grow, ry + grow * .55) for x, y, rx, ry in items)
    front = ''.join('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f"/>'
                    % (x, y, rx, ry) for x, y, rx, ry in items)
    return back, front


def curl_wave(W, H, seed=0, gid='g0'):
    """Разбивающаяся волна: крутое тело, нависшая губа, бочка и пена."""
    body = (
        'M %.2f 0 '
        'C %.2f %.2f, %.2f %.2f, %.2f %.2f '
        'C %.2f %.2f, %.2f %.2f, %.2f %.2f '
        'C %.2f %.2f, %.2f %.2f, %.2f %.2f '
        'C %.2f %.2f, %.2f %.2f, %.2f %.2f '
        'L %.2f 0 Z'
    ) % (
        -0.50 * W,
        -0.30 * W, -0.06 * H, -0.10 * W, -0.56 * H, 0.06 * W, -1.00 * H,
        0.24 * W, -1.07 * H, 0.40 * W, -0.86 * H, 0.45 * W, -0.44 * H,
        0.43 * W, -0.60 * H, 0.34 * W, -0.68 * H, 0.23 * W, -0.61 * H,
        0.12 * W, -0.53 * H, 0.09 * W, -0.28 * H, 0.26 * W, -0.08 * H,
        0.58 * W,
    )

    barrel = (
        '<path d="M %.2f %.2f C %.2f %.2f, %.2f %.2f, %.2f %.2f" stroke-width="1.15" opacity=".5"/>'
        '<path d="M %.2f %.2f C %.2f %.2f, %.2f %.2f, %.2f %.2f" stroke-width=".85" opacity=".32"/>'
        '<path d="M %.2f %.2f C %.2f %.2f, %.2f %.2f, %.2f %.2f" stroke-width=".7" opacity=".22"/>'
    ) % (
        0.40 * W, -0.52 * H, 0.34 * W, -0.74 * H, 0.16 * W, -0.80 * H, 0.02 * W, -0.70 * H,
        0.35 * W, -0.50 * H, 0.30 * W, -0.66 * H, 0.16 * W, -0.71 * H, 0.05 * W, -0.62 * H,
        -0.02 * W, -0.86 * H, -0.10 * W, -0.72 * H, -0.16 * W, -0.55 * H, -0.22 * W, -0.42 * H,
    )

    # ─── пена по губе: комки разного размера, а не ровная лента ───
    lip = _bez((-0.24 * W, -0.62 * H), (-0.02 * W, -1.08 * H),
               (0.30 * W, -1.06 * H), (0.48 * W, -0.38 * H), 13)
    nrm = _normals(lip)
    crest = []
    for i, p in enumerate(lip):
        t = i / float(len(lip) - 1)
        base = (0.135 - 0.055 * t) * H
        r = max(2.0, base * (0.55 + 0.85 * _rnd(seed, i, 0, 1)))
        off = r * (0.20 + 0.35 * _rnd(seed, i + 17, 0, 1))
        jx = _rnd(seed, i + 33, -1, 1) * r * 0.30
        jy = _rnd(seed, i + 41, -1, 1) * r * 0.24
        crest.append((p[0] + nrm[i][0] * off + jx, p[1] + nrm[i][1] * off + jy, r))
    for i in range(4):
        t = 0.15 + 0.72 * (i / 3.0)
        k = int(t * (len(lip) - 1))
        p = lip[k]
        r = max(1.4, 0.055 * H * (0.6 + _rnd(seed, i + 71, 0, 1)))
        crest.append((p[0] + _rnd(seed, i + 83, -1, 1) * 0.09 * W,
                      p[1] - r * (1.4 + _rnd(seed, i + 91, 0, 1.2)), r))
    cb, cf = _cluster(crest, grow=1.5)

    # ─── пенный след у основания ───
    base = []
    for i in range(8):
        t = i / 7.0
        x = (-0.50 + 1.10 * t) * W + _rnd(seed, i + 120, -1, 1) * 0.06 * W
        y = -0.05 * H + _rnd(seed, i + 150, -1, 1) * 0.035 * H
        rx = max(2.2, (0.135 - 0.055 * t) * H * (0.5 + 0.9 * _rnd(seed, i + 180, 0, 1)))
        base.append((x, y, rx, max(1.1, rx * (0.26 + 0.16 * _rnd(seed, i + 199, 0, 1)))))
    bb, bf = _ell_cluster(base, grow=1.1)

    # ─── брызги ───
    spray = ''
    for i in range(7):
        x = (0.00 + 0.36 * (i / 6.0)) * W + _rnd(seed, i + 250, -8, 8)
        y = -1.06 * H - _rnd(seed, i + 290, 2, 16)
        spray += '<circle cx="%.2f" cy="%.2f" r="%.2f"/>' % (x, y, _rnd(seed, i + 330, 0.8, 2.0))

    # ── средний тон: тень под гребнем даёт объём ──
    shade = ('M %.2f %.2f C %.2f %.2f, %.2f %.2f, %.2f %.2f '
             'C %.2f %.2f, %.2f %.2f, %.2f %.2f '
             'C %.2f %.2f, %.2f %.2f, %.2f %.2f Z') % (
        -0.30 * W, -0.30 * H,
        -0.16 * W, -0.60 * H, -0.02 * W, -0.86 * H, 0.07 * W, -0.95 * H,
        0.25 * W, -1.02 * H, 0.39 * W, -0.84 * H, 0.44 * W, -0.46 * H,
        0.26 * W, -0.44 * H, 0.00 * W, -0.28 * H, -0.30 * W, -0.30 * H)

    # ── светлое жерло бочки ──
    barrel_eye = ('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" '
                  'transform="rotate(-26 %.2f %.2f)" fill="#FFFDF8" fill-opacity=".58"/>'
                  % (0.305 * W, -0.585 * H, 0.062 * W, 0.115 * H, 0.305 * W, -0.585 * H))

    # ── передний малый гребень: волна никогда не одна ──
    sh = 0.30 * H
    small = ('M %.2f 0 C %.2f %.2f, %.2f %.2f, %.2f %.2f '
             'C %.2f %.2f, %.2f %.2f, %.2f %.2f L %.2f 0 Z') % (
        -0.66 * W,
        -0.58 * W, -0.18 * sh, -0.52 * W, -0.72 * sh, -0.44 * W, -sh,
        -0.36 * W, -1.06 * sh, -0.28 * W, -0.62 * sh, -0.25 * W, -0.16 * sh,
        -0.18 * W)
    sfoam = []
    for i in range(6):
        t = i / 5.0
        px = (-0.60 + 0.30 * t) * W
        py = -sh * (0.55 + 0.50 * math.sin(math.pi * t)) - 0.04 * H
        r = max(1.4, 0.070 * H * (0.6 + 0.9 * _rnd(seed, i + 300, 0, 1)))
        sfoam.append((px + _rnd(seed, i + 311, -1, 1) * r * 0.4,
                      py + _rnd(seed, i + 322, -1, 1) * r * 0.3, r))
    sb, sf = _cluster(sfoam, grow=1.4)

    return (
        '<path class="swbody" d="%s" fill="url(#%s)" stroke="#16334F" '
        'stroke-width="1.15" stroke-linejoin="round" stroke-opacity=".30"/>'
        '<path d="%s" fill="#16334F" fill-opacity=".13"/>'
        '%s'
        '<g stroke="#16334F" fill="none" stroke-linecap="round">%s</g>'
        '<path d="%s" fill="#16334F" fill-opacity=".14" stroke="#16334F" '
        'stroke-width="1" stroke-opacity=".26" stroke-linejoin="round"/>'
        '<g class="swfoam">'
        '<g fill="#16334F" opacity=".17">%s%s%s</g>'
        '<g fill="#FFFDF8" opacity=".97">%s</g>'
        '<g fill="#FFFDF8" opacity=".9">%s</g>'
        '<g fill="#FFFDF8" opacity=".86">%s</g>'
        '</g>'
        '<g class="swspray" fill="#FFFDF8" opacity=".78">%s</g>'
    ) % (body, gid, shade, barrel_eye, barrel, small,
         bb, cb, sb, cf, sf, bf, spray)


def grad(gid):
    return ('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#16334F" stop-opacity=".28"/>'
            '<stop offset=".5" stop-color="#16334F" stop-opacity=".12"/>'
            '<stop offset="1" stop-color="#16334F" stop-opacity=".035"/>'
            '</linearGradient>') % gid


# раскладка волн вокруг корпуса: x, ширина, высота, зерно, задержка, период
SURF_BACK = [
    # у самого корпуса гребни низкие, чтобы корма и борт читались
    (-140,  96, 14,  23, 4.0, 14.0),
    ( 104, 100, 13,  27, 9.6, 13.0),
    # у самых оконечностей — средние
    (-330, 130, 39,  11, 0.9, 12.5),
    ( 286, 126, 37,   9, 3.4, 13.5),
    # за кормой и за носом — полноразмерные
    (-508, 162, 78,   6, 6.4, 11.5),
    ( 486, 158, 74,  17, 8.2, 12.8),
]
# перед кораблём: у корпуса — только низкая прозрачная рябь,
# полноразмерные волны уходят за нос и корму
SURF_FRONT = [
    ( 128, 104,  8,  21, 0.0,  9.0),
    (-176,  98,  8,  22, 1.7,  9.6),
    ( 262, 118, 28,   2, 3.1, 10.6),
    (-352, 124, 33,   3, 4.7, 10.2),
    ( 500, 150, 64,   5, 6.3, 11.6),
    (-524, 146, 66,  14, 7.8, 12.0),
]


def surf_svg(cls, spec):
    """Поле разбивающихся волн. Правые смотрят вправо, левые — зеркально."""
    defs, waves = '', ''
    for i, (x, W, H, seed, delay, dur) in enumerate(spec):
        gid = 'sw%s%d' % (cls, i)
        defs += grad(gid)
        sx = 1 if x >= 0 else -1
        tx = 26 + 0.10 * abs(x)
        waves += ('<g transform="translate(%d 0) scale(%d 1)">'
                  '<g class="sw" style="--d:%.1fs;--dur:%.1fs;--tx:%.0fpx">%s</g>'
                  '</g>' % (x, sx, delay, dur, tx, curl_wave(W, H, seed, gid)))
    return ('<svg class="surf %s" viewBox="-620 -112 1240 138" fill="none" '
            'preserveAspectRatio="xMidYMax meet" aria-hidden="true" '
            'xmlns="http://www.w3.org/2000/svg"><defs>%s</defs>%s</svg>'
            % (cls, defs, waves))


# ═════════════════════════ морские артефакты ═════════════════════════

def compass_svg():
    """Картушка компаса: лимб, румбы, стороны света и магнитная стрелка.

    Начало координат вынесено в центр viewBox (132 132) — так
    transform-origin:50% 50% одинаково понимается всеми движками.
    """
    C = 132.0
    ticks = ''
    for i in range(72):
        a = math.radians(i * 5)
        s_, c_ = math.sin(a), math.cos(a)
        if i % 18 == 0:      r1, w = 92, 1.9
        elif i % 6 == 0:     r1, w = 98, 1.4
        else:                r1, w = 106, 1.0
        ticks += ('<path d="M%.2f %.2f L%.2f %.2f" stroke-width="%.1f"/>'
                  % (C + r1 * s_, C - r1 * c_, C + 114 * s_, C - 114 * c_, w))

    star = ''
    for i in range(4):
        a = math.radians(i * 90)
        s_, c_ = math.sin(a), math.cos(a)
        px, py = C + 46 * s_, C - 46 * c_
        bx, by = 9 * c_, 9 * s_
        star += '<path d="M%.2f %.2f L%.2f %.2f L%.1f %.1f Z"/>' % (px, py, C + bx, C + by, C, C)
        star += ('<path d="M%.2f %.2f L%.2f %.2f L%.1f %.1f Z" fill="currentColor" '
                 'fill-opacity=".16"/>' % (px, py, C - bx, C - by, C, C))
    for i in range(4):
        a = math.radians(45 + i * 90)
        s_, c_ = math.sin(a), math.cos(a)
        px, py = C + 27 * s_, C - 27 * c_
        star += '<path d="M%.2f %.2f L%.2f %.2f L%.1f %.1f Z"/>' % (px, py, C + 6 * c_, C + 6 * s_, C, C)
        star += '<path d="M%.2f %.2f L%.2f %.2f L%.1f %.1f Z"/>' % (px, py, C - 6 * c_, C - 6 * s_, C, C)

    letters = ''.join(
        '<text x="%.1f" y="%.1f">%s</text>' % (C + 74 * s_, C - 74 * c_ + 7, ch)
        for ch, (s_, c_) in (('N', (0, 1)), ('E', (1, 0)), ('S', (0, -1)), ('W', (-1, 0))))

    def nd(pts):
        return 'M' + ' L'.join('%.1f %.1f' % (C + x, C + y) for x, y in pts) + ' Z'

    return (
        '<svg class="art art-compass" viewBox="0 0 264 264" fill="none" '
        'aria-hidden="true" xmlns="http://www.w3.org/2000/svg">'
        '<g stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke">'
        '<circle cx="132" cy="132" r="126" fill="currentColor" fill-opacity=".05"/>'
        '<circle cx="132" cy="132" r="114" fill="currentColor" fill-opacity=".05"/>'
        '<circle cx="132" cy="132" r="126"/>'
        '<circle cx="132" cy="132" r="118" stroke-width="1"/>'
        '<circle cx="132" cy="132" r="114" stroke-width="1"/>'
        '<circle cx="132" cy="132" r="92" stroke-width="1"/>'
        '<circle cx="132" cy="132" r="58" stroke-width="1"/></g>'
        '<g stroke="currentColor" vector-effect="non-scaling-stroke">' + ticks + '</g>'
        '<g class="rose" stroke="currentColor" stroke-width="1.2" '
        'stroke-linejoin="round" vector-effect="non-scaling-stroke">' + star + '</g>'
        # магнитная стрелка поверх картушки: север залит, юг — контуром
        '<g class="bear"><g class="needle" stroke="currentColor" stroke-width="1.4" '
        'stroke-linejoin="round" vector-effect="non-scaling-stroke">'
        '<path d="' + nd([(0, -67), (7, -11), (0, 3), (-7, -11)]) +
        '" fill="currentColor" fill-opacity=".5"/>'
        '<path d="' + nd([(0, 57), (6, 9), (0, -3), (-6, 9)]) +
        '" fill="currentColor" fill-opacity=".05"/>'
        '<circle cx="132" cy="132" r="6.5" fill="#F7F4EE"/>'
        '<circle cx="132" cy="132" r="2.6" fill="currentColor" '
        'fill-opacity=".55" stroke="none"/></g></g>'
        '<g class="lbl" fill="currentColor" text-anchor="middle" '
        'font-family="Prata,Georgia,serif" font-size="19">' + letters + '</g></svg>')



def _bez(p0, p1, p2, p3, n=54):
    pts = []
    for i in range(n + 1):
        t = i / float(n); m = 1 - t
        pts.append((m*m*m*p0[0] + 3*m*m*t*p1[0] + 3*m*t*t*p2[0] + t*t*t*p3[0],
                    m*m*m*p0[1] + 3*m*m*t*p1[1] + 3*m*t*t*p2[1] + t*t*t*p3[1]))
    return pts


def _poly(pts):
    return 'M %.2f %.2f ' % pts[0] + ' '.join('L %.2f %.2f' % q for q in pts[1:])


def _offset(pts, d):
    out = []
    n = len(pts)
    for i in range(n):
        j, k = min(i + 1, n - 1), max(i - 1, 0)
        dx, dy = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]
        L = math.hypot(dx, dy) or 1.0
        out.append((pts[i][0] - dy / L * d, pts[i][1] + dx / L * d))
    return out


def _rope(pts, half=3.4, every=5, skew=2, sw=1.5, hw=0.95):
    """Канат вдоль ломаной: две шкаторины и косые штрихи крутки."""
    a, b = _offset(pts, half), _offset(pts, -half)
    hatch = ''
    for i in range(0, len(pts) - skew - 1, every):
        hatch += '<path d="M%.2f %.2f L%.2f %.2f"/>' % (a[i][0], a[i][1],
                                                        b[i + skew][0], b[i + skew][1])
    return ('<path d="%s" stroke-width="%.2f"/><path d="%s" stroke-width="%.2f"/>'
            '<g stroke-width="%.2f" opacity=".8">%s</g>'
            % (_poly(a), sw, _poly(b), sw, hw, hatch))


def _rr(x0, x1, hh, cy=76.0, r=3.0):
    """Скруглённый прямоугольник вдоль оси трубы."""
    return ('M %.1f %.1f H %.1f a %.1f %.1f 0 0 1 %.1f %.1f V %.1f '
            'a %.1f %.1f 0 0 1 %.1f %.1f H %.1f a %.1f %.1f 0 0 1 %.1f %.1f '
            'V %.1f a %.1f %.1f 0 0 1 %.1f %.1f Z') % (
        x0 + r, cy - hh, x1 - r, r, r, r, r, cy + hh - r,
        r, r, -r, r, x0 + r, r, r, -r, -r, cy - hh + r, r, r, r, -r)


def telescope_svg():
    """Подзорная труба: четыре выдвижных колена, накатка, кожаная обмотка."""
    cy = 76.0
    secs = [(16, 54, 12.5), (50, 114, 16.5), (110, 178, 20.5), (174, 238, 25.0)]
    bodies = ''.join('<path d="%s" fill="currentColor" fill-opacity=".10"/>'
                     '<path d="%s"/>' % (_rr(x0, x1, hh, cy), _rr(x0, x1, hh, cy))
                     for x0, x1, hh in secs)
    # обоймы на стыках
    bands = ''
    for x0, hh in ((50, 16.5), (110, 20.5), (174, 25.0)):
        bands += ('<path d="%s" fill="currentColor" fill-opacity=".18"/>'
                  % _rr(x0 - 3, x0 + 9, hh + 1.6, cy, 2.0))
        for k in range(5):
            xx = x0 - 1 + k * 2.4
            bands += ('<path d="M %.1f %.1f V %.1f" stroke-width=".9" opacity=".55"/>'
                      % (xx, cy - hh + 1, cy + hh - 1))
    # окуляр
    eye = ('<path d="%s" fill="currentColor" fill-opacity=".20"/><path d="%s"/>'
           % (_rr(6, 20, 14.0, cy, 3.0), _rr(6, 20, 14.0, cy, 3.0)))
    # объектив
    obj = ('<ellipse cx="238" cy="%.0f" rx="5.5" ry="25" fill="currentColor" '
           'fill-opacity=".16"/><ellipse cx="238" cy="%.0f" rx="5.5" ry="25"/>'
           '<ellipse cx="238" cy="%.0f" rx="3" ry="17" stroke-width="1" opacity=".6"/>'
           % (cy, cy, cy))
    # кожаная обмотка на третьем колене
    grip = ''.join('<path d="M %.1f %.1f L %.1f %.1f" stroke-width="1" opacity=".45"/>'
                   % (120 + i * 7.2, cy - 19, 126 + i * 7.2, cy + 19) for i in range(8))
    # блик по верхней кромке
    shine = ''.join('<path d="M %.1f %.1f H %.1f" stroke-width="1.1" opacity=".4"/>'
                    % (x0 + 7, cy - hh + 4.5, x1 - 7) for x0, x1, hh in secs)
    return (
        '<svg class="art art-scope" viewBox="0 0 252 152" fill="none" '
        'aria-hidden="true" xmlns="http://www.w3.org/2000/svg">'
        '<g transform="rotate(-17 126 76)" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke">'
        + bodies + bands + eye + obj +
        '<g stroke-linecap="butt">' + grip + shine + '</g>'
        '</g></svg>')


def anchor_svg():
    """Адмиралтейский якорь: веретено, шток, лапы и обвитый вокруг канат."""
    # ── лапы: полоса постоянной толщины вдоль изогнутой оси ──
    def arm(sign):
        c = _bez((85, 148), (85, 184), (85 - sign * 26, 197), (85 - sign * 54, 191), 34)
        a, b = _offset(c, 8.0), _offset(c, -8.0)
        band = _poly(a) + ' ' + ' '.join('L %.2f %.2f' % q for q in reversed(b)) + ' Z'
        # лапа (перо): треугольная лопасть на конце
        tip = (85 - sign * 80, 176.0)
        p1 = (85 - sign * 52, 180.0)
        p2 = (85 - sign * 50, 203.0)
        palm = 'M %.1f %.1f L %.1f %.1f L %.1f %.1f Z' % (p1 + tip + p2)
        return c, a, b, band, palm

    cL, aL, bL, bandL, palmL = arm(1)
    cR, aR, bR, bandR, palmR = arm(-1)

    shank = 'M 76 40 H 94 V 162 H 76 Z'
    stock = _rr(22, 148, 6.0, 68.0, 3.0)
    capL = _rr(18, 30, 10.0, 68.0, 3.0)
    capR = _rr(140, 152, 10.0, 68.0, 3.0)

    fills = ('<g fill="currentColor" stroke="none" opacity=".15">'
             '<path d="' + shank + '"/>'
             '<path d="' + bandL + '"/><path d="' + bandR + '"/>'
             '<path d="' + palmL + '"/><path d="' + palmR + '"/>'
             '<path d="' + stock + '"/><path d="' + capL + '"/><path d="' + capR + '"/>'
             '<circle cx="85" cy="22" r="14.5"/>'
             '<path d="M77 34 C77 44, 93 44, 93 34 Z"/>'
             '</g>')

    outline = (
        # веретено — только борта, чтобы не было шва у кроны
        '<path d="M 76 40 V 158" /><path d="M 94 40 V 158"/>'
        # лапы
        '<path d="' + _poly(aL) + '"/><path d="' + _poly(bL) + '"/>'
        '<path d="' + _poly(aR) + '"/><path d="' + _poly(bR) + '"/>'
        '<path d="' + palmL + '"/><path d="' + palmR + '"/>'
        # шток и его утолщённые концы
        '<path d="' + stock + '"/><path d="' + capL + '"/><path d="' + capR + '"/>'
        # рым и скоба
        '<circle cx="85" cy="22" r="14.5"/><circle cx="85" cy="22" r="8" stroke-width="1.2"/>'
        '<path d="M77 34 C77 44, 93 44, 93 34"/>')

    detail = (
        '<g stroke-width="1.05" opacity=".55">'
        '<path d="M 85 44 V 92"/>'                      # ось веретена
        '<path d="M 76 96 H 94 M 76 146 H 94"/>'        # бугели
        '<path d="M 26 58 V 78 M 144 58 V 78"/>'        # насечки на концах штока
        '<path d="M %.1f %.1f L %.1f %.1f"/>' % (33, 182, 12, 178) +
        '<path d="M %.1f %.1f L %.1f %.1f"/>' % (137, 182, 158, 178) +
        '<path d="M %.1f %.1f L %.1f %.1f"/>' % (35, 192, 15, 180) +
        '<path d="M %.1f %.1f L %.1f %.1f"/>' % (135, 192, 155, 180) +
        '</g>')

    # ── канат: заводится через шток, тремя шлагами обвивает веретено, свисает петлёй ──
    entry = (_bez((94, 32), (104, 44), (103, 60), (100, 79), 16) +
             _bez((100, 79), (99, 84), (99, 88), (100, 92), 6))
    turns = [_bez((100, y), (92, y + 10), (78, y + 12), (70, y + 6), 16)
             for y in (92, 112, 132)]
    tail = (_bez((70, 140), (58, 152), (54, 170), (60, 188), 18) +
            _bez((60, 188), (67, 207), (56, 226), (38, 223), 18) +
            _bez((38, 223), (25, 220), (25, 205), (38, 202), 14))

    rope = _rope(entry, half=3.5, every=4, skew=2, sw=1.6, hw=1.0)
    for t in turns:
        rope += _rope(t, half=3.9, every=4, skew=2, sw=1.6, hw=1.0)
    rope += _rope(tail, half=3.4, every=4, skew=2, sw=1.5, hw=.95)
    # марка (обмотка) на свободных концах
    rope += ('<g stroke-width="1.2" opacity=".85">'
             '<path d="M36.6 198.8 L37.6 205.6 M40.4 198.2 L41.4 205.0"/></g>')

    return (
        '<svg class="art art-anchor" viewBox="0 0 170 248" fill="none" '
        'aria-hidden="true" xmlns="http://www.w3.org/2000/svg">'
        + fills +
        '<g stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" vector-effect="non-scaling-stroke">'
        + outline + detail +
        '</g>'
        '<g stroke="currentColor" stroke-linecap="round" fill="none" '
        'vector-effect="non-scaling-stroke">' + rope + '</g></svg>')


def cap_svg():
    """Академическая шапочка с кистью."""
    return (
        '<svg class="art art-cap" viewBox="0 0 230 200" fill="none" '
        'aria-hidden="true" xmlns="http://www.w3.org/2000/svg">'
        '<g stroke="currentColor" stroke-width="1.9" stroke-linecap="round" '
        'stroke-linejoin="round" vector-effect="non-scaling-stroke">'
        '<path d="M62 76 C62 112, 78 132, 100 132 C122 132, 138 112, 138 76" fill="currentColor" fill-opacity=".08"/>'
        '<path d="M68 106 C78 116, 122 116, 132 106" stroke-width="1.15"/>'
        '<path d="M100 20 L188 62 L100 104 L12 62 Z" fill="currentColor" fill-opacity=".13"/>'
        '<path d="M12 62 L12 69 L100 111 L188 69 L188 62" stroke-width="1.4"/>'
        '<path d="M100 104 L100 111" stroke-width="1.1"/>'
        '<circle cx="100" cy="62" r="5.4"/>'
        '<circle cx="100" cy="62" r="1.8" fill="currentColor" fill-opacity=".45" stroke="none"/>'
        '<path d="M100 62 C130 56, 158 60, 176 72"/>'
        '<path d="M176 72 L176 112"/>'
        '<path d="M168 112 L184 112 L182 128 L170 128 Z" fill="currentColor" fill-opacity=".18"/>'
        '<path d="M168 118 L184 118" stroke-width="1.1"/>'
        '</g>'
        '<g class="tassel" stroke="currentColor" stroke-width="1.3" '
        'stroke-linecap="round" vector-effect="non-scaling-stroke">'
        '<path d="M171 128 L167 168 M174 128 L172 172 M177 128 L177 174 '
        'M180 128 L182 172 M183 128 L187 166"/>'
        '</g></svg>')


def artifacts():
    """Четыре предмета по углам — целиком в кадре, с отступом от краёв."""
    return ('<div class="hero-art" aria-hidden="true">'
            '<div class="art-slot s-scope"   data-par=".026">%s</div>'
            '<div class="art-slot s-cap"     data-par=".018">%s</div>'
            '<div class="art-slot s-anchor"  data-par=".024">%s</div>'
            '<div class="art-slot s-compass" data-par=".034">%s</div>'
            '</div>') % (telescope_svg(), cap_svg(), anchor_svg(), compass_svg())


CSS = r'''
/* ═══ вода: живёт только вокруг корабля ═══ */
.stage-ship{position:relative;--sea-y:35px;--sea-w:min(1240px,116vw)}
.seaplane{position:absolute;left:50%;translate:-50% 0;
  bottom:calc(var(--sea-y) - 168px);
  width:var(--sea-w);height:168px;pointer-events:none;z-index:0;
  background:
    linear-gradient(180deg,rgba(11,20,32,.075) 0%,rgba(11,20,32,.038) 24%,
                    rgba(11,20,32,.014) 58%,rgba(11,20,32,0) 100%),
    radial-gradient(56% 100% at 50% 0%,rgba(185,154,98,.12) 0%,rgba(185,154,98,0) 74%);
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 18%,#000 82%,transparent);
          mask-image:linear-gradient(90deg,transparent,#000 18%,#000 82%,transparent)}
.seaplane:before{content:"";position:absolute;inset:0 0 auto 0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(11,20,32,.30) 26%,
             rgba(11,20,32,.30) 74%,transparent)}

.searef{position:absolute;left:50%;translate:-50% 0;bottom:calc(var(--sea-y) - 40px);
  width:min(560px,66vw);height:56px;pointer-events:none;z-index:0;
  background:radial-gradient(50% 60% at 50% 0%,rgba(11,20,32,.13) 0%,rgba(11,20,32,0) 72%);
  filter:blur(5px);animation:searef 15s ease-in-out infinite}
@keyframes searef{0%,100%{transform:scaleX(1);opacity:.9}
  50%{transform:scaleX(1.05);opacity:.72}}

/* поле волн: одинаковая геометрия у переднего и заднего плана */
.waves{position:absolute;left:50%;translate:-50% 0;bottom:calc(var(--sea-y) - 61px);
  width:var(--sea-w);height:86px;pointer-events:none;overflow:visible;
  -webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 17%,#000 83%,transparent 100%);
          mask-image:linear-gradient(90deg,transparent 0%,#000 17%,#000 83%,transparent 100%);
  animation:wavesin 2.2s cubic-bezier(.2,.7,.3,1) both}
@keyframes wavesin{from{opacity:0;transform:scaleX(.42)}to{opacity:1;transform:none}}
.waves.back{z-index:1}
.waves.front{z-index:3}
.wvl{fill:none;opacity:var(--o,.2);vector-effect:non-scaling-stroke;
  animation:wvdrift var(--sp,24s) linear infinite}
@keyframes wvdrift{to{transform:translateX(calc(var(--wl,240px) * -1))}}


/* ─── разбивающиеся волны с пеной вокруг корпуса ─── */
.surf{position:absolute;left:50%;translate:-50% 0;width:var(--sea-w);
  aspect-ratio:1240/138;bottom:calc(var(--sea-y) - 28px - var(--sea-w)/47.7);
  pointer-events:none;overflow:visible;
  -webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 8%,#000 92%,transparent 100%);
          mask-image:linear-gradient(90deg,transparent 0%,#000 8%,#000 92%,transparent 100%)}
.surf.back{z-index:1}
.surf.front{z-index:3}
.sw{transform-origin:0 0;opacity:0;
  animation:swell var(--dur,11s) cubic-bezier(.34,.66,.36,1) var(--d,0s) infinite}
@keyframes swell{
  0%  {opacity:0;  transform:translateX(0) scale(.30,.10)}
  12% {opacity:.55}
  30% {opacity:1;  transform:translateX(calc(var(--tx,60px) * .22)) scale(.86,.88)}
  56% {opacity:1;  transform:translateX(calc(var(--tx,60px) * .55)) scale(1,1)}
  80% {opacity:.55;transform:translateX(calc(var(--tx,60px) * .84)) scale(1.14,.66)}
  100%{opacity:0;  transform:translateX(var(--tx,60px)) scale(1.3,.34)}}

/* залп при загрузке */
.wake{position:absolute;left:50%;translate:-50% 0;bottom:calc(var(--sea-y) - 61px);
  width:var(--sea-w);height:86px;pointer-events:none;z-index:4;overflow:visible;
  -webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 20%,#000 80%,transparent 100%);
          mask-image:linear-gradient(90deg,transparent 0%,#000 20%,#000 80%,transparent 100%)}
.wake .wk{stroke-width:2;vector-effect:non-scaling-stroke;opacity:0;
  animation:wkout 3.4s cubic-bezier(.14,.68,.28,1) var(--d,0s) both}
@keyframes wkout{
  0%  {opacity:0;             transform:translateX(0) scaleY(.2)}
  14% {opacity:var(--o,.5)}
  46% {opacity:calc(var(--o,.5) * .7)}
  100%{opacity:0;             transform:translateX(var(--tx,120px)) scaleY(1.6)}}
.wake .wkr{stroke-width:1.5;vector-effect:non-scaling-stroke;opacity:0;
  transform-origin:50% 50%;
  animation:wkring 2.6s cubic-bezier(.16,.72,.3,1) var(--d,0s) both}
@keyframes wkring{
  0%  {opacity:0;            transform:scale(.3)}
  16% {opacity:var(--o,.5)}
  100%{opacity:0;            transform:scale(1.55)}}

/* корпус виден целиком: гасим лишь самый низ, чтобы он вошёл в воду */
.shipimg{
  -webkit-mask-image:linear-gradient(180deg,#000 96.5%,rgba(0,0,0,.55) 99%,transparent 100%);
          mask-image:linear-gradient(180deg,#000 96.5%,rgba(0,0,0,.55) 99%,transparent 100%);
  animation:svfloat 19s ease-in-out 1.4s infinite!important}
@keyframes svfloat{
  0%,100%{transform:translateY(0) rotate(-.22deg)}
  27%{transform:translateY(-2.4px) rotate(.16deg)}
  52%{transform:translateY(.8px) rotate(.30deg)}
  76%{transform:translateY(-1.4px) rotate(-.10deg)}}

/* ═══ морские артефакты: чёткая гравюра глубокого синего ═══ */
.hero-art{position:absolute;inset:0;pointer-events:none;z-index:0;
  color:var(--navy,#16334F);overflow:hidden}
.art-slot{position:absolute;will-change:transform}
.art{display:block;width:100%;height:auto}
.art-slot>svg{animation:artin 1.4s cubic-bezier(.22,.61,.36,1) .35s both}
@keyframes artin{from{opacity:0;transform:translateY(10px) scale(.96)}to{opacity:1;transform:none}}

.s-scope  {left:clamp(18px,2.4vw,52px);
           top:calc(22.3vh - clamp(30px,3.075vw,49px));
           width:clamp(100px,10.2vw,164px); opacity:.28}
.s-cap    {right:clamp(20px,3vw,58px);  top:clamp(92px,12.5vh,142px);
           width:clamp(104px,11vw,168px);   opacity:.25}
.s-anchor {left:clamp(24px,3.4vw,64px); bottom:clamp(34px,6vh,80px);
           width:clamp(78px,8vw,124px);     opacity:.27}
.s-compass{right:clamp(20px,3vw,56px);  bottom:clamp(28px,5vh,70px);
           width:clamp(150px,16vw,236px);   opacity:.26}

.s-cap>svg{animation-delay:.48s}
.s-anchor>svg{animation-delay:.6s}
.s-compass>svg{animation-delay:.72s}

/* каждый предмет живёт по-своему */
/* картушка: стрелка не убегает по кругу, а покачивается, как на палубе,
   и доворачивается на выбранное направление */
.art-compass .rose{transform-box:view-box;transform-origin:50% 50%;animation:swing 33s ease-in-out infinite}
.art-compass .bear{transform-box:view-box;transform-origin:50% 50%;transform:rotate(var(--bear,0deg));
  transition:transform 2.4s cubic-bezier(.18,.82,.28,1)}
.art-compass .needle{transform-box:view-box;transform-origin:50% 50%;
  animation:swing 15s ease-in-out infinite}
@keyframes swing{
  0%  {transform:rotate(-5.4deg)}
  16% {transform:rotate(2.2deg)}
  33% {transform:rotate(-3.1deg)}
  52% {transform:rotate(5.6deg)}
  70% {transform:rotate(-1.5deg)}
  86% {transform:rotate(3.3deg)}
  100%{transform:rotate(-5.4deg)}}

/* выбранное направление — стрелка стоит на его пеленге */
#hero[data-d="uk"] .art-compass .bear{--bear:58deg}
#hero[data-d="eu"] .art-compass .bear{--bear:80deg}
#hero[data-d="us"] .art-compass .bear{--bear:-84deg}
#hero[data-d] .art-compass .needle{animation-duration:11s}

/* наведение перебивает выбор, пока курсор на пункте */
#hero[data-h="uk"] .art-compass .bear{--bear:58deg}
#hero[data-h="eu"] .art-compass .bear{--bear:80deg}
#hero[data-h="us"] .art-compass .bear{--bear:-84deg}
#hero[data-h] .art-compass .needle{animation-duration:8s}
.art-compass .lbl{opacity:.85}
.s-compass{animation:drift1 34s ease-in-out infinite}
@keyframes drift1{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(-6px,4px,0)}}
.s-scope{animation:drift2 41s ease-in-out infinite}
@keyframes drift2{0%,100%{transform:translate3d(0,0,0) rotate(0)}
  50%{transform:translate3d(5px,-4px,0) rotate(2deg)}}
.s-anchor{animation:drift3 29s ease-in-out infinite}
@keyframes drift3{0%,100%{transform:translate3d(0,0,0) rotate(-1.4deg)}
  50%{transform:translate3d(0,-6px,0) rotate(1.8deg)}}
.art-cap .tassel{transform-origin:176px 128px;animation:tassel 9s ease-in-out infinite}
@keyframes tassel{0%,100%{transform:rotate(-3.6deg)}50%{transform:rotate(3.6deg)}}
.s-cap{animation:drift4 37s ease-in-out infinite}
@keyframes drift4{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(-4px,5px,0)}}

@media(max-width:760px){.stage-ship{--sea-w:min(1240px,138vw)}}
@media(max-width:1180px){.s-scope{width:clamp(96px,10vw,140px);opacity:.24}
  .s-cap{width:clamp(92px,9.5vw,128px);opacity:.22}}
@media(max-width:900px){.s-scope,.s-cap{display:none}
  .s-anchor{left:18px;bottom:26px;width:74px;opacity:.20}
  .s-compass{right:14px;bottom:22px;width:126px;opacity:.22}}
@media(max-width:560px){.s-anchor{display:none}
  .s-compass{right:10px;bottom:16px;width:104px;opacity:.20}}

@media(prefers-reduced-motion:reduce){
  .wvl,.searef,.wake .wk,.wake .wkr,.waves,.sw,
  .art-compass .needle,.art-compass .rose,.art-cap .tassel,
  .s-compass,.s-scope,.s-anchor,.s-cap,.art-slot>svg{animation:none!important}
  .art-compass .bear{transition:none!important}
  .waves{opacity:1;transform:none}
  .sw{opacity:1;transform:none}
  .wake{display:none}
  .shipimg{animation:none!important}
}
'''
