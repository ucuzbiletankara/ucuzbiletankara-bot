"""'Telefon ekran kaydı' formatında Reels girişi üretir (kullanıcı isteği, 6 Ara 2026).

Akış: hikâye (uçak klibi) → uygulama değiştirici → Hesap Makinesi (gidiş + dönüş = toplam)
→ Arama (rota sorgusu + uçuş kartı) → Galeri (şehir fotoğrafları, ilki tam ekrana açılır).
Marka/logo taklidi yok: uygulamalar jenerik ("Hesap Makinesi", "Arama", "Galeri").

Kullanım (python):
    import telefon_reels as t
    t.main(pick, story_mp4, gallery_imgs, out_mp4, fonts_css, chrome)
Çıktı: 1080x1920, 30 fps, sessiz giriş videosu (~12 sn). Süreler TIMES'ta.
"""
import json
import subprocess
import tempfile
from pathlib import Path

FPS = 30
# Hikâye başlığındaki profil resmi = hesabın gerçek profil resmi (kullanıcı isteği, 8 Ara)
PROFIL = Path(__file__).resolve().parent.parent / "assets" / "profil.png"
# saniye: hikâye, geçiş1, hesap, geçiş2, arama, geçiş3, galeri
TIMES = {"story": 2.8, "sw1": 0.8, "calc": 5.0, "sw2": 0.8, "search": 3.0, "sw3": 0.8, "gal": 1.4}
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def tl(n):
    return f"{int(round(n)):,}".replace(",", ".")


def dt(s):
    y, m, d = map(int, s.split("-"))
    return f"{d} {AYLAR[m - 1]}"


def run(cmd):
    subprocess.run(cmd, check=True)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8">%(fonts)s<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:Inter,sans-serif;color:#fff}
