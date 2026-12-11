"""Yeşil ekran 'dans eden yavru kedi' açılış sahnesi (kullanıcının 11 Ara sabah gönderdiği kayıt).

Kaynak: /home/claude/sabit/kedi_dans.mp4 (1170x2532, 60 fps, ~7 sn). Müzik ~0.6 sn'de başlar.
SS=0.6'dan DUR=4.0 sn kullanılır, ses KORUNUR (sonda kısa kısılma).
Instagram arayüzü kırpılır (üst ikonlar, sağ ikon sütunu, alt kullanıcı adı/yorum), yeşil silinir, kedi 330 px aşağıda.

python tools/kedi_dans.py <arka_plan.(jpg|mp4)> <cikti.mp4> [bg_ss]
telefon_reels.main(..., story_mp4=<cikti.mp4>, story_ss=0, story_dur=DUR, story_ui=False); bait t0=0,t1=DUR,top=280, kanca ≤2 satır.
"""
import subprocess
import sys

SRC = "/home/claude/sabit/kedi_dans.mp4"
SS, DUR = 0.6, 4.0
CROP = "crop=1015:1680:0:300"


def main(bg, out, bg_ss="0"):
    vid = bg.lower().endswith((".mp4", ".mov"))
    bg_in = ["-ss", str(bg_ss), "-i", bg] if vid else ["-loop", "1", "-i", bg]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *bg_in, "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-filter_complex",
                    "[0]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1[bg];"
                    f"[1:v]fps=30,{CROP},chromakey=0x03EE02:0.2:0.08,despill=type=green,scale=1080:-2:flags=lanczos[cat];"
                    "[bg][cat]overlay=0:330:shortest=1,format=yuv420p",
                    "-t", str(DUR), "-an", "-c:v", "libx264", "-crf", "14", out], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-vn",
                    "-af", f"afade=t=out:st={DUR - 0.3}:d=0.3", "-c:a", "aac", "-b:a", "192k", out.rsplit(".", 1)[0] + ".m4a"], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
