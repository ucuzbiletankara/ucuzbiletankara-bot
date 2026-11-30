"""Günlük postun Reels versiyonu — kullanıcının örnek gösterdiği "gezi bütçesi" formatında (30 Kasım).

Yapı (~14 sn, 1080×1920, sert kesmeler, döngü):
  0,0–3,0  Kanca: 3 şehir klibi + "5 GÜN LONDRA / 7.531TL 🇬🇧✈️ / Ankara'dan direkt, gidiş-dönüş" (kırmızı)
  3,0–5,2  Kanıt: "AJet ile direkt uçuş 7.531TL" + uçuş kartı (NEREDEN ESB / NEREYE STN, tarih, saat)
  5,2–9,2  Akış: 0,8 sn'lik şehir klipleri + üstte küçük "📍Londra, İngiltere 🇬🇧"
  9,2–11,0 "📩 Gideceğin kişiye gönder"
 11,0–13,0 "Ankara'dan ucuza gezmek için takipte kal"
 13,0–14,0 Kancanın ilk karesine dönüş (döngü)
Görüntüler: Pixabay videoları (ücretsiz, ticari kullanım serbest); yetmezse posttaki fotoğraflar hareketli.
Müzik: kendi telifsiz döngümüz — kullanıcı paylaşırken trend sesle değiştirir (yarı otomatik).

Kullanım: PIXABAY_API_KEY=... python -m bot.reel <post_klasörü> <çıktı_klasörü>
"""
from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import sys
import wave
from datetime import date
from pathlib import Path

import numpy as np
import requests

W, H, FPS = 1080, 1920, 30
AY3 = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
COUNTRY_TR = {
    "GB": "İngiltere", "DE": "Almanya", "AT": "Avusturya", "NL": "Hollanda", "FR": "Fransa", "ES": "İspanya", "PT": "Portekiz",
    "IT": "İtalya", "BE": "Belçika", "CH": "İsviçre", "DK": "Danimarka", "SE": "İsveç", "PL": "Polonya", "HU": "Macaristan",
    "RO": "Romanya", "RS": "Sırbistan", "ME": "Karadağ", "MK": "Kuzey Makedonya", "AL": "Arnavutluk", "BA": "Bosna-Hersek",
    "RU": "Rusya", "AZ": "Azerbaycan", "GE": "Gürcistan", "EG": "Mısır", "AE": "BAE", "CY": "KKTC", "CZ": "Çekya",
    "GR": "Yunanistan", "BG": "Bulgaristan", "HR": "Hırvatistan", "IE": "İrlanda", "NO": "Norveç", "FI": "Finlandiya",
    "TH": "Tayland", "JP": "Japonya", "KR": "Kore",
}
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Poppins:ital,wght@1,800;1,900&family=Inter:wght@500;600;700;800&family=Space+Grotesk:wght@700'
         '&display=swap" rel="stylesheet">')
BLOCK_TAGS = {"cartoon", "animation", "3d", "render", "military", "war", "fire", "protest", "police", "crash", "ai generated",
              "flag", "map", "globe", "illustration", "drawing", "painting", "engraving", "text", "logo",
              "fantasy", "mythology", "myth", "sci-fi", "futuristic", "origami", "paper", "craft", "hand", "hands",
              "bird", "duck", "goose", "animal", "wildlife", "digital art", "generated", "ai"}


# ---------------------------------------------------------------- yardımcılar
def tl(x) -> str:
    return f"{int(round(x)):,}".replace(",", ".") + "TL"


def flag(cc: str) -> str:
    cc = "CY" if cc == "CY" else cc
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in cc.upper()) if len(cc) == 2 else ""


def short(d: str) -> str:
    x = date.fromisoformat(d)
    return f"{x.day} {AY3[x.month - 1]}"


