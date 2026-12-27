"""Tek konu videosu (kullanıcı, 27 Ara 2026): bilet -> takip reklamı -> uzun sahneler. FOTOĞRAF YASAK, yalnızca gerçek video.
python3 kur.py KLASOR [on | hepsi | yazi]      KLASOR/ayar.json + KLASOR/src/*.mp4"""
import json,os,re,subprocess,sys,wave,math
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2] if len(sys.argv)>2 else 'hepsi'; T=Path(__file__).resolve().parent; A=json.load(open(D/'ayar.json')); os.chdir(D)
for k in('_ov','bilet','seg','ses'): Path(k).mkdir(exist_ok=True)
W,H,FPS=1080,1920,30; VUR=26; VIZ=A.get('vizesiz',False); VUR2=49 if VIZ else 10**6
CIK0=118 if VIZ else 104; CIK1=CIK0+19; PR0=CIK0+9; PRN=84; S0=PR0+PRN-10   # PR0: reklam paneli girer; S0: 1. sahne başlar
CH='/usr/bin/google-chrome'; F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
sh=lambda *a,**k:subprocess.run([str(x) for x in a],check=True,**k)
ENC=['-an','-r','30','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p']
def vid(o,f,ss,d,x=None,gr='',dusuk=False):
    assert str(f).endswith('.mp4'),'fotoğraf yasak'
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f'src/{f}']).decode().strip().strip(',').split(',')[:2])
    assert dusuk or (h>=1920 and w>=1080), f'{f} yeterince net değil: {w}x{h}'   # dusuk: yalnızca kullanıcının kendi gönderdiği klip
    if dusuk: gr='unsharp=5:5:0.75:3:3:0.3,'+gr
    c=f"crop=ih*9/16:ih:(iw-ih*9/16)*{x}:0," if x is not None else ''
    sh('ffmpeg','-v','error','-y','-ss',ss,'-i',f'src/{f}','-t',d,'-vf',f"{c}{'hqdn3d=1.2:1.2:3:3,' if dusuk else ''}scale=1080:1920:flags=lanczos,{gr}fps=30,setsar=1,format=yuv420p",*ENC,o,stderr=subprocess.DEVNULL)
