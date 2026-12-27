"""Açılış: basılı bilet (kağıt dokusu, gölge, damga) bulanık manzaranın önünde; bilet uçup gidince manzara netleşir ve 1. sahne olarak sürer.
python3 bilet_anim.py cikti.mp4 [kare_no kare_no ...]  -> kare verilirse sadece JPG önizleme"""
import cv2, numpy as np, subprocess, sys, math
W,H,FPS=1080,1920,30
T_BILET=4.2; T_SAHNE=3.15; N=round((T_BILET+T_SAHNE)*FPS)
VUR=27          # damganın kağıda değdiği kare (0,9 sn)
CIK0,CIK1=108,128   # biletin çıkışı
rng=np.random.default_rng(7)
# --- arka plan: Kaneo, yükseklik ekrana oturur, yatay kayar
im=cv2.imread('src/kaneo.jpg'); h,w=im.shape[:2]; bg=cv2.resize(im,(round(w*H/h),H),interpolation=cv2.INTER_AREA); BW=bg.shape[1]
hsv=cv2.cvtColor(bg,cv2.COLOR_BGR2HSV); hsv[...,1]=cv2.convertScaleAbs(hsv[...,1],alpha=1.12); bg=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
def bulanik(s):
    k=cv2.resize(bg,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); k=cv2.GaussianBlur(k,(0,0),s/4); return cv2.resize(k,(BW,H),interpolation=cv2.INTER_CUBIC)
SEV=[bulanik(22),bulanik(12),bulanik(6),bulanik(3),bg]
C0,C1=0.44,0.56
def arka(i,odak):
    u=i/(N-1); x=min(max((C0+(C1-C0)*u)*BW-W/2,0),BW-W); M=np.float32([[1,0,-x],[0,1,0]])
    f=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
    k=odak*(len(SEV)-1); a=int(min(k,len(SEV)-2)); t=k-a
    return f(SEV[a]) if t<1e-3 else (f(SEV[a+1]) if t>.999 else cv2.addWeighted(f(SEV[a]),1-t,f(SEV[a+1]),t,0))