def upper_tr(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


def photo_score(path: Path) -> float:
    """Canlılık × parlaklık: soluk/siyah-beyaz fotoğraflar geride kalır."""
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB").resize((160, 100)), dtype=float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    rg, yb = r - g, 0.5 * (r + g) - b
    colorful = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    return colorful * min(1.0, im.mean() / 255 / 0.45)


def sharp_pick(v: dict) -> tuple[dict | None, bool]:
    """Pixabay boyutlarından 1080×1920'ye büyütmeden yetecek en küçüğü (4K yatay ya da ≥1080 genişlikte dikey).
    Yoksa en büyüğü (keskin değil). Dönüş: (seçim, keskin_mi)."""
    sizes = [v[k] for k in ("large", "medium", "small") if v.get(k, {}).get("url") and v[k].get("size", 0) < 260_000_000]
    ok = [x for x in sizes if (x["height"] >= x["width"] and x["width"] >= 1080) or (x["width"] > x["height"] and x["height"] >= 1900)]
    if ok:
        return min(ok, key=lambda x: x["width"] * x["height"]), True
    big = max(sizes, key=lambda x: x["width"] * x["height"], default=None)
    return (big if big and min(big["width"], big["height"]) >= 1080 else None), False


# ---------------------------------------------------------------- videolar
def pixabay_clips(city_en: str, key: str, need: int, extra: list[str] = ()) -> list[dict]:
    names = {city_en.lower()}
    try:
        from .photos import city_names
        names |= {n.lower() for n in city_names(city_en)}
    except Exception:
        pass
    out, seen = [], set()
    GENERIC = {"city", "street", "old", "town", "view", "night", "day", "the", "of", "and", "in", "historic", "center", "centre"}
    qs = [(q, None) for q in (city_en, f"{city_en} city", f"{city_en} street", f"{city_en} travel")]
    for e in extra:  # postta geçen yerler: "<şehir> <yer>" diye aranır, etikette şehir adı yine şart
        words = [w for w in e.lower().split() if w not in GENERIC and w not in names and len(w) > 2]
        if words:
            qs.append((f"{city_en} {words[0]}", None))
    for q, must in qs:
        try:
            r = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": q, "per_page": 30,
                             "safesearch": "true", "order": "popular"}, timeout=30)
            r.raise_for_status()
        except requests.RequestException:
            continue
        for h in r.json().get("hits", []):
            tags = {t.strip().lower() for t in h.get("tags", "").split(",")}
            text = " ".join(tags)
            hit = any(n in tags or n in text.split(", ") or f" {n}" in f" {text}" for n in names)
            if h["id"] in seen or tags & BLOCK_TAGS or not hit or h.get("duration", 0) < 4:
                continue
            best, sharp = sharp_pick(h["videos"])
            if not best:
                continue
            seen.add(h["id"])
            out.append({"id": h["id"], "url": best["url"], "w": best["width"], "h": best["height"], "sharp": sharp,
                        "duration": h["duration"], "tags": h.get("tags", ""), "page": h.get("pageURL")})
        if sum(1 for o in out if o["sharp"]) >= need:
            break
    out.sort(key=lambda o: not o["sharp"])  # keskinler önce
    return out[:need]


def landmark_clips(code: str, key: str) -> list[dict]:
    """config/reel_landmarks.yaml'daki ünlü yerler: etiketinde yerin adı geçen klipler, 4K/dikey olanlar önde."""
    import yaml
    f = Path(__file__).resolve().parent.parent / "config" / "reel_landmarks.yaml"
    marks = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get(code, []) if f.exists() else []
    out, seen = [], set()
    for q, label, must in marks:
        try:
            r = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": q, "per_page": 30,
                             "safesearch": "true", "order": "popular"}, timeout=30)
            r.raise_for_status()
        except requests.RequestException:
            continue
        cands = []
        for rank, h in enumerate(r.json().get("hits", [])):
            tags = {t.strip().lower() for t in h.get("tags", "").split(",")}
            text = ", ".join(tags)
            if h["id"] in seen or tags & BLOCK_TAGS or must.lower() not in text or h.get("duration", 0) < 4:
                continue
            best, sharp = sharp_pick(h["videos"])
            if not best:
                continue
            cands.append((0 if sharp else 1, rank, {"id": h["id"], "url": best["url"], "w": best["width"], "h": best["height"],
                          "duration": h["duration"], "tags": h.get("tags", ""), "page": h.get("pageURL"), "label": label,
                          "sharp": sharp}))
        cands.sort(key=lambda x: (x[0], x[1]))
        if cands:
            main = cands[0][2]
            main["alts"] = [c[2] for c in cands[1:3]]
            seen.update(c[2]["id"] for c in cands[:3])
            out.append(main)
    return out


