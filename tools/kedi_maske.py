"""Maskeli selfie-çubuklu kedi açılışı (yeşil ekran ekran kaydı, kullanıcı 12 Ara).
Kullanım: python tools/kedi_maske.py <arka_plan.(jpg|mp4)> <out.mp4> [bg_ss]
Çıktı: out.mp4 (1080x1920, 4.3 sn) + out.m4a (orijinal ses). telefon_reels: story_dur=4.3, story_ui=False; bait t1=4.3 top=280.
"""
import subprocess, sys
SRC = "/home/claude/sabit/kedi_maske.mp4"
SS, DUR = 8.8, 4.3
CROP = "crop=1000:1650:0:300"   # sağdaki IG ikonları ve alttaki kullanıcı adı dışarıda
def main(bg, out, bg_ss="0"):
    img = bg.lower().endswith((".jpg", ".jpeg", ".png"))
    bgin = ["-loop", "1", "-t", str(DUR), "-i", bg] if img else ["-ss", bg_ss, "-t", str(DUR), "-i", bg]
    fc = ("[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[bg];"
          f"[1:v]fps=30,{CROP},chromakey=0x15FE0B:0.18:0.08,despill=type=green,scale=1080:-2[cat];"
          "[bg][cat]overlay=-130:main_h-overlay_h,format=yuv420p")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *bgin, "-ss", str(SS), "-t", str(DUR), "-i", SRC,
                    "-filter_complex", fc, "-t", str(DUR), "-an", "-c:v", "libx264", "-crf", "16", out], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(SS), "-t", str(DUR), "-i", SRC, "-vn",
                    "-af", f"afade=t=out:st={DUR-0.3}:d=0.3", "-c:a", "aac", "-b:a", "192k", out.rsplit(".", 1)[0] + ".m4a"], check=True)
if __name__ == "__main__":
    main(*sys.argv[1:])
