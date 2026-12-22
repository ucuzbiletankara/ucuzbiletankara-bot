"""Hamburg: fotoğraflar tam boy (yükseklik=1920, büyütme yok), kamera yatayda kayar. Videolar en az 1080p'den küçültülür."""
import subprocess, sys
import cv2, numpy as np
SRC='src/'; W,H,FPS=1080,1920,30
GR="eq=saturation=1.12:contrast=1.02:gamma=1.05,"
ENC=['-an','-r','30','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p']
def vid(out,f,ss,d,x=None):
    crop=f"crop=ih*9/16:ih:(iw-ih*9/16)*{x}:0," if x is not None else ""
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(d),'-i',SRC+f,'-vf',f"{crop}scale=1080:1920:flags=lanczos,{GR}fps=30,setsar=1,format=yuv420p",*ENC,out],check=True); print(out)
class Konfeti:
    C=[(51,197,255),(60,60,235),(235,160,40),(90,200,80),(200,80,220),(255,255,255)]
    def __init__(s,n=90,seed=3):
        r=np.random.default_rng(seed); s.x=r.uniform(0,W,n); s.y=r.uniform(-1500,-40,n); s.v=r.uniform(620,1050,n); s.a=r.uniform(20,70,n)
        s.p=r.uniform(0,6.28,n); s.w=r.uniform(5,11,n); s.sz=r.uniform(13,24,n); s.c=r.integers(0,len(s.C),n)
    def draw(s,im,t):
        for i in range(len(s.x)):
            y=s.y[i]+s.v[i]*t
            if y<-40 or y>H+40: continue
            x=s.x[i]+s.a[i]*np.sin(s.p[i]+2.2*t); k=abs(np.cos(s.p[i]+s.w[i]*t))*.85+.15
            box=cv2.boxPoints(((x,y),(s.sz[i],s.sz[i]*1.7*k),np.degrees(s.p[i]+1.5*t)))
            cv2.fillPoly(im,[np.round(box*16).astype(np.int32)],s.C[s.c[i]],cv2.LINE_AA,4)
def pan(out,f,d,c0,c1,konfeti=False):
    """c0,c1: kadraj merkezinin fotoğraf genişliğine oranı (başlangıç, bitiş)"""
    im=cv2.imread(SRC+f); h,w=im.shape[:2]; assert h>=H, 'büyütme olur'
    im=cv2.resize(im,(round(w*H/h),H),interpolation=cv2.INTER_AREA); w=im.shape[1]; n=round(d*FPS); kf=Konfeti() if konfeti else None
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf',GR+'setsar=1,format=yuv420p',*ENC,out],stdin=subprocess.PIPE)
    for i in range(n):
        u=i/(n-1); e=u*u*(3-2*u)*.35+u*.65
        x=min(max((c0+(c1-c0)*e)*w-W/2,0),w-W)
        fr=cv2.warpAffine(im,np.float32([[1,0,-x],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR)
        if kf: kf.draw(fr,i/FPS)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); assert p.wait()==0; print(out)
D=3.3
if __name__=='__main__':
    vid('ac/90.mp4','209560.mp4',23.5,2.5,0.735)
    pan('ac/91.mp4','s264.jpg',3.0,0.30,0.52)
    pan('seg/00.mp4','s257.jpg',D,0.22,0.36,konfeti=True)
    pan('seg/01.mp4','s287.jpg',D,0.36,0.50)
    pan('seg/02.mp4','s249.jpg',D,0.32,0.62)
    pan('seg/03.mp4','s306.jpg',D,0.57,0.41)
    vid('seg/04.mp4','218405.mp4',22.5,D,0.42)
    vid('seg/05.mp4','15a84484-13616829_1080_1920_30fps.mp4',4.0,D)
    vid('seg/06.mp4','4939b3fd-16929960_1080_1920_30fps.mp4',0.6,D)
    open('list_ac.txt','w').write("file 'ac/90.mp4'\nfile 'ac/91.mp4'\n")
    open('list_scenes.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(7)))
    for a,b in (('list_ac.txt','acilis.mp4'),('list_scenes.txt','scenes.mp4')):
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',a,'-c','copy',b],check=True)