def kes(o,x,on=0.):
    """x['kesit']=[[ss,sn],...]: aynı ya da farklı ([ss,sn,'dosya.mp4']) klipten hızlı kesmeler; on: bilet/reklam altında akacak ek süre"""
    K=[list(k) for k in (x['kesit'] if 'kesit' in x else [[x['ss'],x['d']]])]; assert abs(sum(k[1] for k in K)-x['d'])<.02,(x['baslik'],sum(k[1] for k in K))
    if on: K=[[x.get('zemin_ss',max(K[0][0]-on,0)),on]]+K if 'kesit' in x else [[K[0][0],K[0][1]+on]]
    P=[]
    for i,k in enumerate(K):
        p=o.replace('.mp4',f'_{i}.mp4'); y={**x,'f':k[2] if len(k)>2 else x['f'],**({'x':None,'gr':'','dusuk':False} if len(k)>3 else {}),**(k[3] if len(k)>3 else {})}; vid(p,y['f'],k[0],round(k[1]*FPS)/FPS,y.get('x'),y.get('gr',''),y.get('dusuk',False)); P.append(p)   # k[3]: kesite özel x/gr/dusuk
    if len(P)==1: os.replace(P[0],o); return
    open(o+'.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in P)); sh('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',o+'.txt','-c','copy',o,stderr=subprocess.DEVNULL)
def oku(o):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',o,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
FONT=f"""@font-face{{font-family:P;font-weight:900;src:url('{u('Poppins-BlackItalic.ttf')}')}}@font-face{{font-family:P;font-weight:800;src:url('{u('Poppins-ExtraBoldItalic.ttf')}')}}@font-face{{font-family:SG;font-weight:300 700;src:url('{u('SpaceGrotesk.ttf')}')}}*{{box-sizing:border-box;margin:0}}"""
CAP="font-family:P;color:#fff;-webkit-text-stroke:10px #0b0f16;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.45);text-align:center;letter-spacing:-.5px"
YER={'baslik':300}
def html(b,css=''): return f'<!doctype html><meta charset=utf-8><style>{FONT}body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}{css}</style>{b}'
def cek(isler):
    from playwright.sync_api import sync_playwright
    out={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=CH); pg=b.new_page(viewport={'width':W,'height':H})
        for n,h in isler:
            f=D/'_ov'/f'{n}.html'; f.write_text(h,encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(D/'_ov'/f'{n}.png'),omit_background=True); out[n]=cv2.imread(str(D/'_ov'/f'{n}.png'),cv2.IMREAD_UNCHANGED)
        b.close()
    return out
class Kat:   # kırpılmış katman, ölçekle/kaydırarak bindirme
    def __init__(s,im):
        ys,xs=np.where(im[...,3]>0); s.x0,s.x1,s.y0,s.y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; s.im=im[s.y0:s.y1,s.x0:s.x1]; s.cx=(s.x0+s.x1)/2; s.cy=(s.y0+s.y1)/2
    def koy(s,fr,o=1.,dx=0,dy=0,op=1.):
        im=s.im if abs(o-1)<1e-3 else cv2.resize(s.im,None,fx=o,fy=o,interpolation=cv2.INTER_AREA if o<1 else cv2.INTER_LINEAR); h,w=im.shape[:2]
        x=round(s.cx+dx-w/2); y=round(s.cy+dy-h/2); a,b=max(x,0),max(y,0); c,d=min(x+w,W),min(y+h,H)
        if a>=c or b>=d: return
        p=im[b-y:d-y,a-x:c-x]; al=cv2.merge([p[...,3]]*3); al=al if op>=1 else cv2.convertScaleAbs(al,alpha=op); r=fr[b:d,a:c]
        fr[b:d,a:c]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(p[...,:3],al,scale=1/255.))
POP=[.55,.8,.98,1.07,1.04,1.01]
pop=lambda j:POP[j] if j<len(POP) else 1.
ez=lambda v:1-(1-min(max(v,0),1))**3
class Konfeti:
    C=[(51,197,255),(60,60,235),(235,160,40),(90,200,80),(200,80,220),(255,255,255)]
    def __init__(s,n=80,seed=3):
        r=np.random.default_rng(seed); s.x=r.uniform(0,W,n); s.y=r.uniform(-1700,-40,n); s.v=r.uniform(620,1050,n); s.a=r.uniform(20,70,n); s.p=r.uniform(0,6.28,n); s.w=r.uniform(5,11,n); s.sz=r.uniform(13,24,n); s.c=r.integers(0,len(s.C),n)
    def draw(s,im,t):
        for i in range(len(s.x)):
            y=s.y[i]+s.v[i]*t
            if not -40<y<H+40: continue
            x=s.x[i]+s.a[i]*np.sin(s.p[i]+2.2*t); k=abs(np.cos(s.p[i]+s.w[i]*t))*.85+.15; b=cv2.boxPoints(((x,y),(s.sz[i],s.sz[i]*1.7*k),np.degrees(s.p[i]+1.5*t))); cv2.fillPoly(im,[np.round(b*16).astype(np.int32)],s.C[s.c[i]],cv2.LINE_AA,4)
# ---------- yazılar
def yazilar():
    isler=[]; Y=[]; t=0
    for i,s in enumerate(A['sahneler']):
        n=1+len(s['satir'])
        for k in range(n):
            g=lambda j:'' if j==k else 'visibility:hidden;'
            b=f'<div style="position:absolute;left:40px;right:40px;top:{s.get("top",300)}px"><div style="{CAP};{g(0)}font-weight:900;font-size:{s.get("punto",70)}px;line-height:1.12;white-space:nowrap">{s["baslik"]}</div>'
            for j,x in enumerate(s['satir'],1): b+=f'<div style="{CAP};{g(j)}font-weight:800;font-size:50px;line-height:1.2;margin-top:{20 if j==1 else 8}px;white-space:nowrap">{re.sub(r"\*(.+?)\*",r"<span style=color:#FFC533>\1</span>",x)}</div>'
            ad=f's{i}_{k}'; isler.append((ad,html(b+'</div>'))); Y.append((ad,t+(.12 if i or k else .35)+(0 if k==0 else .55+.75*(k-1)),t+s['d']))
        t+=s['d']
    return isler,Y
