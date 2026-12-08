"""Kullanıcının çektiği/kurguladığı videoya yazı + logo ekler (30 Kasım). Videonun çözünürlüğü ve kare hızı korunur.

Kullanım: python3 tools/kullanici_reels.py <video> <post.json> <zaman_cizelgesi.json> <çıktı.mp4>
Zaman çizelgesi: [{"t0": 0, "t1": 2.5, "kind": "bait|hook|proof|label|center", "text": "..."}]
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot.reel import CSS, FONTS, overlays  # noqa: E402


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,bit_rate", "-of", "json", path], capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"], int(s.get("bit_rate", 0))


def page(body, fonts=FONTS):
    return f'<!doctype html><html><head><meta charset="utf-8">{fonts}<style>{CSS}</style></head><body>{body}</body></html>'


def main(video, post_json, plan_json, out, chrome=None, fonts=FONTS):
    from playwright.sync_api import sync_playwright
    w, h, fps, br = probe(video)
    scale = w / 1080
    p = json.loads(Path(post_json).read_text(encoding="utf-8"))["pick"]
    plan = json.loads(Path(plan_json).read_text(encoding="utf-8"))
    base = overlays(p, {})
    work = Path(out).parent / "_ov"
    work.mkdir(parents=True, exist_ok=True)
    logo = page('<div class="brand">ucuzbilet<span>ankara</span></div>', fonts)
    pngs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)

        def shot(html, name):
            f = work / f"{name}.html"
            f.write_text(html.replace(FONTS, fonts), encoding="utf-8")
            pg.goto(f.as_uri(), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            png = work / f"{name}.png"
            pg.screenshot(path=str(png), omit_background=True)
            return png

        logo_png = shot(logo, "logo")
        for i, it in enumerate(plan):
            k, t = it["kind"], it.get("text", "")
            if k in ("bait", "hook", "proof"):
                html = base[k].replace('<div class="brand">ucuzbilet<span>ankara</span></div>', "")
                if k == "bait" and t:
                    html = page(f'<div class="wrap" style="top:{it.get("top", 640)}px"><div class="cap" style="font-size:96px">{t}</div></div>', fonts)
            elif k == "label":
                sub = it.get("sub", "")
                html = page(f'<div class="wrap" style="top:300px"><div class="cap" style="font-size:66px">{t}</div>'
                            + (f'<div class="cap" style="font-size:40px;font-weight:800">{sub}</div>' if sub else "") + "</div>", fonts)
            else:  # center
                html = page(f'<div class="wrap" style="top:760px"><div class="cap" style="font-size:76px">{t}</div></div>', fonts)
            pngs.append((shot(html, f"ov{i:02d}"), it["t0"], it["t1"]))
        b.close()
    # Bellek dostu: zaman aralıklarına göre katmanları önceden tek PNG'de birleştir, tek akış olarak bindir.
    from PIL import Image
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True, check=True).stdout.strip())
    cuts = sorted({0.0, dur} | {min(dur, max(0.0, t)) for _, a, b in pngs for t in (a, b)})
    logo_im = Image.open(logo_png).convert("RGBA")
    cache, lines = {}, []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-3:
            continue
        mid = (a + b) / 2
        act = tuple(str(png) for png, t0, t1 in pngs if t0 <= mid < t1)
        if act not in cache:
            im = logo_im.copy()
            for f in act:
                im.alpha_composite(Image.open(f).convert("RGBA"))
            path = work / f"comp_{len(cache):02d}.png"
            im.save(path)
            cache[act] = path
        lines.append(f"file '{cache[act]}'\nduration {b - a:.4f}\n")
    lines.append(f"file '{cache[act]}'\n")
    lst = work / "ov_list.txt"
    lst.write_text("".join(lines))
    target = max(br, 40_000_000)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-f", "concat", "-safe", "0", "-i", str(lst),
           "-filter_complex", f"[1:v]fps={fps},format=rgba[ov];[0:v][ov]overlay=0:0:eof_action=pass,format=yuv420p[vout]",
           "-map", "[vout]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
           "-maxrate", str(int(target * 1.3)), "-bufsize", str(int(target * 2)), "-profile:v", "high", "-level", "5.2",
           "-r", fps, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "copy", "-movflags", "+faststart", "-t", f"{dur:.3f}", out]
    subprocess.run(cmd, check=True)
    print("tamam:", out, probe(out))


if __name__ == "__main__":
    import os
    main(*sys.argv[1:5], chrome=os.environ.get("CHROME_PATH"))