def frame_quality(f: Path, t: float) -> float | None:
    """Klibin t. saniyesindeki 9:16 orta kesit: yeşil bitki örtüsü ve karanlık cezalı. 0..1 (yüksek iyi)."""
    from PIL import Image
    import io
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1",
                              "-vf", f"scale=-2:320,crop=180:320", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        im = Image.open(io.BytesIO(raw)).convert("HSV")
    except Exception:
        return None
    a = np.asarray(im, dtype=float)
    h, sat, val = a[..., 0], a[..., 1], a[..., 2]
    green = ((h > 40) & (h < 120) & (sat > 70) & (val > 40)).mean()
    dark = (val < 45).mean()
    return 1 - 1.4 * green - 0.8 * dark


def prepare(src: dict, work: Path, strict: bool) -> bool:
    """İndir + en iyi başlangıç noktalarını seç. strict (ünlü yer): kötü karede alternatif klibe geç."""
    for cand in [src] + src.get("alts", []):
        f = work / f"src_{cand['id']}.mp4"
        if not f.exists():
            try:
                with requests.get(cand["url"], timeout=120, stream=True) as r:
                    r.raise_for_status()
                    with open(f, "wb") as fh:
                        for ch in r.iter_content(1 << 20):
                            fh.write(ch)
            except requests.RequestException:
                continue
        dd = cand["duration"]
        pts = [x for x in (0.6, dd * 0.12, dd * 0.3, dd * 0.5, dd * 0.7) if x < dd - 2.2]
        scored = sorted(((frame_quality(f, t), t) for t in pts), key=lambda x: -(x[0] if x[0] is not None else -9))
        scored = [x for x in scored if x[0] is not None]
        if not scored or (strict and scored[0][0] < 0.45):
            continue
        src.update({k: cand[k] for k in ("id", "url", "duration", "tags", "page", "w", "h", "sharp") if k in cand})
        src["file"] = f
        src["starts"] = [t for _, t in scored[:2]] or [0.5]
        return True
    return False


def cut(src: str, start: float, dur: float, dst: Path, still: bool = False, sharp: bool = True):
    """Kaynaktan dur sn'lik 1080×1920 parça (yatay videoda ortadan kırpma; fotoğrafta hafif zoom)."""
    if still:
        n = int(dur * FPS)
        vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
              f"zoompan=z='1+0.0015*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", src, "-t", f"{dur:.3f}", "-vf", vf]
    else:
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},setsar=1,"
              "eq=saturation=1.1:contrast=1.03" + ("" if sharp else ",unsharp=5:5:0.6:5:5:0.0"))
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-i", src, "-t", f"{dur:.3f}", "-vf", vf]
    subprocess.run(cmd + ["-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(dst)], check=True)


# ---------------------------------------------------------------- yazı katmanları (Playwright)
CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:transparent;font-family:Inter,sans-serif}
.cap{font-family:Poppins,sans-serif;font-style:italic;font-weight:900;color:#fff;text-align:center;
  -webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.45);letter-spacing:-1px;line-height:1.08}
