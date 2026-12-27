"""Üsküp + Ohri: fotoğraflar tam boy (yükseklik=1920, büyütme yok), kamera yatayda kayar. Videolar en az 1080p'den küçültülür."""
import subprocess, sys
import cv2, numpy as np
SRC='src/'; W,H,FPS=1080,1920,30
GR="eq=saturation=1.12:contrast=1.02:gamma=1.05,"
ENC=['-an','-r','30','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p']
def vid(out,f,ss,d,x=None,gr=None,yavas=False):
    crop=f"crop=ih*9/16:ih:(iw-ih*9/16)*{x}:0," if x is not None else ""
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-i',SRC+f,'-t',str(d),'-vf',f"{crop}scale=1080:1920:flags=lanczos,{gr or GR}{'setpts=N/30/TB,' if yavas else ''}fps=30,setsar=1,format=yuv420p",*ENC,out],check=True); print(out)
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
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'+GR+'setsar=1,format=yuv420p',*ENC,out],stdin=subprocess.PIPE)
    for i in range(n):
        u=i/(n-1); e=u*u*(3-2*u)*.35+u*.65
        x=min(max((c0+(c1-c0)*e)*w-W/2,0),w-W)
        fr=cv2.warpAffine(im,np.float32([[1,0,-x],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR)
        if kf: kf.draw(fr,i/FPS)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); assert p.wait()==0; print(out)

def sabit(out,f,d,s0=1.07,s1=1.012):
    """Dikey fotoğraf: çok hafif uzaklaşma, büyütme yok (kaynak genişliği yeterli olmalı)"""
    im=cv2.imread(SRC+f); h,w=im.shape[:2]; assert w/s0>=W, 'büyütme olur'; n=round(d*FPS)
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'+GR+'setsar=1,format=yuv420p',*ENC,out],stdin=subprocess.PIPE)
    for i in range(n):
        s=s0+(s1-s0)*i/(n-1); k=W/w*s; M=np.float32([[k,0,W/2-w*k/2],[0,k,H/2-h*k/2]])
        p.stdin.write(cv2.cvtColor(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0; print(out)
D=3.15
if __name__=='__main__':
    import os
    U='/mnt/user-data/uploads/'
    for a,k in (('a74515ff-13758519_1080_1920_60fps.mp4','u_tekne.mp4'),('68257128-12852382_1080_1920_60fps.mp4','u_matka.mp4'),('cdd2f6d0-14574729_2160_3840_30fps.mp4','u_meydan.mp4')):
        if not os.path.exists(SRC+k): os.symlink(U+a,SRC+k)
    subprocess.run([sys.executable,'bilet_anim.py','seg/00.mp4'],check=True)      # bilet 4,2 sn + Kaneo 3,15 sn
    vid('seg/01.mp4','u_tekne.mp4',0.5,D)
    pan('seg/02.mp4','yuzme.jpg',D,0.60,0.72)
    pan('seg/03.mp4','tavus.jpg',D,0.49,0.55)
    vid('seg/04.mp4','u_matka.mp4',1.0,D,gr='eq=saturation=1.45:contrast=1.08:gamma=1.22,')
    vid('seg/05.mp4','u_meydan.mp4',1.5,D,gr='eq=saturation=1.2:contrast=1.04:gamma=1.22,')
    pan('seg/06.mp4','kopru_gece.jpg',D,0.36,0.56)
    sabit('seg/07.mp4','trilece.jpg',D)
    open('list.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(8)))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','edit.mp4'],check=True)
