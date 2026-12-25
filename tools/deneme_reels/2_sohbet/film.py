import cv2,numpy as np,subprocess,sys,os
W,H,FPS=1080,1920,30; O='_ov/'; F=lambda t:round(t*FPS)
class L:
    def __init__(s,n):
        im=cv2.imread(O+n+'.png',cv2.IMREAD_UNCHANGED); al=im[...,3]; ys=np.where((al>=235).any(1))[0]; s.top,s.bot=ys[0],ys[-1]+1; s.h=s.bot-s.top
        ys,xs=np.where(al>0); s.y,s.x=ys.min(),xs.min(); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]; a=im[...,3:].astype(np.uint16); s.rgb=((im[...,:3]*a+127)//255).astype(np.uint8); s.a=cv2.merge([im[...,3]]*3)
def koy(fr,l,dx=0,dy=0,s=1.,al=1.,ank=0):   # ank: -1 sol, 1 sağ, 0 orta; ölçek alt köşeden
    if al<=.004: return
    rgb,a=l.rgb,l.a; h,w=a.shape[:2]; x,y=l.x+dx,l.y+dy
    if abs(s-1)>1e-3:
        nw,nh=max(1,round(w*s)),max(1,round(h*s)); ip=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR; rgb,a=cv2.resize(rgb,(nw,nh),interpolation=ip),cv2.resize(a,(nw,nh),interpolation=ip); x+=(w-nw)*(ank+1)/2; y+=(h-nh)*(.5 if ank==0 else 1); w,h=nw,nh
    x,y=round(x),round(y); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    rgb,a=rgb[y0-y:y1-y,x0-x:x1-x],a[y0-y:y1-y,x0-x:x1-x]
    if al<1: rgb,a=cv2.convertScaleAbs(rgb,alpha=al),cv2.convertScaleAbs(a,alpha=al)
    fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(fr[y0:y1,x0:x1],cv2.bitwise_not(a),scale=1/255),rgb)
class V:
    def __init__(s,n): s.c=cv2.VideoCapture(f'src/k_{n}.mp4'); s.i=-1; s.n=int(s.c.get(7)); s.f=None
    def __call__(s,i):
        i=min(max(i,0),s.n-1)
        if i==s.i: return s.f.copy()
        if not s.i<i<s.i+12: s.c.set(1,i); s.i=i-1
        while s.i<i: ok,f=s.c.read(); s.i+=1; assert ok
        s.f=f; return f.copy()
ank,b1,b1b,b2=V('ank'),V('bud1'),V('bud1'),V('bud2')
ez=lambda u:0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
POP=[.35,.72,.96,1.06,1.05,1.02]
MES=[('m1',-1,1),('m2',.7,-1),('m3',2.1,-1),('m4',3.5,-1),('m5',4.3,1),('m6',6.0,-1),('m7',7.8,-1),('m8',9.6,-1),('m9',11.2,1),('m10',12.2,-1),('vid',13.4,-1),('m12',19.9,1),('m13',21.5,-1),('m14',23.1,-1),('m15',24.5,-1),('m16',25.6,1),('sis',27.3,0)]
YAZ={'m3':1.3,'m6':5.3,'m8':8.8,'vid':12.8,'m13':20.8}
AC0,AC1=14.3,14.75; HERO2=17.3; KAP0,KAP1=19.25,19.6; SONT=28.9; SURE=31.4
S={n:L(n) for n in [m[0] for m in MES if m[0]!='vid']+['yaz0','yaz1','yaz2','bas1','bas2','kanca','son','marka','not','konum','t1','t2','oynat']}
KIM={'m1':'B','m2':'C','m3':'E','m4':'C','m5':'B','m6':'E','m7':'C','m8':'E','m9':'B','m10':'C','vid':'E','m12':'B','m13':'E','m14':'E','m15':'C','m16':'B','sis':'-'}
TW,TH=440,560; ALT=1290
def yuk(n): return TH if n=='vid' else S[n].h
def yerlesim(t):
    """görünen öğeler (ad, kare, y, h) ve kaydırma"""
    G=[];y=0;prev=None
    for n,t0,_ in MES:
        k=t-t0
        if k>=0: tip='m'
        elif n in YAZ and t>=YAZ[n]: tip='y'
        else: break
        h=S['yaz0'].h if tip=='y' else yuk(n); y+=0 if prev is None else (16 if KIM[n]==prev else 30); prev=KIM[n]; G.append((n,tip,k if tip=='m' else t-YAZ[n],y,h)); y+=h
    return G,y
def kok(t): return 610-256*ez((t-3.3)/.45)
def hedef(t):
    G,y=yerlesim(t); return max(0,kok(t)+y-ALT)
_k={}
def kaydir(i):             # kaydırma: hedefe yumuşak yaklaşır (kare kare, önbellekli)
    if i<=0: return hedef(0)
    if i not in _k:
        j=i
        while j>0 and j not in _k: j-=1
        v=_k.get(j,hedef(0))
        for q in range(j+1,i+1): v+=(hedef(q/FPS)-v)*.34; _k[q]=v
    return _k[i]
