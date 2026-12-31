"""'2027'de gideceğin yeri seç, ekranı durdur': sabit bilet kartında şehir/tarih/fiyat hızla değişir, arkada şehir klipleri. python3 cark.py KLASOR on|hepsi
Parlaklıklar eşitlenir (hızlı geçişte göz yoran yanıp sönme olmasın). Video başa kesintisiz bağlanır."""
import json,subprocess,sys,random
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; A=json.load(open(D/'ayar.json')); W,H,FPS=1080,1920,30; KR=A['kare']; F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
FONT=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))
html=lambda b:f'<!doctype html><meta charset=utf-8><style>{FONT}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden;color:#fff}}.g{{text-shadow:0 0 4px rgba(0,0,0,.6),0 3px 8px rgba(0,0,0,.65),0 0 30px rgba(0,0,0,.5)}}.s{{color:#FFD35C}}.k{{font:600 34px BC;letter-spacing:2.5px;color:#6B7688}}</style>{b}'
UC='<path fill="#FFC533" stroke="#13233B" stroke-width=".5" transform="rotate(90 12 12)" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>'
KT,KH=A['kart_top'],A['kart_h']
def kart(s):
    ad,tarih,fiyat=s['ad'],s['tarih'],s['fiyat']; p=92 if len(ad)<8 else 80
    return f'''<div style="position:absolute;left:50px;top:{KT}px;width:980px;height:{KH}px;filter:drop-shadow(0 22px 40px rgba(0,0,0,.5))"><div style="width:100%;height:100%;background:#FBF8F1;border-radius:26px;overflow:hidden;color:#13233B;position:relative;-webkit-mask:radial-gradient(circle 24px at 0 88px,#0000 97%,#000) 0 0/51% 100% no-repeat,radial-gradient(circle 24px at 100% 88px,#0000 97%,#000) 100% 0/51% 100% no-repeat">
<div style="background:#0F1E33;height:88px;padding:0 46px;display:flex;align-items:center;justify-content:space-between;font:700 38px SG;letter-spacing:-1px;color:#F5F3EE"><div>ucuzbilet<b style="color:#FFC533">ankara</b></div><span style="font:600 34px BC;letter-spacing:3px;color:#FFC533">2027 BİLETİN</span></div>
<div style="padding:26px 48px 0;display:flex;align-items:center;gap:26px;font:700 {p}px/1 BC;white-space:nowrap"><div>ANKARA</div><svg width="96" height="84" viewBox="0 0 24 24">{UC}</svg><div>{ad}</div></div>
<div style="margin:22px 48px 0;border-top:4px dashed #B9B2A3"></div>
<div style="padding:18px 48px 0"><div style="font:700 58px/1 BC;letter-spacing:.5px">{tarih}</div><div style="font:700 168px/1 BC;letter-spacing:-4px;white-space:nowrap;margin-top:6px">{fiyat}<span style="font-size:88px;letter-spacing:-1px;margin-left:12px">TL</span><span style="display:inline-block;font-size:44px;line-height:.98;letter-spacing:.5px;margin-left:18px">GİDİŞ<br>DÖNÜŞ</span></div></div></div></div>
<svg style="position:absolute;left:748px;top:{KT+KH-258}px;transform:rotate(-13deg)" width="248" height="248" viewBox="0 0 520 520"><defs><path id="u" d="M 88 260 A 172 172 0 0 1 432 260"/><path id="a" d="M 66 260 A 194 194 0 0 0 454 260"/><mask id="m"><rect width="520" height="520" fill="#fff"/><rect x="14" y="196" width="492" height="128" fill="#000"/></mask></defs><g opacity=".9"><g fill="none" stroke="#1D4FB4" mask="url(#m)"><circle cx="260" cy="260" r="224" stroke-width="14"/><circle cx="260" cy="260" r="146" stroke-width="5"/></g><g fill="#1D4FB4" style="font:700 54px BC;letter-spacing:5px"><text><textPath href="#u" startOffset="50%" text-anchor="middle">DİREKT UÇUŞ</textPath></text><text><textPath href="#a" startOffset="50%" text-anchor="middle">ANKARA · ESB</textPath></text></g><rect x="21" y="203" width="478" height="114" rx="14" fill="none" stroke="#1D4FB4" stroke-width="10"/><text x="260" y="283" text-anchor="middle" textLength="440" lengthAdjust="spacingAndGlyphs" fill="#1D4FB4" style="font:66px BO">AKTARMASIZ</text></g></svg>'''
SABIT=f'''<div class="g" style="position:absolute;left:0;right:0;top:{A['bas_top']}px;text-align:center"><div style="font:700 44px/1.2 SG;letter-spacing:-.8px">{A['baslik'][0]}</div><div class="s" style="font:700 78px/1.12 SG;letter-spacing:-3px;white-space:nowrap;margin-top:4px">{A['baslik'][1]}</div><div style="font:700 56px/1.25 SG;letter-spacing:-1.4px;margin-top:6px">{A['baslik'][2]}</div></div>
<div class="g" style="position:absolute;left:0;right:0;top:{KT+KH+34}px;text-align:center"><div style="font:700 50px/1.3 SG;letter-spacing:-1px">{A['alt'][0]}</div><div style="font:700 40px/1.35 SG;letter-spacing:-.8px">{A['alt'][1]}</div></div>'''
S=A['sehirler']; I=[('sabit',SABIT)]+[(f'k{i}',kart(s)) for i,s in enumerate(S)]
from playwright.sync_api import sync_playwright
L={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':W,'height':H})
    for n,h in I: f=D/'_ov'/f'{n}.html'; f.write_text(html(h),encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); L[n]=cv2.imread(str(f.with_suffix('.png')),cv2.IMREAD_UNCHANGED)
    b.close()
def bas(fr,im):
    ys,xs=np.where(im[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; p=im[y0:y1,x0:x1]; al=cv2.merge([p[...,3]]*3); r=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(p[...,:3],al,scale=1/255.))
# sıra: her tur karışık, art arda aynı şehir yok; ilk şehir listedeki ilk şehir
R=random.Random(A.get('tohum',4)); n=len(S); SIRA=list(range(n))
while len(SIRA)<A['tur']*n:
    t=list(range(n)); R.shuffle(t)
    if t[0]!=SIRA[-1] and t[0]!=SIRA[-2]: SIRA+=t
if SIRA[-1]==SIRA[0]: SIRA[-1],SIRA[-3]=SIRA[-3],SIRA[-1]
N=len(SIRA)*KR; TT=N/FPS
HED=A.get('parlaklik',112); C=[]
for i,s in enumerate(S):
    o=D/'seg'/f'{i}.mp4'; c=f"crop=ih*9/16:ih:(iw-ih*9/16)*{s['x']}:0," if s.get('x') is not None else ''
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['ss']),'-i',s['klip'],'-vf',f"{c}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{s.get('gr','null')},fps=30,setsar=1,format=yuv420p",'-frames:v',str(A['tur']*KR+2),'-an','-c:v','libx264','-crf','12','-preset','fast',str(o)],check=True,stderr=subprocess.DEVNULL)
    v=cv2.VideoCapture(str(o)); ok,f0=v.read(); assert ok,s['ad']; m=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY).mean(); g=np.log(HED/255)/np.log(max(m,1)/255); g=s.get('g') or min(max(g,.55),1.7); lut=(255*(np.arange(256)/255.)**g).round().astype(np.uint8); v.set(cv2.CAP_PROP_POS_FRAMES,0); C.append((v,lut)); print(s['ad'],'parlaklık',round(m),'gama',round(g,2))
