import sys,json; sys.path.insert(0,'/home/claude/ucuzbiletankara-bot/tools')
import telefon_reels as t
from pathlib import Path
G='/home/claude/sabit/gf/ofl'
fonts=""
p=json.load(open('/home/claude/dus/post.json'))['pick']; p['discount']=0.151
C='/home/claude/dus/dl/clips/'
gal=[C+f for f in ['6945028.jpg','2674621.jpg','1021013.jpg','1491686.jpg','2198092.jpg','183547.jpg','1046567.jpg','4427344.jpg','4893533.jpg']]
r=t.main(p,'/home/claude/sabit/ucak/382388.mp4',gal,'/home/claude/tel/intro.mp4',fonts,chrome='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',story_ss=2)
print(r)
