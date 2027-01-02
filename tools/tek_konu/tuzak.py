"""'Bu bileti alma' (~10 sn): 1) ucuz bilet + SAKIN ALMA damgası  2) neden: karşılaştırma tablosu (katmansız)  3) doğru tarihin basılı bileti + AKTARMASIZ mührü.
python3 tuzak.py KLASOR on|hepsi   (bilet.py, bilet_anim.py aynı klasörde)"""
import json,os,re,subprocess,sys,wave,math
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; T=Path(__file__).resolve().parent; A=json.load(open(D/'ayar.json')); os.chdir(D); W,H,FPS=1080,1920,30
for k in('_ov','bilet'): Path(k).mkdir(exist_ok=True)
T1,T2,T3,TT=A['damga_sn'],A['neden_sn'],A['bilet_sn'],A['sn']; N=round(TT*FPS); G0=round(T3*FPS)+4; VUR=G0+22
json.dump({**A['bilet'],'vizesiz':False},open('bilet.json','w'),ensure_ascii=False); subprocess.run(['cp',str(T/'bilet.py'),'.'],check=True); subprocess.run(['python3','bilet.py'],check=True,stderr=subprocess.DEVNULL)
s=open(T/'bilet_anim.py').read(); a,b=s.index('# --- arka plan'),s.index('# --- kağıt'); s=s[:a]+s[b:s.index("if __name__=='__main__':")]
s=re.sub(r"^D1=.*$","D1=Damga('bilet/muhur.png',452,264,338,-13,(176,76,24)); D2=D1",s,flags=re.M); g={'__name__':'bilet'}; exec(compile(s,'bilet_anim','exec'),g)
F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
CSS=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))+"*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;overflow:hidden;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.6),0 2px 7px rgba(0,0,0,.65),0 0 28px rgba(0,0,0,.55)}.s{color:#FFD35C}.c{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}.r{position:absolute;left:80px;width:920px;display:flex;align-items:center;justify-content:space-between;border-top:2px solid rgba(255,255,255,.6);white-space:nowrap}.a{font:700 56px/1.02 BC}.t{font:600 39px/1.1 BC;margin-top:8px}"
p1,p2,p3=A['tuzak'],A['neden'],A['dogru']
K={'marka':'<div class="c" style="top:180px;font:700 34px SG;letter-spacing:-.5px">ucuzbilet<span class="s">ankara</span></div>',
'a1':f'<style>{p1.get("css","")}</style><div class="c" style="top:290px;font:700 62px/1.2 SG;letter-spacing:-2px">{p1["ust"]}</div><div class="c" style="top:366px;color:{p1.get("renk","#FFD35C")};font:700 230px/1 BC;letter-spacing:-5px">{p1["fiyat"]}<span style="font-size:120px;letter-spacing:-1px"> TL</span></div><div class="c" style="top:606px;font:700 48px/1.2 SG;letter-spacing:-1.2px">{p1["tarih"]}</div>',
'b0':f'<div class="c s" style="top:270px;font:700 84px/1.15 SG;letter-spacing:-3.4px">{p2["baslik"]}</div><div class="c" style="top:374px;font:700 44px/1.3 SG;letter-spacing:-1px">{p2["ek"]}</div><div class="c" style="top:520px;font:700 56px/1.2 SG;letter-spacing:-1.6px">{p2["tablo"]}</div>',
'b1':f'<div class="r" style="top:620px;height:190px"><div><div class="a">{p2["normal"][0]}</div><div class="t">{p2["normal"][1]}</div></div><div style="font:700 104px/1 BC">{p2["normal"][2]}<span style="font-size:56px"> TL</span></div></div>',
'b2':f'<div class="r" style="top:810px;height:236px;border-bottom:2px solid rgba(255,255,255,.6)"><div><div class="a">{p2["fuar"][0]}</div><div class="t">{p2["fuar"][1]}</div></div><div class="s" style="font:700 164px/1 BC;letter-spacing:-3px">{p2["fuar"][2]}<span style="font-size:72px"> TL</span></div></div><div class="c" style="top:1072px;font:600 38px BC;letter-spacing:.5px">{p2["dip"]}</div>',
'c0':f'<div class="c s" style="top:262px;font:700 90px/1.15 SG;letter-spacing:-3.6px">{p3["baslik"]}</div>',
'c1':f'<div class="c" style="top:{A.get("alt_top",1236)}px;font:700 50px/1.3 SG;letter-spacing:-1.4px">{p3["alt"][0]}</div><div class="c" style="top:{A.get("alt_top",1236)+76}px;font:700 42px/1.35 SG;letter-spacing:-1px">{p3["alt"][1]}</div>',
'damga':f'''<svg style="position:absolute;left:{540-p1.get("dw",860)/2}px;top:{p1.get("dy",716)}px;overflow:visible" width="{p1.get("dw",860)}" height="{p1.get("dw",860)*330/860}" viewBox="0 0 860 330"><g transform="rotate(-8 430 165)" style="filter:drop-shadow(0 6px 16px rgba(0,0,0,.55))"><rect x="40" y="52" width="780" height="226" rx="22" fill="#B3261E" stroke="#fff" stroke-width="9"/><rect x="58" y="70" width="744" height="190" rx="12" fill="none" stroke="#fff" stroke-width="4"/><text x="430" y="214" text-anchor="middle" textLength="650" lengthAdjust="spacingAndGlyphs" fill="#fff" style="font:134px BO;text-shadow:none">{p1["damga"]}</text></g></svg>'''}
from playwright.sync_api import sync_playwright
L={}
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=br.new_page(viewport={'width':W,'height':H})
    for n,h in K.items():
        f=D/'_ov'/f'{n}.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{h}',encoding='utf-8'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready')
        t=pg.evaluate("[...document.querySelectorAll('.c,.a,.t')].filter(e=>{let r=document.createRange();r.selectNodeContents(e);let q=r.getBoundingClientRect();return q.right>1030||q.left<50}).map(e=>e.textContent)")
        if t: print('TASMA',n,t)
        pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); L[n]=cv2.imread(str(f.with_suffix('.png')),cv2.IMREAD_UNCHANGED)
    br.close()
