#!/usr/bin/env python3
"""YEMEN LEGACY static platform generator. Data-driven: edit data/content.json, rerun."""
import json, html, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
D = json.loads((ROOT/'data/content.json').read_text())
OUTLINE=json.loads((ROOT/'data/yemen-outline.json').read_text())
HALLS = D['halls']; PERSONS=D['persons']; EVENTS=D['events']; PLACES=D['places']; DOCS=D['documents']; SOURCES=D['sources']
def esc(x): return html.escape(str(x or ''))
def src_links(ids):
    out=[]
    for i in ids or []:
        s=next((x for x in SOURCES if x['id']==i),None)
        if s: out.append(f'<li><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["publisher"])} — {esc(s["title"])}</a> <span class="muted">({esc(s["type"])})</span></li>')
    return '<ul class="sources">'+''.join(out)+'</ul>' if out else '<p class="muted">المصادر قيد الجمع والتحقق.</p>'
def rel_links(kind, ids, prefix):
    coll={'persons':PERSONS,'events':EVENTS,'places':PLACES,'documents':DOCS}[kind]
    out=[]
    for i in ids or []:
        r=next((x for x in coll if x['id']==i),None)
        if r: out.append(f'<a class="chip" href="{prefix}{kind}/{r["id"]}.html">{esc(r["name"])}</a>')
    return ' '.join(out) or '<span class="muted">لا روابط مسجلة بعد</span>'
