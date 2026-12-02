"""Genereaza index.html din postari.json + img/ (dimensiunile pozelor le citeste cu sips)."""
import json, html, re, subprocess, os
here=os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
P=json.load(open('postari.json',encoding='utf-8'))
LUNI=['ianuarie','februarie','martie','aprilie','mai','iunie','iulie','august','septembrie','octombrie','noiembrie','decembrie']
def dims(f):
    try:
        o=subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight',f],capture_output=True,text=True).stdout
        w=re.search(r'pixelWidth: (\d+)',o); h=re.search(r'pixelHeight: (\d+)',o)
        return int(w.group(1)),int(h.group(1))
    except Exception: return None
cache={}
if os.path.exists('.dims.json'): cache=json.load(open('.dims.json'))
def d(f):
    if f not in cache:
        r=dims('img/'+f); cache[f]=r
    return cache[f]
def fmt_date(s):
    y,m,dd=s.split('-'); return f'{int(dd)} {LUNI[int(m)-1]} {y}'
URL=re.compile(r'(https?://[^\s<]+)')
def text_html(t):
    if not t: return ''
    t=html.escape(t)
    t=URL.sub(lambda m:f'<a href="{m.group(1)}" rel="nofollow noopener">{m.group(1)}</a>',t)
    paras=[p.strip() for p in re.split(r'\n\s*\n',t) if p.strip()]
    return ''.join('<p>'+p.replace('\n','<br>')+'</p>' for p in paras)
years=sorted({p['date'][:4] for p in P})
out=[]; cur=None
for p in P:
    y=p['date'][:4]
    if y!=cur:
        if cur: out.append('</section>')
        n=sum(1 for q in P if q['date'][:4]==y)
        out.append(f'<section class="year" id="y{y}"><h2>{y} <span>{n} postări</span></h2>'); cur=y
    imgs=[f for f in p['img'] if os.path.exists('img/'+f)]
    figs=[]
    for f in imgs:
        wh=d(f); a=f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
        figs.append(f'<img src="img/{f}"{a} loading="lazy" decoding="async" alt="">')
    many=' many' if len(figs)>1 else ''
    gal=f'<div class="gal{many}">{"".join(figs)}</div>' if figs else ''
    cnt=f'<span class="n">{len(figs)} poze →</span>' if len(figs)>1 else ''
    pl=' · '.join(x for x,b in (('Instagram',p['ig']),('Facebook',p['fb'])) if b)
    cls='' if figs else ' class="nogal"'
    out.append(f'<article id="p{p["n"]}"{cls}><div class="meta"><a href="#p{p["n"]}">{fmt_date(p["date"])}</a><span>{pl}</span>{cnt}</div>{gal}<div class="txt">{text_html(p["text"])}</div></article>')
out.append('</section>')
json.dump(cache,open('.dims.json','w'))
nav=''.join(f'<a href="#y{y}">{y}</a>' for y in years)
tpl=open('template.html',encoding='utf-8').read()
page=tpl.replace('{{NAV}}',nav).replace('{{POSTS}}','\n'.join(out)).replace('{{N}}',str(len(P))).replace('{{FIRST}}',years[0]).replace('{{LAST}}',years[-1])
open('index.html','w',encoding='utf-8').write(page)
print('index.html', len(page)//1024,'KB', len(P),'postari')