# --- kağıt
TW=980
def oku(p,w):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED); return cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
t=oku('bilet/bilet.png',TW); TH=t.shape[0]; alfa=t[...,3]; k=t[...,:3].astype(np.float32)
lif=cv2.GaussianBlur(rng.normal(0,1,(TH,TW)).astype(np.float32),(0,0),.8); lif/=lif.std()
iri=cv2.resize(rng.normal(0,1,(TH//40+2,TW//40+2)).astype(np.float32),(TW,TH),interpolation=cv2.INTER_CUBIC)
k*= (1+.014*lif+.010*iri)[...,None]
yy,xx=np.mgrid[0:TH,0:TW].astype(np.float32)
k*= (1.03-.10*(yy/TH)-.04*(xx/TW))[...,None]                    # ışık yönü
kat=TH*.505; d=(yy-kat); k*= (1-.055*np.exp(-(d-3)**2/18)+.05*np.exp(-(d+3)**2/18)-.018*np.exp(-np.abs(d)/60)*(d>0))[...,None]   # hafif kat izi
ink=k.mean(2)<110; k[ink]+= (np.clip(rng.normal(8,10,ink.sum()),0,40))[:,None]     # baskı hafif solgun
kenar=cv2.erode(alfa,np.ones((5,5),np.uint8)); k[(alfa>0)&(kenar==0)]*=.93
TEMIZ=np.clip(k,0,255).astype(np.uint8)
# --- damga mürekkebi (çarpma karışımı)
dm=oku('bilet/damga.png',640); da=dm[...,3].astype(np.float32)/255
lek=cv2.GaussianBlur(rng.normal(0,1,da.shape).astype(np.float32),(0,0),2.2); lek/=lek.std(); da*=np.clip(1.02-.16*np.maximum(lek-.5,0)*2,.35,1)
DR=np.float32([43,33,198])   # BGR kırmızı
def damgala(olcek,opak):
    M=cv2.getRotationMatrix2D((da.shape[1]/2,da.shape[0]/2),11,olcek); cx,cy=672,TH*.532; M[0,2]+=cx-da.shape[1]/2; M[1,2]+=cy-da.shape[0]/2
    a=cv2.warpAffine(da,M,(TW,TH),flags=cv2.INTER_LINEAR)*opak; a=(a*(alfa/255.))[...,None]
    o=TEMIZ.astype(np.float32); m=o*(DR/255.)*.55+DR*.45
    return np.clip(o*(1-a)+m*a,0,255).astype(np.uint8)
DAMGALI=damgala(1,.93)
# --- 3B duruş
def durus(cx,cy,s,rz,rx,ry):
    f=2600.; P=np.float32([[-TW/2,-TH/2,0],[TW/2,-TH/2,0],[TW/2,TH/2,0],[-TW/2,TH/2,0]])*s
    a,b,c=[math.radians(v) for v in (rx,ry,rz)]
    Rx=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Ry=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Rz=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    Q=P@(Rz@Ry@Rx).T; z=f/(f+Q[:,2]); return np.float32(np.stack([cx+Q[:,0]*z,cy+Q[:,1]*z],1))
KOSE=np.float32([[0,0],[TW,0],[TW,TH],[0,TH]])
def koy(fr,yuz,q,golge=1.):
    M=cv2.getPerspectiveTransform(KOSE,q)
    a=cv2.warpPerspective(alfa,M,(W,H),flags=cv2.INTER_LINEAR); c=cv2.warpPerspective(yuz,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    g=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
    for (dx,dy,sg,op) in ((10,16,13,.42),(2,3,3,.30)):
        s=cv2.warpAffine(cv2.GaussianBlur(g,(0,0),sg),np.float32([[1,0,dx],[0,1,dy]]),(W//4,H//4)); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR)
        fr=cv2.multiply(fr,cv2.merge([cv2.convertScaleAbs(s,alpha=-op*golge,beta=255) if False else (255-(s.astype(np.float32)*op*golge)).astype(np.uint8)]*3),scale=1/255.)
    # kağıt kalınlığı
    A=cv2.merge([a]*3); ince=cv2.warpAffine(A,np.float32([[1,0,3],[0,1,4]]),(W,H)); fr=cv2.add(cv2.multiply(fr,255-ince,scale=1/255.),cv2.multiply(np.full_like(fr,(176,186,192)),ince,scale=1/255.))
    return cv2.add(cv2.multiply(fr,255-A,scale=1/255.),cv2.multiply(c,A,scale=1/255.))
ease=lambda u:1-(1-u)**3
def parlak(yuz,i):
    u=(i-46)/34
    if not 0<u<1: return yuz
    x0=-300+u*(TW+900); m=np.exp(-((xx+yy*.45-x0)/95)**2)*34; return cv2.add(yuz,cv2.merge([m.astype(np.uint8)]*3))
def kare(i):
    odak=0. if i<CIK0-4 else min(1,(i-CIK0+4)/26.); odak=odak*odak*(3-2*odak)
    fr=arka(i,odak)
    if i>=CIK1: return fr
    s0=.845; t=i/FPS
    a=ease(min(1,i/12)); s=s0*(1.075-.075*a); rz=-3.2+(-2.2)*(1-a)+.5*math.sin(t*1.7); rx=5+1.6*math.sin(t*1.3+1); ry=-7+2.6*math.sin(t*1.1); cx=540; cy=915+30*(1-a)+5*math.sin(t*1.9)
    dx=dy=0
    if i>=VUR:
        j=i-VUR; e=math.exp(-j/3.2); s*=1-.035*e*math.cos(j*1.1); dy=16*e*math.cos(j*1.5); dx=9*e*math.sin(j*2.1); rx+=5*e
    if i>=CIK0:
        u=(i-CIK0)/(CIK1-CIK0); v=u*u*(1.9*u-.9) if False else u**2.2*1.0-.12*math.sin(math.pi*min(u*2,1))*(u<.5)
        cy-=2150*v; cx+=260*v; rz+=24*v; rx+=30*v; s*=1-.12*v
    yuz=TEMIZ if i<VUR else DAMGALI
    yuz=parlak(yuz,i)
    q=durus(cx+dx,cy+dy,s,rz,rx,ry); fr=koy(fr,yuz,q)
    # inen damga (kağıda değmeden önce, büyükten küçüğe)
    if VUR-6<=i<VUR:
        u=(i-(VUR-6))/6; o=2.5-1.5*u**1.6; M=cv2.getPerspectiveTransform(KOSE,q); R=cv2.getRotationMatrix2D((da.shape[1]/2,da.shape[0]/2),11,o); R[0,2]+=672-da.shape[1]/2; R[1,2]+=TH*.532-da.shape[0]/2
        MM=M@np.vstack([R,[0,0,1]]); a=cv2.warpPerspective((da*255).astype(np.uint8),MM,(W,H)); a=cv2.GaussianBlur(a,(0,0),1+7*(1-u)); a=cv2.convertScaleAbs(a,alpha=.35+.6*u); A=cv2.merge([a]*3)
        fr=cv2.add(cv2.multiply(fr,255-A,scale=1/255.),cv2.multiply(np.full_like(fr,(43,33,198)),A,scale=1/255.))
    if VUR<=i<VUR+3: fr=cv2.convertScaleAbs(fr,alpha=1+.10*(1-(i-VUR)/3))
    return fr
if __name__=='__main__':
    out=sys.argv[1]
    if len(sys.argv)>2:
        K=[cv2.resize(kare(int(a)),(432,768),interpolation=cv2.INTER_AREA) for a in sys.argv[2:]]; cv2.imwrite(out,np.hstack(K),[1,90]); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-r','30','-c:v','libx264','-crf','12','-preset','fast',out],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(cv2.cvtColor(kare(i),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0; print(out,N/FPS)
