"""Pasaport temalı kaydırmalı gönderi (1080x1350): bordo kapak + iç sayfalar + damgalar. python3 pasaport.py KLASOR  (veri.json -> cikti/1..N.jpg)
Resmî pasaporta benzetilmez: devlet adı, arma, ay yıldız yok; üstünde sayfanın kendi adı durur."""
import json,math,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(sys.argv[1]).resolve(); V=json.load(open(D/'veri.json')); F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); W,H=1080,1350; n=len(V['sayfalar'])+1
CSS=''.join(f"@font-face{{font-family:{a};font-weight:{w};src:url('{u(f)}')}}" for a,w,f in(('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))+f'''
*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:SG;color:#13233B}}.abs{{position:absolute;left:0;right:0}}
.br{{position:absolute;left:72px;top:58px;font:700 36px SG;letter-spacing:-.6px}}.no{{position:absolute;right:72px;top:58px;font:600 36px BC;letter-spacing:2px;color:#8A3240}}
.et{{position:absolute;left:72px;top:168px;font:700 62px/1.1 SG;letter-spacing:-2px}}.al{{position:absolute;left:72px;top:246px;font:600 40px/1.25 BC;color:#4A5A72;letter-spacing:.3px}}
.bu{{position:absolute;left:66px;font:700 250px/1 BC;letter-spacing:-6px;color:#7A1526;white-space:nowrap}}.bu i{{font-style:normal;font-size:120px;letter-spacing:-1px;margin-left:16px}}
.es{{position:absolute;left:72px;font:600 50px/1 BC;color:#4A5A72;white-space:nowrap}}.es s{{text-decoration-thickness:5px;text-decoration-color:#7A1526}}
.li{{position:absolute;left:72px;right:72px}}.sa{{display:flex;justify-content:space-between;align-items:center;border-top:3px solid rgba(19,35,59,.22);padding:0 4px;white-space:nowrap}}.sa:last-child{{border-bottom:3px solid rgba(19,35,59,.22)}}.sa b{{font:700 50px/1.05 BC}}.sa small{{display:block;font:600 34px/1.15 BC;color:#4A5A72;margin-top:4px}}.sa span{{font:700 62px/1 BC;color:#7A1526}}.sa em{{font-style:normal;color:#4A5A72;font-weight:600;font-size:46px}}
.nt{{position:absolute;left:72px;right:72px;font:700 42px/1.34 SG;letter-spacing:-1.1px}}.nt p{{padding-left:36px;position:relative;margin-bottom:24px}}.nt p:before{{content:"";position:absolute;left:0;top:21px;width:16px;height:16px;border-radius:50%;background:#7A1526}}
.al2{{position:absolute;left:0;right:0;bottom:54px;text-align:center;font:600 34px BC;letter-spacing:5px;color:#8A3240}}'''
def dalga():  # iç sayfa zemini: ince dalgalı güvenlik çizgileri (özgün desen)
    o=[]
    for k in range(64):
        y0=-60+k*23; p=' '.join(f"{'M' if x==0 else 'L'}{x} {y0+26*math.sin(x/118+k*.33)+11*math.sin(x/41-k*.21):.1f}" for x in range(0,W+18,18)); o.append(f'<path d="{p}" stroke="{"#9DB3CF" if k%2 else "#E0A9AF"}"/>')
    for j in range(40): a=j*math.pi/40; o.append(f'<ellipse cx="800" cy="980" rx="390" ry="150" transform="rotate({a*57.2958:.1f} 800 980)" stroke="#B7C4D8" stroke-width="1.1"/>')
    return f'<svg style="position:absolute;inset:0;opacity:.42" width="{W}" height="{H}" fill="none" stroke-width="1.7">{"".join(o)}</svg>'
ZEMIN=f'<div style="position:absolute;inset:0;background:radial-gradient(120% 90% at 40% 30%,#FBF7EE,#F0E9DB)"></div>{dalga()}<div style="position:absolute;left:0;top:0;bottom:0;width:70px;background:linear-gradient(90deg,rgba(60,30,20,.34),rgba(60,30,20,0))"></div>'
MUREKKEP='<filter id="mk" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="7" result="t"/><feColorMatrix in="t" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -6 5.0" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter>'
def damga(d):
    r=d.get('renk','#1D4FB4'); x,y,b,a=d['x'],d['y'],d.get('boy',330),d.get('aci',-12); g=d['yazi']; tl=min(430,62*len(g)+20)
    return f'''<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({a}deg);mix-blend-mode:multiply" width="{b}" height="{b}" viewBox="0 0 520 520"><defs>{MUREKKEP}<path id="u" d="M 88 260 A 172 172 0 0 1 432 260"/><path id="a" d="M 66 260 A 194 194 0 0 0 454 260"/><mask id="m"><rect width="520" height="520" fill="#fff"/><rect x="14" y="186" width="492" height="148" fill="#000"/></mask></defs><g filter="url(#mk)" opacity=".92"><g fill="none" stroke="{r}" mask="url(#m)"><circle cx="260" cy="260" r="224" stroke-width="14"/><circle cx="260" cy="260" r="146" stroke-width="5"/></g><g fill="{r}" style="font:700 52px BC;letter-spacing:5px"><text><textPath href="#u" startOffset="50%" text-anchor="middle">{d["ust"]}</textPath></text><text><textPath href="#a" startOffset="50%" text-anchor="middle">{d["alt"]}</textPath></text></g><rect x="21" y="193" width="478" height="134" rx="14" fill="none" stroke="{r}" stroke-width="10"/><text x="260" y="289" text-anchor="middle" textLength="{tl}" lengthAdjust="spacingAndGlyphs" fill="{r}" style="font:{d.get("punto",84)}px BO">{g}</text></g></svg>'''
UC='M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z'
def kapak(k):
    y='background:linear-gradient(100deg,#B98A32,#F7E2A0 28%,#D9AE52 52%,#FBEBB6 74%,#BE9038);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 2px 1px rgba(0,0,0,.45))'
    return f'''<svg style="position:absolute;inset:0" width="{W}" height="{H}"><defs><filter id="d" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".055" numOctaves="5" seed="3"/><feDiffuseLighting lighting-color="#8E1C33" surfaceScale="2.1" diffuseConstant="1.02"><feDistantLight azimuth="235" elevation="58"/></feDiffuseLighting></filter></defs><rect width="{W}" height="{H}" filter="url(#d)"/></svg>
<div style="position:absolute;inset:0;background:radial-gradient(90% 75% at 42% 34%,rgba(255,170,170,.16),rgba(0,0,0,0) 55%,rgba(20,0,6,.5))"></div><div style="position:absolute;left:0;top:0;bottom:0;width:58px;background:linear-gradient(90deg,rgba(0,0,0,.5),rgba(0,0,0,.05) 82%,rgba(255,255,255,.14) 92%,rgba(0,0,0,.25))"></div>
<div class="abs" style="top:86px;text-align:center"><span style="font:700 52px SG;letter-spacing:-1px;{y}">ucuzbiletankara</span></div>
<svg style="position:absolute;left:430px;top:196px;filter:drop-shadow(0 2px 1px rgba(0,0,0,.45))" width="220" height="220" viewBox="0 0 220 220"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C5963C"/><stop offset=".35" stop-color="#F7E2A0"/><stop offset=".6" stop-color="#D0A348"/><stop offset=".85" stop-color="#FBEBB6"/></linearGradient></defs><g fill="none" stroke="url(#g)" stroke-width="5"><circle cx="110" cy="110" r="102"/><ellipse cx="110" cy="110" rx="46" ry="102" stroke-width="3"/><path d="M8 110h204M22 58h176M22 162h176" stroke-width="3"/></g><path transform="translate(38 38) scale(6) rotate(45 12 12)" fill="url(#g)" stroke="#6E1527" stroke-width=".9" d="{UC}"/></svg>
<div class="abs" style="top:470px;text-align:center"><div style="font:700 92px/1.1 SG;letter-spacing:-3.4px;{y}">{k["ust"]}</div><div style="font:700 300px/1 BC;letter-spacing:-9px;white-space:nowrap;margin-top:6px;{y}">{k["sayi"]}<span style="font-size:150px;letter-spacing:-2px"> TL</span></div><div style="font:700 92px/1.15 SG;letter-spacing:-3.4px;{y}">{k["alt"]}</div></div>
<div class="abs" style="top:1040px;text-align:center"><div style="font:600 46px/1.3 BC;letter-spacing:1px;{y}">{k["not"]}</div></div>
<div class="abs" style="top:1206px;text-align:center"><span style="font:700 42px SG;letter-spacing:-.6px;{y}">{k["kaydir"]}</span></div>'''
def sayfa(i,s):
    b=ZEMIN+f'<div class="br">ucuzbilet<span style="color:#7A1526">ankara</span></div><div class="no">{i} / {n}</div><div class="et">{s["baslik"]}</div><div class="al">{s["ek"]}</div>'
    if 'sayi' in s: b+=f'<div class="bu" style="top:{s.get("sy",330)}px">{s["sayi"]}<i>{s.get("birim","TL")}</i></div>'
    if 'eski' in s: b+=f'<div class="es" style="top:{s.get("sy",330)+262}px">{s["eski"]}</div>'
    if 'liste' in s:
        r=s.get('satir_h',104); b+=f'<div class="li" style="top:{s["ly"]}px">'+''.join(f'<div class="sa" style="height:{r}px;{x[3] if len(x)>3 else ""}"><b>{x[0]}{f"<small>{x[1]}</small>" if x[1] else ""}</b><span>{x[2]}</span></div>' for x in s['liste'])+'</div>'
    if 'damga' in s: b+=damga(s['damga'])
    if 'notlar' in s: b+=f'<div class="nt" style="top:{s["ny"]}px">'+''.join(f'<p>{x}</p>' for x in s['notlar'])+'</div>'
    return b+s.get('html','')+(f'<div class="al2">{s["dip"]}</div>' if 'dip' in s else '')
P=[kapak(V['kapak'])]+[sayfa(i,s) for i,s in enumerate(V['sayfalar'],2)]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=br.new_page(viewport={'width':W,'height':H})
    for i,h in enumerate(P,1):
        f=D/'_s.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{h}',encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
        t=pg.evaluate("[...document.querySelectorAll('.et,.al,.bu,.es,.sa b,.sa span,.nt p,.abs span,.abs div')].filter(e=>{let r=document.createRange();r.selectNodeContents(e);let q=r.getBoundingClientRect();return q.right>1040||q.left<40||q.bottom>1320}).map(e=>e.textContent.slice(0,50))")
        if t: print(i,'TASMA',t)
        pg.screenshot(path=str(D/f'cikti/{i}.jpg'),type='jpeg',quality=95)
    br.close()
import cv2,numpy as np
a=[cv2.resize(cv2.imread(str(D/f'cikti/{i}.jpg')),(540,675),interpolation=cv2.INTER_AREA) for i in range(1,len(P)+1)]
while len(a)%4: a.append(np.full((675,540,3),30,np.uint8))
cv2.imwrite(str(D/'on.jpg'),np.vstack([np.hstack(a[i:i+4]) for i in range(0,len(a),4)]),[1,92]); print('sayfa',len(P))
