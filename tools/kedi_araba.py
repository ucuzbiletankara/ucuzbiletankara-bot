"""Yeşil ekran 'araba süren kedi' açılış sahnesi (kullanıcının 9 Ara gece gönderdiği kayıt).

Kaynak: /home/claude/sabit/kedi_araba.mov (1170x2532, 60 fps, ~6.1 sn, sesli).
Instagram arayüzü kırpılır (üst ikonlar, sağ ikon sütunu, alt kullanıcı adı/yorum çubuğu), yeşil (8,240,3) silinir,
arka plana o günün şehri konur (4K video tercih; yoksa dikey foto). Orijinal ses KORUNUR.

python tools/kedi_araba.py <arka_plan.(mp4|jpg)> <cikti.mp4> [bg_ss]
→ <cikti.mp4> (DUR sn, sessiz görüntü) + aynı adla .m4a (orijinal ses).
telefon_reels.main(..., story_mp4=<cikti.mp4>, story_ss=0, story_dur=DUR, story_ui=False); plan'da bait t0=0,t1=DUR,top=260.
"""
import subprocess
import sys

SRC = "/home/claude/sabit/kedi_araba.mov"
SS, DUR = 0.3, 5.4
CROP = "crop=1010:1705:0:285"  # x0..1010 (sağ ikonlar dışarıda), y285..1990 (üst ikonlar ve alt yazılar dışarıda)


def main(bg, out, bg_ss="0"):
    vid = bg.lower().endswith((".mp4", ".mov"))
    bg_in = ["-ss", str(bg_ss), "-i", bg] if vid else ["-loop", "1", "-i", bg]
    bgf = ("[0]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1[bg];")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *bg_in, "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-filter_complex",
                    bgf + f"[1:v]fps=30,{CROP},chromakey=0x08F003:0.17:0.07,despill=type=green,"
                    "scale=-2:1920:flags=lanczos,crop=1080:1920:0:0[cat];[bg][cat]overlay=0:0:shortest=1,format=yuv420p",
                    "-t", str(DUR), "-an", "-c:v", "libx264", "-crf", "14", out], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-vn",
                    "-af", f"afade=t=out:st={DUR - 0.25}:d=0.25", "-c:a", "aac", "-b:a", "192k", out.rsplit(".", 1)[0] + ".m4a"], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
