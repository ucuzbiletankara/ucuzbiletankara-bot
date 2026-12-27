"""Wikimedia Commons'ta serbest lisanslı video/foto arar (aday) ya da indirir (indir).

aday:  python tools/commons_ara.py aday plan.json out/  -> out/commons.json + out/sheets/*.jpg
indir: python tools/commons_ara.py indir ids.json out/  -> out/clips/<slug>.<ext>
plan: [{"key": "...", "qs": ["..."], "tur": "video"|"foto", "n": 20}]
"""
import json, re, subprocess, sys, time
from pathlib import Path
import requests

S = requests.Session()
S.headers["User-Agent"] = "ucuzbiletankara-bot/1.0 (https://github.com/ucuzbiletankara/ucuzbiletankara-bot)"
API = "https://commons.wikimedia.org/w/api.php"


def strip(h):
    return re.sub(r"<[^>]+>", "", h or "").strip()


def ara(q, tur, n):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 50,
         "gsrsearch": f"{q} filetype:{'video' if tur == 'video' else 'bitmap'}", "prop": "imageinfo",
         "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 640}
    pages = S.get(API, params=p, timeout=60).json().get("query", {}).get("pages", {})
    out = []
    for pg in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        ii = (pg.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        out.append({"title": pg["title"], "w": ii.get("width"), "h": ii.get("height"), "size": ii.get("size"), "dur": ii.get("duration"),
                    "url": ii.get("url"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                    "lisans": strip(m.get("LicenseShortName", {}).get("value")), "yazar": strip(m.get("Artist", {}).get("value"))[:80],
                    "tarih": strip(m.get("DateTimeOriginal", {}).get("value"))[:20], "key": None, "tur": tur})
    return out[:n]


def slug(t):
    return re.sub(r"[^A-Za-z0-9]+", "_", t.split(":", 1)[-1])[:70]


def main(mode, inp, out):
    out = Path(out); (out / "sheets").mkdir(parents=True, exist_ok=True); (out / "clips").mkdir(parents=True, exist_ok=True)
    data = json.loads(Path(inp).read_text())
    if mode == "aday":
        seen, res = set(), []
        for it in data:
            for q in it["qs"]:
                for x in ara(q, it.get("tur", "video"), it.get("n", 30)):
                    if x["title"] in seen: continue
                    seen.add(x["title"]); x["key"] = it["key"]; x["slug"] = slug(x["title"]); res.append(x)
                    print(x["key"], x["title"], x["w"], x["h"], x["dur"], x["lisans"])
                    if x["thumb"]:
                        try:
                            r = S.get(x["thumb"], timeout=60)
                            if r.ok: (out / "sheets" / f"{x['slug']}.jpg").write_bytes(r.content)
                            time.sleep(0.3)
                        except Exception as e: print("thumb", e)
        (out / "commons.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for x in data:
            ext = x["url"].split("?")[0].rsplit(".", 1)[-1].lower()
            for deneme in range(6):   # Commons yoğunlukta 429 döner: istenen süre kadar bekle, sonra yeniden dene
                r = S.get(x["url"], stream=True, timeout=600)
                print(x["slug"], r.status_code)
                if r.ok: break
                time.sleep(min(int(r.headers.get("retry-after") or 0) or 15 * (deneme + 1), 120))
            if not r.ok: continue
            time.sleep(2)
            with open(out / "clips" / f"{x['slug']}.{ext}", "wb") as fh:
                for ch in r.iter_content(1 << 20): fh.write(ch)


main(*sys.argv[1:4])
