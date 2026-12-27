"""Haftalık carousel: veri.json -> cikti/01..08.png (1080x1350). Kullanım: python3 yap.py [kapak_gorseli kapak_pos]"""
import json,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
W=Path(__file__).parent; V=json.loads((W/'veri.json').read_text()); S=V['sehir']; n=len(S)
def fnt(name): return (W/'font'/name).as_uri()
CSS=f"""<style>
@font-face{{font-family:Poppins;font-style:italic;font-weight:900;src:url('{fnt('Poppins-BlackItalic.ttf')}')}}
@font-face{{font-family:Poppins;font-style:italic;font-weight:800;src:url('{fnt('Poppins-ExtraBoldItalic.ttf')}')}}
@font-face{{font-family:SG;font-weight:300 700;src:url('{fnt('SpaceGrotesk.ttf')}')}}
:root{{--n:#0F1E33;--y:#FFC533;--c:#F5F3EE;--i:#4A5A72}}
*{{box-sizing:border-box;margin:0}} body{{width:1080px;height:1350px;overflow:hidden;background:var(--n);font-family:Inter,sans-serif;color:var(--c);position:relative}}
.ph{{position:absolute;left:0;top:0;width:1080px;background-size:cover}}
.sh{{position:absolute;inset:0}}
.br{{position:absolute;left:64px;top:52px;font:700 34px SG;letter-spacing:-.5px;text-shadow:0 2px 10px rgba(0,0,0,.55)}} .br b{{color:var(--y)}}
.pill{{position:absolute;right:64px;top:46px;font:700 28px SG;background:var(--n);color:var(--c);padding:9px 20px;border-radius:99px;box-shadow:0 0 0 2px rgba(245,243,238,.35)}} .pill.y{{background:var(--y);color:var(--n);box-shadow:none}}
.t{{font-family:Poppins,'Noto Color Emoji';font-style:italic;font-weight:900;color:#fff;letter-spacing:-1.5px;line-height:1.08;paint-order:stroke fill;-webkit-text-stroke:12px #0b1626;text-shadow:0 8px 22px rgba(0,0,0,.45)}}
.e{{-webkit-text-stroke:0;text-shadow:none;font-style:normal}}
.t y{{color:var(--y)}}
.cw{{position:absolute;left:48px;right:48px;bottom:56px;filter:drop-shadow(0 14px 26px rgba(0,0,0,.45))}} .card{{background:var(--c);color:var(--n);border-radius:30px;-webkit-mask:radial-gradient(circle 20px at 0 calc(100% - 82px),#0000 98%,#000) 0 0/51% 100% no-repeat,radial-gradient(circle 20px at 100% calc(100% - 82px),#0000 98%,#000) 100% 0/51% 100% no-repeat}}
.r1{{display:flex;justify-content:space-between;align-items:center;padding:30px 40px 24px}}
.d{{font:700 52px/1.05 SG;letter-spacing:-1.5px;white-space:nowrap}} .s{{font-size:27px;font-weight:500;color:var(--i);margin-top:8px;white-space:nowrap}}
.p{{font:700 92px/1 SG;letter-spacing:-4px;white-space:nowrap;text-align:right}} .p i{{font-style:normal;font-size:46px;letter-spacing:-1px;margin-left:8px}}
.cut{{border-top:4px dashed #CBC5B8;margin:0 40px}}
.r2{{height:80px;padding:0 40px;display:flex;justify-content:space-between;align-items:center;gap:20px;font-size:27px;font-weight:600}}
.ok{{background:#D8F0DC;color:#12522A;padding:7px 18px;border-radius:12px;margin-left:-10px}}
</style>"""
def em(s):
    import re
    return re.sub(r'([\U0001F1E6-\U0001F1FF]{2}|[\U0001F300-\U0001FAFF\u2600-\u27BF][\uFE0F\u200D\U0001F300-\U0001FAFF\u2600-\u27BF]*)',r'<span class="e">\1</span>',s)
def page(b,z='#0F1E33'): return '<!doctype html><meta charset=utf-8>'+CSS+f'<body style="background:{z}">'+b
BR='<div class="br">ucuzbilet<b>ankara</b></div>'
def ph(img,pos,h=1350,ust=0): return f'<div class="ph" style="top:{ust}px;height:{h}px;background-image:url(\'{(W/img).as_uri()}\');background-position:{pos}"></div>'
def kapak(img,pos,yer='sol'):
    ort=yer=='orta'; al='center' if ort else 'left'
    return page(ph(img,pos,ust=V.get('kapak_ust',0))+'<div class="sh" style="background:linear-gradient(180deg,rgba(11,22,38,.45),rgba(11,22,38,.05) 45%,rgba(11,22,38,0) 70%,rgba(11,22,38,.7))"></div>'+BR+
     f'''<div style="position:absolute;left:64px;right:64px;top:190px;text-align:{al}"><div style="display:inline-block;background:var(--y);color:var(--n);font:700 40px SG;padding:12px 28px;border-radius:14px;margin-bottom:24px">Ankara'dan direkt</div>
     <div class="t" style="font-size:118px;letter-spacing:-3px;white-space:nowrap"><y>{V["ust"]} TL</y>'nin<br>altına {n} şehir</div><div class="t" style="font-size:50px;margin-top:24px;-webkit-text-stroke-width:9px;letter-spacing:-.5px">Gidiş-dönüş, aktarmasız</div></div>
     {f'<div style="position:absolute;left:0;right:0;bottom:158px;text-align:center"><span style="display:inline-block;background:var(--c);color:var(--n);font:700 35px SG,Noto Color Emoji;padding:15px 30px;border-radius:99px;box-shadow:0 10px 26px rgba(0,0,0,.4)">{V["kapak_not"]}</span></div>' if V.get("kapak_not") else ""}
     <div style="position:absolute;left:0;right:0;bottom:64px;text-align:center"><span style="background:var(--n);font:700 36px SG,'Noto Color Emoji';padding:16px 32px;border-radius:99px">En ucuzu en sonda 👀&nbsp; Kaydır →</span></div>''')
