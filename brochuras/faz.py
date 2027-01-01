# Faz as brochuras em PDF a partir das folhas "Brochuras" e "Obras" do Google Sheets.
# Corre sozinho no GitHub (.github/workflows/brochuras.yml) e só refaz as brochuras que mudaram.
import csv,hashlib,html,io,json,os,re,sys,urllib.request
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';AQ=R+'brochuras/'
FOLHA='1rKKgIaX8XexS8snC4VpO3yv47m0sBGmBXOEbw6WeOzA';GID={'brochuras':'905510001','obras':'705585247','numeros':'2017708847'};VERSAO='1'
def folha(n):
    p=os.environ.get('CSV_'+n.upper())
    t=open(p,encoding='utf-8').read() if p else urllib.request.urlopen(f'https://docs.google.com/spreadsheets/d/{FOLHA}/export?format=csv&gid={GID[n]}',timeout=60).read().decode('utf-8')
    l=list(csv.reader(io.StringIO(t)));k=[c.strip() for c in l[1]]
    return [{a:b.strip() for a,b in zip(k,r)} for r in l[2:] if any(x.strip() for x in r)]
LG=json.load(open(AQ+'logo.json'));LV=f'<svg viewBox="0 0 1066.5 322"><path d="{LG["markH"]}"/><path d="{LG["txtH"]}"/></svg>'
_h=open(R+'index.html',encoding='utf-8').read()
def simb(i): a=_h.index(f'<symbol id="{i}"');return _h[_h.index('>',a)+1:_h.index('</symbol>',a)]
EL=simb('el');G9=simb('lg')
FIM=f'<div class="fim"><svg viewBox="28.8 49.4 616.2 89">{G9}</svg><p>© 2027 Vicente Vieira Grupo. Todos os direitos reservados.</p></div>'
CF='''.fim{position:absolute!important;left:%smm;bottom:11mm;display:flex;align-items:center;gap:7mm;color:#fff}.fim svg{width:52mm;height:7.51mm;fill:#fff;color:#fff;display:block}.fim p{margin:0!important;padding-left:7mm;border-left:.25mm solid #ffffff66;font-size:3.1mm!important;line-height:7.5mm!important;letter-spacing:.05em;font-weight:400!important}'''
e=lambda x:html.escape(x,quote=False)
def tx(x): return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',e(x))
def mn(v): return ' class="mn"' if re.search(r'@|^\S+\.(pt|com)$',v) else ''
def img(x):
    x=x.strip().rstrip('*').strip()
    m=re.search(r'drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:.*&)?id=)([\w-]+)',x)
    if m: return f'https://lh3.googleusercontent.com/d/{m[1]}=w2000'
    if re.match(r'https?://',x): return html.escape(x)
    p=R+(x if '/' in x else f'img/{x}.jpg')
    if not os.path.exists(p): raise SystemExit(f'A imagem "{x}" não existe no site.')
    return 'file://'+p
linhas=lambda t:[x.strip() for x in t.splitlines() if x.strip()]
def par(x): # "Local: Funchal" dá etiqueta e valor; sem dois pontos é só valor
    m=re.match(r'([^:]{1,40}):\s+(.*)',x);return (m[1],m[2]) if m else ('',x)
def dados(t,o):
    r=[]
    for x in linhas(t):
        a,b=par(x);usa=re.findall(r'\{(\w+)\}',b);b=re.sub(r'\{(\w+)\}',lambda m:o.get(m[1],''),b).strip()
        if usa and not b: continue
        if a=='Conclusão' and 'ano' in usa and o.get('estado','Concluído')!='Concluído': a='Conclusão prevista'
        r.append((a,b))
    return r
