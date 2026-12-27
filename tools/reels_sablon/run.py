"""Yazı bindirme: kullanici_reels ile aynı stil + yazılarda zıplayarak giriş (pop)."""
import sys, json, subprocess; sys.path[:0]=['/home/claude/ucuzbiletankara-bot/tools','/home/claude/ucuzbiletankara-bot']
from pathlib import Path
from PIL import Image
import kullanici_reels as k
from playwright.sync_api import sync_playwright
B=Path('/home/claude/hal'); G='/home/claude/sabit/gf/ofl'; W=B/'_ov'; W.mkdir(exist_ok=True)
F=f"""<style>@font-face{{font-family:Poppins;font-style:italic;font-weight:900;src:url('{Path(G+'/poppins/Poppins-BlackItalic.ttf').as_uri()}')}}
@font-face{{font-family:Poppins;font-style:italic;font-weight:800;src:url('{Path(G+'/poppins/Poppins-ExtraBoldItalic.ttf').as_uri()}')}}
@font-face{{font-family:'Space Grotesk';font-weight:300 700;src:url('{Path(G+'/spacegrotesk/SpaceGrotesk[wght].ttf').as_uri()}')}}</style>"""
plan=json.load(open(B/'plan.json')); FPS=30
# Sabit yazı konumları (kullanıcı, 23 Ara 2026: yazılar ortada-yukarıda, aşağı inmez)
KONUM={'bait':640,'label':300,'center':760}
def ust(it):
    t=it.get('top',KONUM[it['kind']]); assert t<=760, f"yazı çok aşağıda ({t}px): {it['text'][:40]}"; return t
def shot(pg,html,n):
    f=W/f'{n}.html'; f.write_text(html,encoding='utf-8'); pg.goto(f.as_uri(),wait_until='networkidle'); pg.evaluate("document.fonts.ready"); pg.screenshot(path=str(W/f'{n}.png'),omit_background=True)
    return Image.open(W/f'{n}.png').convert('RGBA')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
    logo=shot(pg,k.page('<div class="brand">ucuzbilet<span>ankara</span></div>',F),'logo'); ims=[]
    for i,it in enumerate(plan):
        if it['kind']=='label':
            h=f'<div class="wrap" style="top:{ust(it)}px"><div class="cap" style="font-size:66px">{it["text"]}</div><div class="cap" style="font-size:42px;font-weight:800">{it["sub"]}</div></div>'
        else: h=f'<div class="wrap" style="top:{ust(it)}px"><div class="cap">{it["text"]}</div></div>'
        ims.append(shot(pg,k.page(h,F),f'ov{i:02d}'))
    b.close()
POP=[.55,.8,.98,1.09,1.06,1.02]
def pop(im,s):
    x0,y0,x1,y1=im.getbbox(); c=im.crop((x0,y0,x1,y1)); c=c.resize((max(1,round(c.width*s)),max(1,round(c.height*s))),Image.LANCZOS)
    o=Image.new('RGBA',im.size); cx,cy=(x0+x1)//2,(y0+y1)//2; o.paste(c,(cx-c.width//2,cy-c.height//2)); return o
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(B/'edit.mp4')])); N=round(dur*FPS)
LOGO0=140  # bilet ekrandayken logo yok (biletin üstünde var)
cache={}; prev=None; runs=[]
for f in range(N):
    key=[('logo',0)] if f>=LOGO0 else [('bos',0)]
    for i,it in enumerate(plan):
        a,z=round(it['t0']*FPS),round(it['t1']*FPS)
        if a<=f<z: key.append((i,f-a if f-a<len(POP) and it['t0']>0 else 99))
    key=tuple(key)
    if key!=prev: runs.append([key,0]); prev=key
    runs[-1][1]+=1
lst=[]
for key,n in runs:
    if key not in cache:
        o=logo.copy() if key[0][0]=='logo' else Image.new('RGBA',logo.size)
        for i,s in key[1:]: o.alpha_composite(ims[i] if s==99 else pop(ims[i],POP[s]))
        cache[key]=W/f'comp_{len(cache):03d}.png'; o.save(cache[key],compress_level=1)
    lst.append(f"file '{cache[key]}'\nduration {n/FPS:.5f}\n")
lst.append(f"file '{cache[key]}'\n"); (W/'l.txt').write_text(''.join(lst))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(B/'edit.mp4'),'-f','concat','-safe','0','-i',str(W/'l.txt'),'-filter_complex',
 '[1:v]fps=30,format=rgba[o];[0:v][o]overlay=0:0:eof_action=pass,format=yuv420p[v]','-map','[v]','-an','-c:v','libx264','-preset','fast','-crf','13','-profile:v','high','-r','30',
 '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-t',f'{dur:.3f}',str(B/'hallstatt_reels.mp4')],check=True); print('tamam',dur)
