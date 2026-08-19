#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Study Voyage — новый лёгкий герой-блок.
Один фирменный парусник, три направления. Без WebGL и без 3D."""

import seascape as SEASCAPE
import atlas as ATLAS


# ─────────────────────────── содержимое ───────────────────────────
# Тексты первого экрана и список направлений живут в content/pages.json.
import contentdb as CDB

_P = CDB.PAGES

DEST = {L: [(d['key'], d['label'], d['title'],
             [(x['name'], x['href']) for x in d['links']])
            for d in _P['hero_destinations'][L]] for L in ('ru', 'en')}

COPY = {L: {k: v[L] for k, v in _P['hero'].items()} for L in ('ru', 'en')}


def hero_markup(L, url):
    """url(path) -> абсолютная ссылка внутри сайта."""
    t = COPY[L]
    ds = DEST[L]

    tabs = ''.join(
        '<button class="dst" type="button" data-d="%s" aria-controls="dpanel" '
        'aria-selected="false"><span>%s</span></button>' % (k, label)
        for k, label, _title, _links in ds)

    panels = ''.join(
        '<div class="dp" data-d="%s" hidden><span class="dp-t">%s</span>'
        '<nav>%s</nav></div>' % (
            k, title,
            ''.join('<a href="%s">%s<i></i></a>' % (url(href), name)
                    for name, href in links))
        for k, _label, title, links in ds)

    return '''
<section id="hero">
  %(map)s
  %(art)s
  <div class="wrap hero-in">
    <p class="eyebrow rv">%(eyebrow)s</p>
    <h1 class="display"><span class="ln"><span>%(h1a)s</span></span>&#32;<span class="ln"><span>%(h1b)s</span></span></h1>
    <p class="hero-sub rv">%(sub)s</p>

    <div class="stage-ship">
      <div class="seaplane" aria-hidden="true"></div>
      <div class="searef" aria-hidden="true"></div>
      %(wback)s
      %(surfback)s
      <div class="ship-enter"><div class="ship-tilt">
        <img class="shipimg" src="%(shipsrc)s" width="900" height="567"
             alt="Парусник Study Voyage" decoding="async" fetchpriority="high">
      </div></div>
      %(wfront)s
      %(surffront)s
      %(wake)s
    </div>

    <p class="choose rv"><span>%(choose)s</span></p>
    <div class="dsts" role="tablist" aria-label="%(choose)s">%(tabs)s</div>

    <div class="dpanel" id="dpanel" aria-live="polite">
      <p class="dhint">%(hint)s</p>
      %(panels)s
    </div>

    <p class="hero-cta rv">
      <a class="btn primary" href="%(a1)s">%(cta1)s<em>&#8594;</em></a>
      <a class="btn quiet" href="%(a2)s">%(cta2)s<em>&#8594;</em></a>
    </p>
  </div>
  <div class="scroll-cue" aria-hidden="true"><span></span></div>
</section>''' % dict(t, wback=SEASCAPE.waves_back_svg(), wfront=SEASCAPE.waves_front_svg(),
                     surfback=SEASCAPE.surf_svg('back', SEASCAPE.SURF_BACK),
                     surffront=SEASCAPE.surf_svg('front', SEASCAPE.SURF_FRONT),
                     wake=SEASCAPE.wake_svg(), art=SEASCAPE.artifacts(), map=ATLAS.map_svg(L), shipsrc='/assets/img/ship.avif', tabs=tabs, panels=panels,
                     a1=url('assessment/'), a2=url('services/'))


# ─────────────────────────── стили ───────────────────────────
CSS = SEASCAPE.CSS + ATLAS.CSS + r'''
/* ═══ герой: светлая издательская сцена ═══ */
#hero{position:relative;min-height:100svh;display:flex;align-items:center;
  background:
    radial-gradient(120% 80% at 50% 6%,#FFFDF8 0%,rgba(255,253,248,0) 62%),
    linear-gradient(180deg,#F7F4EE 0%,#F2EEE6 100%);
  color:var(--ink);padding:96px 0 44px;overflow:hidden}
#hero:before{content:"";position:absolute;inset:auto 0 0 0;height:38%;
  background:linear-gradient(180deg,rgba(11,20,32,0) 0%,rgba(11,20,32,.045) 100%);
  pointer-events:none}
.hero-in{position:relative;z-index:2;text-align:center;
  display:flex;flex-direction:column;align-items:center;gap:0}

.eyebrow{font-family:var(--sans);font-size:11px;letter-spacing:.32em;text-transform:uppercase;
  color:var(--ink-40);font-weight:500}

h1.display{font-family:var(--serif);font-weight:500;color:var(--ink);
  font-size:clamp(32px,min(6vw,8.2svh),76px);line-height:1.0;letter-spacing:-.018em;
  margin:15px 0 0}
h1.display .ln{display:block;overflow:hidden}
h1.display .ln>span{display:block;transform:translateY(102%);
  animation:lnup .95s var(--ease) forwards}
h1.display .ln:nth-child(2)>span{animation-delay:.10s}
@keyframes lnup{to{transform:none}}

.hero-sub{margin-top:15px;max-width:47ch;font-size:clamp(14.5px,1.3vw,18px);
  line-height:1.55;color:var(--ink-60)}

/* сцена с парусником */
.stage{margin:clamp(4px,1.6vw,18px) auto 0;position:relative;width:100%;
  display:flex;justify-content:center}
#svship{width:min(760px,90vw);height:auto;max-height:min(31svh,330px);
  display:block;overflow:visible}

.hull{fill:var(--ink)}
.sheer{stroke:var(--gold);stroke-width:1.5;fill:none;opacity:.9}
.wale{stroke:#F7F4EE;stroke-width:1.1;fill:none;opacity:.20}
.rail{stroke:var(--ink);stroke-width:1;fill:none;opacity:.5}
.mast{stroke:var(--ink);stroke-width:2.6;stroke-linecap:round}
.yard{stroke:var(--ink);stroke-width:2;stroke-linecap:round}
.top{stroke:var(--ink);stroke-width:2.6;stroke-linecap:round}
.rig{stroke:var(--ink);stroke-width:.75;opacity:.34}
.sail{fill:#FFFDF7;stroke:var(--ink);stroke-width:1.25;stroke-linejoin:round}
.fold{stroke:var(--ink);stroke-width:.7;opacity:.18;fill:none}
.flag{fill:var(--red)}
.wave{stroke:var(--ink);fill:none;stroke-width:1.5;opacity:var(--o,.8);stroke-linecap:round}

/* движение — только transform/opacity */
#sv-ship{transform-box:view-box;transform-origin:470px 442px;
  animation:rock 11s var(--ease) infinite;
  transition:transform 1.05s cubic-bezier(.22,.61,.36,1)}
@keyframes rock{
  0%,100%{transform:rotate(-.42deg) translateY(0)}
  50%    {transform:rotate(.42deg)  translateY(-4px)}}
.sg{transform-box:fill-box;transform-origin:50% 100%;
  animation:breathe 7.5s ease-in-out infinite}
.sg-main{animation-duration:8.4s}
.sg-fore{animation-duration:6.9s;animation-delay:-1.2s}
.sg-jib {animation-duration:9.1s;animation-delay:-2.4s}
@keyframes breathe{0%,100%{transform:scaleX(1)}50%{transform:scaleX(1.014)}}
#sv-flag{transform-box:fill-box;transform-origin:0% 50%;
  animation:flutter 3.4s ease-in-out infinite}
@keyframes flutter{
  0%,100%{transform:skewY(0deg) scaleX(1)}
  32%    {transform:skewY(-2.4deg) scaleX(.985)}
  66%    {transform:skewY(2deg) scaleX(1.012)}}
.wave{animation:drift var(--sp,17s) linear infinite}
.wave.w0{animation-duration:22s}
.wave.w1{animation-duration:17s}
.wave.w2{animation-duration:13s}
.wave.w3{animation-duration:10s}
@keyframes drift{to{transform:translateX(-248px)}}

/* реакция на выбор направления */
#hero[data-d="uk"] #sv-ship{transform:rotate(-1.15deg) translate(-22px,-2px)}
#hero[data-d="eu"] #sv-ship{transform:rotate(0deg) translate(0,-6px) scale(1.012)}
#hero[data-d="us"] #sv-ship{transform:rotate(1.15deg) translate(24px,-2px)}
#hero[data-d] #sv-ship{animation-play-state:paused}
#hero[data-d] .wave.w1{animation-duration:11s}
#hero[data-d] .wave.w2{animation-duration:8.5s}
#hero[data-d] .wave.w3{animation-duration:6.5s}

/* выбор направления */
.choose{margin-top:clamp(10px,1.9vw,24px);font-family:var(--sans);font-size:11px;
  letter-spacing:.3em;text-transform:uppercase;color:var(--ink-40);font-weight:500;
  display:flex;align-items:center;gap:14px}
.choose:before,.choose:after{content:"";width:clamp(18px,4vw,54px);height:1px;
  background:var(--ink-15)}

.dsts{display:flex;flex-wrap:wrap;justify-content:center;gap:clamp(6px,3vw,44px);
  margin-top:16px}
.dst{background:none;border:0;padding:8px 2px 12px;cursor:pointer;position:relative;
  font-family:var(--sans);font-size:clamp(12px,1.25vw,15px);font-weight:500;
  letter-spacing:.15em;text-transform:uppercase;color:var(--ink-60);
  transition:color .35s var(--ease)}
.dst span{display:block;transition:transform .4s var(--ease)}
.dst:after{content:"";position:absolute;left:0;right:0;bottom:2px;height:1px;
  background:var(--red);transform:scaleX(0);transform-origin:50%;
  transition:transform .45s var(--ease)}
.dst:hover{color:var(--ink)}
.dst:hover span{transform:translateY(-2px)}
.dst:hover:after{transform:scaleX(.42)}
.dst[aria-selected="true"]{color:var(--ink)}
.dst[aria-selected="true"]:after{transform:scaleX(1)}
.dst:focus-visible{outline:1px solid var(--red);outline-offset:6px}

/* раскрытое меню */
.dpanel{position:relative;width:100%;min-height:66px;margin-top:14px}
.dhint{font-size:12.5px;letter-spacing:.06em;color:var(--ink-35);
  transition:opacity .4s var(--ease)}
#hero[data-d] .dhint{opacity:0}
.dp{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;gap:10px}
.dp[hidden]{display:none}
.dp-t{font-family:var(--serif);font-size:clamp(19px,2vw,26px);font-weight:500;
  color:var(--ink);opacity:0;transform:translateY(8px);
  animation:up .5s var(--ease) .04s forwards}
.dp nav{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 26px}
.dp nav a{position:relative;font-size:14.5px;color:var(--ink-60);padding:3px 0;
  opacity:0;transform:translateY(8px);animation:up .5s var(--ease) forwards;
  transition:color .3s}
.dp nav a:nth-child(1){animation-delay:.09s}
.dp nav a:nth-child(2){animation-delay:.14s}
.dp nav a:nth-child(3){animation-delay:.19s}
.dp nav a:nth-child(4){animation-delay:.24s}
.dp nav a i{position:absolute;left:0;right:100%;bottom:0;height:1px;background:var(--red);
  transition:right .38s var(--ease)}
.dp nav a:hover{color:var(--ink)}
.dp nav a:hover i{right:0}
@keyframes up{to{opacity:1;transform:none}}

.hero-cta{margin-top:clamp(12px,2.2vw,28px);display:flex;flex-wrap:wrap;
  justify-content:center;gap:12px}

/* подсказка прокрутки */
.scroll-cue{position:absolute;left:50%;bottom:16px;translate:-50% 0;width:1px;height:46px;
  background:var(--ink-15);overflow:hidden}
.scroll-cue span{position:absolute;inset:0;background:var(--red);
  animation:cue 2.6s var(--ease) infinite}
@keyframes cue{0%{transform:translateY(-100%)}55%,100%{transform:translateY(100%)}}

@media (max-width:760px){
  #hero{padding:104px 0 56px;min-height:auto}
  .stage{margin-inline:calc(var(--pad)*-1)}
  #svship{width:100%;max-height:none}
  .dsts{flex-direction:column;gap:0;width:100%;max-width:340px;margin-inline:auto}
  .dst{border-bottom:1px solid var(--ink-12);padding:15px 4px;width:100%}
  .dst:after{bottom:-1px}
  .dpanel{min-height:98px}
  .scroll-cue{display:none}
  .hero-cta .btn{width:100%;justify-content:center}
}

@media (prefers-reduced-motion:reduce){
  #sv-ship,.sg,#sv-flag,.wave,.scroll-cue span{animation:none!important}
  h1.display .ln>span{transform:none;animation:none}
  .dp-t,.dp nav a{opacity:1;transform:none;animation:none}
  #hero[data-d] #sv-ship{transform:none}
  .rv{opacity:1!important;transform:none!important}
}
'''

# ─────────────────────────── скрипт ───────────────────────────
JS = r'''
/* герой: выбор направления. Ни одного цикла анимации — только классы. */
(function(){
  var hero=document.getElementById('hero'); if(!hero) return;
  var tabs=[].slice.call(hero.querySelectorAll('.dst'));
  var pans=[].slice.call(hero.querySelectorAll('.dp'));
  var cur=null;

  function pick(k){
    if(k===cur) return;
    cur=k; hero.setAttribute('data-d',k);
    tabs.forEach(function(b){b.setAttribute('aria-selected', b.dataset.d===k?'true':'false')});
    pans.forEach(function(p){
      if(p.dataset.d===k){ p.hidden=false; reflow(p); }
      else p.hidden=true;
    });
  }
  function reflow(p){                    /* перезапуск появления пунктов */
    var n=p.cloneNode(true); p.parentNode.replaceChild(n,p);
    pans[pans.indexOf(p)]=n;
  }
  tabs.forEach(function(b){
    b.addEventListener('click',function(){pick(b.dataset.d)});
    b.addEventListener('keydown',function(e){
      var i=tabs.indexOf(b), n=null;
      if(e.key==='ArrowRight'||e.key==='ArrowDown') n=tabs[(i+1)%tabs.length];
      if(e.key==='ArrowLeft' ||e.key==='ArrowUp')   n=tabs[(i-1+tabs.length)%tabs.length];
      if(n){e.preventDefault(); n.focus(); pick(n.dataset.d);}
    });
  });
  /* на десктопе — мягкая реакция корабля при наведении, без раскрытия меню */
  if(matchMedia('(hover:hover) and (pointer:fine)').matches){
    tabs.forEach(function(b){
      b.addEventListener('mouseenter',function(){
        if(!cur) hero.setAttribute('data-d',b.dataset.d);
      });
      b.addEventListener('mouseleave',function(){
        if(!cur) hero.removeAttribute('data-d');
      });
    });
  }
})();
'''