troca=lambda t,o:re.sub(r'\{(\w+)\}',lambda m:o.get(m[1],''),t)
def dl(F): return '<dl>'+''.join(f'<div><dt>{e(a)}</dt><dd{mn(b)}>{e(b)}</dd></div>' if a else f'<div class="s"><dd>{e(b)}</dd></div>' for a,b in F)+'</dl>'
def predio(nome,P,o):
    el=nome.startswith('elite');c=('#1f1f1e','#dfd2b0') if el else ('#003263','#ffffff');W9=66;LT='J' if el else 'Gilroy,U'
    L=lambda cl:f'<svg class="{cl}" viewBox="52 28 640 272">{EL}</svg>' if el else ''
    ag=L('ma');pg=[];F=[];tit=nome
    for p in P:
        t,x,k=troca(p['titulo'],o),troca(p['texto'],o),p['pagina'].lower()
        if k.startswith('capa'):
            tit=('Elite ' if el else '')+t
            if el:
                fs=min(11,W9/(max(1,len(t))*.70));le=''.join(f'<i>{e(q) if q!=" " else "&nbsp;"}</i>' for q in t)
                pg.append(f'<section class="cz"><img class="f" src="{img(p["imagem"])}"><div class="g"></div><div class="ce">{L("gd")}<h1 style="font-size:{fs:.1f}mm">{le}</h1><p>{e(x)}</p></div></section>')
            else: pg.append(f'<section><img class="f" src="{img(p["imagem"])}"><div class="g3"></div><h1 class="cm">{e(t)}</h1><p class="lo">{e(x)}</p></section>')
        elif k.startswith('dados'):
            F=dados(p['dados'],o);pg.append(f'<section class="d">{ag}<div>'+(f'<h2>{e(t)}</h2>' if t else '')+f'<p class="gr">{tx(x)}</p></div>{dl(F)}</section>')
        elif k.startswith('foto'):
            z=' style="transform:scale(1.2);transform-origin:100% 100%"' if p['imagem'].startswith('fb-ribeiro') else ''
            cap=('Imagem do projeto. ' if p['imagem'].strip().endswith('*') else '')+troca(p['legenda'],o)
            pg.append(f'<section><img class="f"{z} src="{img(p["imagem"])}"><div class="g2"></div>{ag}<p class="cp">{e(cap)}</p></section>')
        elif k.startswith('contacto'):
            pg.append(f'<section class="d e">{ag}<div><h2>{e(t)}</h2><p class="gr">{tx(x)}</p></div>{dl(dados(p["dados"],o))}<div class="as"><div><small>Promoção</small><img class="vl" src="file://{R}img/vilismob.png"></div><div><small>Construção</small>{LV}</div></div><p class="nt">{e(p["legenda"])}</p>{FIM}</section>')
        else: raise SystemExit(f'Página desconhecida em {nome}: "{p["pagina"]}"')
    S=R
    return tit,f'''@font-face{{font-family:U;font-weight:100 900;src:url(file://{S}fonts/urbanist-latin-wght-normal.woff2)}}@font-face{{font-family:J;font-weight:100 900;src:url(file://{S}fonts/jost-latin-wght-normal.woff2)}}@font-face{{font-family:W;src:url(file://{S}fonts/waking.woff2)}}@page{{size:297mm 210mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:{LT};color:{c[1]};text-transform:uppercase;-webkit-print-color-adjust:exact}}section{{width:297mm;height:210mm;position:relative;overflow:hidden;background:{c[0]};page-break-after:always}}section:last-child{{page-break-after:auto}}
.f{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.g{{position:absolute;inset:0;background:radial-gradient(ellipse 62% 78% at 0% 100%,#141413f0 0%,#141413d0 38%,#14141300 100%),linear-gradient(#14141300 62%,#14141399 100%)}}.g3{{position:absolute;inset:0;background:linear-gradient({c[0]}b0,{c[0]}00 30%),linear-gradient({c[0]}00 45%,{c[0]}f2 88%)}}.g2{{position:absolute;inset:0;background:linear-gradient({c[0]}00 78%,{c[0]}d8)}}
.ce{{position:absolute;left:16mm;bottom:15mm;display:grid;justify-items:start}}.gd{{width:{W9}mm;height:auto;fill:#dfd2b0;display:block}}.ce h1{{width:{W9}mm;display:flex;justify-content:space-between;font-family:W;font-weight:400;line-height:1;color:#dfd2b0;margin-top:5.5mm}}.ce h1 i{{font-style:normal}}.ce p{{margin-top:6mm;font-size:4mm;letter-spacing:.16em;color:#fff;font-weight:400}}
.ma{{position:absolute;z-index:1;right:14mm;bottom:11mm;height:11mm;width:auto;fill:#fff;opacity:.72}}.d .ma{{fill:#dfd2b0;opacity:.5;height:9mm}}.d>:not(.ma){{position:relative}}
.vl{{height:20mm;filter:brightness(0) invert(1)}}.cm{{position:absolute;left:16mm;bottom:27mm;font-size:22mm;line-height:.95;font-weight:700;letter-spacing:-.02em;max-width:265mm}}.lo{{position:absolute;left:17mm;bottom:15mm;font-weight:600;font-size:5mm;color:#fff}}
.d{{padding:14mm 16mm;display:grid;grid-template-columns:1fr 1.12fr;gap:16mm;align-items:center}}.gr{{font-size:8.4mm;line-height:1.36;font-weight:{300 if el else 400};color:#fff}}dl{{border-top:.4mm solid {c[1]}}}dl div{{padding:{3.3 if len(F)>8 else 4.2}mm 0;border-bottom:.2mm solid {c[1]}80;display:grid;grid-template-columns:44mm 1fr;align-items:baseline}}.s dd{{grid-column:2}}dt{{font-size:3.7mm;font-weight:400;letter-spacing:.04em}}dd{{font-size:5.2mm;font-weight:{500 if el else 700};color:#fff}}.mn{{text-transform:none}}.cp{{position:absolute;left:16mm;bottom:11mm;font-weight:400;font-size:4.6mm;letter-spacing:.05em;color:#fff}}
.e{{align-content:center}}.e h2{{font-weight:300;font-size:15mm;line-height:1.05;margin-bottom:9mm}}.e .gr{{font-size:6.4mm}}.as{{grid-column:1/-1;display:flex;gap:28mm;align-items:end}}.as small{{display:block;font-size:3.6mm;font-weight:400;letter-spacing:.06em;margin-bottom:4mm}}.as svg{{height:17mm;fill:#fff}}.as .vl{{height:19mm}}.nt{{grid-column:1/-1;font-size:3.2mm;line-height:1.5;color:#fff;opacity:.85}}.e{{padding-bottom:32mm}}'''+CF%16,''.join(pg)
def grupo(nome,P,o):
    A='#244ee2';S=R;pg=[];tit='Vicente Vieira Construções'
    def cx(t,x,pri=0): return f'<div class="a"><h2>{e(t)}</h2>'+''.join(f'<p{" style=" + chr(34) + "font-size:7mm;line-height:1.4" + chr(34) if pri else ""}>{tx(q)}</p>' for q in linhas(x))+'</div>'
    for p in P:
        t,x,k=p['titulo'],p['texto'],p['pagina'].lower();D=linhas(p['dados'])
        if k.startswith('capa'): pg.append(f'<section style="background:{A}"><img src="{img(p["imagem"])}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"><div style="position:absolute;inset:0;background:linear-gradient(90deg,#0a1c74e6,#0a1c7433 75%)"></div><div style="position:absolute;left:18mm;top:18mm;width:88mm;fill:#fff">{LV}</div><h1>{"<br>".join(e(q) for q in linhas(t))}</h1></section>')
        elif k.startswith('texto'): pg.append(f'<section class="c">{cx(t,x)}<div class="n">'+''.join(f'<div><b>{e(a)}</b>{e(b)}</div>' for a,b in map(par,D))+'</div></section>')
        elif k.startswith('duas'):
            a,b=[q.strip() for q in (t+'|').split('|')[:2]];m,n=(re.split(r'\n\s*---\s*\n',x)+[''])[:2];pg.append(f'<section class="c az">{cx(a,m,1)}{cx(b,n)}</section>')
        elif k.startswith('lista'): pg.append(f'<section class="p"><h2>{e(t)}</h2><div class="g4">'+''.join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a,b in map(par,D))+'</div></section>')
        elif k.startswith('imagens'):
            q=[([z.strip() for z in y.split('|')]+['',''])[:3] for y in D];tem=any(z[2] for z in q)
            pg.append(f'<section class="p"><h2>{e(t)}</h2><div class="g3{" o" if tem else ""}">'+''.join(f'<div><img src="{img(a)}"><h3>{e(b)}</h3>'+(f'<p>{e(c)}</p>' if tem else '')+'</div>' for a,b,c in q)+'</div></section>')
        elif k.startswith('contacto'): pg.append(f'<section class="c az"><div class="a"><h2>{e(t)}</h2><p style="font-size:6mm">{"<br>".join(f"<span{mn(q)}>{e(q)}</span>" for q in D)}</p><p>{"<br>".join(e(q) for q in linhas(x))}</p></div><div style="width:110mm;fill:#fff;justify-self:end">{LV}</div>{FIM}</section>')
        else: raise SystemExit(f'Página desconhecida em {nome}: "{p["pagina"]}"')
    return tit,f'''@font-face{{font-family:U;font-weight:100 900;src:url(file://{S}fonts/urbanist-latin-wght-normal.woff2)}}@page{{size:297mm 210mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:Gilroy,U;color:#0c1330;text-transform:uppercase;-webkit-print-color-adjust:exact}}section{{width:297mm;height:210mm;position:relative;overflow:hidden;background:#fff;page-break-after:always}}section:last-child{{page-break-after:auto}}h1{{position:absolute;left:18mm;bottom:20mm;color:#fff;font-size:25mm;line-height:.95;font-weight:800;letter-spacing:-.02em}}h2{{font-size:13mm;line-height:1.02;font-weight:800;letter-spacing:-.02em;color:{A}}}.az{{background:{A};color:#fff}}.az h2{{color:#fff}}.c{{padding:20mm 18mm;display:grid;grid-template-columns:1.1fr 1fr;gap:20mm;align-items:center}}.a p{{margin-top:7mm;font-size:4.9mm;line-height:1.55;font-weight:500}}.n{{display:grid;grid-template-columns:1fr 1fr;gap:12mm 8mm;font-size:4mm;font-weight:600}}.n b{{display:block;font-size:20mm;line-height:1;color:{A};letter-spacing:-.03em}}.p{{padding:16mm 18mm}}.g4{{display:grid;grid-template-columns:repeat(4,1fr);gap:16mm 9mm;margin-top:18mm}}.g4 h3,.g3 h3{{font-size:5.4mm;font-weight:800;color:{A};line-height:1.15}}.g4 p{{margin-top:3mm;font-size:4.2mm;line-height:1.5;font-weight:500}}.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8mm 7mm;margin-top:10mm}}.g3 img{{width:100%;height:52mm;object-fit:cover;display:block;margin-bottom:3mm}}.o{{gap:4.5mm 7mm;margin-top:7mm}}.o img{{height:35mm;margin-bottom:2mm}}.o h3{{font-size:4.1mm}}.o p{{font-size:3.4mm;font-weight:500}}.mn{{text-transform:none}}'''+CF%18,''.join(pg)