CSS = """
@font-face{font-family:Amiri;src:url(assets/Amiri-Bold.ttf);font-weight:700;font-display:swap}
@font-face{font-family:PlexAr;src:url(assets/IBMPlexSansArabic-Regular.ttf);font-display:swap}
@font-face{font-family:PlexAr;src:url(assets/IBMPlexSansArabic-Bold.ttf);font-weight:700;font-display:swap}
@font-face{font-family:Cinzel;src:url(assets/Cinzel.ttf);font-display:swap}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#0b0908;color:#eadfc8;font-family:PlexAr,system-ui,sans-serif;line-height:1.9}
a{color:#f0cf8a}button,input,select,textarea{font:inherit}button{cursor:pointer}
:focus-visible{outline:3px solid #f0cf8a;outline-offset:2px}
nav{position:sticky;top:0;z-index:50;display:flex;gap:14px;align-items:center;justify-content:space-between;padding:12px 5vw;background:#0b0908ee;backdrop-filter:blur(8px);border-bottom:1px solid #8a623955}
.brand{font-family:Amiri,serif;font-size:24px;color:#f3e7cf;text-decoration:none}.brand span{font-family:Cinzel,serif;font-size:12px;letter-spacing:.3em;color:#c9a45c}
nav .links{display:flex;gap:6px;flex-wrap:wrap}nav .links a{color:#eadfc8;text-decoration:none;padding:5px 11px;border:1px solid #8a623955;border-radius:999px;font-size:14px}
main{max-width:1180px;margin:auto;padding:44px 5vw 80px}
h1,h2,h3{font-family:Amiri,serif;line-height:1.3;color:#f3e7cf}h1{font-size:clamp(38px,6vw,68px);margin:.2em 0}h2{font-size:clamp(28px,4vw,44px)}
.kicker{color:#c9a45c;font-weight:700}.muted{color:#b9a67f}.lead{font-size:19px;color:#d8c9a8;max-width:820px}
.hero{min-height:88svh;display:flex;flex-direction:column;justify-content:center;text-align:center;align-items:center;background:radial-gradient(60% 50% at 50% 40%,#2a1c0f,#0b0908 70%);padding:60px 5vw}
.hero h1{font-size:clamp(56px,11vw,124px);margin:0}.latin{font-family:Cinzel,serif;letter-spacing:.42em;color:#c9a45c;direction:ltr}
#yemenPath{fill:#c9a45c14;stroke:#e6c47c;stroke-width:2.5;filter:drop-shadow(0 0 10px #c9a45c99)}
.btn{display:inline-block;background:linear-gradient(180deg,#3a2812,#211609);color:#f3e7cf;border:1px solid #8a6239;border-radius:999px;padding:10px 22px;text-decoration:none}
.btn.primary{background:linear-gradient(180deg,#8a6239,#5d3d1e)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin:26px 0}
.card{border:1px solid #8a623966;background:linear-gradient(160deg,#1c130a,#100b06);padding:22px;text-decoration:none;color:#eadfc8;display:block;transition:transform .35s,border-color .35s}
.card:hover{transform:translateY(-4px);border-color:#c9a45c}.card h3{margin:.2em 0}.card .era{color:#c9a45c;font-size:14px}
.tag{display:inline-block;border:1px solid #c9a45c88;color:#f0d9a0;border-radius:999px;padding:2px 12px;font-size:13px}
.chip{display:inline-block;border:1px solid #8a6239;border-radius:999px;padding:3px 13px;margin:3px;text-decoration:none}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:24px 0}
.fact{border-top:2px solid #8a6239;background:#ffffff08;padding:16px}.fact b{color:#c9a45c;display:block}
.medallion{width:190px;aspect-ratio:1;border-radius:50%;border:2px solid #c9a45c;display:grid;place-items:center;font-family:Amiri,serif;font-size:84px;color:#f0d9a0;background:radial-gradient(circle,#6e142355,#0006);margin:20px auto}
.portrait{border:1px solid #8a6239;padding:26px;text-align:center;background:linear-gradient(160deg,#241708,#100b06);max-width:420px}
.timeline{border-inline-start:2px solid #8a6239;margin:30px 10px;padding-inline-start:26px}
.timeline article{position:relative;margin-bottom:30px}.timeline article:before{content:"";width:13px;height:13px;border-radius:50%;background:#c9a45c;position:absolute;inset-inline-start:-34px;top:10px}
.timeline time{color:#c9a45c;font-weight:700}
input[type=search],input,select,textarea{background:#17100a;color:#eadfc8;border:1px solid #8a6239;border-radius:10px;padding:10px 14px;width:100%}
label{display:block;margin:14px 0 4px;color:#f0d9a0}
table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #8a623955;padding:10px;text-align:right}
.musnad{letter-spacing:.35em;color:#8a6239;font-size:20px;text-align:center}
.sanaani{height:26px;background:repeating-linear-gradient(90deg,#8a6239 0 3px,transparent 3px 26px),repeating-linear-gradient(0deg,#c9a45c55 0 2px,transparent 2px 13px);opacity:.55}
.verse{font-family:Amiri,serif;font-size:clamp(22px,3.4vw,34px);line-height:2;color:#f0d9a0;text-align:center}
.sea{fill:#7fb3c8;font-size:17px;font-family:PlexAr}.city{fill:#eadfc8;font-size:15px;font-family:PlexAr}
footer{padding:40px 5vw;border-top:1px solid #8a623944;color:#b9a67f}
.bookstage{perspective:1800px;max-width:920px;margin:30px auto}.book{position:relative;display:grid;grid-template-columns:1fr 1fr;filter:drop-shadow(0 45px 55px #000)}
.page{min-height:460px;background:linear-gradient(100deg,#e2d0a6,#f2e7c9 45%,#d8c295);color:#17110b;padding:40px 36px;position:relative}
.page h3{color:#17110b;font-size:34px}.pnum{position:absolute;bottom:18px;color:#7a5a2e;font-weight:700}
.leaf{position:absolute;top:0;bottom:0;right:0;width:50%;transform-origin:left center;transform-style:preserve-3d;z-index:5;pointer-events:none}
.leaf .face{position:absolute;inset:0;backface-visibility:hidden}.leaf .back{transform:rotateY(180deg)}
.terrain-wrap{position:relative;height:60svh;min-height:420px;border:1px solid #8a623955;background:radial-gradient(60% 80% at 50% 100%,#3a2110,#080706 70%)}
#terrain{position:absolute;inset:0;width:100%;height:100%}
@media(max-width:760px){nav .links a:nth-child(n+5){display:none}.book{grid-template-columns:1fr}.page.left{display:none}.leaf{width:100%;transform-origin:right center}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none!important;transition:none!important}}
"""
def page(title, body, prefix='', extra=''):
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | ذاكرة اليمن</title>
<meta name="description" content="YEMEN LEGACY — متحف وطني رقمي لتاريخ اليمن وشخصياته وأحداثه ووثائقه، بمصادر قابلة للمراجعة.">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>ذ</text></svg>">
<style>{CSS.replace('assets/', prefix+'assets/')}</style></head><body>
<nav><a class="brand" href="{prefix}index.html">ذاكرة اليمن <span>YEMEN LEGACY</span></a>
<div class="links"><a href="{prefix}halls/index.html">القاعات</a><a href="{prefix}persons/index.html">الشخصيات</a>
<a href="{prefix}events/index.html">الأحداث</a><a href="{prefix}places/index.html">الأماكن</a>
<a href="{prefix}timeline.html">الخط الزمني</a><a href="{prefix}map.html">الخريطة</a>
<a href="{prefix}search.html">البحث</a><a href="{prefix}book.html">الكتاب الحي</a><a href="{prefix}terrain.html">التضاريس</a><a href="{prefix}relations.html">العلاقات</a><a href="{prefix}sources.html">المصادر</a><a href="{prefix}admin.html">الإدارة</a></div></nav>
{body}
<footer>YEMEN LEGACY — ذاكرة اليمن. كل شخصية بملف موثق، وكل صورة بمصدر وحقوق، وكل حدث بخط زمني ومراجع. إعادة البناء الفنية موسومة دائماً ولا تُنسب إلى الأرشيف.</footer>
{extra}</body></html>"""
def write(rel, content):
    p=SITE/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content)
def cards(items, kind, prefix=''):
    return '<div class="grid">'+''.join(
      f'<a class="card" href="{prefix}{kind}/{i["id"]}.html"><span class="era">{esc(i.get("era") or i.get("date") or "")}</span><h3>{esc(i["name"])}</h3><p>{esc(i.get("summary","")[:150])}</p><span class="tag">{esc(i.get("confidence","قيد التحقق"))}</span></a>'
      for i in items)+'</div>'
# index
hall_cards=''.join(f'<a class="card" href="halls/{h["id"]}.html"><span class="era">قاعة {n+1}</span><h3>{esc(h["name"])}</h3><p>{esc(h["desc"])}</p></a>' for n,h in enumerate(HALLS))
C=OUTLINE['cities']
city_svg=''.join(f'<g><circle cx="{C[k][0]}" cy="{C[k][1]}" r="5" fill="#f0d9a0"/><text class="city" x="{C[k][0]+8}" y="{C[k][1]-8}">{n}</text></g>' for k,n in [('sanaa','صنعاء'),('aden','عدن'),('marib','مأرب'),('shibam','شبام'),('mukalla','المكلا'),('hudaydah','الحديدة'),('taiz','تعز')])
hero=f"""<header class="hero"><div class="musnad" aria-hidden="true">𐩽 𐩾 𐩿 𐪀 𐪁 𐪂 𐪃 𐪄</div>
<svg viewBox="0 0 640 430" width="min(760px,96vw)" role="img" aria-label="خريطة اليمن الحقيقية من بيانات Natural Earth">
<defs><linearGradient id="land" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#6e142355"/><stop offset=".45" stop-color="#c9a45c33"/><stop offset="1" stop-color="#8a623955"/></linearGradient></defs>
<text class="sea" x="8" y="180" transform="rotate(-72 20 180)">البحر الأحمر</text>
<text class="sea" x="210" y="415">خليج عدن</text><text class="sea" x="470" y="330">بحر العرب</text>
<path id="yemenPath" d="{OUTLINE['svg_path']}" fill="url(#land)"/>
<ellipse cx="{C['socotra'][0]}" cy="{C['socotra'][1]}" rx="26" ry="9" fill="#c9a45c33" stroke="#e6c47c"/>
<text class="city" x="{C['socotra'][0]-24}" y="{C['socotra'][1]+28}">سقطرى</text>{city_svg}</svg>
<p class="latin">YEMEN LEGACY</p><h1>ذاكرةُ اليمن</h1>
<p class="verse">هنا لا تنام الحكاية، فهذه أرضٌ إذا مرّ الزمانُ عليها، أنبتت من الذاكرة تاريخاً.</p>
<p class="lead">متحف وطني رقمي: شخصيات وأحداث ومدن ووثائق وخرائط، كل سجل بمصدره ودرجة تحققه، وكل قاعة تقود إلى قصة أخرى.</p>
<p><a class="btn primary" href="#halls">ادخل المتحف</a> <a class="btn" href="book.html">الكتاب الحي</a> <a class="btn" href="diwan.html">ديوان الذاكرة</a> <a class="btn" href="search.html">ابحث في الذاكرة</a></p>
<p class="tag">حدود حقيقية: Natural Earth 1:110m، ملكية عامة، تعميم خرائطي لا مساحي</p><div class="sanaani" aria-hidden="true"></div></header>
<main id="halls"><p class="kicker">القاعة الكبرى</p><h2>قاعات المتحف</h2><div class="grid">{hall_cards}</div>
<h2>شخصيات تأسيسية موثقة</h2>{cards(PERSONS,'persons')}
<h2>محطات تاريخية</h2>{cards(EVENTS,'events')}
<h2>أماكن الذاكرة</h2>{cards(PLACES,'places')}</main>
<script src="assets/gsap.min.js"></script><script>
const p=document.getElementById('yemenPath');
if(p&&!matchMedia('(prefers-reduced-motion: reduce)').matches){{const L=p.getTotalLength();
p.style.strokeDasharray=L;p.style.strokeDashoffset=L;
gsap.to(p,{{strokeDashoffset:0,duration:2.6,ease:'power2.inOut'}});
gsap.from('.hero h1,.hero .verse,.hero .lead,.hero .btn',{{y:30,opacity:0,stagger:.15,duration:.9,delay:.5}});}}
</script>"""
write('index.html', page('القاعة الكبرى', hero))
# halls
write('halls/index.html', page('قاعات المتحف', f'<main><p class="kicker">الهيكل المعماري</p><h1>قاعات المتحف</h1><div class="grid">' +
 ''.join(f'<a class="card" href="{h["id"]}.html"><span class="era">قاعة {n+1}</span><h3>{esc(h["name"])}</h3><p>{esc(h["desc"])}</p></a>' for n,h in enumerate(HALLS))+'</div></main>', '../'))
for h in HALLS:
    linked_p=[x for x in PERSONS if h['id'] in (x.get('halls') or [])]
    linked_e=[x for x in EVENTS if h['id'] in (x.get('halls') or [])]
    linked_pl=[x for x in PLACES if h['id'] in (x.get('halls') or [])]
    body=f"""<main><p class="kicker">قاعة متحفية</p><h1>{esc(h['name'])}</h1><p class="lead">{esc(h['desc'])}</p>
    <p><span class="tag">حالة التغطية: {esc(h.get('coverage','قيد البناء والبحث'))}</span></p>"""
    if linked_p: body+=f"<h2>شخصيات القاعة</h2>{cards(linked_p,'persons','../')}"
    if linked_e: body+=f"<h2>أحداث القاعة</h2>{cards(linked_e,'events','../')}"
    if linked_pl: body+=f"<h2>أماكن القاعة</h2>{cards(linked_pl,'places','../')}"
    if not (linked_p or linked_e or linked_pl):
        body+='<p class="lead">هذه القاعة مؤسسة في هيكل المتحف، ومحتواها يُجمع ويُتحقق منه قبل النشر. لا نملؤها بمعلومات غير موثقة لمجرد زيادة العدد.</p>'
    body+='<p><a class="btn" href="index.html">كل القاعات</a></p></main>'
    write(f'halls/{h["id"]}.html', page(h['name'], body, '../'))
# entity pages
def entity(kind, item, coll_name):
    facts=''.join(f'<div class="fact"><b>{esc(k)}</b>{esc(v)}</div>' for k,v in (item.get('facts') or {}).items())
    disputed=''.join(f'<li>{esc(x)}</li>' for x in item.get('disputed') or [])
    body=f"""<main><p class="kicker">{esc(coll_name)} · {esc(item.get('era') or item.get('date') or '')}</p>
    <h1>{esc(item['name'])}</h1>"""
    if kind=='persons':
        body+=f"""<div class="portrait"><div class="medallion" aria-hidden="true">{esc(item['name'][0])}</div>
        <p><span class="tag">تصميم رمزي — إعادة بناء فنية</span></p><p class="muted">{esc(item.get('photo_note','لا صورة منشورة قبل حسم المصدر والحقوق.'))}</p></div>"""
    body+=f"""<p class="lead">{esc(item.get('summary',''))}</p>
    <div class="facts">{facts}<div class="fact"><b>درجة التحقق</b>{esc(item.get('confidence','قيد التحقق'))}</div>
    <div class="fact"><b>آخر مراجعة</b>{esc(item.get('reviewed','2026-12-23'))}</div></div>"""
    if item.get('body'): body+=''.join(f'<p>{esc(p)}</p>' for p in item['body'])
    if disputed: body+=f'<h2>مواضع الاختلاف</h2><ul>{disputed}</ul>'
    body+=f"""<h2>روابط الذاكرة</h2>
    <p><b>الشخصيات:</b> {rel_links('persons',item.get('persons'),'../')}</p>
    <p><b>الأحداث:</b> {rel_links('events',item.get('events'),'../')}</p>
    <p><b>الأماكن:</b> {rel_links('places',item.get('places'),'../')}</p>
    <p><b>الوثائق:</b> {rel_links('documents',item.get('documents'),'../')}</p>
    <h2>المصادر والمراجع</h2>{src_links(item.get('sources'))}</main>"""
    write(f'{kind}/{item["id"]}.html', page(item['name'], body, '../'))
for kind, coll, name in [('persons',PERSONS,'الشخصيات'),('events',EVENTS,'الأحداث'),('places',PLACES,'الأماكن'),('documents',DOCS,'الوثائق')]:
    write(f'{kind}/index.html', page(name, f'<main><p class="kicker">قاعة {name}</p><h1>{name}</h1>{cards(coll,kind,"../")}</main>', '../'))
    for it in coll: entity(kind, it, name)
# timeline
tl=sorted(EVENTS, key=lambda e:e.get('sort',0))
write('timeline.html', page('الخط الزمني', '<main><p class="kicker">الرحلة التاريخية</p><h1>الخط الزمني التفاعلي</h1><div class="timeline">'+
 ''.join(f'<article><time>{esc(e.get("date"))}</time><h3><a href="events/{e["id"]}.html">{esc(e["name"])}</a></h3><p>{esc(e.get("summary",""))}</p></article>' for e in tl)+'</div></main>'))
# map
markers=''.join(f'<g><circle cx="{p.get("x",320)}" cy="{p.get("y",210)}" r="8" fill="#e6c47c"/><text x="{p.get("x",320)-20}" y="{p.get("y",210)-16}" fill="#eadfc8" font-size="16">{esc(p["name"])}</text></g>' for p in PLACES)
write('map.html', page('الخريطة التفاعلية', f"""<main><p class="kicker">قاعة الخرائط</p><h1>خريطة أماكن الذاكرة</h1>
<p class="lead">حدود حقيقية من Natural Earth بمقياس 1:110m (ملكية عامة)، تعميم خرائطي مناسب للويب لا للمساحة أو الحدود القانونية. مواضع الأماكن تقريبية داخل الخريطة.</p>
<svg viewBox="0 0 640 420" style="width:100%;max-width:860px" role="img" aria-label="خريطة رمزية لليمن وأماكن الذاكرة">
<path d="{OUTLINE['svg_path']}" fill="#c9a45c14" stroke="#c9a45c" stroke-width="2"/>{markers}</svg>
{cards(PLACES,'places')}</main>"""))
# relations
nodes=PERSONS+EVENTS+PLACES
import math
pos={n['id']:(320+250*math.cos(2*math.pi*i/max(len(nodes),1)),230+180*math.sin(2*math.pi*i/max(len(nodes),1))) for i,n in enumerate(nodes)}
edges=''
for n in nodes:
    for k in ('persons','events','places'):
        for t in n.get(k) or []:
            if t in pos and n['id'] in pos:
                x1,y1=pos[n['id']];x2,y2=pos[t]
                edges+=f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#8a6239" stroke-opacity=".55"/>'
circles=''.join(f'<g><circle cx="{pos[n["id"]][0]:.0f}" cy="{pos[n["id"]][1]:.0f}" r="9" fill="#e6c47c"/><text x="{pos[n["id"]][0]-30:.0f}" y="{pos[n["id"]][1]-16:.0f}" fill="#eadfc8" font-size="13">{esc(n["name"][:22])}</text></g>' for n in nodes)
write('relations.html', page('شبكة العلاقات', f"""<main><p class="kicker">قاعة العلاقات</p><h1>شبكة العلاقات التاريخية</h1>
<p class="lead">كل خط علاقة مسجلة في بيانات المتحف بين شخصية وحدث ومكان.</p>
<svg viewBox="0 0 640 460" style="width:100%;max-width:900px" role="img" aria-label="شبكة علاقات تاريخية">{edges}{circles}</svg></main>"""))
# search
index=[{'name':i['name'],'kind':k,'url':f"{k}/{i['id']}.html",'text':(i.get('summary','')+' '+(i.get('era') or ''))} for k,c in [('persons',PERSONS),('events',EVENTS),('places',PLACES),('documents',DOCS)] for i in c]
write('search.html', page('البحث الشامل', f"""<main><p class="kicker">البحث الشامل</p><h1>ابحث في ذاكرة اليمن</h1>
<label for="q">اسم شخصية أو حدث أو مكان</label><input type="search" id="q" placeholder="مثال: ردفان، عبدالمغني، مأرب" autocomplete="off">
<div id="results" class="grid" aria-live="polite"></div></main>
<script>const IDX={json.dumps(index,ensure_ascii=False)};
const norm=s=>s.replace(/[إأآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').toLowerCase();
const q=document.getElementById('q'),r=document.getElementById('results');
function run(){{const v=norm(q.value.trim());const hits=v?IDX.filter(x=>norm(x.name+' '+x.text).includes(v)):IDX;
r.innerHTML=hits.length?hits.map(x=>`<a class="card" href="${{x.url}}"><h3>${{x.name}}</h3><p>${{x.text.slice(0,140)}}</p></a>`).join(''):'<p>لا نتائج موثقة بهذا الاسم بعد.</p>'}}
q.addEventListener('input',run);run();</script>"""))
# sources / methodology
rows=''.join(f'<tr><td>{esc(s["publisher"])}</td><td><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["title"])}</a></td><td>{esc(s["type"])}</td></tr>' for s in SOURCES)
write('sources.html', page('المصادر والمنهجية', f"""<main><p class="kicker">قاعة التوثيق والتحقق</p><h1>المصادر ومنهجية التوثيق</h1>
<p class="lead">كل شخصية لها ملف موثق، وكل صورة لها مصدر وحقوق، وكل حدث له خط زمني ومراجع. عند اختلاف المصادر نعرض الاختلاف ولا نختار رواية اعتباطياً. الصور المولدة أو الرمزية موسومة إعادة بناء فنية ولا تُنسب إلى الأرشيف. لا صورة تُنشر قبل حسم مصدرها وحقوقها وهوية من فيها.</p>
<table><thead><tr><th>الناشر</th><th>المصدر</th><th>النوع</th></tr></thead><tbody>{rows}</tbody></table></main>"""))
# book + terrain reuse POC logic condensed
write('book.html', page('الكتاب الحي', open(ROOT/'src/book_fragment.html').read()))
write('terrain.html', page('قاعة التضاريس', open(ROOT/'src/terrain_fragment.html').read()))
write('diwan.html', page('ديوان الذاكرة اليمنية', '''<main><div class="musnad" aria-hidden="true">𐩽 𐩾 𐩿 𐪀 𐪁 𐪂</div>
<p class="kicker">قاعة الشعر والأدب</p><h1>ديوان الذاكرة اليمنية</h1>
<p class="verse">هنا لا تنام الحكاية،<br>فهذه أرضٌ إذا مرّ الزمانُ عليها،<br>أنبتت من الذاكرة تاريخاً.</p>
<p class="muted" style="text-align:center">عبارة أصلية لهوية المتحف، لا تُنسب إلى شاعر تاريخي.</p><div class="sanaani"></div>
<h2>شعراء في ملفات المتحف</h2><p>محمد محمود الزبيري، شاعر الأحرار، ملفه موثق بمصادره واختلافاته في قاعة الشخصيات. قصائده لا تُعرض نصياً قبل توثيق المصدر وحقوق النشر لكل قصيدة.</p>
<p><a class="btn" href="persons/muhammad-mahmoud-al-zubayri.html">ملف الزبيري</a></p>
<h2>أقسام الديوان القادمة بتوثيقها</h2><div class="grid">
<div class="card"><h3>الشعر الوطني</h3><p>قصائد مرتبطة بالأحداث، بشاعرها ومصدرها وحقوقها.</p></div>
<div class="card"><h3>الشعر الحميني</h3><p>اللون الشعبي والموروث الشفهي بتوثيق الرواة والمصادر.</p></div>
<div class="card"><h3>شعراء عبر العصور</h3><p>من المسند إلى اليوم، بملف لكل شاعر.</p></div>
<div class="card"><h3>تسجيلات صوتية</h3><p>لا تُنشر إلا بحقوق واضحة.</p></div></div></main>'''))
# admin
write('admin.html', page('لوحة الإدارة', open(ROOT/'src/admin_fragment.html').read()))
# data export for admin/search
(SITE/'data.json').write_text(json.dumps(D,ensure_ascii=False,indent=1))
print('pages built:', sum(1 for _ in SITE.rglob('*.html')))
