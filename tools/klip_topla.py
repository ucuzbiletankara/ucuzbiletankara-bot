"""Pixabay'den şehir klip/görsel adayları toplar (aday modu) ya da seçilenleri indirir (indir modu).

aday:  python tools/klip_topla.py aday plan.json out/   -> out/adaylar.json + out/sheets/<id>.jpg
indir: python tools/klip_topla.py indir ids.json out/   -> out/clips/<id>.mp4 / .jpg
plan.json: [{"key":"kalemegdan","qs":["belgrade fortress","kalemegdan"],"must":["belgrade","kalemegdan"],"img":false}, ...]
"""
import json, os, subprocess, sys
from pathlib import Path
import requests

KEY = os.environ.get("PIXABAY_API_KEY", "")
PKEY = os.environ.get("PEXELS_API_KEY", "")
BLOCK = {"cartoon", "animation", "3d", "render", "ai generated", "illustration", "drawing", "painting", "generated",
         "ai", "digital art", "fantasy", "map", "flag", "logo", "text"}


def best(v):
    s = [v[k] for k in ("large", "medium", "small") if v.get(k, {}).get("url") and v[k].get("size", 0) < 300_000_000]
    ok = [x for x in s if (x["height"] >= x["width"] and x["width"] >= 1080) or (x["width"] > x["height"] and x["height"] >= 1900)]
    if ok:
        return min(ok, key=lambda x: x["width"] * x["height"]), True
    return max(s, key=lambda x: x["width"] * x["height"], default=None), False


def tagsof(h):
    return ", ".join(t.strip().lower() for t in h.get("tags", "").split(","))


def pexels(it, out):
    """Pexels video araması. Etiket yok; sayfa adresindeki açıklama kelimeleri 'tags' olarak kullanılır."""
    seen, c = set(), []
    for q in it["qs"]:
        p = {"query": q, "per_page": 40, "size": "large"}
        if it.get("ori"):
            p["orientation"] = it["ori"]
        try:
            vids = requests.get("https://api.pexels.com/videos/search", params=p, headers={"Authorization": PKEY}, timeout=30).json().get("videos", [])
        except Exception as e:
            print("pexels hata", q, e); continue
        for v in vids:
            vid = f"px{v['id']}"
            slug = v.get("url", "").rstrip("/").split("/")[-1].replace("-", " ")
            if vid in seen or (it.get("must") and not any(m in slug.lower() for m in it["must"])):
                continue
            fs = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
            ok = [f for f in fs if (f["height"] >= f["width"] and f["width"] >= 1080) or (f["width"] > f["height"] and f["height"] >= 2160)]
            if not ok or v.get("duration", 0) < 3:
                continue
            b = min(ok, key=lambda f: f["width"] * f["height"])
            seen.add(vid)
            c.append({"id": vid, "type": "vid", "url": b["link"], "w": b["width"], "h": b["height"], "sharp": True,
                      "dur": v["duration"], "tags": slug, "page": v.get("url"), "author": (v.get("user") or {}).get("name"),
                      "pics": [x["picture"] for x in v.get("video_pictures", [])][:: max(1, len(v.get("video_pictures", [])) // 4)][:4]})
    c = c[: it.get("n", 6)]
    for x in c:
        sh = out / "sheets" / f"{x['id']}.jpg"
        try:
            fr = []
            for i, u in enumerate(x["pics"]):
                f = out / f"p{i}.jpg"; f.write_bytes(requests.get(u, timeout=60).content)
                g = out / f"q{i}.jpg"
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(f), "-vf", "scale=-2:240", str(g)], check=True)
                fr.append(str(g))
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum([["-i", f] for f in fr], []),
                            "-filter_complex", "".join(f"[{i}]" for i in range(len(fr))) + f"hstack={len(fr)}", str(sh)], check=True)
        except Exception as e:
            print("sheet fail", x["id"], e)
    return c


def aday(plan, out):
    (out / "sheets").mkdir(parents=True, exist_ok=True)
    res = {}
    for it in plan:
        if it.get("src") == "pexels":
            res[it["key"]] = pexels(it, out); print(it["key"], len(res[it["key"]])); continue
        seen, c = set(), []
        for q in it["qs"]:
            ep = "https://pixabay.com/api/" if it.get("img") else "https://pixabay.com/api/videos/"
            p = {"key": KEY, "q": q, "per_page": 40, "safesearch": "true", "order": "popular"}
            if it.get("img"):
                p["image_type"] = "photo"
            if it.get("ori"):
                p["orientation"] = it["ori"]
            try:
                hits = requests.get(ep, params=p, timeout=30).json().get("hits", [])
            except Exception:
                continue
            for h in hits:
                t = tagsof(h)
                if h["id"] in seen or set(t.split(", ")) & BLOCK or not any(m in t for m in it["must"]):
                    continue
                seen.add(h["id"])
                if it.get("img"):
                    if h.get("imageWidth", 0) < 1500:
                        continue
                    c.append({"id": h["id"], "type": "img", "url": h.get("imageURL") or h.get("fullHDURL") or h["largeImageURL"],
                              "full": bool(h.get("imageURL") or h.get("fullHDURL")), "w": h["imageWidth"],
                              "h": h["imageHeight"], "tags": h["tags"], "page": h["pageURL"], "prev": h["webformatURL"]})
                else:
                    b, sharp = best(h["videos"])
                    if not b or h.get("duration", 0) < 3:
                        continue
                    c.append({"id": h["id"], "type": "vid", "url": b["url"], "w": b["width"], "h": b["height"],
                              "sharp": sharp, "dur": h["duration"], "tags": h["tags"], "page": h["pageURL"],
                              "thumb": h["videos"].get("tiny", {}).get("url") or h["videos"]["small"]["url"]})
        c.sort(key=lambda x: (not x.get("sharp", True)))
        c = c[: it.get("n", 6)]
        for x in c:
            sh = out / "sheets" / f"{x['id']}.jpg"
            try:
                if x["type"] == "img":
                    sh.write_bytes(requests.get(x["prev"], timeout=60).content)
                else:
                    tmp = out / "t.mp4"
                    tmp.write_bytes(requests.get(x["thumb"], timeout=120).content)
                    d = x["dur"]
                    fr = []
                    for i, tt in enumerate([0.15 * d, 0.4 * d, 0.65 * d, 0.9 * d]):
                        f = out / f"f{i}.jpg"
                        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{tt:.2f}", "-i", str(tmp), "-frames:v", "1",
                                        "-vf", "scale=-2:240", str(f)], check=True)
                        fr.append(str(f))
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum([["-i", f] for f in fr], []),
                                    "-filter_complex", "".join(f"[{i}]" for i in range(4)) + "hstack=4", str(sh)], check=True)
            except Exception as e:
                print("sheet fail", x["id"], e)
        res[it["key"]] = c
        print(it["key"], len(c))
    (out / "adaylar.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))


def indir(items, out):
    (out / "clips").mkdir(parents=True, exist_ok=True)
    for x in items:
        ext = "jpg" if x["type"] == "img" else "mp4"
        with requests.get(x["url"], stream=True, timeout=300) as r, open(out / "clips" / f"{x['id']}.{ext}", "wb") as fh:
            for ch in r.iter_content(1 << 20):
                fh.write(ch)
        print("ok", x["id"])


if __name__ == "__main__":
    mode, inp, out = sys.argv[1], json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    aday(inp, out) if mode == "aday" else indir(inp, out)
