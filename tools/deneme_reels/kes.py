import subprocess,glob
U='/mnt/user-data/uploads/'; H='/home/claude/'; g=lambda p: glob.glob(U+'*'+p+'*')[0]
G="eq=saturation=1.14:contrast=1.03:gamma=1.05"
C=[('ssh',g('16117127'),3.0,3.6,None),('lis',g('13498288'),2.9,3.0,None),('otp',g('17050891'),6.0,3.0,None),('ham',g('16929960'),0.8,3.0,None),
('bud',g('17099251'),0.4,3.0,None),('bcn',H+'bcn2/src/381257.mp4',1.0,3.0,0.487),('par',H+'par/src/203402.mp4',1.0,3.2,0.5)]
for n,f,ss,d,x in C:
    c=f"crop=ih*9/16:ih:(iw-ih*9/16)*{x}:0," if x is not None else ""
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(d),'-i',f,'-vf',f"{c}scale=1080:1920:flags=lanczos,{G},fps=30,setsar=1,format=yuv420p",'-an','-c:v','libx264','-crf','12','-preset','fast','-g','15',f'src/k_{n}.mp4'],check=True)
# Atakule: kule kadrajda kalsın diye pencere kuleyle birlikte kayar (kaynak 4096x2160, pencere 1215 px)
x="4096*(0.335-0.0107*t+0.012)-607"
subprocess.run(['ffmpeg','-v','error','-y','-i','src/12717.mp4','-vf',f"crop=1215:2160:'max(0,min(iw-1215,{x}))':0,scale=1080:1920:flags=lanczos,eq=saturation=1.35:contrast=1.06:gamma=1.22,fps=30,setsar=1,format=yuv420p",'-an','-c:v','libx264','-crf','12','-preset','fast','-g','15','src/k_ank.mp4'],check=True)