# ---------- reklam arası
UCAK='<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>'
def reklam_katman():
    z="position:absolute;left:0;right:0;text-align:center;"
    bg=f'''<div style="position:absolute;inset:0;background:radial-gradient(1200px 900px at 50% 30%,#1b3357,#0F1E33 70%)"></div><svg width="{W}" height="{H}" style="position:absolute;inset:0"><path d="M90 640 Q 540 250 990 540" fill="none" stroke="#FFC533" stroke-width="6" stroke-dasharray="4 26" stroke-linecap="round" opacity=".75"/><circle cx="90" cy="640" r="15" fill="#FFC533"/><circle cx="990" cy="540" r="15" fill="none" stroke="#FFC533" stroke-width="6"/><rect x="0" y="0" width="{W}" height="14" fill="#FFC533"/><rect x="0" y="{H-14}" width="{W}" height="14" fill="#FFC533"/></svg>'''
    t1=f'<div style="{z}top:720px;font:900 84px/1.14 P;color:#fff;letter-spacing:-1.5px">Her gün Ankara\'dan<br><span style="color:#FFC533">direkt uçuş fırsatı</span></div>'
    t2=f'<div style="{z}top:946px;font:800 60px/1.2 P;color:#fff">Kaçırma, takip et 👇</div>'
    kart=lambda dug:f'''<div style="position:absolute;left:100px;right:100px;top:1110px;height:210px;border-radius:44px;background:#F5F3EE;box-shadow:0 24px 60px rgba(0,0,0,.45);display:flex;align-items:center;padding:0 34px 0 28px;gap:24px"><img src="{(T/'profil.png').as_uri()}" style="width:158px;height:158px;border-radius:50%;flex:none;box-shadow:0 0 0 5px #FFC533"><div style="font:700 38px/1.2 SG;color:#0F1E33;letter-spacing:-1px;flex:1">ucuzbilet<span style="color:#B98500">ankara</span><div style="font:500 26px SG;color:#5b6678;letter-spacing:0;margin-top:4px">Ankara çıkışlı, aktarmasız</div></div>{dug}</div>'''
    boş='<div style="width:226px;flex:none"></div>'
    dug=lambda s,y:f'<div style="position:absolute;right:134px;top:1172px;width:226px;height:86px;border-radius:24px;{s};display:flex;align-items:center;justify-content:center;font:700 34px SG;letter-spacing:-.5px">{y}</div>'
    el='<div style="position:absolute;left:826px;top:1228px;font-size:120px;line-height:1">👆</div>'
    uc=f'<svg style="position:absolute;left:490px;top:490px" width="100" height="100" viewBox="0 0 24 24" fill="#fff"><g transform="rotate(90 12 12)">{UCAK}</g></svg>'
    return [('r_bg',html(bg)),('r_t1',html(t1)),('r_t2',html(t2)),('r_kart',html(kart(boş))),('r_d1',html(dug('background:#FFC533;color:#0F1E33','Takip et'))),('r_d2',html(dug('background:#0F1E33;color:#FFC533','Takiptesin ✓'))),('r_el',html(el)),('r_uc',html(uc))]
