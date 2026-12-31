"""Kampanya haberi (~10 sn, tek klip, katmansız): kod -> 'SÜRESİ DOLDU' damgası (sesli) -> bir sonrakini yakalama adımları. python3 kampanya.py KLASOR on|hepsi"""
import json,subprocess,sys,wave
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; A=json.load(open(D/'ayar.json')); W,H,FPS=1080,1920,30; F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); (D/'_ov').mkdir(exist_ok=True)
CSS=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))+"*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;overflow:hidden;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 6px rgba(0,0,0,.6),0 0 26px rgba(0,0,0,.5)}.s{color:#FFD35C}.c{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}.r{position:absolute;left:70px;width:900px;display:flex;align-items:center;gap:30px;border-top:2px solid rgba(255,255,255,.55)}.no{font:700 104px/1 BC;color:#fff;width:62px;flex-shrink:0;text-align:center}.a{font:700 57px/1.02 BC;white-space:nowrap}.t{font:600 41px/1.1 BC;margin-top:8px;white-space:nowrap}"
a,b,v=A['kod'],A['adimlar'],A['son']; RT,RH=A['tablo_top'],A['satir_h']; T1,T2,TT=A['damga_sn'],A['gecis_sn'],A['sn']
K={'marka':'<div class="c" style="top:180px;font:700 34px SG;letter-spacing:-.5px">ucuzbilet<span class="s">ankara</span></div>',
'k1':f'<div class="c" style="top:286px;font:700 62px/1.2 SG;letter-spacing:-2px">{a["ust"]}</div><div class="c s" style="top:362px;font:700 132px/1.1 SG;letter-spacing:-5px">{a["buyuk"]}</div><div class="c" style="top:522px;font:700 50px/1.2 SG;letter-spacing:-1.2px">{a["orta"]}</div><div class="c" style="top:690px;font:700 132px/1 BC;letter-spacing:1px">{a["kod"]}</div>',
'k2':f'<div class="c" style="top:1010px;font:700 54px/1.3 SG;letter-spacing:-1.4px">{a["alt"][0]}</div><div class="c" style="top:1084px;font:700 42px/1.3 SG;letter-spacing:-1px">{a["alt"][1]}</div>',
'b0':f'<div class="c" style="top:262px;font:700 52px/1.2 SG;letter-spacing:-1.3px">{b["ust"]}</div><div class="c s" style="top:328px;font:700 84px/1.12 SG;letter-spacing:-3.4px">{b["baslik"]}</div>',
'son':f'<div class="c s" style="top:{RT+3*RH+112}px;font:700 56px/1.25 SG;letter-spacing:-1.4px">{v[0]}</div><div class="c" style="top:{RT+3*RH+186}px;font:700 44px/1.35 SG;letter-spacing:-1px">{v[1]}</div>'}
for i,(x,y) in enumerate(b['satir']): K[f'r{i}']=f'<div class="r" style="top:{RT+i*RH}px;height:{RH}px;{"border-bottom:2px solid rgba(255,255,255,.55);" if i==2 else ""}"><div class="no">{i+1}</div><div><div class="a">{x}</div><div class="t">{y}</div></div></div>'
K['damga']='''<svg style="position:absolute;left:160px;top:592px;overflow:visible" width="760" height="330" viewBox="0 0 760 330"><g transform="rotate(-9 380 165)" style="filter:drop-shadow(0 6px 16px rgba(0,0,0,.55))"><rect x="20" y="62" width="720" height="206" rx="20" fill="#B3261E" stroke="#fff" stroke-width="9"/><rect x="38" y="80" width="684" height="170" rx="10" fill="none" stroke="#fff" stroke-width="4"/><text x="380" y="206" text-anchor="middle" textLength="600" lengthAdjust="spacingAndGlyphs" fill="#fff" style="font:112px BO;text-shadow:none">SÜRESİ DOLDU</text></g></svg>'''
from playwright.sync_api import sync_playwright
L={}
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=br.new_page(viewport={'width':W,'height':H})
    for n,h in K.items(): f=D/'_ov'/f'{n}.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{h}',encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); L[n]=cv2.imread(str(f.with_suffix('.png')),cv2.IMREAD_UNCHANGED)
    br.close()
