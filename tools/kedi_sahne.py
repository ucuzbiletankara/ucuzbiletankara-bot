"""Yeşil ekran 'büyücü kedi' açılış sahnesi (kullanıcı onaylı örnek, 8 Ara 2026).

Kaynak: kullanıcının gönderdiği ekran kaydı (/home/claude/sabit/kedi_yesil.mp4, 1170x2532, 60 fps).
Kaynakta 0.5 sn'den 5.5 sn'ye: kedi bakınır, patilerini kaldırır, ~5.2 sn'de klavyeye vurur; geçiş vuruştan SONRA.
Instagram arayüzü kırpılır, yeşil silinir, kedi o günün şehir fotoğrafının önüne konur. Klavye sesi KORUNUR.

python tools/kedi_sahne.py <arka_plan.jpg> <cikti.mp4>
→ <cikti.mp4> (5.0 sn, sessiz görüntü) ve aynı adla .m4a (klavye sesi). Son videoya ses ekleme:
  ffmpeg -i son.mp4 -i <cikti>.m4a -filter_complex "[1:a]apad[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -t <süre> out.mp4
telefon_reels.main(..., story_mp4=<cikti.mp4>, story_ss=0, story_dur=5.0, story_ui=False); plan'da bait t0=0,t1=5.0,top=260.
"""
import subprocess
import sys

SRC = "/home/claude/sabit/kedi_yesil.mp4"
SS, DUR = 0.5, 5.0


def main(bg, out):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", bg, "-ss", str(SS), "-t", str(DUR), "-i", SRC,
                    "-filter_complex",
                    "[0]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1[bg];"
                    "[1:v]fps=30,crop=910:1120:120:560,chromakey=0x03F103:0.16:0.06,despill=type=green,scale=1080:-2:flags=lanczos[cat];"
                    "[bg][cat]overlay=0:H-h:shortest=1,format=yuv420p",
                    "-t", str(DUR), "-an", "-c:v", "libx264", "-crf", "14", out], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-vn",
                    "-af", f"afade=t=out:st={DUR - 0.2}:d=0.2", "-c:a", "aac", "-b:a", "192k", out.rsplit(".", 1)[0] + ".m4a"], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