def reklam(K,fr,j):
    """j: 0..PRN-1; panel alttan girer, üstten çıkar"""
    y=round(H*(1-ez(j/9))) if j<9 else (-round(H*(((j-(PRN-10))/10)**2)) if j>=PRN-10 else 0)
    p=K['r_bg'][...,:3].copy(); v=ez((j-4)/66)*.92+.04; X=(1-v)**2*90+2*v*(1-v)*540+v*v*990; Y=(1-v)**2*640+2*v*(1-v)*250+v*v*540; aci=math.degrees(math.atan2(2*(1-v)*(130-520)+2*v*(420-130),2*(1-v)*450+2*v*450))
    im=K['uc']; M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),-aci,1); r=cv2.warpAffine(im,M,im.shape[1::-1]); k=Kat.__new__(Kat); k.im=r; k.cx,k.cy=X,Y; k.koy(p)
    if j>=6: K['r_t1'].koy(p,pop(j-6))
    if j>=17: K['r_t2'].koy(p,pop(j-17))
    if j>=25:
        e=ez((j-25)/7); K['r_kart'].koy(p,dy=300*(1-e),op=e); b=1-.09*math.exp(-((j-51)/2.2)**2); K['r_d2' if j>=52 else 'r_d1'].koy(p,b if j!=54 else 1.05,dy=300*(1-e),op=e)
    if 37<=j<64:
        e=ez((j-37)/10); c=ez((j-58)/6) if j>=58 else 0; K['r_el'].koy(p,1-.10*math.exp(-((j-51)/2.2)**2),dx=170*(1-e),dy=330*(1-e)+200*c,op=1-c)
    if y==0: return p
    fr=fr.copy()
    if y>0: fr[y:]=p[:H-y]
    else: fr[:H+y]=p[-y:]
    return fr
# ---------- kurulum
def main():
    json.dump({**A['bilet'],'vizesiz':VIZ},open('bilet.json','w'),ensure_ascii=False,indent=1); sh('cp',T/'bilet.py','.'); sh('python3','bilet.py',stderr=subprocess.DEVNULL)
    h=A['sahneler'][0]; TOP=S0/FPS
    kes('seg/hero.mp4',h,TOP)
    s=open(T/'bilet_anim.py').read(); a,b=s.index('# --- arka plan'),s.index('# --- kağıt'); s=s[:a]+s[b:s.index("if __name__=='__main__':")]
    s=re.sub(r'^VUR=.*$',f'VUR={VUR}; VUR2={VUR2}',s,flags=re.M); s=re.sub(r'^CIK0,CIK1=.*$',f'CIK0,CIK1={CIK0},{CIK1}',s,flags=re.M)
    s=re.sub(r"^D1=.*$","D1=Damga('bilet/muhur.png',452,264,338,-13,(176,76,24)); D2=Damga('bilet/damga.png',440,735,1500,9,(43,33,198))",s,flags=re.M)
    g={'__name__':'bilet'}; exec(compile(s,'bilet_anim','exec'),g); ZEM={'k':None}
    g['arka']=lambda i,odak:ZEM['k'].copy()
    ri=reklam_katman(); yi,Y=yazilar(); logo=('logo',html('<div style="position:absolute;left:56px;top:196px;font:700 36px SG;color:#fff;letter-spacing:-.5px;text-shadow:0 2px 10px rgba(0,0,0,.55)">ucuzbilet<span style="color:#FFC533">ankara</span></div>'))
    L=cek(ri+yi+[logo]); K={k:(L[k] if k=='r_bg' else Kat(L[k])) for k,_ in ri}; K['uc']=L['r_uc'][490:590,490:590]; YK={n:Kat(L[n]) for n,_ in yi}; LG=Kat(L['logo'])
    def bul(f): k=cv2.resize(f,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); return cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(k,(0,0),5.5),(W,H),interpolation=cv2.INTER_CUBIC),alpha=.92)
    top=sum(x['d'] for x in A['sahneler']); N=S0+round(top*FPS)
    KF={i:Konfeti(seed=3+i) for i,x in enumerate(A['sahneler']) if x.get('konfeti')}
    def kaynak():
        yield from oku('seg/hero.mp4')
        for i,x in enumerate(A['sahneler'][1:],1): yield from oku(f'seg/{i:02d}.mp4')
    def kare(i,src):
        if i<PR0+9:
            ZEM['k']=bul(src); fr=g['kare'](i) if i<CIK1 else ZEM['k']
        else: fr=src.copy()
        if i>=S0:
            t=(i-S0)/FPS; b=0
            for si,x in enumerate(A['sahneler']):
                if x.get('konfeti') and b<=t<b+x['d']: KF[si].draw(fr,t-b+.35)
                b+=x['d']
            LG.koy(fr)
            for n,a,z in Y:
                if a<=t<z-1e-6: YK[n].koy(fr,pop(round((t-a)*FPS)))
        if PR0<=i<PR0+PRN: fr=reklam(K,fr,i-PR0)
        return fr
    if adim=='on':
        bak=[0,24,60,CIK1-6,PR0+16,PR0+34,PR0+50,PR0+60,PR0+PRN-4,S0+75]; I=[]
        for i,src in enumerate(oku('seg/hero.mp4')):
            if i in bak: I.append(cv2.resize(kare(i,src),(360,640),interpolation=cv2.INTER_AREA))
        cv2.imwrite('on.jpg',np.vstack([np.hstack(I[:5]),np.hstack(I[5:10])]),[1,88]); return
    for i,x in enumerate(A['sahneler'][1:],1): kes(f'seg/{i:02d}.mp4',x)
    ad=A['ad']; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','13','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',f'{ad}_ham.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    n=0
    for i,src in enumerate(kaynak()): p.stdin.write(cv2.cvtColor(kare(i,src),cv2.COLOR_BGR2RGB).tobytes()); n+=1
    p.stdin.close(); assert p.wait()==0; dur=n/FPS; assert dur<=35,dur; ses(dur); disa(ad); print('süre',round(dur,2),'hedef',N,n)
    b=[S0/FPS]; 
    for x in A['sahneler']: b.append(b[-1]+x['d'])
    sh('python3',T/'sheet.py',f'{ad}_instagram_1080p.mp4','v.jpg',','.join(f'{x:.2f}' for x in [.5,2.2,PR0/30+.75,PR0/30+2.1]+[z-.5 for z in b[1:]]))
