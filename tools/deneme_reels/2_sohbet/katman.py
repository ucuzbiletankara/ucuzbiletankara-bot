"""Sohbet balonları ve yazılar: her biri şeffaf PNG."""
import sys; sys.path[:0]=['/home/claude/ucuzbiletankara-bot/tools']
from pathlib import Path
import kullanici_reels as k
from playwright.sync_api import sync_playwright
G='/home/claude/sabit/gf/ofl'; W=Path('/home/claude/sohbet/_ov'); W.mkdir(exist_ok=True)
F=f"""<style>@font-face{{font-family:Poppins;font-style:italic;font-weight:900;src:url('{Path(G+'/poppins/Poppins-BlackItalic.ttf').as_uri()}')}}
@font-face{{font-family:Poppins;font-style:italic;font-weight:800;src:url('{Path(G+'/poppins/Poppins-ExtraBoldItalic.ttf').as_uri()}')}}
@font-face{{font-family:SG;font-weight:300 700;src:url('{Path(G+'/spacegrotesk/SpaceGrotesk[wght].ttf').as_uri()}')}}
.x{{position:absolute;font-family:SG,'Noto Color Emoji';box-sizing:border-box}}
.b{{position:absolute;top:300px;max-width:920px;white-space:nowrap;border-radius:44px;padding:18px 34px 20px;font:600 52px/1.2 SG,'Noto Color Emoji';color:#0F1E33;box-shadow:0 8px 24px rgba(0,0,0,.28);letter-spacing:-.5px}}
.ben{{right:36px;background:#FFC533;border-bottom-right-radius:12px}} .o{{left:132px;background:#fff;border-bottom-left-radius:12px}}
.ad{{display:block;font-size:31px;line-height:38px;font-weight:700;letter-spacing:0}}
.av{{position:absolute;left:32px;bottom:0;width:84px;height:84px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 42px SG;color:#fff;box-shadow:0 6px 16px rgba(0,0,0,.28)}}</style>"""
q="'"; Y=lambda t:f'<span style="color:#FFC533">{t}</span>'
RENK={'Mert':'#7A3FF2','Can':'#2B7DE0'}
def balon(kim,t):
    if kim=='Ben': return f'<div class="b ben">{t}</div>'
    return f'<div style="position:absolute;top:300px;left:0;width:1080px"><div style="position:relative;display:inline-block;padding-left:132px"><div class="b o" style="position:relative;top:0;left:0"><span class="ad" style="color:{RENK[kim]}">{kim}</span>{t}</div><div class="av" style="background:{RENK[kim]}">{kim[0]}</div></div></div>'
KART=('<div style="display:flex;align-items:center;gap:26px;padding:8px 6px 6px;width:640px"><div style="width:128px;height:128px;border-radius:50%;background:#0F1E33;display:flex;align-items:center;justify-content:center;font-size:66px;flex:none">✈️</div>'
 '<div><div style="font-size:46px;font-weight:700;letter-spacing:-1px">ucuzbilet<span style="color:#D79300">ankara</span></div><div style="font-size:33px;line-height:42px;font-weight:500;color:#46536a">Ankara’dan direkt<br>ucuz yurt dışı uçuşları</div></div></div>')