def numeros(): # {projetos}, {trabalhadores}, {parceiros} e {fundacao} vêm da folha Números
    N={}
    for l in folha('numeros'):
        for a,b in(('projet','projetos'),('trabalh','trabalhadores'),('parceir','parceiros'),('funda','fundacao')):
            if a in l.get('pt','').lower(): N[b]=l.get('valor','')
    return N
def tudo():
    N=numeros()
    ob={os.path.basename(o.get('brochura','')).replace('.pdf',''):o for o in folha('obras') if o.get('brochura')};B={}
    for l in folha('brochuras'):
        l={k:re.sub(r'\{(projetos|trabalhadores|parceiros|fundacao)\}',lambda m:N.get(m[1],''),v) for k,v in l.items()}
        n=re.sub(r'[^a-z0-9-]','',l.get('brochura','').lower())
        if n and not re.match('n',l.get('mostrar','').lower()): B.setdefault(n,[]).append(l)
    return {n:(P,ob.get(n,{})) for n,P in B.items()}
def marca(n,P,o):
    u={'{'+m+'}':o.get(m,'') for l in P for v in l.values() for m in re.findall(r'\{(\w+)\}',v)};u['estado']=o.get('estado','')
    return hashlib.sha256(json.dumps([VERSAO,P,u],sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:16]
if __name__=='__main__':
    B=tudo();E=AQ+'estado.json';ant=json.load(open(E)) if os.path.exists(E) else {};nov={n:marca(n,*v) for n,v in B.items()}
    faz=[n for n in B if nov[n]!=ant.get(n) or not os.path.exists(R+f'docs/{n}.pdf')]
    if '--ver' in sys.argv: print('mudou='+('sim' if faz else 'nao'));sys.exit()
    from playwright.sync_api import sync_playwright
    os.makedirs(R+'docs',exist_ok=True);maus=[]
    with sync_playwright() as q:
        b=q.chromium.launch();g=b.new_page()
        for n in faz:
            try:
                t,s,pg=(grupo if n=='vicente-vieira-apresentacao' else predio)(n,*B[n]);f='/tmp/b.html'
                open(f,'w',encoding='utf-8').write(f'<!DOCTYPE html><meta charset="utf-8"><title>{e(t)}</title><style>{s}</style>{pg}')
                g.goto('file://'+f,wait_until='networkidle');g.evaluate('document.fonts.ready');g.wait_for_timeout(300)
                if g.evaluate('[...document.images].some(i=>!i.naturalWidth)'): raise SystemExit(f'Uma imagem de {n} não abre. Se for do Google Drive, partilhe-a com "Qualquer pessoa com o link".')
                g.pdf(path=R+f'docs/{n}.pdf',prefer_css_page_size=True,print_background=True);ant[n]=nov[n];print(n,os.path.getsize(R+f'docs/{n}.pdf')//1024,'KB')
            except SystemExit as x: maus.append(f'{n}: {x}');print('ERRO',n,x)
        b.close()
    json.dump(ant,open(E,'w'),indent=1,sort_keys=True)
    if maus: open('/tmp/erros.txt','w').write('\n'.join(maus))
