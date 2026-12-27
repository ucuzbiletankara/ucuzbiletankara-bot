# Biletle açılan kurgu (27 Ara 2026). Proje klasörü: /home/claude/skp
set -e
cd /home/claude/skp
python3 bilet.py            # bilet.json -> bilet/bilet.png + damga.png
python3 build.py            # bilet_anim.py (bilet 4,2 sn + 1. sahne) + diğer sahneler -> edit.mp4
python3 run.py              # plan.json yazıları -> *_reels.mp4
