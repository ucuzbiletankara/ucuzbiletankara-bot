"""Günlük postun eğlenceli Reels versiyonu (kullanıcı kararı, 30 Kasım: yarı otomatik — sistem üretir,
kullanıcı trend sesi ekleyip paylaşır).

Akış (~13 sn, 1080×1920, 30 fps):
  1. Kanca (1,6 sn)    – "Ankara'dan Londra'ya kaç TL'ye gidilir? 🤔" + en canlı fotoğraf, hızlı zoom
  2. Fiyat (2,2 sn)    – sayaç 0 → fiyat, "DİREKT ✈" damgası; tek yön fırsatta veriye dayalı "normalinden ~%X ucuz"
  3. Montaj (5×1,0 sn) – neden şimdi + 3 yer + yemek; emoji ve kısa yazı, sert kesmeler
  4. Bilet (2,2 sn)    – tarih, kalkış-varış saatleri, havayolu
  5. Çağrı (1,8 sn)    – "Kiminle gidersin? Ona gönder ✈️" + "Bilet linki profilde"
Müzik: kendi ürettiğimiz telifsiz döngü (kullanıcı paylaşırken trend sesle değiştirir).

Kullanım: python -m bot.reel <post_klasörü> <çıktı_klasörü>
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import wave
from datetime import date
from pathlib import Path

import numpy as np

W, H, FPS = 1080, 1920, 30
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY3 = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
FONTS_LINK = ('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800;900'
              '&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">')


# ---------------------------------------------------------------- yardımcılar
def tl(x) -> str:
    return f"{int(round(x)):,}".replace(",", ".") + " TL"


def dative(name: str) -> str:
    """Türkçe yönelme eki: Londra'ya, Kahire'ye, Viyana'ya, Berlin'e, Bakü'ye."""
    vowels = "aeıioöuüAEIİOÖUÜ"
    last = next((ch for ch in reversed(name) if ch in vowels), "a").lower()
    back = last in "aıou"
    suf = "a" if back else "e"
    return f"{name}'{'y' if name[-1] in vowels else ''}{suf}"


def short(d: str) -> str:
    x = date.fromisoformat(d)
    return f"{x.day} {AY3[x.month - 1]}"


def photo_score(path: Path) -> float:
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB").resize((160, 100)), dtype=float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    rg, yb = r - g, 0.5 * (r + g) - b
    colorful = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    return colorful * min(1.0, im.mean() / 255 / 0.45)


# ---------------------------------------------------------------- sahneler
def build(post_dir: Path, exclude=()) -> tuple[list[dict], dict]:
    d = json.loads((post_dir / "post.json").read_text(encoding="utf-8"))
    c, p = d["content"], d["pick"]
    city = p["city_name"]
    rt = p["format"] == "rt"
    items = c["sights_1"]["items"] + c["sights_2"]["items"]
    sights = [(f"sights_{1 + i // 4}_{i % 4}", it["name"]) for i, it in enumerate(items)]
    sights = [(k, n) for k, n in sights if (post_dir / f"{k}.jpg").exists() and k not in exclude]
    sights.sort(key=lambda x: -photo_score(post_dir / f"{x[0]}.jpg"))
    hero = sights[0][0] + ".jpg" if sights else "cover.jpg"
    S = []
    S.append(dict(kind="hook", dur=1.6, img=hero, l1=f"Ankara'dan {dative(city)}", l2="kaç TL'ye gidilir? 🤔"))
    note = ""
    if not rt and p.get("mode") == "firsat" and (p.get("discount") or 0) >= 0.15 and (p.get("samples") or 0) >= 10:
        note = f"Bu rotanın normal fiyatından ~%{round(p['discount'] * 100)} ucuz"
    S.append(dict(kind="price", dur=2.2, img=hero, price=p["price"], fmt="gidiş-dönüş" if rt else "tek yön", note=note))
    wn = c.get("why_now") or {}
    if (post_dir / "why_now.jpg").exists() and wn.get("subtitle"):
        S.append(dict(kind="snap", dur=1.0, img="why_now.jpg", tag="NEDEN ŞİMDİ?", text=f"📅 {wn['subtitle']}"))
    for k, n in sights[1:4]:
        S.append(dict(kind="snap", dur=1.0, img=f"{k}.jpg", tag="GEZ", text=f"📍 {n}"))
    if (post_dir / "food_0.jpg").exists():
        S.append(dict(kind="snap", dur=1.0, img="food_0.jpg", tag="YE", text=f"😋 {c['food']['items'][0]['name']}"))
    legs = [("GİDİŞ", short(p["out_date"]), p.get("out_dep_time"), p.get("out_arr_time"))]
    if rt:
        legs.append(("DÖNÜŞ", short(p["ret_date"]), p.get("ret_dep_time"), p.get("ret_arr_time")))
    S.append(dict(kind="ticket", dur=2.2, code=p.get("destination_airport", ""), city=city, price=tl(p["price"]),
                  fmt="gidiş-dönüş" if rt else "tek yön", legs=legs,
                  airline=f"{p.get('airline_name', '')} {p.get('flight_number', '')}".strip()))
    S.append(dict(kind="cta", dur=1.8))
    return S, d


