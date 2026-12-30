"""Sade 2027 izin planı: katmansız (şeffaf) tablo, tek klip, 3 sn. python3 izin_sade.py KLASOR on|hepsi"""
import json,subprocess,sys
from pathlib import Path
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; A=json.load(open(D/'ayar.json')); F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri()
CSS=f"""@font-face{{font-family:SG;font-weight:300 700;src:url('{u('SpaceGrotesk.ttf')}')}}@font-face{{font-family:BC;font-weight:700;src:url('{u('BarlowCondensed-Bold.ttf')}')}}@font-face{{font-family:BC;font-weight:600;src:url('{u('BarlowCondensed-SemiBold.ttf')}')}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;overflow:hidden;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.55),0 2px 6px rgba(0,0,0,.6),0 0 26px rgba(0,0,0,.45)}}
.s{{color:#FFD35C}}.r{{display:grid;grid-template-columns:1fr 150px 170px;align-items:center;height:{A['satir_h']}px;border-top:2px solid rgba(255,255,255,.55)}}.r:last-child{{border-bottom:2px solid rgba(255,255,255,.55)}}
.a{{font:700 50px/1 BC;letter-spacing:.3px;white-space:nowrap}}.t{{font:600 38px/1 BC;margin-top:5px;opacity:.96;white-space:nowrap}}.i{{text-align:center;font:700 50px/1 BC;white-space:nowrap}}.g{{text-align:right;font:700 60px/1 BC;white-space:nowrap}}.g span{{font-size:37px;margin-left:6px}}"""
satir=''.join(f'<div class="r"><div><div class="a">{a}</div><div class="t">{t}</div></div><div class="i">{i}</div><div class="g s">{g}<span>gün</span></div></div>' for a,t,i,g in A['satirlar'])
H=f'''<div style="position:absolute;left:0;right:0;top:{A['bas_top']}px;text-align:center"><div style="font:700 50px/1.2 SG;letter-spacing:-.5px">{A['baslik'][0]}</div><div style="font:700 74px/1.12 SG;letter-spacing:-2.5px;white-space:nowrap;margin-top:4px">{A['baslik'][1]}</div></div>
<div style="position:absolute;left:70px;width:880px;top:{A['tablo_top']}px"><div style="display:grid;grid-template-columns:1fr 150px 170px;font:600 32px BC;letter-spacing:2px;padding-bottom:8px"><div></div><div style="text-align:center">İZİN</div><div style="text-align:right">TATİL</div></div>{satir}</div>
<div style="position:absolute;left:0;right:0;top:{A['alt_top']}px;text-align:center"><div style="font:700 44px/1.3 SG;letter-spacing:-.8px">{A['alt'][0]}</div><div style="font:600 37px/1.32 SG;letter-spacing:-.6px;margin-top:10px">{A['alt'][1]}</div></div>
<div style="position:absolute;left:0;right:0;top:{A['logo_top']}px;text-align:center;font:700 34px SG;letter-spacing:-.5px">ucuzbilet<span class="s">ankara</span></div>'''
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=2); f=D/'y.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{H}'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(D/'y.png'),omit_background=True); b.close()
def yap(klip,ss,gr,w,crf,cikis,sn=None):
    fc=f"[0:v]scale={w}:{w*16//9}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{w*16//9},{gr},fps=30,setsar=1[v];[1:v]scale={w}:-1:flags=lanczos[o];[v][o]overlay,format=yuv420p[z]"
    ek=['-frames:v','1'] if sn is None else ['-map','2:a','-t',str(sn),'-c:v','libx264','-crf',str(crf),'-preset','veryfast','-c:a','aac','-b:a','128k','-movflags','+faststart']
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',klip,'-i',str(D/'y.png'),'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc,'-map','[z]']+ek+[str(cikis)],check=True)
if adim=='on':
    for i,(k,ss,gr) in enumerate(A['aday']): yap(k,ss,gr,1080,0,D/f'on{i}.png')
else:
    k,ss,gr=A['aday'][A['secim']]
    for y,w,c in(('instagram_1080p',1080,17),('youtube_4k',2160,16)): yap(k,ss,gr,w,c,D/f"{A['ad']}_{y}.mp4",A['sn'])
