"""Tek ekranlık yoğun tablo videosu (~10 sn): '2027 izin planı'. python3 izin.py KLASOR on|hepsi"""
import json,subprocess,sys,wave,re
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; T=Path(__file__).resolve().parent; A=json.load(open(D/'ayar.json')); W,H,FPS=1080,1920,30
F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); sh=lambda *a:subprocess.run([str(x) for x in a],check=True,stderr=subprocess.DEVNULL)
FONT=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('P',900,'Poppins-BlackItalic.ttf'),('P',800,'Poppins-ExtraBoldItalic.ttf'),('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf')))
CAP="font-family:P;color:#fff;-webkit-text-stroke:13px #0b0f16;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.45);text-align:center;letter-spacing:-1px;white-space:nowrap"
html=lambda b:f'<!doctype html><meta charset=utf-8><style>{FONT}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}</style>{b}'
yaz=lambda t,top,p,w=900:f'<div style="position:absolute;left:0;right:0;top:{top}px;{CAP};font-weight:{w};font-size:{p}px;line-height:1.1">'+re.sub(r"\*(.+?)\*",r"<span style=color:#FFC533>\1</span>",t)+'</div>'
X0,X1,Y0,HB,HS=60,940,A['kart_top'],74,A['satir_h']; R=A['satirlar']; YS=lambda i:Y0+HB+i*HS; TY=YS(len(R)); HT=118
SUT='display:grid;grid-template-columns:1fr 150px 176px;align-items:center;padding:0 26px 0 34px'
def satir(i,r,ak):
    bg='#FFC533' if ak else ('#FBF8F1' if i%2==0 else '#F1ECDF'); sif=r[2]=='0'
    return f'''<div style="position:absolute;left:{X0}px;width:{X1-X0}px;top:{YS(i)}px;height:{HS}px;background:{bg};{SUT};color:#13233B"><div style="white-space:nowrap"><div style="font:700 45px/1 BC;letter-spacing:.2px">{r[0]}</div><div style="font:600 33px/1 BC;color:{'#4b3a00' if ak else '#6B7688'};margin-top:5px">{r[1]}</div></div><div style="text-align:center;font:700 {40 if sif else 58}px/1 BC;color:{'#13233B' if ak else ('#1D4FB4' if sif else '#13233B')}">{'YOK' if sif else r[2]}</div><div style="text-align:right;font:700 62px/1 BC">{r[3]}<span style="font-size:36px;margin-left:7px">gün</span></div></div>'''
