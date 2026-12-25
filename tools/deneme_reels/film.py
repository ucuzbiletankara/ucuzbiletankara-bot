"""Deneme reels: gri Ankara → saat 12:00 bildirimi → 7 günde 7 şehir → renkli Ankara → başa döner."""
import cv2,numpy as np,subprocess,sys
W,H,FPS=1080,1920,30; O='_ov/'; F=lambda t:round(t*FPS)
# --- katmanlar: önceden çarpılmış alfa, sadece dolu kutu
class L:
    def __init__(s,n):
        im=cv2.imread(O+n+'.png',cv2.IMREAD_UNCHANGED); ys,xs=np.where(im[...,3]>0); s.y,s.x=ys.min(),xs.min(); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
        a=im[...,3:].astype(np.uint16); s.rgb=((im[...,:3]*a+127)//255).astype(np.uint8); s.a=cv2.merge([im[...,3]]*3)
def koy(fr,l,dx=0,dy=0,s=1.,al=1.):
    if al<=0.004: return
    rgb,a=l.rgb,l.a; h,w=a.shape[:2]; x,y=l.x+dx,l.y+dy
    if abs(s-1)>1e-3:
        nw,nh=max(1,round(w*s)),max(1,round(h*s)); ip=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR; rgb,a=cv2.resize(rgb,(nw,nh),interpolation=ip),cv2.resize(a,(nw,nh),interpolation=ip); x+=(w-nw)/2; y+=(h-nh)/2; w,h=nw,nh
    x,y=round(x),round(y); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    rgb,a=rgb[y0-y:y1-y,x0-x:x1-x],a[y0-y:y1-y,x0-x:x1-x]
    if al<1: rgb,a=cv2.convertScaleAbs(rgb,alpha=al),cv2.convertScaleAbs(a,alpha=al)
    r=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(r,cv2.bitwise_not(a),scale=1/255),rgb)
A={n:L(n) for n in ['logo','s1','s2','s5a','s5b','s6','s7','buyuk_1159','buyuk_1200','buyuk_gun','saat_yarin','kart_yarin']+[f'cip_{i}' for i in range(8)]+[p+n for p in('saat_','kart_') for n in('ssh','lis','otp','ham','bud','bcn','par')]}
POP=[.55,.8,.98,1.09,1.06,1.02]
def pop(fr,n,k,**kw): koy(fr,A[n],s=POP[k] if 0<=k<len(POP) else 1.,**kw)
def yay(k,n=11):   # kart düşüşü: hafif taşmalı
    if k>=n: return 1.
    u=k/n; return 1+2.2*(u-1)**3+1.2*(u-1)**2
ez=lambda u: 0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
class V:
    def __init__(s,n): s.c=cv2.VideoCapture(f'src/k_{n}.mp4'); s.i=-1; s.n=int(s.c.get(7)); s.f=None
    def __call__(s,i):
        i=min(max(i,0),s.n-1)
        if i==s.i: return s.f.copy()
        if not s.i<i<s.i+12: s.c.set(1,i); s.i=i-1
        while s.i<i: ok,f=s.c.read(); s.i+=1; assert ok,(i,s.n)
        s.f=f; return f.copy()
VID={n:V(n) for n in('ank','ssh','lis','otp','ham','bud','bcn','par')}
LUT=np.clip((np.arange(256)/255)**.96*216+14,0,255).astype(np.uint8)
def gri(f):
    g=cv2.LUT(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),LUT); g=cv2.merge([cv2.add(g,7),g,cv2.subtract(g,4)]); return cv2.addWeighted(g,.93,f,.07,0)
