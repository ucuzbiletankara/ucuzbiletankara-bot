"""Tek klip, tek cümle (~8 sn): kesme yok, bilet grafiği yok. python3 tekklip.py KLASOR   (ayar.json: ad, klip, ss, sn, gr, yazi [[metin,top,punto,bas,bit]...])"""
import json,subprocess,sys,re
from pathlib import Path
D=Path(sys.argv[1]).resolve(); A=json.load(open(D/'ayar.json')); F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); (D/'_ov').mkdir(exist_ok=True)
CSS=f"@font-face{{font-family:P;font-weight:900;src:url('{u('Poppins-BlackItalic.ttf')}')}}@font-face{{font-family:P;font-weight:800;src:url('{u('Poppins-ExtraBoldItalic.ttf')}')}}@font-face{{font-family:SG;font-weight:300 700;src:url('{u('SpaceGrotesk.ttf')}')}}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;overflow:hidden}}"
from playwright.sync_api import sync_playwright
G=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
    K=[(f'<div style="position:absolute;left:0;right:0;top:{t}px;text-align:center;white-space:nowrap;font:{900 if p>=62 else 800} {p}px/1.15 P;letter-spacing:-.5px;color:#fff;-webkit-text-stroke:11px #0b0f16;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.5)">'+re.sub(r"\*(.+?)\*",r"<span style=color:#FFC533>\1</span>",m)+'</div>',a,z) for m,t,p,a,z in A['yazi']]+[('<div style="position:absolute;left:0;right:0;text-align:center;top:180px;font:700 34px SG;color:#fff;letter-spacing:-.5px;text-shadow:0 2px 10px rgba(0,0,0,.7)">ucuzbilet<span style="color:#FFC533">ankara</span></div>',0,99)]
    for i,(h,a,z) in enumerate(K): f=D/'_ov'/f'{i}.html'; f.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>{h}'); pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(f.with_suffix('.png')),omit_background=True); G.append((f.with_suffix('.png'),a,z))
    b.close()
for y,w,crf in(('instagram_1080p',1080,17),('youtube_4k',2160,16)):
    f=f"[0:v]scale={w}:{w*16//9}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{w*16//9},{A['gr']},fps=30,setsar=1[v]"; s='v'
    for i,(p,a,z) in enumerate(G): f+=f";[{i+1}:v]scale={w}:-1[o{i}];[{s}][o{i}]overlay=enable='gte(t,{a})*lt(t,{z})'[w{i}]"; s=f'w{i}'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(A['ss']),'-i',A['klip']]+sum([['-i',str(p)] for p,_,_ in G],[])+['-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',f+f";[{s}]format=yuv420p[z]",'-map','[z]','-map',f'{len(G)+1}:a','-t',str(A['sn']),'-c:v','libx264','-crf',str(crf),'-preset','veryfast','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f"{A['ad']}_{y}.mp4")],check=True)
