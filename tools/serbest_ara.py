"""Ticari kullanıma ve değiştirmeye açık (CC BY / CC0 / PD) görseller: Commons kategorisi + Openverse (Flickr vb.).
python tools/serbest_ara.py aday plan.json out/  |  indir ids.json out/
plan: {"kategoriler": ["Hafengeburtstag"], "sorgular": ["Hafengeburtstag fireworks"], "video": true}
"""
import json, re, sys, time
from pathlib import Path
import requests

S = requests.Session()
S.headers["User-Agent"] = "ucuzbiletankara-bot/1.0 (https://github.com/ucuzbiletankara/ucuzbiletankara-bot)"
API = "https://commons.wikimedia.org/w/api.php"
strip = lambda h: re.sub(r"<[^>]+>", "", h or "").strip()
OK = re.compile(r"^(CC0|CC BY \d|CC BY-?\d|Public domain|Attribution)", re.I)


def commons(search):
    out, cont = [], {}
    for _ in range(6):
        p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 50, "gsrsearch": search,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 400, **cont}
        d = S.get(API, params=p, timeout=60).json()
        for pg in d.get("query", {}).get("pages", {}).values():
            ii = (pg.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
            out.append({"kaynak": "commons", "title": pg["title"][5:], "w": ii.get("width"), "h": ii.get("height"), "dur": ii.get("duration"), "url": ii.get("url"),
                        "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "lisans": strip(m.get("LicenseShortName", {}).get("value")),
                        "yazar": strip(m.get("Artist", {}).get("value"))[:80], "tarih": strip(m.get("DateTimeOriginal", {}).get("value"))[:20],
                        "aciklama": strip(m.get("ImageDescription", {}).get("value"))[:200]})
        cont = d.get("continue") or {}
        if not cont: break
    return out


def openverse(q):
    out = []
    for page in (1, 2, 3):
        r = S.get("https://api.openverse.org/v1/images/", params={"q": q, "license": "by,cc0,pdm", "aspect_ratio": "tall", "page": page, "page_size": 20}, timeout=60)
        if not r.ok: print("openverse", r.status_code, r.text[:150]); break
        for x in r.json().get("results", []):
            out.append({"kaynak": x.get("source"), "title": x.get("title"), "w": x.get("width"), "h": x.get("height"), "url": x.get("url"), "thumb": x.get("thumbnail"),
                        "page": x.get("foreign_landing_url"), "lisans": f"CC {x.get('license','').upper()} {x.get('license_version','')}", "yazar": x.get("creator"),
                        "tarih": None, "aciklama": ", ".join(t["name"] for t in (x.get("tags") or [])[:12])})
        time.sleep(1)
    return out


def main(mode, inp, out):
    out = Path(out); (out / "sheets").mkdir(parents=True, exist_ok=True); (out / "clips").mkdir(parents=True, exist_ok=True)
    d = json.loads(Path(inp).read_text())
    if mode == "indir":
        for x in d:
            r = S.get(x["url"], timeout=300); ext = x["url"].split("?")[0].rsplit(".", 1)[-1].lower()
            print(x["no"], r.status_code, len(r.content)); (out / "clips" / f"s{x['no']}.{ext}").write_bytes(r.content)
        return
    res = []
    for k in d.get("kategoriler", []):
        if d.get("video"): res += [dict(x, tur="video") for x in commons(f'deepcat:"{k}" filetype:video')]
        res += [dict(x, tur="foto") for x in commons(f'deepcat:"{k}" filetype:bitmap fileh:>1900 filew:>1080') if (x["h"] or 0) > (x["w"] or 0)]
    for q in d.get("sorgular", []): res += [dict(x, tur="foto") for x in openverse(q)]
    seen, fin = set(), []
    for x in res:
        if x["url"] in seen: continue
        seen.add(x["url"])
        if x["tur"] == "foto" and (not OK.match(x["lisans"]) or (x["h"] or 0) < 1900 or (x["w"] or 0) < 1080): continue
        x["no"] = len(fin); fin.append(x)
        print(x["no"], x["tur"], x["kaynak"], x["title"], x["w"], x["h"], x.get("dur"), "|", x["lisans"], "|", x["yazar"], "|", x["tarih"])
        try:
            r = S.get(x["thumb"], timeout=60)
            if r.ok: (out / "sheets" / f"s{x['no']}.jpg").write_bytes(r.content)
        except Exception as e: print("thumb", e)
        time.sleep(0.2)
    (out / "serbest.json").write_text(json.dumps(fin, ensure_ascii=False, indent=1))


main(*sys.argv[1:4])
