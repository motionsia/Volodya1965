#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Study Voyage — фирменный парусник.

Клипер под всеми парусами: чёрный корпус с красной отбивкой,
белые паруса с рифбантами, полная оснастка с выбленками.
Рисуется вправо и зеркалится — на сайте идёт влево, как в логотипе.
"""

W, H = 1000, 620
WL = 470.0                        # ватерлиния
X_STERN, X_BOW = 208.0, 792.0

def f(x): return round(x, 1)
def pl(seq): return ' '.join('%s %s' % (f(a), f(b)) for a, b in seq)


# ═══════════════════════ корпус ═══════════════════════
def deckline(x):
    """Планширь: седловатость — к носу и корме борт поднимается."""
    x = max(X_STERN, min(X_BOW, x))
    if x >= 496.0:
        return 398.0 - 15.0 * ((x - 496.0) / 296.0) ** 1.9
    return 398.0 - 11.0 * ((496.0 - x) / 288.0) ** 1.9


HULL = ('M 214 385 '
        'C 208 404, 210 430, 220 452 '
        'C 234 481, 282 497, 372 502 '
        'C 486 508, 606 500, 686 478 '
        'C 730 466, 766 442, 794 406 '
        'L 790 383 '
        'C 742 388, 676 391, 600 393 '
        'C 500 396, 396 395, 308 391 '
        'C 268 389, 234 387, 214 385 Z')

STRIPE = ('M 218 392 C 262 396, 344 400, 452 401 '
          'C 560 402, 664 398, 754 391 C 772 390, 782 389, 788 388')
GOLD   = ('M 218 386 C 262 390, 344 394, 452 395 '
          'C 560 396, 664 392, 754 385 C 772 384, 782 383, 788 382')
WALE   = ('M 216 406 C 262 411, 346 415, 454 416 '
          'C 562 417, 668 413, 760 405')


def bulwark():
    """Фальшборт со стойками."""
    out = ['<path class="rail" d="M 222 378 C 268 383, 350 387, 456 388 '
           'C 566 389, 672 385, 776 376"/>']
    x = 250.0
    while x < 762:
        y = deckline(x)
        out.append('<path class="rail thin" d="M %s %s L %s %s"/>' % (
            f(x), f(y - 2), f(x), f(y - 8)))
        x += 22
    return ''.join(out)


def deckgear():
    return ('<path class="deck" d="M 404 388 L 405 373 L 468 370 L 468 386 Z"/>'
            '<path class="deckline" d="M 404 379 L 468 376"/>'
            '<path class="deck" d="M 300 389 C 306 378, 350 376, 356 384 '
            'C 352 388, 316 390, 300 389 Z"/>')


def counter():
    return ('<path class="deckline" d="M 216 397 C 228 401, 244 403, 262 404"/>'
            '<path class="deckline" d="M 219 413 C 232 417, 248 419, 266 420"/>')


def cutwater():
    return ('<path class="deckline" d="M 788 390 C 800 386, 812 379, 822 370"/>'
            '<path class="deckline" d="M 786 399 C 800 394, 814 386, 826 376"/>')


# ═══════════════════════ рангоут ═══════════════════════
MASTS = [('miz', 322, 92, 0.78), ('main', 484, 30, 1.00), ('fore', 644, 70, 0.90)]
RAKE = 0.055

TIER = [0.105, 0.325, 0.468, 0.608, 0.730, 0.842]
HALF = [104.0, 98.0, 88.0, 74.0, 58.0, 40.0]


def mx(x0, y): return x0 - (398.0 - y) * RAKE


def geo(x0, ytop, k):
    base = deckline(x0)
    ys = [base + (ytop - base) * t for t in TIER]
    return base, ys, [mx(x0, y) for y in ys], [w * k for w in HALF]


def sail_path(xt, yt, wt, xb, yb, wb, belly, roach=0.0):
    h = yb - yt
    b = h * belly
    return ('M %s %s L %s %s '
            'C %s %s, %s %s, %s %s '
            'C %s %s, %s %s, %s %s '
            'C %s %s, %s %s, %s %s Z' % (
                f(xt - wt), f(yt), f(xt + wt), f(yt),
                f(xt + wt + b * 1.20), f(yt + h * .34),
                f(xb + wb + b * 1.05), f(yb - h * .30),
                f(xb + wb), f(yb),
                f(xb + wb * .4), f(yb + roach), f(xb - wb * .4), f(yb + roach),
                f(xb - wb), f(yb),
                f(xb - wb + b * .58), f(yb - h * .34),
                f(xt - wt + b * .50), f(yt + h * .32),
                f(xt - wt), f(yt)))


def reefband(xt, yt, wt, xb, yb, wb, belly, t):
    h = yb - yt
    b = h * belly
    y = yt + h * t
    xl = (xt - wt) + ((xb - wb) - (xt - wt)) * t + b * .5
    xr = (xt + wt) + ((xb + wb) - (xt + wt)) * t + b * 1.15
    return '<path class="reef" d="M %s %s C %s %s, %s %s, %s %s"/>' % (
        f(xl), f(y), f(xl + (xr - xl) * .3), f(y - 2.4),
        f(xl + (xr - xl) * .7), f(y - 2.4), f(xr), f(y))


def sails(name, x0, ytop, k):
    base, ys, xs, hw = geo(x0, ytop, k)
    out = []
    for i in range(5):
        yb, xb, wb = ys[i], xs[i], hw[i]
        yt, xt, wt = ys[i + 1], xs[i + 1], hw[i + 1]
        belly = 0.115 - i * 0.008
        roach = 5.0 if i == 0 else 2.0
        out.append('<path class="sail" d="%s"/>' %
                   sail_path(xt, yt, wt, xb, yb, wb, belly, roach))
        for t in ((0.22, 0.36) if i <= 1 else (0.28,)):
            out.append(reefband(xt, yt, wt, xb, yb, wb, belly, t))
        h = yb - yt; b = h * belly
        out.append('<path class="seam" d="M %s %s C %s %s, %s %s, %s %s"/>' % (
            f(xt + b * .15), f(yt + 2.5),
            f(xt + b * 1.05), f(yt + h * .38),
            f(xb + b * 1.00), f(yb - h * .34),
            f(xb + b * .15), f(yb - 2.5)))
    return ''.join(out)


def spars(name, x0, ytop, k):
    base, ys, xs, hw = geo(x0, ytop, k)
    tip = ytop if name == 'main' else ys[5] - 16
    out = ['<path class="mast" d="M %s %s L %s %s"/>' % (
        f(x0), f(base + 6), f(mx(x0, tip)), f(tip))]
    for i in range(6):
        w = hw[i]
        out.append('<path class="yard%s" d="M %s %s L %s %s"/>' % (
            '' if i < 3 else ' thin',
            f(xs[i] - w - 11), f(ys[i]), f(xs[i] + w + 11), f(ys[i])))
    for i, half in ((1, 19), (3, 12)):
        out.append('<path class="topfl" d="M %s %s L %s %s"/>' % (
            f(xs[i] - half), f(ys[i] - 5), f(xs[i] + half), f(ys[i] - 5)))
    return ''.join(out)


def shrouds(name, x0, ytop, k):
    """Ванты с выбленками."""
    base, ys, xs, hw = geo(x0, ytop, k)
    out = []

    def fan(n, y0, xa, xb_, y1, xc, xd, steps):
        low = [(xa + (xb_ - xa) * i / (n - 1.0)) for i in range(n)]
        hi = [(xc + (xd - xc) * i / (n - 1.0)) for i in range(n)]
        for a, b_ in zip(low, hi):
            out.append('<path class="rig" d="M %s %s L %s %s"/>' % (
                f(a), f(y0), f(b_), f(y1)))
        for s in range(1, steps):
            t = s / float(steps)
            pts = [(a + (b_ - a) * t, y0 + (y1 - y0) * t) for a, b_ in zip(low, hi)]
            out.append('<path class="ratline" d="M %s"/>' % pl(pts))

    y0 = deckline(x0) - 4
    fan(6, y0, x0 - 34, x0 + 34, ys[1] - 4, xs[1] - 17, xs[1] + 17, 8)
    fan(4, ys[1] - 4, xs[1] - 15, xs[1] + 15, ys[3] - 3, xs[3] - 10, xs[3] + 10, 5)
    out.append('<path class="rig" d="M %s %s L %s %s"/>' % (
        f(xs[4]), f(ys[4]), f(x0 - 48), f(deckline(x0 - 48) - 3)))
    return ''.join(out)


# ═══════════════════════ носовая часть ═══════════════════════
BSP = (792.0, 383.0, 906.0, 346.0)

def bsp(t):
    x1, y1, x2, y2 = BSP
    return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)


def bowsprit():
    x1, y1, x2, y2 = BSP
    return ('<path class="mast" d="M %s %s L %s %s"/>'
            '<path class="rig" d="M %s %s L %s %s"/>' % (
                f(x1 - 30), f(y1 + 6), f(x2), f(y2),
                f(x1 - 4), f(y1 + 16), f(x2 - 6), f(y2 + 13)))


def jibs():
    x0, ytop, k = 644, 70, 0.90
    base, ys, xs, hw = geo(x0, ytop, k)
    out = []
    spec = ((0.92, 0.455, 744.0), (0.62, 0.360, 716.0), (0.32, 0.272, 688.0))
    for tack_t, head_t, clew in spec:
        ax, ay = bsp(tack_t)
        hy = base + (ytop - base) * head_t
        hx = mx(x0, hy)
        cy = deckline(clew) - 15
        out.append('<path class="stay" d="M %s %s L %s %s"/>' % (
            f(hx), f(hy), f(ax), f(ay)))
        d = ('M %s %s L %s %s '
             'C %s %s, %s %s, %s %s '
             'C %s %s, %s %s, %s %s Z' % (
                 f(hx), f(hy), f(ax), f(ay),
                 f(ax - (ax - clew) * .34), f(ay + (cy - ay) * .62),
                 f(clew + (ax - clew) * .36), f(cy + 7),
                 f(clew), f(cy),
                 f(clew + (hx - clew) * .26 + 26), f(cy - (cy - hy) * .34),
                 f(hx + 24), f(hy + (cy - hy) * .30),
                 f(hx), f(hy)))
        out.append('<path class="sail" d="%s"/>' % d)
        out.append('<path class="seam" d="M %s %s C %s %s, %s %s, %s %s"/>' % (
            f(hx + 5), f(hy + 10),
            f(hx + (clew - hx) * .32 + 16), f(hy + (cy - hy) * .46),
            f(clew + (ax - clew) * .24), f(cy - 9),
            f(clew + 7), f(cy - 3)))
    return ''.join(out)


# ═══════════════════════ косые паруса ═══════════════════════
def staysail(a, b):
    (na, xa, ya, ka) = a
    (nb, xb, yb_, kb) = b
    _, ysa, xsa, _ = geo(xa, ya, ka)
    _, ysb, xsb, _ = geo(xb, yb_, kb)
    hx, hy = xsa[3], ysa[3]
    tx, ty = xsb[1] - 6, ysb[1] + 26
    cx, cy = xb - 58, deckline(xb - 58) - 20
    d = ('M %s %s L %s %s C %s %s, %s %s, %s %s Z' % (
        f(hx), f(hy), f(tx), f(ty),
        f(tx - (tx - cx) * .3), f(ty + (cy - ty) * .5),
        f(cx + 24), f(cy - 4), f(cx), f(cy)))
    return ('<path class="stay" d="M %s %s L %s %s"/>'
            '<path class="sail dim" d="%s"/>' % (f(hx), f(hy), f(tx), f(ty), d))


def spanker():
    x0, ytop, k = 322, 92, 0.78
    base, ys, xs, hw = geo(x0, ytop, k)
    thy = base + (ytop - base) * 0.30
    thx = mx(x0, thy) - 5
    pky = base + (ytop - base) * 0.505
    pkx = thx - 86
    bmy = base - 9
    bmx = x0 - 110
    tkx, tky = x0 - 6, base - 8
    out = ['<path class="mast thin" d="M %s %s L %s %s"/>' % (
               f(thx + 5), f(thy + 2), f(pkx), f(pky)),
           '<path class="mast thin" d="M %s %s L %s %s"/>' % (
               f(tkx + 5), f(tky), f(bmx), f(bmy))]
    d = ('M %s %s L %s %s C %s %s, %s %s, %s %s L %s %s Z' % (
        f(thx), f(thy), f(pkx), f(pky),
        f(pkx - 10), f(pky + (bmy - pky) * .42),
        f(bmx - 8), f(bmy - (bmy - pky) * .24),
        f(bmx), f(bmy), f(tkx), f(tky)))
    out.append('<path class="sail" d="%s"/>' % d)
    out.append('<path class="seam" d="M %s %s L %s %s"/>' % (
        f(thx - 4), f(thy + 6), f(bmx + 16), f(bmy - 4)))
    return ''.join(out)


def ensign():
    """Красный кормовой флаг на флагштоке."""
    x, y = 224.0, deckline(224.0) - 6
    t = y - 40
    d = ('M %s %s C %s %s, %s %s, %s %s L %s %s '
         'C %s %s, %s %s, %s %s Z' % (
             f(x), f(t), f(x - 13), f(t + 5), f(x - 25), f(t - 2), f(x - 40), f(t + 3),
             f(x - 40), f(t + 16), f(x - 25), f(t + 11), f(x - 13), f(t + 18), f(x), f(t + 13)))
    return ('<path class="mast thin" d="M %s %s L %s %s"/>'
            '<path class="flag" d="%s"/>' % (f(x), f(y), f(x), f(t - 3), d))


def stays():
    g = {n: geo(x, y, k) for n, x, y, k in MASTS}
    out = []
    for a, b in (('miz', 'main'), ('main', 'fore')):
        _, ya, xa, _ = g[a]
        _, yb_, xb, _ = g[b]
        for i in (2, 4):
            out.append('<path class="stay" d="M %s %s L %s %s"/>' % (
                f(xa[i]), f(ya[i]), f(xb[i - 1] - 6), f(yb_[i - 1] + 22)))
    return ''.join(out)


def pennant():
    x0, ytop = 484, 30
    x, y = mx(x0, ytop - 4), ytop - 4
    d = ('M %s %s C %s %s, %s %s, %s %s L %s %s '
         'C %s %s, %s %s, %s %s Z' % (
             f(x), f(y), f(x + 22), f(y - 4), f(x + 42), f(y + 5), f(x + 66), f(y),
             f(x + 66), f(y + 10), f(x + 42), f(y + 15), f(x + 22), f(y + 6), f(x), f(y + 10)))
    return ('<path class="mast thin" d="M %s %s L %s %s"/>'
            '<path class="flag" d="%s"/>' % (f(x), f(y - 6), f(x), f(y + 26), d))


# ═══════════════════════ вода ═══════════════════════
STEP = 138.0

def wave(y, amp, phase=0):
    d, x, k = ['M -360 %s' % f(y)], -360.0, 0
    while x < 1370:
        s = 1 if (k + phase) % 2 == 0 else -1
        d.append('C %s %s, %s %s, %s %s' % (
            f(x + STEP * .3), f(y - amp * s), f(x + STEP * .7), f(y + amp * s),
            f(x + STEP), f(y)))
        x += STEP; k += 1
    return ' '.join(d)


def water():
    spec = [(WL + 21, 3.0, .40, 1), (WL + 42, 2.4, .25, 0), (WL + 66, 1.9, .14, 1)]
    out = ['<path class="wave w0" d="%s"/>' % wave(WL, 3.4, 0)]
    out += ['<path class="wave w%d" style="--o:%s" d="%s"/>' % (i + 1, o, wave(y, a, p))
            for i, (y, a, o, p) in enumerate(spec)]
    return ''.join(out)


# ═══════════════════════ сборка ═══════════════════════
DEFS = (
    '<linearGradient id="sg" x1="0" y1="0" x2=".85" y2=".4">'
    '<stop offset="0" stop-color="#FFFEFB"/><stop offset=".55" stop-color="#F8F4EC"/>'
    '<stop offset="1" stop-color="#E4DCCC"/></linearGradient>'
    '<linearGradient id="hg" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#18232F"/><stop offset=".5" stop-color="#0B1420"/>'
    '<stop offset="1" stop-color="#04080D"/></linearGradient>'
    '<radialGradient id="shd" cx=".5" cy=".5" r=".5">'
    '<stop offset="0" stop-color="#0B1420" stop-opacity=".2"/>'
    '<stop offset="1" stop-color="#0B1420" stop-opacity="0"/></radialGradient>')


def build():
    clip = wave(WL, 3.4, 0) + ' L 1370 0 L -360 0 Z'
    s = ['<svg id="svship" viewBox="168 12 790 534" fill="none" '
         'preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg" '
         'role="img" aria-label="Парусник Study Voyage">']
    s.append('<defs>%s<clipPath id="svAbove"><path d="%s"/></clipPath>'
             '<linearGradient id="svFadeG" x1="0" x2="1">'
             '<stop offset=".175" stop-color="#000"/><stop offset=".295" stop-color="#fff"/>'
             '<stop offset=".84" stop-color="#fff"/><stop offset=".945" stop-color="#000"/>'
             '</linearGradient>'
             '<mask id="svFade"><rect x="0" y="0" width="%d" height="%d" fill="url(#svFadeG)"/>'
             '</mask></defs>' % (DEFS, clip, W, H))

    s.append('<g id="sv-enter"><g id="sv-tilt">')
    s.append('<g id="sv-flip"><g id="sv-ship">')
    s.append('<ellipse class="shadow" cx="500" cy="480" rx="252" ry="15"/>')
    s.append('<g clip-path="url(#svAbove)">')

    s.append('<g id="sv-rig">%s%s%s</g>' % (
        bowsprit(), stays(), ''.join(shrouds(n, x, y, k) for n, x, y, k in MASTS)))
    s.append('<g id="sv-spars">%s</g>' % ''.join(spars(n, x, y, k) for n, x, y, k in MASTS))
    s.append('<g id="sv-sails">'
             '<g class="sg sg-stay">%s%s</g>'
             '<g class="sg sg-miz">%s%s</g>'
             '<g class="sg sg-main">%s</g>'
             '<g class="sg sg-fore">%s</g>'
             '<g class="sg sg-jib">%s</g></g>' % (
                 staysail(MASTS[1], MASTS[0]), staysail(MASTS[2], MASTS[1]),
                 sails('miz', 322, 92, .78), spanker(),
                 sails('main', 484, 30, 1.0),
                 sails('fore', 644, 70, .90), jibs()))
    s.append('<g id="sv-flag">%s%s</g>' % (pennant(), ensign()))
    s.append('<g id="sv-hull">'
             '<path class="hull" d="%s"/>%s%s%s'
             '<path class="stripe" d="%s"/>'
             '<path class="gold" d="%s"/>'
             '<path class="waleline" d="%s"/>'
             '%s</g>' % (HULL, deckgear(), counter(), cutwater(),
                         STRIPE, GOLD, WALE, bulwark()))

    s.append('</g></g></g></g></g>')
    s.append('<g id="sv-water" mask="url(#svFade)">%s</g>' % water())
    s.append('</svg>')
    return ''.join(s)


if __name__ == '__main__':
    print('ok', len(build()))