CSS = """*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;background:#0F1E33;font-family:Inter,sans-serif;color:#F5F3EE}
.sc{position:absolute;inset:0;display:none;overflow:hidden}
.ph{position:absolute;inset:-4%;background-size:cover;background-position:center}
.blur{position:absolute;inset:-80px;background-size:cover;background-position:center;filter:blur(40px) brightness(.5)}
.dark{position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,30,51,.6),rgba(15,30,51,.15) 35%,rgba(15,30,51,.2) 60%,rgba(15,30,51,.9))}
.brand{position:absolute;top:150px;left:70px;font-family:'Space Grotesk',Inter;font-weight:700;font-size:36px;text-shadow:0 2px 12px rgba(0,0,0,.5)}
.brand span{color:#FFC533}
.pill{display:inline-block;background:#FFC533;color:#0F1E33;font-weight:900;font-size:34px;letter-spacing:2px;padding:10px 20px;border-radius:12px}
.white{display:inline-block;background:#fff;color:#0F1E33;font-weight:900;border-radius:20px;padding:16px 26px;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.card{position:absolute;left:60px;right:60px;top:420px;height:760px;border-radius:40px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.5)}
"""


def html_for(S: list[dict], base: Path, fonts: str) -> str:
    u = lambda f: (base / f).resolve().as_uri()
    parts = []
    for i, s in enumerate(S):
        k = s["kind"]
        if k == "hook":
            body = f"""<div class="ph" data-zoom="0.18" style="background-image:url('{u(s['img'])}')"></div><div class="dark"></div>
<div class="brand">ucuzbilet<span>ankara</span></div>
<div style="position:absolute;left:60px;right:140px;top:600px;display:flex;flex-direction:column;gap:22px;align-items:flex-start">
 <div class="white" data-pop="0" style="font-size:70px;line-height:1.05">{s['l1']}</div>
 <div class="white" data-pop="0.25" style="font-size:70px;line-height:1.05;background:#FFC533">{s['l2']}</div></div>"""
        elif k == "price":
            note = f'<div class="white" data-pop="1.4" style="font-size:40px;background:#fff">📉 {s["note"]}</div>' if s["note"] else ""
            body = f"""<div class="blur" style="background-image:url('{u(s['img'])}')"></div>
<div class="brand">ucuzbilet<span>ankara</span></div>
<div style="position:absolute;left:60px;right:140px;top:560px;display:flex;flex-direction:column;gap:26px;align-items:flex-start">
 <div class="pill" data-pop="0">ANKARA'DAN DİREKT ✈</div>
 <div data-count="{s['price']}" style="font-family:'Space Grotesk',Inter;font-weight:700;font-size:190px;line-height:1;color:#FFC533;letter-spacing:-6px;text-shadow:0 8px 40px rgba(0,0,0,.4)">0 TL</div>
 <div data-pop="1.1" style="font-size:52px;font-weight:800">{s['fmt']} · aktarmasız 😎</div>{note}</div>"""
        elif k == "snap":
            body = f"""<div class="blur" style="background-image:url('{u(s['img'])}')"></div>
<div class="brand">ucuzbilet<span>ankara</span></div>
<div class="card" data-whip="1"><div class="ph" data-zoom="0.12" style="background-image:url('{u(s['img'])}')"></div></div>
<div style="position:absolute;left:60px;right:140px;top:1230px;display:flex;flex-direction:column;gap:18px;align-items:flex-start">
 <div class="pill" data-pop="0.05">{s['tag']}</div>
 <div class="white" data-pop="0.12" style="font-size:62px;line-height:1.1">{s['text']}</div></div>"""
        elif k == "ticket":
            legs = "".join(f"""<div style="padding:24px 0;{'border-top:4px dashed #C9D3E1' if j else ''}">
<div style="font-size:28px;font-weight:800;letter-spacing:2px;color:#4A5A72">{a} · {b}</div>
<div style="font-family:'Space Grotesk',Inter;font-weight:700;font-size:78px;letter-spacing:-2px">{c_ or ''} → {d_ or ''}</div></div>"""
                           for j, (a, b, c_, d_) in enumerate(s["legs"]))
            body = f"""<div class="brand">ucuzbilet<span>ankara</span></div>
<div style="position:absolute;left:60px;right:140px;top:330px;display:flex;flex-direction:column;gap:28px">
 <div data-pop="0" style="font-family:'Space Grotesk',Inter;font-weight:700;font-size:96px;line-height:1;letter-spacing:-3px">ESB ✈ {s['code']}</div>
 <div data-pop="0.1" style="font-size:44px;font-weight:700;color:#FFC533">{s['city']} · {s['price']} · {s['fmt']}</div>
 <div data-slide="0.2" style="background:#F5F3EE;color:#0F1E33;border-radius:36px;padding:30px 46px">{legs}
  <div style="font-size:30px;font-weight:700;color:#4A5A72;padding-top:8px">{s['airline']} · yerel saat</div></div></div>"""
        else:  # cta
            body = """<div class="brand">ucuzbilet<span>ankara</span></div>
<div style="position:absolute;left:60px;right:140px;top:560px;display:flex;flex-direction:column;gap:36px;align-items:flex-start">
 <div data-pop="0" style="font-family:'Space Grotesk',Inter;font-weight:700;font-size:118px;line-height:.98;letter-spacing:-4px">Kiminle<br>gidersin? 👀</div>
 <div class="white" data-pop="0.3" style="font-size:66px;background:#FFC533">Ona gönder ✈️</div>
 <div data-pop="0.6" style="font-size:46px;font-weight:800">Bilet linki profilde 🔗</div></div>"""
        parts.append(f'<div class="sc" id="s{i}">{body}</div>')
    js = """<script>
const D=%s;
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
const back=x=>{x=Math.min(Math.max(x,0),1);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function fmt(n){return Math.round(n).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')+' TL'}
window.renderAt=function(t){let st=0;D.forEach((dur,i)=>{const el=document.getElementById('s'+i),lt=t-st;
 const on=lt>=0&&lt<dur;el.style.display=on?'block':'none';
 if(on){const k=lt/dur;
  el.querySelectorAll('[data-zoom]').forEach(z=>{z.style.transform='scale('+(1+parseFloat(z.dataset.zoom)*ease(k))+')'});
  el.querySelectorAll('[data-pop]').forEach(z=>{const x=(lt-parseFloat(z.dataset.pop))/.28;z.style.opacity=x>0?1:0;z.style.transform='scale('+(x>0?back(x):.5)+')';z.style.transformOrigin='left center'});
  el.querySelectorAll('[data-slide]').forEach(z=>{const x=ease((lt-parseFloat(z.dataset.slide))/.35);z.style.opacity=x;z.style.transform='translateY('+((1-x)*160)+'px)'});
  el.querySelectorAll('[data-whip]').forEach(z=>{const x=ease(lt/.22);z.style.transform='translateX('+((1-x)*900)+'px) rotate('+((1-x)*6)+'deg)'});
  el.querySelectorAll('[data-count]').forEach(z=>{const v=parseFloat(z.dataset.count),x=ease((lt-.15)/1.0);z.textContent=fmt(v*x);
     z.style.transform='scale('+(x>=1?1+0.06*Math.max(0,1-(lt-1.15)/.25):1)+')';z.style.transformOrigin='left center'});
 }st+=dur;});};
</script>""" % json.dumps([s["dur"] for s in S])
    return f'<!doctype html><html><head><meta charset="utf-8">{fonts}<style>{CSS}</style></head><body>{"".join(parts)}{js}</body></html>'


