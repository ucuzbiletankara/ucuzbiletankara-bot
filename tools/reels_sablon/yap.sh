set -e
cd /home/claude/int
python3 build.py >/dev/null
python3 run_intro.py /home/claude/int/acilis.mp4 5.5 2>/dev/null
ffmpeg -v error -y -i intro.mp4 -i scenes.mp4 -filter_complex "[0:v]trim=0:9.2,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.4,fps=30,scale=1080:1920,setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -an -c:v libx264 -crf 12 -preset fast -r 30 edit.mp4
python3 run.py
