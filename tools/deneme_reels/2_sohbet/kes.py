import subprocess,glob
U='/mnt/user-data/uploads/'; g=lambda p:glob.glob(U+'*'+p+'*')[0]
def al(n,f,ss,d,vf,slow):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(d),'-i',f,'-vf',vf+(',setpts=N/30/TB' if slow else '')+',fps=30,setsar=1,format=yuv420p','-an','-c:v','libx264','-crf','12','-preset','fast','-g','15',f'src/k_{n}.mp4'],check=True)
al('ank','/home/claude/den/src/12717.mp4',0.6,20.4,"crop=1215:2160:(iw-1215)*0.50:0,scale=1080:1920:flags=lanczos,eq=saturation=1.35:contrast=1.05:gamma=1.18",True)
al('bud1',g('16296417'),0.6,9.8,"scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,eq=saturation=1.1:contrast=1.03:gamma=1.06",False)
al('bud2',g('14777334'),0.2,8.7,"scale=1080:1920:flags=lanczos,eq=saturation=1.12:contrast=1.03:gamma=1.08",True)
