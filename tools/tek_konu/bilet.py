"""Basılı bilet görseli: HTML -> şeffaf PNG (2x). Damga ayrı katman."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
B=Path(__file__).parent; F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
b=json.load(open(B/'bilet.json'))
CSS=f"""<style>
@font-face{{font-family:SG;font-weight:300 700;src:url('{u('SpaceGrotesk.ttf')}')}}
@font-face{{font-family:CP;font-weight:700;src:url('{u('CourierPrime-Bold.ttf')}')}}
@font-face{{font-family:BC;font-weight:700;src:url('{u('BarlowCondensed-Bold.ttf')}')}}
@font-face{{font-family:BC;font-weight:600;src:url('{u('BarlowCondensed-SemiBold.ttf')}')}}
@font-face{{font-family:BR;src:url('{u('LibreBarcode39-Regular.ttf')}')}}
@font-face{{font-family:BO;src:url('{u('BlackOpsOne-Regular.ttf')}')}}
*{{box-sizing:border-box;margin:0}} body{{width:860px;background:transparent;color:#13233B}}
.b{{width:860px;height:1470px;background:#FBF8F1;position:relative;-webkit-mask:radial-gradient(circle 30px at 0 1218px,#0000 97%,#000) 0 0/51% 100% no-repeat,radial-gradient(circle 30px at 100% 1218px,#0000 97%,#000) 100% 0/51% 100% no-repeat;border-radius:26px;overflow:hidden}}
.h{{background:#0F1E33;color:#F5F3EE;height:128px;padding:0 48px;display:flex;align-items:center;justify-content:space-between;font:700 42px SG;letter-spacing:-1px}} .h b{{color:#FFC533}} .h span{{font:600 34px BC;letter-spacing:3px;color:#FFC533}}
.k{{font:600 29px BC;letter-spacing:2.5px;color:#6B7688}}
.v{{font:700 50px/1.05 CP;letter-spacing:-1.5px;margin-top:2px}}
.r{{display:flex;justify-content:space-between;align-items:flex-end;padding:38px 48px 0}}
.kod{{font:700 190px/.84 BC;letter-spacing:-2px}}
</style>"""
H=CSS+f"""<body><div class="b">
<div class="h"><div>ucuzbilet<b>ankara</b></div><span>UÇAK BİLETİ</span></div>
<div style="height:206px;padding:36px 48px 0;text-align:right"><div class="k">YOLCU</div><div class="v">SEN</div><div class="k" style="margin-top:14px">KOLTUK</div><div class="v">CAM KENARI</div></div>
<div class="r" style="align-items:center"><div><div class="k">NEREDEN</div><div class="kod">{b['kod1']}</div><div style="font:700 66px/1 BC;letter-spacing:1px;margin-top:18px">{b['sehir1']}</div></div>
<div style="text-align:center;margin-top:-30px"><svg width="150" height="120" viewBox="0 0 24 24" style="display:block"><path fill="#FFC533" stroke="#13233B" stroke-width=".5" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z" transform="rotate(90 12 12)"/></svg><div class="k" style="color:#13233B;font-size:33px;margin-top:4px">DİREKT</div></div>
<div style="text-align:right"><div class="k">NEREYE</div><div class="kod">{b['kod2']}</div><div style="font:700 66px/1 BC;letter-spacing:1px;margin-top:18px">{b['sehir2']}</div></div></div>
<div style="margin:20px 48px 0;border-top:3px solid #13233B"></div>
<div class="r" style="padding-top:22px"><div><div class="k">GİDİŞ</div><div class="v">{b['gidis']}</div></div><div style="text-align:right"><div class="k">DÖNÜŞ</div><div class="v">{b['donus']}</div></div></div>
<div class="r" style="padding-top:20px"><div><div class="k">HAVAYOLU</div><div class="v">{b['hava']}</div></div></div>
<div style="padding:24px 48px 0"><div class="k">KİŞİ BAŞI</div><div style="font:700 218px/.86 BC;letter-spacing:-5px;white-space:nowrap;margin-top:4px">{b['fiyat']}<span style="font-size:110px;letter-spacing:-1px;margin-left:16px">TL</span><span style="display:inline-block;font-size:52px;line-height:.98;letter-spacing:.5px;margin-left:22px">GİDİŞ<br>DÖNÜŞ</span></div></div>
<div style="position:absolute;left:44px;right:44px;top:1216px;border-top:5px dashed #B9B2A3"></div>
<div style="position:absolute;left:48px;right:48px;top:1248px;text-align:{'left' if b.get('vizesiz') else 'center'}"><div style="font:172px/1 BR;white-space:nowrap;transform:scale({'.56' if b.get('vizesiz') else '1.0'},1.15);transform-origin:top {'left' if b.get('vizesiz') else 'center'};height:128px;overflow:hidden">*{b['barkod']}*</div><div style="font:700 33px CP;margin-top:20px;letter-spacing:0;color:#6B7688">{b['alt']}</div></div>
</div>"""
D=CSS+f"""<body style="width:1300px;padding:30px"><div style="display:inline-block;border:13px solid #C6212B;border-radius:26px;padding:6px 10px;color:#C6212B"><div style="border:4px solid #C6212B;border-radius:16px;padding:20px 34px 2px;text-align:center"><div style="font:128px/1 BO;letter-spacing:2px;white-space:nowrap">{b['damga']}</div></div></div>"""
Y=CSS+f"""<body style="width:520px"><svg width="520" height="520" viewBox="0 0 520 520" style="display:block"><defs><path id="u" d="M 88 260 A 172 172 0 0 1 432 260"/><path id="a" d="M 66 260 A 194 194 0 0 0 454 260"/><mask id="m"><rect width="520" height="520" fill="#fff"/><rect x="14" y="196" width="492" height="128" fill="#000"/></mask></defs>
<g fill="none" stroke="#1D4FB4" mask="url(#m)"><circle cx="260" cy="260" r="224" stroke-width="14"/><circle cx="260" cy="260" r="146" stroke-width="5"/></g>
<g fill="#1D4FB4" style="font:700 54px BC;letter-spacing:5px"><text><textPath href="#u" startOffset="50%" text-anchor="middle">DİREKT UÇUŞ</textPath></text><text><textPath href="#a" startOffset="50%" text-anchor="middle">ANKARA · ESB</textPath></text></g>
<g transform="translate(260 158) scale(2.5) rotate(90) translate(-12 -12)"><path fill="#1D4FB4" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></g>
<g fill="#1D4FB4"><circle cx="222" cy="362" r="6"/><circle cx="260" cy="366" r="8"/><circle cx="298" cy="362" r="6"/></g>
<rect x="21" y="203" width="478" height="114" rx="14" fill="none" stroke="#1D4FB4" stroke-width="10"/>
<text x="260" y="283" text-anchor="middle" textLength="440" lengthAdjust="spacingAndGlyphs" fill="#1D4FB4" style="font:66px BO">{b['muhur']}</text></svg>"""
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n,h,w,hh in(('bilet',H,860,1470),('damga',D,1300,330),('muhur',Y,520,520)):
        pg=br.new_page(viewport={'width':w,'height':hh},device_scale_factor=2); f=B/'_ov'/f'{n}.html'; f.write_text('<!doctype html><meta charset=utf-8>'+h,encoding='utf-8')
        pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(B/'bilet'/f'{n}.png'),omit_background=True)
    br.close()
from PIL import Image
im=Image.open(B/'bilet/damga.png'); im.crop(im.getbbox()).save(B/'bilet/damga.png')   # metin uzunluğundan bağımsız: boşluklar kırpılır