# --- zaman çizelgesi (kare)
S1,S2,S3=0,F(2.6),F(5.1); VUR=S3+F(.9); AC=S3+F(2.6); SUR=[2.2,1.9,1.8,1.7,1.7,1.7,1.9]
SEH=['ssh','lis','otp','ham','bud','bcn','par']; B=[AC]
for d in SUR: B.append(B[-1]+F(d))
S5=B[-1]; S5b=S5+F(2.3); S6=S5b+F(2.1); S7=S6+F(2.7); SON=S7+F(2.0)
ANK0=F(2.0)       # 1. karede Ankara videosunun konumu; son sahne tam buraya bağlanır (kusursuz döngü)
def daire(f0,f1,u,cx,cy):   # f1, merkezden büyüyen daireyle açılır
    r=ez(u)*2050+90; q=4; m=np.zeros((H//q,W//q),np.uint8); cv2.circle(m,(round(cx/q*16),round(cy/q*16)),round(r/q*16),255,-1,cv2.LINE_AA,4); m=cv2.merge([cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)]*3)
    return cv2.add(cv2.multiply(f1,m,scale=1/255),cv2.multiply(f0,cv2.bitwise_not(m),scale=1/255))
def it(f0,f1,u):            # yeni gün soldan iter
    x=round(W*(1-(1-u)**3)); o=np.empty_like(f0); 
    if x<W: o[:,x:]=f0[:,:W-x]
    if x>0: o[:,:x]=f1[:,W-x:]
    return o
RENK=np.clip(np.linspace(0,255,220),0,255).astype(np.uint8)
def renk(f,u):              # renk soldan sağa yayılır
    g=gri(f); x=round(u*(W+220))-220; m=np.zeros(W,np.uint8); xs=np.arange(W)-x; m=np.clip(255-xs*255/220,0,255).astype(np.uint8); m=cv2.merge([np.repeat(m[None],H,0)]*3)
    return cv2.add(cv2.multiply(f,m,scale=1/255),cv2.multiply(g,cv2.bitwise_not(m),scale=1/255))
def kare(i):
    if i<S2: fr=gri(VID['ank'](ANK0+i)); koy(fr,A['logo']); koy(fr,A['s1']); return fr
    if i<S3: fr=gri(VID['ank'](ANK0+i)); koy(fr,A['logo']); pop(fr,'s2',i-S2); return fr
    if i<AC+12:
        fr=cv2.convertScaleAbs(gri(VID['ank'](ANK0+min(i,AC+11))),alpha=1-.24*ez((i-S3+1)/8)); k=i-VUR; u=ez((i-AC+2)/12)   # u: büyük saat → küçük saat
        if i>=AC: fr=daire(fr,VID['ssh'](i-AC),(i-AC+1)/12,540,640)
        koy(fr,A['logo']); tit=round(9*np.sin(k*2.6)*max(0,1-k/9)) if k>=0 else 0
        if u<1:
            b=max(0,1-2.4*u); koy(fr,A['buyuk_gun'],al=b); nm='buyuk_1200' if k>=0 else 'buyuk_1159'
            s=1+.10*max(0,1-k/7) if k>=0 else 1; koy(fr,A[nm],dx=tit,dy=round(-150*u),s=s*(1-.62*u),al=b)
        y=max(0,2*u-1); koy(fr,A['saat_ssh'],al=y)
        if k>=0:
            p=yay(k); koy(fr,A['kart_ssh'],dx=tit,dy=round(210*(1-u)-170*(1-p)),al=min(1,k/4+.25))
        koy(fr,A['cip_1'],al=y)
        return fr
    if i<S5:
        j=max(q for q in range(7) if B[q]<=i); n=SEH[j]; k=i-B[j]; fr=VID[n](k)
        if j and k<7: fr=it(VID[SEH[j-1]](B[j]-B[j-1]+k),fr,(k+1)/7)
        koy(fr,A['logo']); koy(fr,A['saat_'+n])
        if j and k<11:
            if k<4: koy(fr,A['kart_'+SEH[j-1]],dy=-round(16*k*k),al=1-k/4)
            if k>=2: koy(fr,A['kart_'+n],dy=round(-150*(1-yay(k-2,9))),al=min(1,(k-1)/3))
        else: koy(fr,A['kart_'+n])
        koy(fr,A[f'cip_{j+1}' if k>=3 or j==0 else f'cip_{j}']); return fr
    t=ANK0+S5b-S5+i-S5 if False else F(7.6)+i-S5
    if i<S7:
        fr=VID['ank'](t); k=i-S5
        if k<F(1.1): fr=renk(fr,ez(k/F(1.1)))
        if k<7: fr=it(VID['par'](B[7]-B[6]+k),fr,(k+1)/7)
        koy(fr,A['logo'])
        if i<S5b: pop(fr,'s5a',k)
        elif i<S6: pop(fr,'s5b',i-S5b)
        else:
            q=i-S6; al=min(1,q/5); koy(fr,A['saat_yarin'],al=al); koy(fr,A['kart_yarin'],dy=round(-150*(1-yay(q))),al=min(1,q/4+.2),dx=round(5*np.sin(q*2.6)) if q>F(2.2) else 0); 
            if q>=5: pop(fr,'s6',q-5)
        return fr
    # son sahne: Ankara tekrar griye döner ve 1. kareye birebir bağlanır
    k=i-S7; f=VID['ank'](ANK0-(SON-i)); u=ez((k-F(.7))/F(1.1)); g=gri(f); fr=cv2.addWeighted(g,u,f,1-u,0)
    if k<8: a=ez((k+1)/8); fr=cv2.addWeighted(fr,a,VID['ank'](t),1-a,0)
    koy(fr,A['logo']); pop(fr,'s7',k); return fr
if __name__=='__main__':
    print('süre',SON/FPS,'vuruş',VUR/FPS,'açılış',AC/FPS,'şehirler',[round(b/FPS,2) for b in B],'renk',S5/FPS,'yarın',S6/FPS,'döngü',S7/FPS)
    if sys.argv[1]=='on':
        R=[]
        for t in [float(x) for x in sys.argv[2].split(',')]:
            f=cv2.resize(kare(min(F(t),SON-1)),(330,587),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{t}',(6,578),0,.6,(0,0,255),2); R.append(f)
        n=9; R+=[np.zeros_like(R[0])]*(-len(R)%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(R[a:a+n]) for a in range(0,len(R),n)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','film_gecici.mp4'],stdin=subprocess.PIPE)
        for i in range(SON): p.stdin.write(cv2.cvtColor(kare(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; import os; os.replace('film_gecici.mp4',sys.argv[2]); print('tamam')