.red{color:#FF2D2D}
.wrap{position:absolute;left:40px;right:40px;display:flex;flex-direction:column;align-items:center;gap:14px}
.small{font-size:50px;font-weight:800}
.card{width:880px;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.45);font-family:Inter;color:#0F1E33}
.card .hd{background:#0F1E33;color:#fff;display:flex;justify-content:space-between;align-items:center;padding:26px 34px}
.card .code{font-size:64px;font-weight:800;color:#FFC533;line-height:1}
.card .lbl{font-size:20px;font-weight:700;letter-spacing:1.5px;color:#9FB0C8}
.card .sub{font-size:20px;color:#C9D3E1;margin-top:4px}
.leg{display:flex;align-items:center;gap:22px;padding:20px 34px;border-top:2px solid #E6EAF0}
.leg .t{font-size:44px;font-weight:800}
.leg .mid{flex:1;text-align:center;font-size:20px;color:#4A5A72;font-weight:600}
.leg .bar{height:3px;background:#0F1E33;margin:8px 0;position:relative}
.leg .d{font-size:22px;font-weight:700;color:#4A5A72;width:120px}
.brand{position:absolute;top:190px;left:56px;font-family:'Space Grotesk',Inter;font-weight:700;font-size:38px;color:#fff;
  letter-spacing:-.5px;text-shadow:0 2px 10px rgba(0,0,0,.55)}
.brand span{color:#FFC533}
.price{background:#FFC533;padding:16px 34px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:30px}"""


def page(body: str) -> str:
    brand = '<div class="brand">ucuzbilet<span>ankara</span></div>'
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>{brand}{body}</body></html>'


def dative(name: str) -> str:
    vowels = "aeıioöuüAEIİOÖUÜ"
    last = next((ch for ch in reversed(name) if ch in vowels), "a").lower()
    return f"{name}'{'y' if name[-1] in vowels else ''}{'a' if last in 'aıou' else 'e'}"


def olta(p: dict) -> str:
    """Açılış oltası (kullanıcı kararı, 30 Kasım): her gün kalıplar arasında döner. Yanlış iddia yok."""
    city = p["city_name"]
    k = [
        "🚨 Ankaralılar, bu fiyatı kaçırmayın!",
        f"Ankara'dan {dative(city)} bu fiyata uçulur mu? 👀",
        f"Esenboğa'dan direkt {city}, fiyatı gör 👀",
        "Aktarma yok, bekleme yok, Esenboğa'dan direkt ✈️",
        f"{city} tatili bu kadar ucuz olur mu? 🤔",
    ]
    if p.get("mode") == "firsat":
        k.append(f"🚨 Ankaralılar, {city} bileti düştü!")
    # Ana kalıp "Ankaralılar, bu fiyatı kaçırmayın!" (kullanıcının tercihi): günlerin yarısında o, kalanında diğerleri dönüşümlü
    n = date.today().toordinal()
    return k[0] if n % 2 == 0 else k[1 + (n // 2) % (len(k) - 1)]


def overlays(p: dict, c: dict, labels: list[str] | None = None, hook_label: str | None = None) -> dict[str, str]:
    rt = p["format"] == "rt"
    city = p["city_name"]
    fl = flag(p.get("country", ""))
    days = (date.fromisoformat(p["ret_date"]) - date.fromisoformat(p["out_date"])).days + 1 if rt else None
    head = f"{days} GÜN {upper_tr(city)}" if rt and days and days <= 10 else upper_tr(city)
    red = "Ankara'dan direkt · gidiş-dönüş" if rt else "Ankara'dan direkt · tek yön"
    hook = page(f"""<div class="wrap" style="top:560px">
<div class="cap" style="font-size:112px">{head}</div>
<div class="cap" style="font-size:150px">{tl(p['price'])} <span style="-webkit-text-stroke:0">{fl}✈️</span></div>
<div class="cap red small" style="font-size:56px">{red}</div></div>""")
    legs = [("GİDİŞ", short(p["out_date"]), p.get("out_dep_time", ""), p.get("out_arr_time", ""), "ESB", p.get("destination_airport", ""))]
    if rt:
        legs.append(("DÖNÜŞ", short(p["ret_date"]), p.get("ret_dep_time", ""), p.get("ret_arr_time", ""), p.get("destination_airport", ""), "ESB"))
    rows = "".join(f"""<div class="leg"><div class="d">{a}<br><span style="font-size:26px;color:#0F1E33">{b}</span></div>
<div class="t">{c_}</div><div class="mid">Direkt<div class="bar"></div>{o} → {_}</div><div class="t">{d_}</div></div>"""
                   for a, b, c_, d_, o, _ in legs)
    airline = p.get("airline_name", "")
    proof = page(f"""<div class="wrap" style="top:330px">
<div class="cap" style="font-size:78px">{airline} ile direkt uçuş<br>{tl(p['price'])}</div>
<div class="card" style="margin-top:26px">
 <div class="hd"><div><div class="lbl">NEREDEN</div><div class="code">ESB</div><div class="sub">Ankara Esenboğa</div></div>
  <div style="font-size:54px">✈️</div>
  <div style="text-align:right"><div class="lbl">NEREYE</div><div class="code">{p.get('destination_airport', '')}</div><div class="sub">{city}</div></div></div>
 {rows}
 <div class="price"><span>{airline} {p.get('flight_number', '')} · yerel saat</span><span>{tl(p['price'])}</span></div>
</div></div>""")
    loc = page(f"""<div class="wrap" style="top:250px"><div class="cap" style="font-size:54px;font-weight:800">📍{city}, {COUNTRY_TR.get(p.get('country', ''), '')} {fl}</div></div>""")
    sub = f"{city}, {COUNTRY_TR.get(p.get('country', ''), '')} {fl}"
    bait = page(f"""<div class="wrap" style="top:640px"><div class="cap" style="font-size:96px">{olta(p)}</div></div>""")
    mid = lambda t: page(f"""<div class="wrap" style="top:700px"><div class="cap" style="font-size:76px">{t}</div></div>""")
    send = mid("💌 Birlikte gitmek istediğin<br>kişiye gönder")
    guide = mid(f"📌 {city} rehberi<br>profildeki {city} paylaşımında")
    follow = mid("✈️ Ankara'dan direkt uçuş<br>fırsatları için takip et")
    res = {"bait": bait, "hook": hook, "proof": proof, "loc": loc, "send": send, "guide": guide, "follow": follow}
    if hook_label:
        res["hook"] = hook.replace("</body>", f"""<div class="wrap" style="top:250px"><div class="cap" style="font-size:54px;font-weight:800">📍{hook_label}</div></div></body>""")
    for i, lb in enumerate(labels or []):
        res[f"loc_{i}"] = page(f"""<div class="wrap" style="top:250px"><div class="cap" style="font-size:66px">📍{lb}</div>
<div class="cap" style="font-size:40px;font-weight:800">{sub}</div></div>""")
    return res


def render_overlays(html: dict[str, str], out: Path, chrome=None):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
        pg = b.new_page(viewport={"width": W, "height": H})
        for k, h in html.items():
            f = out / f"_{k}.html"
            f.write_text(h, encoding="utf-8")
            pg.goto(f.as_uri(), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(out / f"ov_{k}.png"), omit_background=True)
            f.unlink()
        b.close()


# ---------------------------------------------------------------- müzik
def music(path: Path, dur: float, bpm=104, sr=44100):
    """Latin/reggae esintili basit, telifsiz döngü (kendi üretimimiz; kullanıcı trend sesle değiştirir)."""
    n = int(dur * sr); out = np.zeros(n); beat = 60 / bpm
    N = {"A": 220.0, "B": 246.94, "C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 196.0}
    prog = [("A", [220.0, 261.63, 329.63]), ("D", [293.66, 349.23, 440.0]), ("A", [220.0, 261.63, 329.63]), ("E", [246.94, 329.63, 415.3])]
    for k in range(int(dur / beat) + 1):
        root, chord = prog[(k // 4) % 4]
        t0 = k * beat
        for off in (0.5,):  # off-beat gitar "skank"
            i0 = int((t0 + off * beat) * sr)
            if i0 >= n: continue
            L = min(n - i0, int(0.16 * sr)); tt = np.arange(L) / sr
            env = np.exp(-tt * 22)
            for fr in chord:
                out[i0:i0 + L] += 0.06 * env * (np.sign(np.sin(2 * np.pi * fr * tt)) * 0.3 + np.sin(2 * np.pi * fr * 2 * tt))
        i0 = int(t0 * sr)
        if i0 < n:
            L = min(n - i0, int(beat * 0.9 * sr)); tt = np.arange(L) / sr
            out[i0:i0 + L] += 0.16 * np.exp(-tt * 4) * np.sin(2 * np.pi * N[root] / 2 * tt)  # bas
            if k % 2 == 0:
                L2 = min(n - i0, int(0.25 * sr)); t2 = np.arange(L2) / sr
                out[i0:i0 + L2] += 0.5 * np.exp(-t2 * 12) * np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-t2 * 30)) / sr)
            else:
                L2 = min(n - i0, int(0.12 * sr)); t2 = np.arange(L2) / sr
                out[i0:i0 + L2] += 0.15 * np.exp(-t2 * 25) * np.random.default_rng(k).standard_normal(L2)
    fade = int(0.4 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    out = out / max(1e-9, np.abs(out).max()) * 0.8
    pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- açıklama
def caption(p: dict) -> str:
    rt = p["format"] == "rt"
    city = p["city_name"]
    lines = [f"{city} {flag(p.get('country', ''))} Ankara'dan direkt, {'gidiş-dönüş' if rt else 'tek yön'} {tl(p['price'])} ✈️", ""]
    lines.append(f"🛫 Gidiş {short(p['out_date'])} · {p.get('out_dep_time', '')} → {p.get('out_arr_time', '')}")
    if rt:
        lines.append(f"🛬 Dönüş {short(p['ret_date'])} · {p.get('ret_dep_time', '')} → {p.get('ret_arr_time', '')}")
    lines += [f"{p.get('airline_name', '')} {p.get('flight_number', '')} · yerel saat".strip(), "",
              "📩 Bu rotaya kiminle gidersin? Ona gönder.",
              f"📌 Gezilecek yerler, yemek ve konaklama rehberi profildeki {city} postunda.",
              "🔗 Bilet linki profilde.", "",
              "Fiyatlar paylaşım anında bulunan en düşük fiyattır, değişebilir.", "Videolar: Pixabay", "",
              "Tanıtım · Aviasales: profildeki bilet linki satış ortaklığı (komisyon) linkidir.", ""]
    tags = ["reklam", city.lower().replace(" ", ""), "ankara", "esenboğa", "ucuzbilet", "direktuçuş", "gezi", "seyahat", "travel", "reels"]
    return "\n".join(lines + [" ".join("#" + t for t in tags)])


# ---------------------------------------------------------------- ana akış
SEGMENTS = [  # (yazı katmanı, süre) — 30 Kasım: daha uzun/sakin, ünlü yerler adıyla
    ("bait", 2.0), ("hook", 2.5), ("proof", 2.6),
    ("loc_0", 1.9), ("loc_1", 1.9), ("loc_2", 1.9), ("loc_3", 1.9), ("loc_4", 1.9),
    ("send", 2.0), ("guide", 2.0), ("follow", 2.2),
    ("bait", 1.2),
]


def make(post_dir: Path, out: Path, chrome=None) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"
    shutil.rmtree(work, ignore_errors=True); work.mkdir()
    d = json.loads((post_dir / "post.json").read_text(encoding="utf-8"))
    p, c = d["pick"], d["content"]
    city_en = c.get("city_en") or p["city_name"]
    key = os.environ.get("PIXABAY_API_KEY", "")
    need = len(SEGMENTS) - 1
    marks = landmark_clips(p["city"], key) if key else []
    extra = pixabay_clips(city_en, key, need) if key and len(marks) < need else []
    have = {m["id"] for m in marks}
    clips = marks + [dict(x, label=None) for x in extra if x["id"] not in have]
    clips = [cl for cl in clips if prepare(cl, work, strict=bool(cl.get("label")))]
    photos = [ph for ph in [post_dir / "cover.jpg"] + sorted(post_dir.glob("sights_*.jpg")) if ph.exists()]
    photos.sort(key=lambda f: -photo_score(f))
    # Videolar önce; 10'dan az video varsa en canlı fotoğraflar (hareketli) aralara serpiştirilir.
    sources = [("v", cl) for cl in clips]
    fill = [("p", ph) for ph in photos[: max(0, 8 - len(clips))]]
    if len(clips) >= 3:  # ünlü yer klipleri açılışta kalsın; fotoğraflar sona
        sources += fill
    else:
        for j, ph in enumerate(fill):
            sources.insert(min(len(sources), 1 + j * 2), ph)
    if not sources:
        raise SystemExit("Reels için görüntü yok")
    # Düzen (30 Kasım): ünlü yerler hep adıyla görünür. bait ve proof genel şehir klipleri (varsa), hook en ünlü yer
    # (üstte adı), loc_* sıradaki ünlü yerler; yetmezse genel klipler "şehir adı" etiketiyle.
    named = [x for x in sources if x[0] == "v" and x[1].get("label")]
    plain = [x for x in sources if x not in named]
    hook_src = named[0] if named else (plain[0] if plain else sources[0])
    rest_named = named[1:]
    gen = plain or named
    bait_src, proof_src = gen[0], gen[1 % len(gen)]
    loc_src = (rest_named + [x for x in plain if x not in (bait_src, proof_src)] + plain + named)[:5]
    while len(loc_src) < 5:
        loc_src.append(sources[len(loc_src) % len(sources)])
    labels = [(src.get("label") if kind == "v" else None) or p["city_name"] for kind, src in loc_src]
    hook_label = hook_src[1].get("label") if hook_src[0] == "v" else None
    render_overlays(overlays(p, c, labels, hook_label), work, chrome)
    def local(cl: dict) -> Path | None:
        f = work / f"src_{cl['id']}.mp4"
        if not f.exists():
            try:
                with requests.get(cl["url"], timeout=120, stream=True) as r:
                    r.raise_for_status()
                    with open(f, "wb") as fh:
                        for ch in r.iter_content(1 << 20):
                            fh.write(ch)
            except requests.RequestException:
                return None
        return f

    def ok(f: Path) -> bool:
        return f.exists() and f.stat().st_size > 10_000

    order = [bait_src, hook_src, proof_src] + loc_src
    order += named[::-1] + plain  # kapanış sahneleri: farklı klipler/bölümler
    parts, k, used = [], 0, {}
    for i, (ov, dur) in enumerate(SEGMENTS):
        if i == len(SEGMENTS) - 1:  # döngü: ilk parçayı tekrar kullan
            parts.append((parts[0][0], ov)); continue
        seg = work / f"seg_{i:02d}.mp4"
        for _ in range(len(order) * 2):
            kind, src = order[k % len(order)]
            k += 1
            try:
                if kind == "v":
                    n_used = used.get(src["id"], 0)
                    used[src["id"]] = n_used + 1
                    st = src["starts"][min(n_used, len(src["starts"]) - 1)] + (0.8 if n_used >= len(src["starts"]) else 0)
                    st = min(st, max(0, src["duration"] - dur - 0.3))
                    cut(str(src["file"]), st, dur, seg, sharp=src.get("sharp", True))
                else:
                    cut(str(src), 0, dur, seg, still=True)
            except subprocess.CalledProcessError:
                continue
            if ok(seg):
                break
        else:
            raise SystemExit("Reels parçası üretilemedi")
        parts.append((seg, ov))
    # her parçaya yazı katmanı ve birleştirme
    finals = []
    for i, (seg, ov) in enumerate(parts):
        f = work / f"fin_{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(seg), "-i", str(work / f"ov_{ov}.png"),
                        "-filter_complex", "[0:v][1:v]overlay=0:0,format=yuv420p", "-t", f"{SEGMENTS[i][1]:.3f}",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "12", str(f)], check=True)
        finals.append(f)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in finals))
    total = sum(s[1] for s in SEGMENTS)
    music(work / "m.wav", total)
    mp4 = out / "reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(work / "m.wav"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "16M", "-bufsize", "32M",
                    "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(out / "kapak.jpg")], check=True)
    (out / "aciklama.txt").write_text(caption(p), encoding="utf-8")
    (out / "kaynaklar.json").write_text(json.dumps([{"id": cl["id"], "label": cl.get("label"), "res": f"{cl.get('w')}x{cl.get('h')}", "sharp": cl.get("sharp"), "page": cl["page"], "tags": cl["tags"]} for cl in clips],
                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(work)
    print(f"Reels hazır: {mp4} ({total:.1f} sn, {len(clips)} Pixabay klibi)")
    return mp4


if __name__ == "__main__":
    make(Path(sys.argv[1]), Path(sys.argv[2]), chrome=os.environ.get("CHROME_PATH"))
