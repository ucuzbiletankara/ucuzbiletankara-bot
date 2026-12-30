"""Soru formatı (30 Ara 2026 taslağı): 'Bu bilette hata mı var?' ~15 sn. Şehir + bilet ilk karede, takip çağrısı en sonda, son sahne ilk sahneye bağlanır.
python3 soru.py KLASOR [on|hepsi]   KLASOR/ayar.json + src/*.mp4"""
import json,subprocess,sys,wave,math,re
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2] if len(sys.argv)>2 else 'on'; T=Path(__file__).resolve().parent; A=json.load(open(D/'ayar.json')); W,H,FPS=1080,1920,30
for k in('_ov','seg','ses'): (D/k).mkdir(exist_ok=True)
F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); sh=lambda *a:subprocess.run([str(x) for x in a],check=True,stderr=subprocess.DEVNULL)
FONT=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('P',900,'Poppins-BlackItalic.ttf'),('P',800,'Poppins-ExtraBoldItalic.ttf'),('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('CP',700,'CourierPrime-Bold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))
CAP="font-family:P;color:#fff;-webkit-text-stroke:11px #0b0f16;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.45);text-align:center;letter-spacing:-.5px;white-space:nowrap"
html=lambda b:f'<!doctype html><meta charset=utf-8><style>{FONT}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}.k{{font:600 34px BC;letter-spacing:2.5px;color:#6B7688}}</style>{b}'
yaz=lambda t,top,punto,w=900:f'<div style="position:absolute;left:0;right:0;top:{top}px;{CAP};font-weight:{w};font-size:{punto}px;line-height:1.14">'+re.sub(r"\*(.+?)\*",r"<span style=color:#FFC533>\1</span>",t)+'</div>'
UC='<path fill="#FFC533" stroke="#13233B" stroke-width=".5" transform="rotate(90 12 12)" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>'
B=A['bilet']
def kart(ic,h): return f'''<div style="position:absolute;left:50px;top:{B['top']}px;width:980px;height:{h}px;transform:rotate(-2deg);filter:drop-shadow(0 22px 40px rgba(0,0,0,.5))"><div style="width:100%;height:100%;background:#FBF8F1;border-radius:26px;overflow:hidden;color:#13233B;position:relative;-webkit-mask:radial-gradient(circle 24px at 0 88px,#0000 97%,#000) 0 0/51% 100% no-repeat,radial-gradient(circle 24px at 100% 88px,#0000 97%,#000) 100% 0/51% 100% no-repeat"><div style="background:#0F1E33;height:88px;padding:0 46px;display:flex;align-items:center;justify-content:space-between;font:700 38px SG;letter-spacing:-1px;color:#F5F3EE"><div>ucuzbilet<b style="color:#FFC533">ankara</b></div><span style="font:600 32px BC;letter-spacing:3px;color:#FFC533">{B['ust']}</span></div>{ic}</div></div>'''
def k1():
    y=lambda k,s,c,al:f'<div style="text-align:{al}"><div class="k">{k}</div><div style="font:700 176px/.95 BC;letter-spacing:-3px;margin-top:4px">{s}</div><div style="font:700 60px/1 BC;letter-spacing:1px;margin-top:10px">{c}</div></div>'
    return kart(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:30px 52px 0">{y("KALKIŞ",B["kalkis"],B["sehir1"],"left")}<div style="text-align:center"><svg width="130" height="104" viewBox="0 0 24 24" style="display:block">{UC}</svg><div class="k" style="color:#13233B">DİREKT</div></div>{y("VARIŞ",B["varis"],B["sehir2"],"right")}</div>',430)
def k2():
    return kart(f'<div style="padding:30px 52px 0;display:flex;justify-content:space-between"><div><div class="k">ANKARA ⇄ {B["sehir2"]}</div><div style="font:700 62px/1.05 BC;margin-top:6px">{B["tarih"]}</div></div><div style="text-align:right;margin-right:0"><div class="k">HAVAYOLU</div><div style="font:700 62px/1.05 BC;margin-top:6px">{B["hava"]}</div></div></div><div style="margin:18px 52px 0;border-top:4px dashed #B9B2A3"></div><div style="padding:18px 52px 0;font:700 205px/.92 BC;letter-spacing:-5px;white-space:nowrap">{B["fiyat"]}<span style="font-size:104px;letter-spacing:-1px;margin-left:14px">TL</span><span style="display:inline-block;font-size:50px;line-height:.98;letter-spacing:.5px;margin-left:20px">GİDİŞ<br>DÖNÜŞ</span></div>',490)
MUH=f'''<svg style="position:absolute;left:752px;top:{B['top']+222}px;transform:rotate(-13deg)" width="262" height="262" viewBox="0 0 520 520"><defs><path id="u" d="M 88 260 A 172 172 0 0 1 432 260"/><path id="a" d="M 66 260 A 194 194 0 0 0 454 260"/><mask id="m"><rect width="520" height="520" fill="#fff"/><rect x="14" y="196" width="492" height="128" fill="#000"/></mask></defs><g opacity=".92"><g fill="none" stroke="#1D4FB4" mask="url(#m)"><circle cx="260" cy="260" r="224" stroke-width="14"/><circle cx="260" cy="260" r="146" stroke-width="5"/></g><g fill="#1D4FB4" style="font:700 54px BC;letter-spacing:5px"><text><textPath href="#u" startOffset="50%" text-anchor="middle">DİREKT UÇUŞ</textPath></text><text><textPath href="#a" startOffset="50%" text-anchor="middle">ANKARA · ESB</textPath></text></g><rect x="21" y="203" width="478" height="114" rx="14" fill="none" stroke="#1D4FB4" stroke-width="10"/><text x="260" y="283" text-anchor="middle" textLength="440" lengthAdjust="spacingAndGlyphs" fill="#1D4FB4" style="font:66px BO">AKTARMASIZ</text></g></svg>'''
TAKIP=f'''<div style="position:absolute;left:150px;right:150px;top:{A['takip_top']}px;height:150px;border-radius:75px;background:#0F1E33;box-shadow:0 18px 44px rgba(0,0,0,.5);display:flex;align-items:center;padding:0 26px 0 14px;gap:22px"><img src="{(T/'profil.png').as_uri()}" style="width:122px;height:122px;border-radius:50%;box-shadow:0 0 0 4px #FFC533"><div style="flex:1;font:700 38px/1.2 SG;color:#fff;letter-spacing:-1px">ucuzbilet<span style="color:#FFC533">ankara</span><div style="font:500 26px SG;color:#c9d2df;letter-spacing:0;margin-top:2px">Her gün bir direkt uçuş</div></div><div style="background:#FFC533;color:#0F1E33;border-radius:22px;font:700 32px SG;padding:18px 26px">Takip et</div></div>'''
LOGO='<div style="position:absolute;left:56px;top:176px;font:700 34px SG;color:#fff;letter-spacing:-.5px;text-shadow:0 2px 10px rgba(0,0,0,.6)">ucuzbilet<span style="color:#FFC533">ankara</span></div>'
def cek(I):
    from playwright.sync_api import sync_playwright
    o={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':W,'height':H})
        for n,h in I: f=D/'_ov'/f'{n}.html'; f.write_text(html(h),encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); o[n]=cv2.imread(str(f.with_suffix('.png')),cv2.IMREAD_UNCHANGED)
        b.close()
    return o
class Kat:
    def __init__(s,im): ys,xs=np.where(im[...,3]>0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; s.im=im[y0:y1,x0:x1]; s.cx=(x0+x1)/2; s.cy=(y0+y1)/2; s.x=(x0,x1); s.y=(y0,y1)
    def koy(s,fr,o=1.,dx=0,dy=0,op=1.):
        im=s.im if abs(o-1)<1e-3 else cv2.resize(s.im,None,fx=o,fy=o,interpolation=cv2.INTER_AREA if o<1 else cv2.INTER_LINEAR); h,w=im.shape[:2]; x=round(s.cx+dx-w/2); y=round(s.cy+dy-h/2); a,b=max(x,0),max(y,0); c,d=min(x+w,W),min(y+h,H)
        if a>=c or b>=d: return
        p=im[b-y:d-y,a-x:c-x]; al=cv2.merge([p[...,3]]*3); al=al if op>=1 else cv2.convertScaleAbs(al,alpha=op); r=fr[b:d,a:c]; fr[b:d,a:c]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(p[...,:3],al,scale=1/255.))
POP=[.55,.8,.98,1.07,1.04,1.01]; pop=lambda j:POP[j] if j<len(POP) else 1.
ez=lambda v:1-(1-min(max(v,0),1))**3
def halka(fr,cx,cy,rx,ry,v,faz=0):   # elle çizilmiş kırmızı daire
    n=80; m=max(2,int(n*v)); t=np.linspace(0,2*np.pi*1.08,n)[:m]-2.2+faz; k=1+.035*np.sin(1.7*t+faz)+.05*(t-t[0])/7; P=np.stack([cx+rx*k*np.cos(t),cy+ry*k*np.sin(t)-.035*rx*np.cos(t)],1)
    cv2.polylines(fr,[np.round(P*16).astype(np.int32)],False,(40,30,225),11,cv2.LINE_AA,4)
I=[('k1',k1()),('k2',k2()),('muh',MUH),('takip',TAKIP),('logo',LOGO)]; Y=[]; t0=0
for i,s in enumerate(A['sahneler']):
    for j,(t,top,punto,tt) in enumerate(s['yazi']): I.append((f'y{i}_{j}',yaz(t,top,punto,900 if j==0 else 800))); Y.append((f'y{i}_{j}',t0+tt,t0+s['d'],i==0 and j==0))
    s['t0']=t0; t0+=s['d']
TOP=t0; N=round(TOP*FPS); L={n:Kat(i) for n,i in cek(I).items()}; S5=A['sahneler'][-1]['t0']; VUR=round((S5+.75)*FPS); S1=A['sahneler'][0]
def kare(i,src):
    fr=src.copy(); t=i/FPS
    if t<S1['d']-1e-6:
        L['k1'].koy(fr)
        k=L['k1']; cyy=B['top']+225
        if t>=.7: halka(fr,250,cyy+32,178,92,ez((t-.7)/.35))
        if t>=1.05: halka(fr,832,cyy+14,178,92,ez((t-1.05)/.35),.6)
    if t>=S5-1e-6:
        j=i-round(S5*FPS); L['k2'].koy(fr,pop(j))
        if i>=VUR-4:
            q=i-VUR; L['muh'].koy(fr,1+.9*max(0,-q/4)**1.4,op=min(1,.35+.65*(q+4)/4))
        if t>=S5+1.35: e=ez((t-S5-1.35)/.3); L['takip'].koy(fr,dy=160*(1-e),op=e)
    if S1['d']<=t<S5: L['logo'].koy(fr)
    for n,a,z,ilk in Y:
        if a-1e-6<=t<z-1e-6: L[n].koy(fr,1. if ilk else pop(round((t-a)*FPS)))
    return fr
def kaynak():
    for i,s in enumerate(A['sahneler']):
        o=D/'seg'/f'{i}.mp4'; c=f"crop=ih*9/16:ih:(iw-ih*9/16)*{s['x']}:0," if s.get('x') is not None else ''; n=round(s['d']*FPS)
        w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(D/'src'/s['f'])]).decode().strip().strip(',').split(',')[:2]); assert h>=1920 and w>=1080
        sh('ffmpeg','-v','error','-y','-ss',s['ss'],'-i',D/'src'/s['f'],'-vf',f"{c}scale=1080:1920:flags=lanczos,{s['gr']},fps=30,setsar=1,format=yuv420p",'-frames:v',n,'-an','-c:v','libx264','-crf','12','-preset','fast',o)
        p=subprocess.Popen(['ffmpeg','-v','error','-i',str(o),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); m=0
        while len(b:=p.stdout.read(W*H*3))==W*H*3: m+=1; yield np.frombuffer(b,np.uint8).reshape(H,W,3)
        assert m==n,(s['f'],m,n)
if adim=='on':
    bak=[0,int(1.3*30),int(2.6*30)]+[round((s['t0']+s['d']-.3)*30) for s in A['sahneler'][1:-1]]+[round((S5+.5)*30),VUR+8,N-8]; im=[]
    for i,src in enumerate(kaynak()):
        if i in bak: im.append(cv2.resize(kare(i,src),(432,768),interpolation=cv2.INTER_AREA))
    while len(im)%5: im.append(np.zeros_like(im[0]))
    cv2.imwrite(str(D/'on.jpg'),np.vstack([np.hstack(im[k:k+5]) for k in range(0,len(im),5)]),[1,90]); print('süre',TOP); sys.exit()
ad=A['ad']; ham=D/f'{ad}_ham.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','13','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(ham)],stdin=subprocess.PIPE)
for i,src in enumerate(kaynak()): p.stdin.write(cv2.cvtColor(kare(i,src),cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); assert p.wait()==0
SR=48000; rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(T/'ses'/f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
a=rd('office_stamp_whammy_cc0.mp3'); th=rd('thump_mpuffenbarger_cc0.mp3'); kt=int(np.argmax(np.abs(th)>.3)); tok=th[kt:kt+int(.28*SR)].copy(); tok/=np.abs(tok).max(); tok*=np.linspace(1,0,len(tok))**1.5; o=np.zeros(int(TOP*SR)+SR); i=int(1.13*SR); k=i+int(np.argmax(np.abs(a[i:i+int(.12*SR)]))); s=a[k-int(.06*SR):k+int(.48*SR)].copy(); s[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR)); s[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))**2; s/=np.abs(s).max(); q=int(VUR/30*SR); o[q-int(.06*SR):q-int(.06*SR)+len(s)]+=s*2.6; o[q:q+len(tok)]+=tok*.55; o=np.tanh(o*1.15)[:int(TOP*SR)]; o*=.7/np.abs(o).max()
w=wave.open(str(D/'ses/damga.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close()
R='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null',17),('youtube_4k','scale=2160:3840:flags=lanczos',16)): sh('ffmpeg','-v','error','-y','-i',ham,'-i',D/'ses/damga.wav','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',*R,D/f'{ad}_{y}.mp4')
print('bitti',TOP,N)