KART=f'''<div style="position:absolute;left:{X0}px;width:{X1-X0}px;top:{Y0}px;height:{HB+len(R)*HS+HT}px;border-radius:28px;box-shadow:0 24px 60px rgba(0,0,0,.55);background:#0F1E33"></div><div style="position:absolute;left:{X0}px;width:{X1-X0}px;top:{Y0}px;height:{HB}px;{SUT};font:600 32px BC;letter-spacing:2px;color:#FFC533"><div style="font:700 34px SG;letter-spacing:-1px;color:#F5F3EE">ucuzbilet<span style="color:#FFC533">ankara</span></div><div style="text-align:center">İZİN</div><div style="text-align:right">TATİL</div></div>'''+''.join(satir(i,r,0) for i,r in enumerate(R))
def toplam(ak): return f'''<div style="position:absolute;left:{X0}px;width:{X1-X0}px;top:{TY}px;height:{HT}px;{SUT};color:{'#0F1E33' if ak else '#FFC533'};background:{'#FFC533' if ak else '#0F1E33'};border-radius:0 0 28px 28px"><div style="font:700 56px/1 BC;letter-spacing:1px">TOPLAM</div><div style="text-align:center;font:700 74px/1 BC">{A['toplam'][0]}</div><div style="text-align:right;font:700 78px/1 BC;white-space:nowrap">{A['toplam'][1]}<span style="font-size:42px;margin-left:7px">gün</span></div></div>'''
def cek(I):
    from playwright.sync_api import sync_playwright
    o={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':W,'height':H})
        for n,h in I: f=D/'_ov'/f'{n}.html'; f.write_text(html(h),encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); o[n]=cv2.imread(str(f.with_suffix('.png')),cv2.IMREAD_UNCHANGED)
        b.close()
    return o
class Kat:
    def __init__(s,im): ys,xs=np.where(im[...,3]>0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; s.im=im[y0:y1,x0:x1]; s.cx=(x0+x1)/2; s.cy=(y0+y1)/2
    def koy(s,fr,o=1.):
        im=s.im if abs(o-1)<1e-3 else cv2.resize(s.im,None,fx=o,fy=o,interpolation=cv2.INTER_AREA if o<1 else cv2.INTER_LINEAR); h,w=im.shape[:2]; x=round(s.cx-w/2); y=round(s.cy-h/2); a,b=max(x,0),max(y,0); c,d=min(x+w,W),min(y+h,H); p=im[b-y:d-y,a-x:c-x]; al=cv2.merge([p[...,3]]*3); r=fr[b:d,a:c]; fr[b:d,a:c]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(p[...,:3],al,scale=1/255.))
POP=[1.0,1.035,1.06,1.05,1.03,1.02]
pop=lambda j:POP[j] if j<len(POP) else 1.015
I=[('kart',KART+toplam(0)),('top1',toplam(1)),('b1',yaz(A['baslik'][0],A['bas_top'],A['bas_p'])+yaz(A['baslik'][1],A['bas_top']+A['bas_p']*1.08,A['bas_p']*1.12))]+[(f's{i}',satir(i,r,1)) for i,r in enumerate(R)]+[(f'a{i}',yaz(t,A['alt_top'],A['alt_p'],800)) for i,(t,a,z) in enumerate(A['alt'])]
L={n:Kat(i) for n,i in cek(I).items()}; SN=A['satir_sn']; N=round((SN*len(R)+A['son_sn'])*FPS); TT=N/FPS
def kare(i,src):
    fr=src.copy(); t=i/FPS; L['b1'].koy(fr); L['kart'].koy(fr); k=int(t/SN+1e-6)
    if k<len(R): L[f's{k}'].koy(fr,pop(i-round(k*SN*FPS)) if i>=6 else 1.)
    else: L['top1'].koy(fr,pop(i-round(len(R)*SN*FPS)))
    for q,(x,a,z) in enumerate(A['alt']):
        if a-1e-6<=t<z-1e-6: L[f'a{q}'].koy(fr)
    return fr
def kaynak():
    top=0
    for i,(f,ss) in enumerate(A['klip']):
        bas=round(i*SN*FPS); son=round((i+1)*SN*FPS) if i<len(A['klip'])-1 else N; n=son-bas; o=D/'seg'/f'{i}.mp4'
        w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(D/'src'/f)]).decode().strip().strip(',').split(',')[:2]); assert h>=1920 and w>=1080,f
        sh('ffmpeg','-v','error','-y','-ss',ss,'-i',D/'src'/f,'-vf','scale=1080:1920:flags=lanczos,eq=saturation=1.12:contrast=1.04,fps=30,setsar=1,format=yuv420p','-frames:v',n,'-an','-c:v','libx264','-crf','12','-preset','fast',o)
        p=subprocess.Popen(['ffmpeg','-v','error','-i',str(o),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); m=0
        while len(b:=p.stdout.read(W*H*3))==W*H*3: m+=1; yield np.frombuffer(b,np.uint8).reshape(H,W,3)
        assert m==n,(f,m,n)
if adim=='on':
    bak=[0,int(1.6*SN*30),int(3.5*SN*30),N-6]; im=[]
    for i,s in enumerate(kaynak()):
        if i in bak: im.append(cv2.resize(kare(i,s),(540,960),interpolation=cv2.INTER_AREA))
    cv2.imwrite(str(D/'on.jpg'),np.hstack(im),[1,92]); print('süre',TT); sys.exit()
ad=A['ad']; ham=D/f'{ad}_ham.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','13','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(ham)],stdin=subprocess.PIPE)
for i,s in enumerate(kaynak()): p.stdin.write(cv2.cvtColor(kare(i,s),cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); assert p.wait()==0
Rk='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 128k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null',17),('youtube_4k','scale=2160:3840:flags=lanczos',16)): sh('ffmpeg','-v','error','-y','-i',ham,'-f','lavfi','-t',TT,'-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',*Rk,D/f'{ad}_{y}.mp4')
print('bitti',TT,N)
