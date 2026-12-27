"""Serbest lisanslı (CC0 / CC BY) ses efekti: Openverse (Freesound vb.) + Wikimedia Commons.
python tools/ses_ara.py aday plan.json out/   plan: {"sorgular": ["rubber stamp"], "en_uzun": 8}
Bulunanların hepsi indirilir (kısa dosyalar), liste out/sesler.json."""
import json, re, sys
from pathlib import Path
import requests
S = requests.Session(); S.headers["User-Agent"] = "ucuzbiletankara-bot/1.0 (https://github.com/ucuzbiletankara/ucuzbiletankara-bot)"
_, mod, girdi, out = sys.argv; out = Path(out); out.mkdir(exist_ok=True, parents=True)
pl = json.load(open(girdi)); mx = pl.get("en_uzun", 8) * 1000; L, gor = [], set()
for q in pl["sorgular"]:
    try:
        r = S.get("https://api.openverse.org/v1/audio/", params={"q": q, "license": "cc0,by", "page_size": 20}, timeout=60); print("openverse", q, r.status_code)
        for x in r.json().get("results", []):
            if x["id"] in gor or (x.get("duration") or 0) > mx: continue
            gor.add(x["id"]); L.append({"kaynak": x.get("source"), "ad": x.get("title"), "yazar": x.get("creator"), "lisans": f"{x.get('license')} {x.get('license_version')}", "sure": x.get("duration"), "url": x.get("url"), "sayfa": x.get("foreign_landing_url"), "q": q})
    except Exception as e: print("hata", q, e)
    try:
        d = S.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:audio", "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|size|extmetadata"}, timeout=60).json()
        for p in d.get("query", {}).get("pages", {}).values():
            i = p["imageinfo"][0]; m = i.get("extmetadata", {}); li = m.get("LicenseShortName", {}).get("value", "")
            if not re.match(r"CC0|Public|CC BY \d", li) or (i.get("duration") or 99) * 1000 > mx or i["url"] in gor: continue
            gor.add(i["url"]); L.append({"kaynak": "commons", "ad": p["title"], "yazar": re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")), "lisans": li, "sure": (i.get("duration") or 0) * 1000, "url": i["url"], "sayfa": i.get("descriptionurl"), "q": q})
    except Exception as e: print("commons hata", q, e)
for n, x in enumerate(L):
    try:
        b = S.get(x["url"], timeout=60).content; f = f"s{n:02d}" + (Path(x["url"].split("?")[0]).suffix or ".mp3"); (out / f).write_bytes(b); x["dosya"] = f; print(f, len(b), x["ad"], x["lisans"], x["sure"])
    except Exception as e: print("indirilemedi", x["ad"], e)
json.dump(L, open(out / "sesler.json", "w"), ensure_ascii=False, indent=1)