def sehir(k,x):
    sira=n-k; son=sira==1
    f=150 if len(x['ad'])<=6 else 124 if len(x['ad'])<=9 else 104
    H=x.get('ph',1350)
    fade=f'<div class="sh" style="background:linear-gradient(180deg,rgba(15,30,51,0) {H/1350*100-28:.0f}%,#0F1E33 {H/1350*100-1:.0f}%)"></div>' if H<1350 else ''
    vz=f'<span class="ok">🛂 {x["vize"]}</span>' if x.get('serbest') else f'<span>🛂 {x["vize"]}</span>'
    return page(ph(x['img'],x['pos'],H,x.get('ust',0))+fade+('' if x.get('ust') else '<div class="sh" style="background:linear-gradient(180deg,rgba(11,22,38,.62),rgba(11,22,38,.22) 26%,rgba(11,22,38,0) 40%)"></div>')+BR+
     f'<div class="pill {"y" if son else ""}">{"1. sıra · en ucuzu" if son else f"{sira}. sıra"}</div>'
     f'<div style="position:absolute;left:58px;right:40px;top:138px"><div class="t" style="font-size:{f}px;letter-spacing:-4px;white-space:nowrap">{x["ad"]} <span class="e" style="font-size:.62em">{x["bayrak"]}</span></div>'
     f'<div class="t" style="font-size:43px;font-weight:800;margin-top:24px;-webkit-text-stroke-width:9px;letter-spacing:-.6px;white-space:nowrap">{em(x["alt"])}</div></div>'
     f'<div class="cw"><div class="card"><div class="r1"><div><div class="d">{x["tarih"]}</div><div class="s">Ankara ⇄ {x["ad"]} · {x["gece"]} gece</div><div class="s" style="margin-top:4px">{x["hava"]} · direkt</div></div><div><div class="p">{x["fiyat"]}<i>TL</i></div><div class="s" style="text-align:right">gidiş-dönüş, kişi başı</div></div></div><div class="cut"></div><div class="r2">{vz}</div></div></div>',x.get('zemin','#0F1E33'))
def ozet():
    rows=''.join(f'<div style="display:flex;align-items:center;justify-content:space-between;padding:19px 0;border-bottom:2px solid #2A3D5A"><div style="display:flex;align-items:center;gap:22px"><span style="font:52px \'Noto Color Emoji\'">{x["bayrak"]}</span><div><div style="font:700 42px/1.1 SG;letter-spacing:-1px">{x["ad"]}</div><div style="font-size:27px;color:#B9C6D8;margin-top:5px">{x["tarih"]}{" · vizesiz" if x.get("serbest") else ""}</div></div></div><div style="font:700 54px SG;letter-spacing:-2px;color:{"var(--y)" if i==0 else "var(--c)"}">{x["fiyat"]} TL</div></div>' for i,x in enumerate(reversed(S)))
    return page(BR+f'''<div style="position:absolute;left:64px;right:64px;top:132px"><div class="t" style="font-size:82px;-webkit-text-stroke:0;text-shadow:none">Kaydet, <y>lazım olur</y> <span class="e" style="font-size:.8em">📌</span></div>
    <div style="font-size:29px;color:#B9C6D8;margin:12px 0 16px">Ankara'dan direkt, gidiş-dönüş, kişi başı</div>{rows}</div>
    <div style="position:absolute;left:64px;right:64px;bottom:128px;background:var(--y);color:var(--n);border-radius:24px;padding:26px 32px;font:700 38px/1.2 SG,'Noto Color Emoji';text-align:center">📩 Kiminle gidersin? Ona gönder</div>
    <div style="position:absolute;left:64px;right:64px;bottom:46px;font-size:23px;line-height:1.45;color:#B9C6D8;text-align:center">Fiyatlar {V["kontrol"]} tarihinde bulunan en düşük fiyatlardır, değişebilir.<br>Bilet linki profilde (satış ortaklığı linki).</div>''')
if __name__=='__main__':
    P=[kapak(V['kapak'],V['kapak_pos'],V.get('kapak_yer','sol'))]+[sehir(k,x) for k,x in enumerate(S)]+[ozet()]
    (W/'cikti').mkdir(exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1350})
        for i,h in enumerate(P,1):
            f=W/'t.html'; f.write_text(h,encoding='utf-8'); pg.goto(f.as_uri(),wait_until='load'); pg.evaluate('document.fonts.ready')
            tas=pg.evaluate("[...document.querySelectorAll('div,span')].filter(e=>e.childElementCount<9&&!e.classList.contains('ph')&&!e.classList.contains('sh')).filter(e=>{let r=e.getBoundingClientRect();return r.right>1080||r.left<0||r.bottom>1350||e.scrollWidth>e.clientWidth+30&&e.clientWidth>0&&getComputedStyle(e).display!='inline'}).map(e=>e.className+':'+e.textContent.slice(0,40))")
            if tas: print(i,'TASMA',tas)
            pg.screenshot(path=str(W/f'cikti/{i:02d}.png'))
        b.close()
