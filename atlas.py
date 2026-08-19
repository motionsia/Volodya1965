# -*- coding: utf-8 -*-
"""Карта Северной Атлантики для первого экрана.

Гравюрная подложка «золотой эпохи парусника»: сетка широт и долгот,
румбовые линии, побережья. Три направления — Великобритания, Европа,
США — выделены плотнее остальной суши и кликабельны.

Геометрия берегов — Natural Earth 1:110 млн (public domain),
спроецирована по Меркатору и упрощена алгоритмом Дугласа — Пойкера.
"""

import json
import math
import os

LON0, LON1 = -124.0, 32.0
LAT0, LAT1 = 14.0, 66.0
W = 2000.0

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map.json')
with open(_DATA, encoding='utf-8') as fh:
    _M = json.load(fh)
H = float(_M['h'])

SX = W / (LON1 - LON0)
SR = W / math.radians(LON1 - LON0)


def _my(lat):
    return math.log(math.tan(math.radians(45.0 + lat / 2.0)))


_Y1 = _my(LAT1)


def prj(lon, lat):
    return ((lon - LON0) * SX, (_Y1 - _my(lat)) * SR)


# ─────────────────────── сетка и румбы ───────────────────────

def _graticule():
    out = []
    for lon in range(-120, 31, 10):
        x = prj(lon, 0)[0]
        out.append('M%.0f 0V%.0f' % (x, H))
    for lat in range(20, 66, 10):
        y = prj(0, lat)[1]
        out.append('M0 %.0fH%.0f' % (y, W))
    return ' '.join(out)


def _rhumbs():
    """Две розы с 16 румбами — как на портоланах."""
    out = []
    for lon, lat, r in ((-46.0, 41.0, 1600.0),):
        cx, cy = prj(lon, lat)
        for i in range(16):
            a = math.pi * i / 8.0
            out.append('M%.0f %.0fL%.0f %.0f' % (
                cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r * 0.62))
    return ' '.join(out)


# ─────────────────────── подписи ───────────────────────

# ключ: (подпись lon/lat, точка привязки на суше lon/lat, сторона выноски)
LABELS = {
    'uk': ((7.7, 56.7), (-2.5, 54.0), 'b'),    # Норвежское море, севернее Британии
    'eu': ((23.6, 48.0), (12.5, 46.5), 'l'),    # над материковой Европой
    'us': ((-97.0, 43.9), None, 'n'),           # внутри контура США, без выноски
}

# английская подпись длиннее — её приходится ставить западнее,
# иначе хвост уезжает на Великие озёра
LABELS_EN = {'us': ((-101.0, 43.9), None, 'n')}

NAMES = {
    'ru': {'uk': 'ВЕЛИКОБРИТАНИЯ', 'eu': 'ЕВРОПА', 'us': 'США'},
    'en': {'uk': 'UNITED KINGDOM', 'eu': 'EUROPE', 'us': 'UNITED STATES'},
}


def map_svg(L='ru'):
    land = ''.join('<path d="%s"/>' % d for d in _M['land'])

    regs = ''
    for k in ('us', 'eu', 'uk'):
        body = ''.join('<path d="%s"/>' % d for d in _M[k])
        regs += ('<g class="mrg" data-d="%s">%s</g>' % (k, body))

    lbl = ''
    lab = dict(LABELS)
    if L == 'en':
        lab.update(LABELS_EN)
    for k, (pos, tgt, side) in lab.items():
        lon, lat = pos
        x, y = prj(lon, lat)
        if side == 'n':                      # подпись стоит на самой территории
            lbl += ('<g class="mlb" data-d="%s"><text x="%.0f" y="%.0f">%s</text></g>'
                    % (k, x, y, NAMES[L][k]))
            continue
        tlon, tlat = tgt
        tx, ty = prj(tlon, tlat)
        half = 0.44 * 27.0 * len(NAMES[L][k]) + 10.0     # половина набора с трекингом
        if side == 'r':
            sx, sy = x + half + 16.0, y - 8.0
        elif side == 'l':
            sx, sy = x - half - 16.0, y - 8.0
        elif side == 'b':
            sx, sy = x, y + 20.0
        else:
            sx, sy = x, y - 40.0
        mx, my = (sx + tx) / 2.0, sy + (ty - sy) * 0.22
        lbl += ('<g class="mlb" data-d="%s"><text x="%.0f" y="%.0f">%s</text>'
                '<path d="M%.0f %.0f Q%.0f %.0f %.0f %.0f"/>'
                '<circle cx="%.0f" cy="%.0f" r="4"/></g>' % (
                    k, x, y, NAMES[L][k], sx, sy, mx, my, tx, ty, tx, ty))

    return (
        '<div class="seamap" aria-hidden="true">'
        '<svg viewBox="-60 -10 %.0f %.0f" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<g class="mrh"><path d="%s"/></g>'
        '<g class="mgr"><path d="%s"/></g>'
        '<g class="mln">%s</g>'
        '%s'
        '<g class="mlbs">%s</g>'
        '</svg></div>' % (W + 120, H + 20, _rhumbs(), _graticule(), land, regs, lbl))