def ses(dur):
    SR=48000; rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(T/'ses'/f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
    a=rd('office_stamp_whammy_cc0.mp3'); th=rd('thump_mpuffenbarger_cc0.mp3'); kt=int(np.argmax(np.abs(th)>.3)); tok=th[kt:kt+int(.28*SR)].copy(); tok/=np.abs(tok).max(); tok*=np.linspace(1,0,len(tok))**1.5; o=np.zeros(int(dur*SR)+SR)
    for f,t0,g in ((VUR,1.16,1.),)+(((VUR2,3.11,1.),) if VIZ else ()):
        i=int((t0-.03)*SR); k=i+int(np.argmax(np.abs(a[i:i+int(.12*SR)]))); s=a[k-int(.06*SR):k+int(.48*SR)].copy(); s[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR)); s[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))**2; s/=np.abs(s).max(); q=int(f/30*SR)-int(.06*SR); o[q:q+len(s)]+=g*s*2.6; q=int(f/30*SR); o[q:q+len(tok)]+=g*tok*.55
    o=np.tanh(o*1.15)[:int(dur*SR)]; o*=.70/np.abs(o).max(); w=wave.open('ses/damga.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close()
def disa(ad):
    R='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart'.split()
    sh('ffmpeg','-v','error','-y','-i',f'{ad}_ham.mp4','-i','ses/damga.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','veryfast','-profile:v','high','-pix_fmt','yuv420p',*R,f'{ad}_instagram_1080p.mp4',stderr=subprocess.DEVNULL)
    sh('ffmpeg','-v','error','-y','-i',f'{ad}_ham.mp4','-i','ses/damga.wav','-map','0:v','-map','1:a','-vf','scale=2160:3840:flags=lanczos','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',*R,f'{ad}_youtube_4k.mp4',stderr=subprocess.DEVNULL)
main()