# ---------------------------------------------------------------- müzik (telifsiz, kendi üretimimiz)
def music(path: Path, dur: float, bpm=118, sr=44100):
    n = int(dur * sr); out = np.zeros(n); beat = 60 / bpm; bar = beat * 4
    N = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0, "A": 440.0, "B": 493.88}
    prog = [("C", ["C", "E", "G", "B"]), ("A", ["A", "C5", "E5", "G5"]), ("F", ["F", "A", "C5", "E5"]), ("G", ["G", "B", "D5", "F5"])]
    f = lambda nm: N[nm[0]] * (2 if nm.endswith("5") else 1)
    for b in range(int(dur / bar) + 1):
        root, chord = prog[b % 4]
        for hit in (0, 1.5, 2.5, 3.5):
            i0 = int((b * bar + hit * beat) * sr)
            if i0 >= n: continue
            L = min(n - i0, int(beat * 1.2 * sr)); tt = np.arange(L) / sr
            env = np.exp(-tt * 5) * (1 - np.exp(-tt * 200))
            for nm in chord:
                fr = f(nm); out[i0:i0 + L] += 0.05 * env * (np.sin(2 * np.pi * fr * tt) + 0.4 * np.sin(4 * np.pi * fr * tt))
            out[i0:i0 + L] += 0.14 * env * np.sin(2 * np.pi * N[root] / 2 * tt)
    for k in range(int(dur / beat) + 1):
        i0 = int(k * beat * sr)
        if i0 >= n: continue
        L = min(n - i0, int(0.3 * sr)); tt = np.arange(L) / sr
        fr = 48 + 80 * np.exp(-tt * 30)
        out[i0:i0 + L] += 0.55 * np.exp(-tt * 10) * np.sin(2 * np.pi * np.cumsum(fr) / sr)
        if k % 2:
            L2 = min(n - i0, int(0.18 * sr)); t2 = np.arange(L2) / sr
            out[i0:i0 + L2] += 0.18 * np.exp(-t2 * 20) * np.random.default_rng(k).standard_normal(L2)
        for h in (0.5,):
            j0 = int((k + h) * beat * sr)
            if j0 >= n: continue
            L3 = min(n - j0, int(0.04 * sr)); t3 = np.arange(L3) / sr
            out[j0:j0 + L3] += 0.06 * np.exp(-t3 * 90) * np.random.default_rng(999 + k).standard_normal(L3)
    fade = int(0.6 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / max(1e-9, np.abs(out).max()) * 0.8
    pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- açıklama
def caption(d: dict) -> str:
    p, c = d["pick"], d["content"]
    rt = p["format"] == "rt"
    city = p["city_name"]
    lines = [f"Ankara'dan {dative(city)} direkt, {'gidiş-dönüş' if rt else 'tek yön'} {tl(p['price'])} ✈️", ""]
    if rt:
        lines += [f"Gidiş {short(p['out_date'])} {p.get('out_dep_time', '')} → {p.get('out_arr_time', '')}",
                  f"Dönüş {short(p['ret_date'])} {p.get('ret_dep_time', '')} → {p.get('ret_arr_time', '')} (yerel saat)"]
    else:
        lines += [f"{short(p['out_date'])} · kalkış {p.get('out_dep_time', '')} → varış {p.get('out_arr_time', '')} (yerel saat)"]
    lines += [f"{p.get('airline_name', '')} {p.get('flight_number', '')}".strip(), "",
              "✈️ Bu rotaya kiminle gidersin? Ona gönder.", "",
              f"Bilet linki profilde. {city} rehberinin tamamı (gezilecek yerler, yemek, konaklama) profildeki postta.", "",
              "Fiyatlar paylaşım anında bulunan en düşük fiyattır, değişebilir.", "",
              "Fotoğraflar: Pixabay, Wikimedia Commons", "",
              "Tanıtım · Aviasales: profildeki bilet linki satış ortaklığı (komisyon) linkidir.", ""]
    tags = ["reklam", city.lower().replace(" ", ""), "ankara", "esenboğa", "ucuzbilet", "direktuçuş", "seyahat", "travel", "reels"]
    lines.append(" ".join("#" + t for t in tags))
    return "\n".join(lines)


# ---------------------------------------------------------------- ana akış
def make(post_dir: Path, out: Path, exclude=(), chrome=None, fonts=FONTS_LINK) -> Path:
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    frames = out / "_frames"
    shutil.rmtree(frames, ignore_errors=True); frames.mkdir()
    S, d = build(post_dir, exclude)
    total = sum(s["dur"] for s in S)
    page = out / "_reel.html"
    page.write_text(html_for(S, post_dir, fonts), encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(page.as_uri(), wait_until="networkidle")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        for k in range(int(math.ceil(total * FPS))):
            pg.evaluate(f"renderAt({k / FPS + 1e-4})")
            pg.screenshot(path=str(frames / f"{k:05d}.jpg"), type="jpeg", quality=90)
        b.close()
    wav = out / "_music.wav"
    music(wav, total)
    mp4 = out / "reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.jpg"), "-i", str(wav),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    shutil.copy(frames / f"{int(2.0 * FPS):05d}.jpg", out / "kapak.jpg")  # fiyat sahnesi kapak
    (out / "aciklama.txt").write_text(caption(d), encoding="utf-8")
    shutil.rmtree(frames); page.unlink(); wav.unlink()
    print(f"Reels hazır: {mp4} ({total:.1f} sn, {len(S)} sahne)")
    return mp4


if __name__ == "__main__":
    make(Path(sys.argv[1]), Path(sys.argv[2]), tuple(os.environ.get("REEL_EXCLUDE", "").split(",")) if os.environ.get("REEL_EXCLUDE") else (),
         chrome=os.environ.get("CHROME_PATH"))
