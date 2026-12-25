"""Yazı ve telefon katmanlarını şeffaf PNG olarak çizer."""
import sys; sys.path[:0]=['/home/claude/ucuzbiletankara-bot/tools']
from pathlib import Path
import kullanici_reels as k
from playwright.sync_api import sync_playwright
G='/home/claude/sabit/gf/ofl'; W=Path('/home/claude/den/_ov'); W.mkdir(exist_ok=True)
F=f"""<style>@font-face{{font-family:Poppins;font-style:italic;font-weight:900;src:url('{Path(G+'/poppins/Poppins-BlackItalic.ttf').as_uri()}')}}
@font-face{{font-family:Poppins;font-style:italic;font-weight:800;src:url('{Path(G+'/poppins/Poppins-ExtraBoldItalic.ttf').as_uri()}')}}
@font-face{{font-family:'Space Grotesk';font-weight:300 700;src:url('{Path(G+'/spacegrotesk/SpaceGrotesk[wght].ttf').as_uri()}')}}
.p{{position:absolute;left:0;width:1080px;text-align:center;font-family:'Space Grotesk','Noto Color Emoji';color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.55),0 0 3px rgba(0,0,0,.5)}}
.bkart{{position:absolute;left:44px;width:992px;height:178px;border-radius:44px;background:rgba(250,248,243,.965);box-shadow:0 16px 44px rgba(0,0,0,.42);font-family:'Space Grotesk','Noto Color Emoji';color:#0F1E33;box-sizing:border-box;padding:22px 34px 0 172px}}
.ic{{position:absolute;left:30px;top:33px;width:112px;height:112px;border-radius:28px;background:#0F1E33;display:flex;align-items:center;justify-content:center;font-size:62px}}
.t1{{font-size:28px;font-weight:600;color:#5c6675;display:flex;justify-content:space-between}}
.t2{{font-size:55px;font-weight:700;letter-spacing:-1.5px;display:flex;justify-content:space-between;line-height:66px;white-space:nowrap}}
.t2 b{{background:#FFC533;border-radius:16px;padding:0 18px;font-weight:700}}
.t3{{font-size:29px;font-weight:500;color:#3a4659;line-height:36px}}
.chips{{position:absolute;left:44px;width:992px;display:flex;justify-content:space-between}}
.c{{width:130px;height:52px;border-radius:26px;display:flex;align-items:center;justify-content:center;font:700 29px 'Space Grotesk';color:#fff;background:rgba(12,20,34,.55)}}
.on{{background:#FFC533;color:#0F1E33}}</style>"""
Y=lambda t:f'<span style="color:#FFC533">{t}</span>'
YAZI={'s1':(760,70,f"Ankara'nın en güzel yanı<br>{Y(chr(304)+'stanbul'+chr(39)+'a dönüşüymüş')} 🙄"),
 's2':(760,67,f"Çünkü {Y('saat 12:00')+chr(39)}de<br>ne olduğunu bilmiyorlar 👀"),
 's5a':(760,80,f"Her gün saat 12:00'de<br>{Y('1 ucuz yurt dışı bileti')} ✈️"),
 's5b':(760,76,f"Ankara'dan direkt,<br>{Y(chr(304)+'stanbul'+chr(39)+'a uğramadan')} 😌"),
 's6':(640,80,f"Yarın hangi şehir? 👀<br>{Y('Takip et,')} 12:00'de gör"),
 's7':(760,64,f"Şimdi tekrar soralım:<br>{Y('Ankara'+chr(39)+'nın en güzel yanı?')} 😏")}
GUN=[('ssh','19 Aralık Cumartesi','Şarm El-Şeyh 🇪🇬','7.794 TL','gidiş-dönüş'),('lis','20 Aralık Pazar','Lizbon 🇵🇹','9.979 TL','gidiş-dönüş'),
 ('otp','21 Aralık Pazartesi','Bükreş 🇷🇴','5.914 TL','gidiş-dönüş'),('ham','22 Aralık Salı','Hamburg 🇩🇪','3.463 TL','tek yön'),
 ('bud','23 Aralık Çarşamba','Budapeşte 🇭🇺','3.268 TL','gidiş-dönüş'),('bcn','24 Aralık Perşembe','Barselona 🇪🇸','9.616 TL','gidiş-dönüş'),
 ('par','25 Aralık Cuma','Paris 🇫🇷','4.183 TL','tek yön')]
KISA=['Cmt','Paz','Pzt','Sal','Çar','Per','Cum']
def card(sehir,fiyat,alt,top=372): return (f'<div class="bkart" style="top:{top}px"><div class="ic">✈️</div><div class="t1"><span>ucuzbiletankara</span><span>şimdi</span></div>'
  f'<div class="t2"><span>{sehir}</span><b>{fiyat}</b></div><div class="t3">{alt}</div></div>')
def saat(s,gun): return f'<div class="p" style="top:262px"><span style="display:inline-flex;align-items:center;gap:22px;height:88px;padding:0 34px;border-radius:44px;background:rgba(12,20,34,.62);text-shadow:none"><span style="font-size:68px;font-weight:700;letter-spacing:-2px">{s}</span><span style="font-size:36px;font-weight:600">{gun}</span></span></div>'
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
        def shot(n,body):
            f=W/f'{n}.html'; f.write_text(k.page(body,F),encoding='utf-8'); pg.goto(f.as_uri(),wait_until='load'); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(W/f'{n}.png'),omit_background=True)
        shot('logo','<div class="brand">ucuzbilet<span>ankara</span></div>')
        for n,(top,px,t) in YAZI.items():
            assert top<=760; shot(n,f'<div class="wrap" style="top:{top}px"><div class="cap" style="font-size:{px}px;white-space:nowrap;max-width:none">{t}</div></div>')
        for s in ('11:59','12:00'): shot('buyuk_'+s.replace(':',''),f'<div class="p" style="top:300px;font-size:250px;font-weight:700;line-height:250px;letter-spacing:-10px">{s}</div>')
        shot('buyuk_gun','<div class="p" style="top:252px;font-size:46px;font-weight:600">19 Aralık Cumartesi</div>')
        for i,(n,g,s,f,a) in enumerate(GUN):
            shot('saat_'+n,saat('12:00',g)); shot('kart_'+n,card(s,f,f'Direkt · {a} · o günkü fiyat'))
        for i in range(8): shot(f'cip_{i}','<div class="chips" style="top:570px">'+''.join(f'<div class="c{" on" if j<i else ""}">{x}</div>' for j,x in enumerate(KISA))+'</div>')
        shot('saat_yarin',saat('11:59','Yarın')); shot('kart_yarin',card('??????? 🌍','?.??? TL','Direkt · Ankara çıkışlı'))
        b.close()