# altın konfeti: döngüde başa kesintisiz bağlanır
r=np.random.default_rng(5); M=A.get('konfeti',90); kx=r.uniform(0,W,M); ky=r.uniform(0,H,M); kt=r.integers(1,4,M); kb=r.uniform(7,17,M); ka=r.uniform(0,6.28,M); kd=r.integers(1,5,M); kc=[(92,211,255),(60,175,235),(200,236,255),(235,245,250)]
def konfeti(fr,i):
    q=i/N
    for j in range(M):
        x=kx[j]+26*np.sin(2*np.pi*q*kd[j]+ka[j]); y=(ky[j]+q*kt[j]*(H+60))%(H+60)-30; a=2*np.pi*q*kd[j]*2+ka[j]; w=kb[j]*abs(np.cos(a*1.0))+2; h=kb[j]*.62
        cv2.fillPoly(fr,[cv2.boxPoints(((float(x),float(y)),(float(w),float(h)),float(np.degrees(a)%360))).astype(np.int32)],kc[j%4],cv2.LINE_AA)
def kare(i):
    k=SIRA[i//KR]; v,lut=C[k]; ok,fr=v.read(); assert ok,(i,k); fr=cv2.LUT(fr,lut); konfeti(fr,i); bas(fr,L['sabit']); bas(fr,L[f'k{k}']); return fr
if adim=='on':
    ilk={}; son={}; ge=[]; q=None; lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    for i in range(N):
        f=kare(i); k=SIRA[i//KR]; z=cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA); ilk.setdefault(k,z); son[k]=z
        l=(lin(cv2.resize(f,(90,160),interpolation=cv2.INTER_AREA)/255.)@np.array([.0722,.7152,.2126]))
        if q is not None and ((np.abs(l-q)>=.1)&(np.minimum(l,q)<.8)).mean()>.25: ge.append(i)
        q=l
    cv2.imwrite(str(D/'on.jpg'),np.vstack([np.hstack([x[k] for k in range(n)]) for x in (ilk,son)]),[1,92])
    print('süre',TT,len(SIRA),'| 1 sn içinde en çok parlaklık geçişi:',max(sum(a<=x<a+FPS for x in ge) for a in range(N)),'(sınır 6 = 3 yanıp sönme)'); print('sıra',[S[k]['ad'][:3] for k in SIRA]); sys.exit()
ad=A['ad']; ham=D/'ham.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','12','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(ham)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(N): p.stdin.write(cv2.cvtColor(kare(i),cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); assert p.wait()==0
Rk='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 128k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null','15'),('youtube_4k','scale=2160:3840:flags=lanczos','17')): subprocess.run(['ffmpeg','-v','error','-y','-i',str(ham),'-f','lavfi','-t',str(TT),'-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-g','4','-preset','veryfast','-pix_fmt','yuv420p',*Rk,str(D/f'{ad}_{y}.mp4')],check=True,stderr=subprocess.DEVNULL)
print('bitti',TT,N)