def yuvarlak(w,h,r):
    m=np.zeros((h,w),np.uint8); r=max(1,min(r,w//2,h//2)); cv2.rectangle(m,(r,0),(w-r-1,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r-1),255,-1)
    for c in ((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)): cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
    return m
def pencere(fr,f,x,y,w,h,r,cer=0):   # videoyu (kırparak) yuvarlak pencereye koyar
    x,y,w,h=map(round,(x,y,w,h))
    if cer: pencere(fr,np.full((8,8,3),255,np.uint8),x-cer,y-cer,w+2*cer,h+2*cer,r+cer)
    fh,fw=f.shape[:2]; o=w/h
    if fw/fh>o: cw=round(fh*o); c=f[:,(fw-cw)//2:(fw-cw)//2+cw]
    else: ch=round(fw/o); a=round((fh-ch)*.38); c=f[a:a+ch]
    c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA); m=cv2.merge([yuvarlak(w,h,round(r))]*3); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    c,m=c[y0-y:y1-y,x0-x:x1-x],m[y0-y:y1-y,x0-x:x1-x]; b=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(c,m,scale=1/255),cv2.multiply(b,cv2.bitwise_not(m),scale=1/255))
def arka(i):
    t=i/FPS
    if t<KAP0-.1: return cv2.convertScaleAbs(ank(i),alpha=.86)
    k=i-F(KAP0); f=b1b(90+k)
    if k>=190: a=min(1,(k-190)/12); f=cv2.addWeighted(b2(60+k-190),a,f,1-a,0)
    return cv2.convertScaleAbs(f,alpha=.80)
SOLMA=np.clip((np.arange(H)-334)/34.,0,1); SM=cv2.merge([np.repeat((SOLMA*255).astype(np.uint8)[:,None],W,1)]*3)
def kare(i):
    t=i/FPS; tam=AC1<=t<KAP0; vr=None
    if not tam:
        bg=arka(i); fr=bg.copy(); G,_=yerlesim(t); ko=kok(t)-kaydir(i)
        for n,tip,k,y,h in G:
            kk=round(k*FPS); s=POP[kk] if kk<len(POP) else 1.; yan=dict((m[0],m[2]) for m in MES)[n]; Y=ko+y
            if Y+h<300: 
                if n=='vid': vr=(132,Y,TW,TH)
                continue
            if tip=='y': l=S[f'yaz{(kk//6)%3}']; koy(fr,l,dy=Y-l.top,s=s,ank=-1); continue
            if n=='vid':
                vr=(132,Y,TW,TH); w,h2=TW*s,TH*s; f=b1(0 if t<AC0 else 0); pencere(fr,f,132,Y+TH-h2,w,h2,38,cer=8); koy(fr,S['oynat'],dx=132+w/2-465,dy=Y+TH-h2/2-465,s=s); continue
            l=S[n]; koy(fr,l,dy=Y-l.top,s=s if n!='m1' else 1,ank=yan)
        fr=cv2.add(cv2.multiply(fr,SM,scale=1/255),cv2.multiply(bg,cv2.bitwise_not(SM),scale=1/255))
        gec=t-27.3; koy(fr,S['bas1' if gec<0 else 'bas2'],s=1+.05*max(0,1-gec*5) if gec>=0 else 1)
        if t<3.75: koy(fr,S['kanca'],al=1-ez((t-3.3)/.3),dy=-60*ez((t-3.3)/.4))
    if AC0<=t<KAP1:
        k=i-F(AC0); f=b1(k) if t<HERO2 else b2(i-F(HERO2))
        if t>=HERO2 and i-F(HERO2)<5: a=(i-F(HERO2)+1)/6; f=cv2.addWeighted(f,a,b1(k),1-a,0)
        if tam: fr=f
        else:
            u=ez((t-AC0)/(AC1-AC0)) if t<AC1 else 1-ez((t-KAP0)/(KAP1-KAP0)); x,y,w,h=vr or (132,-700,TW,TH); pencere(fr,f,x*(1-u),y*(1-u),w+(W-w)*u,h+(H-h)*u,38*(1-u)+1)
        if tam:
            q=t-AC1; koy(fr,S['konum'],al=min(1,q*6))
            for n,t0,y,a in (('t1',15.5,310,-1),('t2',17.7,472,1)):
                kk=i-F(t0)
                if kk>=0: koy(fr,S[n],dy=y-S[n].top,s=POP[kk] if kk<len(POP) else 1.,ank=a)
    if t>=SONT:
        u=ez((t-SONT)/.3); fr=cv2.convertScaleAbs(cv2.addWeighted(fr,1-u,cv2.convertScaleAbs(b2(60+i-F(KAP0)-190),alpha=.72),u,0)); k=i-F(SONT)-8
        if k>=0: s=POP[k] if k<len(POP) else 1.; koy(fr,S['marka'],s=s); koy(fr,S['son'],s=s); koy(fr,S['not'],al=min(1,max(0,(k-8)/8)))
    return fr
SON=F(SURE)
if __name__=='__main__':
    if sys.argv[1]=='on':
        R=[]
        for t in [float(x) for x in sys.argv[2].split(',')]:
            f=cv2.resize(kare(min(F(t),SON-1)),(330,587),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{t}',(6,578),0,.6,(0,0,255),2); R.append(f)
        n=8; R+=[np.zeros_like(R[0])]*(-len(R)%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(R[a:a+n]) for a in range(0,len(R),n)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','20M','-bufsize','40M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','gecici.mp4'],stdin=subprocess.PIPE)
        for i in range(SON): p.stdin.write(cv2.cvtColor(kare(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace('gecici.mp4',sys.argv[2]); print('tamam',SON/FPS)
