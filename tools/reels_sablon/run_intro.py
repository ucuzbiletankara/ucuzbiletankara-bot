import sys,json; sys.path.insert(0,'/home/claude/ucuzbiletankara-bot/tools')
import telefon_reels as t
STORY=sys.argv[1] if len(sys.argv)>1 else '/home/claude/bcn2/dans_sahne.mp4'
DUR=float(sys.argv[2]) if len(sys.argv)>2 else 4.0
p=json.load(open('/home/claude/bcn2/post.json'))['pick']
C='/home/claude/bcn2/dl/clips/'
import glob,subprocess,os
os.makedirs('/home/claude/bcn2/gal',exist_ok=True)
segs=sorted(glob.glob('/home/claude/bcn2/seg/[0-9][0-9].mp4'))
gal=[]
for i,(n,ss) in enumerate([(0,0.0),(1,0.4),(2,0.4),(3,3.0),(4,1.5),(5,1.0),(6,1.0),(1,3.0),(2,3.0),(3,0.2)]):
    g=f'/home/claude/bcn2/gal/{i:02d}.jpg'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-i',f'/home/claude/bcn2/seg/0{n}.mp4','-frames:v','1','-q:v','2',g],check=True); gal.append(g)
for i,(f,ss) in enumerate([('ac/90.mp4',1.0),('ac/91.mp4',1.5)]):
    g=f'/home/claude/bcn2/gal/a{i}.jpg'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-i','/home/claude/bcn2/'+f,'-frames:v','1','-q:v','2',g],check=True); gal.append(g)
print(t.main(p,STORY,gal,'/home/claude/bcn2/intro.mp4',"",chrome='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',story_ss=0,legs=None,story_dur=DUR,story_ui=False,calc=False))