MSG=[('m1','Ben',f"Akşam Tunalı{q}da kahve? ☕"),('m2','Can',"Ben varım"),('m3','Mert',f"Gelemem, Budapeşte{q}deyim 😅"),('m4','Can',"NE"),('m5','Ben',f"Dün Kızılay{q}daydın??"),
 ('m6','Mert',f"Ankara{q}dan direkt, 2,5 saat ✈️"),('m7','Can',"Zengin mi oldun oğlum 😂"),('m8','Mert','Gidiş-dönüş <span style="background:#FFC533;border-radius:16px;padding:0 16px;font-weight:700;font-size:62px">3.268 TL</span>'),('m9','Ben',"Yalan söyleme 😳"),('m10','Can',"Kanıt at"),
 ('m12','Ben',"Nereden buluyorsun bunları??"),('m13','Mert',KART),('m14','Mert',f"Her gün 12:00{q}de atıyorlar 🔔"),('m15','Can',"Takip ettim bile"),('m16','Ben',"Kahve iptal.<br>Pasaportum nerede 😂")]
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
        def shot(n,body):
            f=W/f'{n}.html'; f.write_text(k.page(body,F),encoding='utf-8'); pg.goto(f.as_uri(),wait_until='load'); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(W/f'{n}.png'),omit_background=True)
        for n,kim,t in MSG: shot(n,balon(kim,t))
        # Ece'nin attığı video için boş çerçeve + yazıyor balonu
        for i in range(3):
            d=''.join(f'<span style="width:22px;height:22px;border-radius:50%;background:{"#0F1E33" if j==i else "#b9c0cb"};display:inline-block;margin:0 7px"></span>' for j in range(3)); shot(f'yaz{i}',balon('Mert',f'<span style="display:inline-block;height:44px">{d}</span>'))
        for n,ad in (('bas1','Ankara Tayfa ☕'),('bas2','Budapeşte Tayfa ✈️')):
            shot(n,f'<div class="x" style="left:36px;top:196px;width:1008px;height:132px;border-radius:44px;background:rgba(15,30,51,.95);box-shadow:0 10px 30px rgba(0,0,0,.35)"></div>'
              f'<div class="x" style="left:58px;top:214px;width:96px;height:96px;border-radius:50%;background:#FFC533;display:flex;align-items:center;justify-content:center;font-size:54px">{ad.split()[-1]}</div>'
              f'<div class="x" style="left:180px;top:212px;color:#fff;font-size:48px;font-weight:700;letter-spacing:-1px">{" ".join(ad.split()[:-1])}</div><div class="x" style="left:180px;top:270px;color:#aebbd0;font-size:32px;font-weight:500">Mert, Can, Sen</div>')
        shot('sis','<div class="x" style="left:0;top:300px;width:1080px;text-align:center"><span style="display:inline-block;background:rgba(15,30,51,.9);color:#fff;border-radius:30px;padding:14px 32px;font-size:36px;line-height:46px;font-weight:600">Can, grubun adını<br><span style="color:#FFC533">“Budapeşte Tayfa ✈️”</span> yaptı</span></div>')
        for n,top,px,t in (('kanca',372,84,f"Kahveye çağırdım,<br>{Y('cevaba bak')} 😳"),('son',560,92,f"{Y('Takip et,')}<br>sıradaki sen ol ✈️")):
            shot(n,f'<div class="wrap" style="top:{top}px"><div class="cap" style="font-size:{px}px;white-space:nowrap;max-width:none">{t}</div></div>')
        shot('marka','<div class="x" style="left:0;top:420px;width:1080px;text-align:center;font-size:76px;font-weight:700;letter-spacing:-2px;color:#fff;text-shadow:0 4px 20px rgba(0,0,0,.6)">ucuzbilet<span style="color:#FFC533">ankara</span></div>')
        shot('not','<div class="x" style="left:0;top:800px;width:1080px;text-align:center;font-size:38px;line-height:50px;font-weight:600;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.8)">Sohbet kurgu, fiyat gerçek 😉<br><span style="font-weight:500;font-size:34px">3.268 TL · 23 Aralık’ta paylaştık</span></div>')
        shot('konum','<div class="x" style="left:44px;top:196px;background:rgba(15,30,51,.9);color:#fff;border-radius:40px;padding:14px 32px;font-size:42px;font-weight:700"><span style="color:#c9b0ff">Mert</span> · Budapeşte 📍</div>')
        shot('t1',balon('Can','Şaka mı bu 😭')); shot('t2',balon('Ben','Gerçekten oradaymış 😳'))
        shot('oynat','<div class="x" style="left:400px;top:400px;width:130px;height:130px;border-radius:50%;background:rgba(15,30,51,.72);display:flex;align-items:center;justify-content:center"><div style="width:0;height:0;border-left:50px solid #fff;border-top:31px solid transparent;border-bottom:31px solid transparent;margin-left:14px"></div></div>')
        b.close()