#bg{position:absolute;inset:-60px;background-size:cover;background-position:center;filter:blur(40px) brightness(.45)}
.card{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:50%% 50%%;background:#000}
.app{position:absolute;left:0;top:-92px;display:flex;align-items:center;gap:16px;font-size:34px;font-weight:600;opacity:0;white-space:nowrap}
.ico{width:58px;height:58px;border-radius:15px;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:800}
.sb{position:absolute;left:0;right:0;top:0;height:120px;display:flex;justify-content:space-between;align-items:center;padding:30px 70px 0;font-size:40px;font-weight:600;z-index:5}
.sb .r{display:flex;gap:16px;align-items:center}
.bars{display:flex;gap:5px;align-items:flex-end}.bars i{display:block;width:8px;background:#fff;border-radius:2px}
.bat{width:62px;height:30px;border:3px solid rgba(255,255,255,.6);border-radius:9px;padding:3px}.bat b{display:block;height:100%%;width:78%%;background:#fff;border-radius:4px}
/* hikâye */
#story #simg{width:100%%;height:100%%;object-fit:cover}
.prog{position:absolute;left:24px;right:24px;top:150px;height:6px;background:rgba(255,255,255,.35);border-radius:3px}.prog b{display:block;height:100%%;width:70%%;background:#fff;border-radius:3px}
.who{position:absolute;left:30px;top:262px;display:flex;align-items:center;gap:18px;font-size:34px;font-weight:700;text-shadow:0 2px 8px rgba(0,0,0,.5)}
#story .who .av{width:78px;height:78px;border-radius:50%%;object-fit:cover;display:block;flex:none}
.who span{font-weight:400;opacity:.8}
.msg{position:absolute;left:30px;right:150px;bottom:70px;height:96px;border:3px solid rgba(255,255,255,.7);border-radius:48px;font-size:34px;padding:26px 40px;color:rgba(255,255,255,.85)}
.hrt{position:absolute;right:46px;bottom:86px;font-size:60px}
/* hesap */
#calc{background:#000}
.disp{position:absolute;right:80px;left:80px;top:400px;text-align:right}
.disp .ex{font-size:64px;color:#9a9a9a;height:80px}
.disp .res{font-size:180px;font-weight:300;letter-spacing:-4px;line-height:1.1}
.keys{position:absolute;left:50px;right:50px;bottom:110px;display:grid;grid-template-columns:repeat(4,1fr);gap:28px}
.k{height:196px;border-radius:98px;background:#333;display:flex;align-items:center;justify-content:center;font-size:86px;font-weight:500}
.k.l{background:#a5a5a5;color:#000}.k.o{background:#ff9f0a}.k.z{grid-column:span 2;justify-content:flex-start;padding-left:80px}
.k.on{filter:brightness(1.5)}.k.o.on{background:#fff;color:#ff9f0a;filter:none}
/* arama */
#search{background:#101114}
.bar{position:absolute;left:50px;right:50px;top:330px;height:120px;border-radius:60px;background:#2a2b30;display:flex;align-items:center;gap:26px;padding:0 44px;font-size:42px}
.bar .cur{display:inline-block;width:4px;height:52px;background:#5aa0ff;vertical-align:middle;margin-left:4px}
.res{opacity:1}
.rtitle{position:absolute;left:60px;top:500px;font-size:34px;color:#9aa0a8;font-weight:600}
.fc{position:absolute;left:50px;right:50px;top:560px;background:#fff;border-radius:34px;overflow:hidden;color:#0F1E33}
.fc .hd{background:#0F1E33;color:#fff;display:flex;justify-content:space-between;align-items:center;padding:40px 50px}
.fc .code{font-size:96px;font-weight:800;color:#FFC533;line-height:1}
.fc .lbl{font-size:26px;font-weight:700;letter-spacing:2px;color:#9FB0C8}
.fc .sub{font-size:28px;color:#C9D3E1;margin-top:6px}
.fc .leg{display:flex;align-items:center;gap:30px;padding:34px 50px;border-top:2px solid #E6EAF0}
.fc .leg .t{font-size:64px;font-weight:800}
.fc .leg .d{font-size:26px;font-weight:700;color:#4A5A72;width:150px;line-height:1.3}
.fc .leg .mid{flex:1;text-align:center;font-size:26px;color:#4A5A72;font-weight:600;border-bottom:3px dashed #C9D3E1;padding-bottom:10px}
.fc .ft{display:flex;justify-content:space-between;align-items:center;background:#FFC533;padding:34px 50px;font-size:32px;font-weight:700}
.fc .ft .p{font-size:64px;font-weight:800}
.chips{position:absolute;left:50px;top:1500px;display:flex;gap:20px;flex-wrap:wrap;right:50px}
.chip{background:#2a2b30;border-radius:40px;padding:20px 34px;font-size:32px;font-weight:600;color:#dfe3ea}
/* galeri */
#gal{background:#000}
.gt{position:absolute;left:50px;top:300px;font-size:76px;font-weight:800}
.gs{position:absolute;left:50px;top:400px;font-size:34px;color:#9aa0a8}
.grid{position:absolute;left:0;right:0;top:480px;display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.grid div{aspect-ratio:3/4;background-size:cover;background-position:center}
#zoom{position:absolute;background-size:cover;background-position:center;display:none}
</style></head><body>
<div id="bg"></div>
<div class="card" id="story"><img id="simg">%(sb)s<div class="prog"><b></b></div>
 <div class="who"><img class="av" src="%(profil)s">ucuzbiletankara <span>9 dk</span></div><div class="msg">Mesaj gönder…</div><div class="hrt">♡</div>
 <div class="app"><img class="ico" src="%(profil)s" style="border-radius:50%%">ucuzbiletankara</div></div>
<div class="card" id="calc">%(sb)s<div class="disp"><div class="ex" id="ex"></div><div class="res" id="res">0</div></div>
 <div class="keys">%(keys)s</div>
 <div class="app"><div class="ico" style="background:#ff9f0a">±</div>Hesap Makinesi</div></div>
<div class="card" id="search">%(sb)s<div class="bar">🔍 <span id="q"></span><span class="cur"></span></div>
 <div id="resbox" style="opacity:0"><div class="rtitle">EN UCUZ DİREKT UÇUŞ</div>%(fc)s
 <div class="chips"><div class="chip">Aktarmasız</div><div class="chip">%(days)s</div><div class="chip">%(airline)s</div></div></div>
 <div class="app"><div class="ico" style="background:#2f6fed">🔍</div>Arama</div></div>
<div class="card" id="gal">%(sb)s<div class="gt">Galeri</div><div class="gs">%(city)s · %(n)s fotoğraf</div><div class="grid">%(grid)s</div>
 <div class="app"><div class="ico" style="background:linear-gradient(135deg,#ff5f6d,#ffc371,#47c9ff)">❀</div>Galeri</div></div>
<div id="zoom"></div>
<script>
const Q=%(query)s, CARDS=['story','calc','search','gal'], LEGS=%(legs)s, TOTAL=%(total)s, TLBL=%(tlbl)s;
function lerp(a,b,t){return a+(b-a)*t}
function ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2}
function clamp(t){return Math.max(0,Math.min(1,t))}
// tek bir kart tam ekran
function full(id){CARDS.forEach(c=>{const e=document.getElementById(c);e.style.display=c==id?'block':'none';e.style.transform='none';e.style.borderRadius='0';e.querySelector('.app').style.opacity=0})}
// geçiş: a kartı küçülür, sola kayar; b kartı sağdan gelir ve büyür
function sw(a,b,t){
  const s1=ease(clamp(t/0.3)), m=ease(clamp((t-0.25)/0.5)), s2=ease(clamp((t-0.75)/0.25));
  const sc=lerp(1,0.74,s1)*(1-s2)+lerp(0.74,1,s2)*s2, gap=1080*0.74+60;
  CARDS.forEach(c=>document.getElementById(c).style.display='none');
  [[a,0],[b,1]].forEach(([id,i])=>{const e=document.getElementById(id);e.style.display='block';
    const x=(i-m)*gap*(s2>0?1:1); const s=(i==1)?sc:(s2>0?0.74:sc);
    e.style.transform=`translateX(${x}px) scale(${s})`;e.style.borderRadius=`${lerp(0,70,s1)*(1-s2)}px`;
    e.style.overflow='visible';e.querySelector('.app').style.opacity=(1-s2)*s1;e.style.clipPath=`inset(0 round ${lerp(0,70,s1)*(1-s2)}px)`;});
}
function typed(v,k){return v.slice(0,Math.max(1,Math.ceil(v.length*k)))}
function press(id){const e=document.getElementById(id);if(e)e.classList.add('on')}
function calc(t,T){full('calc');const ex=document.getElementById('ex'),r=document.getElementById('res');
  document.querySelectorAll('.k').forEach(k=>k.classList.remove('on'));
  if(LEGS){const g=LEGS[0],d=LEGS[1];
    if(t<0.3){ex.textContent='';r.textContent='0'}
    else if(t<1.5){ex.textContent='Gidiş';r.textContent=typed(g,(t-0.3)/0.9)}
    else if(t<1.9){ex.textContent='Gidiş '+g+' +';r.textContent=g;press('kplus')}
    else if(t<3.2){ex.textContent='Gidiş '+g+' + Dönüş';r.textContent=typed(d,(t-1.9)/0.9)}
    else if(t<3.5){ex.textContent=g+' + '+d+' =';r.textContent=d;press('keq')}
    else {ex.textContent=g+' + '+d+' =';r.textContent=TOTAL+' TL'}}
  else {if(t<0.3){ex.textContent='';r.textContent='0'}
    else if(t<2.4){ex.textContent=TLBL+' bilet';r.textContent=typed(TOTAL,(t-0.3)/1.6)}
    else if(t<2.7){ex.textContent=TLBL+' bilet =';r.textContent=TOTAL;press('keq')}
    else {ex.textContent=TLBL+' toplam';r.textContent=TOTAL+' TL'}}}
function search(t,T){full('search');const n=Math.floor(clamp(t/1.1)*Q.length);document.getElementById('q').textContent=Q.slice(0,n);
  document.getElementById('resbox').style.opacity=clamp((t-1.25)/0.35)}
function gal(t,T){full('gal');const z=document.getElementById('zoom'),f=document.querySelector('.grid div'),k=ease(clamp((t-0.55)/0.6));
  if(k<=0){z.style.display='none';return}const r=f.getBoundingClientRect();z.style.display='block';z.style.backgroundImage=f.style.backgroundImage;
  z.style.left=lerp(r.left,0,k)+'px';z.style.top=lerp(r.top,0,k)+'px';z.style.width=lerp(r.width,1080,k)+'px';z.style.height=lerp(r.height,1920,k)+'px'}
function frame(name,t,T){document.getElementById('zoom').style.display='none';
  if(name=='story'){full('story')}
  else if(name=='sw1'){sw('story','calc',t/T)} else if(name=='sw1s'){sw('story','search',t/T)} else if(name=='calc'){calc(t,T)}
  else if(name=='sw2'){calc(9,9);sw('calc','search',t/T)} else if(name=='search'){search(t,T)}
  else if(name=='sw3'){search(9,9);sw('search','gal',t/T)} else if(name=='gal'){gal(t,T)}}
</script></body></html>"""


def build_html(p, gallery, story_still, fonts, legs=None):
    sb = ('<div class="sb"><div>12:07</div><div class="r"><div class="bars"><i style="height:12px"></i><i style="height:18px"></i>'
          '<i style="height:24px"></i><i style="height:30px"></i></div><div>5G</div><div class="bat"><b></b></div></div></div>')
    keys = "".join(
        f'<div class="k {c}"{(" id=" + chr(34) + i + chr(34)) if i else ""}>{t}</div>' for t, c, i in [
            ("AC", "l", ""), ("±", "l", ""), ("%", "l", ""), ("÷", "o", ""),
            ("7", "", ""), ("8", "", ""), ("9", "", ""), ("×", "o", ""),
            ("4", "", ""), ("5", "", ""), ("6", "", ""), ("−", "o", "kminus"),
            ("1", "", ""), ("2", "", ""), ("3", "", ""), ("+", "o", "kplus"),
            ("0", "z", ""), (",", "", ""), ("=", "o", "keq")])
    rt = p.get("format") == "rt"
    from datetime import date
    days = (date.fromisoformat(p["ret_date"]) - date.fromisoformat(p["out_date"])).days + 1 if rt else None
    leg = lambda lbl, d, a, b, f, t: (f'<div class="leg"><div class="d">{lbl}<br>{d}</div><div class="t">{f}</div>'
                                      f'<div class="mid">Direkt · {a} → {b}</div><div class="t">{t}</div></div>')
    fc = (f'<div class="fc"><div class="hd"><div><div class="lbl">NEREDEN</div><div class="code">ESB</div><div class="sub">Ankara Esenboğa</div></div>'
          f'<div style="font-size:80px">✈️</div><div style="text-align:right"><div class="lbl">NEREYE</div><div class="code">{p["destination_airport"]}</div>'
          f'<div class="sub">{p["city_name"]}</div></div></div>'
          + leg("GİDİŞ", dt(p["out_date"]), "ESB", p["destination_airport"], p["out_dep_time"], p["out_arr_time"])
          + (leg("DÖNÜŞ", dt(p["ret_date"]), p["destination_airport"], "ESB", p["ret_dep_time"], p["ret_arr_time"]) if rt else "")
          + f'<div class="ft"><div>{p["airline_name"]} {p["flight_number"]}<br><span style="font-size:24px;font-weight:600">{"gidiş-dönüş" if rt else "tek yön"} · yerel saat</span></div>'
          f'<div class="p">{tl(p["price"])} TL</div></div></div>')
    # Hesap makinesi: iki bacağın o günlerdeki tek yön fiyatı biliniyorsa gidiş + dönüş = toplam;
    # bilinmiyorsa sadece gidiş-dönüş toplamı yavaşça yazılır. (Kullanıcı isteği: "normal fiyat/şu kadar ucuz" yok.)
    total = p["price"]
    if legs:
        total = legs[0] + legs[1]
    grid = "".join(f'<div style="background-image:url(\'{Path(g).as_uri()}\')"></div>' for g in gallery[:12])
    html = PAGE % dict(profil=PROFIL.as_uri(), fonts=fonts, sb=sb, keys=keys, fc=fc, days=(f"{days} gün" if days else "Tek yön"), airline=p["airline_name"], city=p["city_name"],
                       n=len(gallery), grid=grid, query=json.dumps(f"ankara {p['city_name'].lower()} direkt uçuş"),
                       legs=json.dumps([tl(legs[0]), tl(legs[1])] if legs else None), total=json.dumps(tl(total)), tlbl=json.dumps('Gidiş + dönüş' if rt else 'Tek yön'))
    html = html.replace('<img id="simg">', f'<img id="simg" src="{Path(story_still).as_uri()}">')
    html = html.replace('<div id="bg"></div>', f'<div id="bg" style="background-image:url(\'{Path(story_still).as_uri()}\')"></div>')
    return html, total


def main(pick, story_mp4, gallery, out_mp4, fonts="", chrome=None, story_ss=0.0, legs=None, story_dur=None, story_ui=True, calc=True):
    """story_ui=False: açılış hazır bir sahne (ör. yeşil ekran kedi) — hikâye arayüzü eklenmez.
    calc=False: hesap makinesi atlanır (kullanıcı 15 Ara), fiyat bilet kartında görünür."""
    from playwright.sync_api import sync_playwright
    tmp = Path(tempfile.mkdtemp(prefix="tel_"))
    T = dict(TIMES)
    if story_dur:
        T["story"] = story_dur
    # 1) hikâye videosu (dikey kaynak, büyütme yok) + son kare
    st = tmp / "story.mp4"
    run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(story_ss), "-t", str(T["story"]), "-i", story_mp4, "-an", "-vf",
         "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "14", str(st)])
    still = tmp / "still.png"
    run(["ffmpeg", "-loglevel", "error", "-y", "-sseof", "-0.1", "-i", str(st), "-frames:v", "1", str(still)])
    html, total = build_html(pick, gallery, still, fonts, legs)
    (tmp / "p.html").write_text(html, encoding="utf-8")
    fr = tmp / "fr"
    fr.mkdir()
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto((tmp / "p.html").as_uri())
        pg.wait_for_timeout(400)
        # hikâye arayüzü katmanı (şeffaf) — videonun üstüne bindirilir
        pg.evaluate("full('story');document.getElementById('simg').style.visibility='hidden';document.getElementById('story').style.background='transparent';document.body.style.background='transparent';document.getElementById('bg').style.display='none'")
        pg.screenshot(path=str(tmp / "story_ui.png"), omit_background=True)
        if not story_ui:  # hazır açılış sahnesi: geçişteki kartta hikâye arayüzü görünmesin
            pg.evaluate("document.querySelectorAll('#story .prog,#story .who,#story .msg,#story .hrt,#story .sb').forEach(e=>e.style.display='none')")
        pg.evaluate("document.getElementById('simg').style.visibility='visible';document.getElementById('story').style.background='#000';document.body.style.background='#000';document.getElementById('bg').style.display='block'")
        i = 0
        seqn = ["sw1", "calc", "sw2", "search", "sw3", "gal"] if calc else ["sw1s", "search", "sw3", "gal"]
        T["sw1s"] = T["sw1"]
        for name in seqn:
            n = int(round(T[name] * FPS))
            for f in range(n):
                pg.evaluate(f"frame('{name}',{f / FPS},{T[name]})")
                pg.screenshot(path=str(fr / f"{i:05d}.png"))
                i += 1
        b.close()
    seq = tmp / "seq.mp4"
    run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "30", "-i", str(fr / "%05d.png"), "-vf", "format=yuv420p",
         "-c:v", "libx264", "-crf", "14", str(seq)])
    sto = tmp / "story_ui.mp4"
    if story_ui:
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(st), "-i", str(tmp / "story_ui.png"), "-filter_complex",
             "[0][1]overlay=0:0,format=yuv420p", "-c:v", "libx264", "-crf", "14", str(sto)])
    else:
        sto = st
    (tmp / "l.txt").write_text(f"file '{sto}'\nfile '{seq}'\n")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "l.txt"), "-c", "copy", out_mp4])
    return {"total": total, "dur": T["story"] + sum(T[n] for n in seqn)}