CSS = r'''
/* ═══ карта Северной Атлантики за кораблём ═══ */
.seamap{position:absolute;left:50%;top:50%;translate:-54.8% -50%;
  width:min(1560px,108vw);z-index:0;pointer-events:none;
  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 5%,#000 95%,transparent 100%);
          mask-image:linear-gradient(90deg,transparent 0,#000 5%,#000 95%,transparent 100%)}
.seamap svg{display:block;width:100%;height:auto;color:var(--navy);
  -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 13%,#000 82%,transparent 100%);
          mask-image:linear-gradient(180deg,transparent 0,#000 13%,#000 82%,transparent 100%)}
.seamap .mrh path{stroke:var(--navy);stroke-width:1;opacity:.035}
.seamap .mgr path{stroke:var(--navy);stroke-width:1.1;opacity:.05}
.seamap .mln path{fill:var(--navy);fill-opacity:.04;
  stroke:var(--navy);stroke-width:1.2;stroke-opacity:.11;stroke-linejoin:round}

.hero-in{pointer-events:none}
.hero-in a,.hero-in button,.hero-in input,.hero-in label{pointer-events:auto}
.seamap .mrg{pointer-events:auto;cursor:pointer;outline:none}
.seamap .mrg{fill:var(--navy);opacity:.11;transition:opacity .45s ease}
.seamap .mrg path{stroke:none}
.seamap .mrg:hover,.seamap .mrg:focus-visible{opacity:.22}

.seamap .mlbs text{fill:var(--navy);font-family:Prata,Georgia,serif;font-size:26px;
  letter-spacing:.26em;text-anchor:middle;opacity:.42;transition:opacity .45s ease}
.seamap .mlbs path{stroke:var(--navy);stroke-width:1.1;fill:none;opacity:.20;
  transition:opacity .45s ease}
.seamap .mlbs circle{fill:var(--navy);opacity:.26;transition:opacity .45s ease}

/* активное или наведённое направление */
#hero[data-d="uk"] .mrg[data-d="uk"],
#hero[data-d="eu"] .mrg[data-d="eu"],
#hero[data-d="us"] .mrg[data-d="us"]{opacity:.30}
#hero[data-d="uk"] .mlb[data-d="uk"] text,
#hero[data-d="eu"] .mlb[data-d="eu"] text,
#hero[data-d="us"] .mlb[data-d="us"] text{opacity:.66}
#hero[data-d="uk"] .mlb[data-d="uk"] path,#hero[data-d="uk"] .mlb[data-d="uk"] circle,
#hero[data-d="eu"] .mlb[data-d="eu"] path,#hero[data-d="eu"] .mlb[data-d="eu"] circle,
#hero[data-d="us"] .mlb[data-d="us"] path,#hero[data-d="us"] .mlb[data-d="us"] circle{opacity:.5}

/* на узких десктопах полоса между границей и гребнями уже — поджимаем подпись */
@media(max-width:1380px){
  .seamap .mlb[data-d="us"]{transform:translateY(-34px)}
}
@media(max-width:1180px){
  .seamap{width:min(1320px,124vw)}
  .seamap .mlbs text{font-size:31px}
}
@media(max-width:760px){
  .seamap{width:250vw;
    -webkit-mask-image:radial-gradient(104% 74% at 50% 46%,#000 26%,rgba(0,0,0,.5) 60%,transparent 88%);
            mask-image:radial-gradient(104% 74% at 50% 46%,#000 26%,rgba(0,0,0,.5) 60%,transparent 88%)}
  .seamap .mlbs{display:none}
  .seamap .mrh{display:none}
  .seamap .mrg{opacity:.14}
  .seamap .mln path{fill-opacity:.05;stroke-opacity:.13}
}
'''
