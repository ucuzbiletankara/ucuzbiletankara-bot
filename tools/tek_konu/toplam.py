"""'Toplam kaça gelir?' formatı: sade, katmansız, tek klip; satırlar sırayla gelir. python3 toplam.py KLASOR on|hepsi"""
import json,subprocess,sys
from pathlib import Path
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; A=json.load(open(D/'ayar.json')); F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
CSS=f"""@font-face{{font-family:SG;font-weight:300 700;src:url('{u('SpaceGrotesk.ttf')}')}}@font-face{{font-family:BC;font-weight:700;src:url('{u('BarlowCondensed-Bold.ttf')}')}}@font-face{{font-family:BC;font-weight:600;src:url('{u('BarlowCondensed-SemiBold.ttf')}')}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;overflow:hidden;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 6px rgba(0,0,0,.6),0 0 26px rgba(0,0,0,.45)}}.s{{color:#FFD35C}}
.r{{position:absolute;left:70px;width:880px;height:{A['satir_h']}px;display:flex;align-items:center;justify-content:space-between;border-top:2px solid rgba(255,255,255,.55)}}.a{{font:700 56px/1 BC;white-space:nowrap}}.t{{font:600 37px/1 BC;margin-top:7px;white-space:nowrap}}.g{{font:700 66px/1 BC;white-space:nowrap}}.g span{{font-size:40px;margin-left:8px}}"""
S=A['satirlar']; T0=A['tablo_top']; h=A['satir_h']
K=[(f'''<div style="position:absolute;left:0;right:0;top:180px;text-align:center;font:700 34px SG;letter-spacing:-.5px">ucuzbilet<span class="s">ankara</span></div><div style="position:absolute;left:0;right:0;top:{A['bas_top']}px;text-align:center"><div style="font:700 60px/1.15 SG;letter-spacing:-1.2px">{A['baslik'][0]}</div><div style="font:700 104px/1.12 SG;letter-spacing:-3.5px;white-space:nowrap">{A['baslik'][1]}</div><div style="font:600 36px/1.3 SG;letter-spacing:-.5px">{A['baslik'][2]}</div></div>''',0)]
for i,(a,t,g) in enumerate(S): K.append((f'<div class="r" style="top:{T0+i*h}px;{"border-bottom:2px solid rgba(255,255,255,.55);" if i==len(S)-1 else ""}"><div><div class="a">{a}</div><div class="t">{t}</div></div><div class="g s">{g}<span>TL</span></div></div>',A['bas_sn']+i*A['ara_sn']))
K.append((f'<div style="position:absolute;left:0;right:0;top:{T0+len(S)*h+26}px;text-align:center"><div class="s" style="font:700 52px/1.25 SG;letter-spacing:-1px">{A["alt"][0]}</div><div style="font:700 42px/1.35 SG;letter-spacing:-.8px">{A["alt"][1]}</div><div style="font:600 34px/1.35 SG;letter-spacing:-.6px;margin-top:4px">{A["alt"][2]}</div></div>',A['bas_sn']+len(S)*A['ara_sn']))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=2)
    for i,(x,_) in enumerate(K): f=D/f'y{i}.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{x}'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(D/f'y{i}.png'),omit_background=True)
    b.close()
def yap(a,w,crf,cikis,sn):
    klip,ss,gr,kr=a; n=len(K); fc=f"[0:v]{kr}scale={w}:{w*16//9}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{w*16//9},{gr},fps=30,setsar=1[v]"; s='v'
    for i,(_,t) in enumerate(K): fc+=f";[{i+1}:v]scale={w}:-1:flags=lanczos,format=rgba"+(f",fade=in:st={t}:d=0.18:alpha=1" if t and sn else '')+f"[o{i}];[{s}][o{i}]overlay=shortest=0[w{i}]"; s=f'w{i}'
    G=sum([(['-loop','1','-framerate','30','-t',str(sn)] if sn else [])+['-i',str(D/f'y{i}.png')] for i in range(n)],[])
    son=['-frames:v','1'] if not sn else ['-map',f'{n+1}:a','-t',str(sn),'-c:v','libx264','-crf',str(crf),'-preset','veryfast','-c:a','aac','-b:a','128k','-movflags','+faststart']
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',klip]+G+['-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc+f";[{s}]format=yuv420p[z]",'-map','[z]']+son+[str(cikis)],check=True)
if adim=='on':
    for i,a in enumerate(A['aday']): yap(a,1080,0,D/f'on{i}.png',None)
else:
    for y,w,c in(('instagram_1080p',1080,17),('youtube_4k',2160,16)): yap(A['aday'][A['secim']],w,c,D/f"{A['ad']}_{y}.mp4",A['sn'])