def bas(fr,im,al=1.,olc=1.,mer=(540,881)):
    if al<=0: return
    if olc!=1: im=cv2.warpAffine(im,np.float32([[olc,0,mer[0]*(1-olc)],[0,olc,mer[1]*(1-olc)]]),(W,H),flags=cv2.INTER_LINEAR)
    q=im[...,3:].astype(np.float32)/255*al; ys=np.where(q.any((1,2)))[0]
    if len(ys)==0: return
    s=slice(ys[0],ys[-1]+1); fr[s]=(fr[s]*(1-q[s])+im[s,:,:3].astype(np.float32)*q[s]).round().astype(np.uint8)
e=lambda t,s,d=.18: float(np.clip((t-s)/d,0,1)); ez=lambda v:1-(1-min(max(v,0),1))**3
def kare(fr,i):
    t=i/FPS; bas(fr,L['marka'])
    if t<T2:
        bas(fr,L['a1'])
        if t>=T1: p=e(t,T1,.13); bas(fr,L['damga'],min(1,.35+p),1+.75*(1-p)**2)
    elif t<T3:
        bas(fr,L['b0'],e(t,T2)); bas(fr,L['b1'],e(t,T2+.55)); q=e(t,T2+1.35,.14); bas(fr,L['b2'],q)
    else:
        bas(fr,L['c0'],e(t,T3)); j=i-G0
        if j>=0:
            k=ez(j/13); asma=math.exp(-j/9)*math.sin(j/3.2); cy=A.get('bilet_y',800)+(1-k)*1500; rz=-3+9*(1-k)+1.6*asma; bsk=math.exp(-((i-VUR)/2.0)**2) if i>=VUR-1 else 0
            y=g['TEMIZ'] if i<VUR else g['YUZ1']; fr=g['koy'](fr,y,g['durus'](540,cy+5*bsk,A.get('bilet_olcek',.8)*(1-.022*bsk),rz+.35*math.sin(j/26),1.5+2*bsk,-2+1.6*math.sin(j/30)),1.)
        bas(fr,L['c1'],e(t,(VUR+8)/FPS))
    return fr
SN=[T2,T3-T2,TT-T3]; KS=[round(T2*FPS),round(T3*FPS)-round(T2*FPS),N-round(T3*FPS)]
def oku():
    for c,n in zip(A['klip'],KS):
        x=f"crop=ih*9/16:ih:(iw-ih*9/16)*{c['x']}:0," if 'x' in c else ''
        p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(c['ss']),'-i',c['f'],'-vf',f"{x}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},{c.get('gr','null')},fps=30",'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); m=0
        while len(r:=p.stdout.read(W*H*3))==W*H*3: m+=1; yield np.frombuffer(r,np.uint8).reshape(H,W,3).copy()
        assert m==n,(c['f'],m,n)
if adim=='on':
    bak=[0,round((T1+.5)*30),round((T3-.1)*30),G0+6,VUR+2,N-2]; I=[cv2.resize(kare(f,i),(500,889),interpolation=cv2.INTER_AREA) for i,f in enumerate(oku()) if i in bak]; cv2.imwrite('on.jpg',np.vstack([np.hstack(I[:3]),np.hstack(I[3:])]),[1,92]); print('süre',TT); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','12','-preset','fast','ham.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i,f in enumerate(oku()): p.stdin.write(kare(f,i).tobytes())
p.stdin.close(); assert p.wait()==0
SR=48000; s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(T/'ses'/'damga.wav'),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); v0=int(np.argmax(np.abs(s))); on=min(v0,int(.06*SR)); s=s[v0-on:v0+int(.5*SR)]; s=s*(.75/np.abs(s).max()); o=np.zeros(round(TT*SR))
for z in(T1+.12,VUR/FPS+.02): k=round(z*SR)-on; o[k:k+len(s)]+=s
w=wave.open('damga.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close()
R='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 160k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null','17'),('youtube_4k','scale=2160:3840:flags=lanczos','17')): subprocess.run(['ffmpeg','-v','error','-y','-i','ham.mp4','-i','damga.wav','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',*R,f"{A['ad']}_{y}.mp4"],check=True,stderr=subprocess.DEVNULL)
print('bitti',TT,N)
