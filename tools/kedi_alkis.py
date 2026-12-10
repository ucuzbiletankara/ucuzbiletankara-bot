"""Yeşil ekran 'alkışlayan kara kedi' açılış sahnesi (kullanıcının 10 Ara gece gönderdiği kayıt).

Kaynak: /home/claude/sabit/kedi_alkis.mp4 (1170x2532, 60 fps, ~9.8 sn). İlk ~0.9 sn kontrol merkezi (ekran kaydı başlangıcı),
~8.4 sn'den sonra "Tekrar izle" katmanı var → kullanılmaz. Alkış sesleri ~1.8, 2.75, 3.6, 4.3 sn.
SS=1.2'den DUR=3.6 sn: kedi bakar, 4 kez alkışlar; son alkıştan hemen sonra geçiş. Orijinal ses KORUNUR.
Instagram arayüzü (üst kullanıcı adı satırı, alt ikonlar) kırpılır, yeşil silinir, arka plana şehir konur.

python tools/kedi_alkis.py <arka_plan.(jpg|mp4)> <cikti.mp4> [bg_ss]
telefon_reels.main(..., story_mp4=<cikti.mp4>, story_ss=0, story_dur=DUR, story_ui=False); bait t0=0,t1=DUR,top=280 (kedi 330 px aşağı kaydırıldı; kanca 2 satırı geçmesin).
"""
import subprocess
import sys

SRC = "/home/claude/sabit/kedi_alkis.mp4"
SS, DUR = 1.2, 3.6
CROP = "crop=1170:1700:0:475"  # y475..2175: üstte kullanıcı adı satırı, altta ikonlar dışarıda


def main(bg, out, bg_ss="0"):
    vid = bg.lower().endswith((".mp4", ".mov"))
    bg_in = ["-ss", str(bg_ss), "-i", bg] if vid else ["-loop", "1", "-i", bg]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *bg_in, "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-filter_complex",
                    "[0]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1[bg];"
                    f"[1:v]fps=30,{CROP},chromakey=0x02D002:0.22:0.08,despill=type=green,"
                    "scale=-2:1920:flags=lanczos,crop=1080:1920[cat];[bg][cat]overlay=0:330:shortest=1,format=yuv420p",
                    "-t", str(DUR), "-an", "-c:v", "libx264", "-crf", "14", out], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-vn",
                    "-af", f"afade=t=out:st={DUR - 0.15}:d=0.15", "-c:a", "aac", "-b:a", "192k", out.rsplit(".", 1)[0] + ".m4a"], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