def bas(fr,im,al=1.,olc=1.,mer=(540,757)):
    if al<=0: return
    if olc!=1: im=cv2.warpAffine(im,np.float32([[olc,0,mer[0]*(1-olc)],[0,olc,mer[1]*(1-olc)]]),(W,H),flags=cv2.INTER_AREA if olc<1 else cv2.INTER_LINEAR)
    q=im[...,3:].astype(np.float32)/255*al; ys=np.where(q.any((1,2)))[0]
    if len(ys)==0: return
    s=slice(ys[0],ys[-1]+1); fr[s]=(fr[s]*(1-q[s])+im[s,:,:3].astype(np.float32)*q[s]).round().astype(np.uint8)
e=lambda t,s,d=.18: float(np.clip((t-s)/d,0,1))
def kare(fr,t):
    bas(fr,L['marka']); g1=1-e(t,T2-.2,.2)
    if g1>0:
        bas(fr,L['k1'],g1)
        if t>=T1: p=e(t,T1,.13); bas(fr,L['damga'],g1*min(1,.35+p),1+.75*(1-p)**2)
        bas(fr,L['k2'],g1*e(t,T1+.35))
    if t>=T2:
        bas(fr,L['b0'],e(t,T2))
        for i in range(3): bas(fr,L[f'r{i}'],e(t,T2+.35+i*A['ara_sn']))
        bas(fr,L['son'],e(t,T2+.35+3*A['ara_sn']))
    return fr
def oku(c,ss,sn):
    x=f"crop=ih*9/16:ih:(iw-ih*9/16)*{c['x']}:0," if 'x' in c else ''
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-i',str(D/c['klip']),'-vf',f"{x}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},{c.get('gr','null')},fps=30",'-frames:v',str(round(sn*FPS)),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    while True:
        r=p.stdout.read(W*H*3)
        if len(r)<W*H*3: break
        yield np.frombuffer(r,np.uint8).reshape(H,W,3).copy()
if adim=='on':
    for i,c in enumerate(A['aday']):
        f=next(oku(c,c['ss'],.1)); o=[kare(f.copy(),t) for t in (0,T1+.8,TT-.1)]; cv2.imwrite(str(D/f'on{i}.jpg'),np.hstack([cv2.resize(z,(600,1067),interpolation=cv2.INTER_AREA) for z in o]),[1,92])
    sys.exit()
c=A['aday'][A['secim']]; N=round(TT*FPS); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','12','-preset','fast',str(D/'ham.mp4')],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL); n=0
for i,f in enumerate(oku(c,c['ss'],TT)): p.stdin.write(kare(f,i/FPS).tobytes()); n+=1
p.stdin.close(); assert p.wait()==0 and n==N,(n,N)
SR=48000; s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(Path(__file__).parent/'ses'/'damga.wav'),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); o=np.zeros(round(TT*SR)); v0=int(np.argmax(np.abs(s))); s=s[max(0,v0-int(.06*SR)):v0+int(.5*SR)]; k=round((T1+.12)*SR)-min(v0,int(.06*SR)); o[k:k+len(s)]=s*(.75/np.abs(s).max())
w=wave.open(str(D/'damga.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close()
R='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 160k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null','17'),('youtube_4k','scale=2160:3840:flags=lanczos','17')): subprocess.run(['ffmpeg','-v','error','-y','-i',str(D/'ham.mp4'),'-i',str(D/'damga.wav'),'-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',*R,str(D/f"{A['ad']}_{y}.mp4")],check=True,stderr=subprocess.DEVNULL)
print('bitti',TT,N)
