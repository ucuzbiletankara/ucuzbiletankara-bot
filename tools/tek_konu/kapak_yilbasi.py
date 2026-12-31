"""Yılbaşı kapağı: ANKARA -> 2027 tek yön bilet, arkada karlı ormanda ışıklı çam. python3 kapak_yilbasi.py KLASOR kare.png"""
import sys
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); src=cv2.imread(sys.argv[2]); F=Path('/home/claude/car/font'); u=lambda n:(F/n).as_uri(); W,H=1080,1920
# renk: kırmızı ve yeşil ampuller altına, mor gölgeler geceye
h=cv2.cvtColor(src,cv2.COLOR_BGR2HSV).astype(np.float32); a,s,v=h[...,0],h[...,1],h[...,2]
sicak=(a<17)|(a>158); yesil=(a>27)&(a<98); a[sicak]=17; a[yesil&(s>25)]=20; m=(a>105)&(a<158); a[m]=np.clip(a[m]*.35+111*.65,0,179); s[m]=np.clip(s[m]*1.12,0,255)
src=cv2.cvtColor(np.dstack([a,s,v]).clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
# ağacın tamamı görünsün: 1600 px genişlik; üstte kalan alan geceye karışır
cx,gen=2388,1600; x0=cx-gen//2; k=W/gen; im=cv2.resize(src[:,x0:x0+gen],(W,round(2160*k)),interpolation=cv2.INTER_AREA); ih=im.shape[0]; y0=H-ih+20
gece=np.array([52,24,11],np.float32); T=np.zeros((H,W,3),np.float32)+gece; T[y0:]=im[:H-y0]
al=np.clip((np.arange(H)-y0)/230,0,1); al=al*al*(3-2*al); xs=np.arange(W); agac=np.exp(-((xs-W*.575)/130.)**4)  # ağacın ucu solmasın
A=np.clip(al[:,None]+(np.clip((np.arange(H)-y0)/30,0,1)[:,None]*agac[None]),0,1)[...,None]; T=T*A+gece*(1-A)
yy=np.linspace(0,1,H)[:,None,None]; T*=(1-.18*np.clip((yy-.8)/.2,0,1)); Y=np.arange(H)[:,None]; X=np.arange(W)[None]; T*=(1-.62*np.exp(-(((Y-1535)/75.)**4+((X-W/2)/500.)**4)))[...,None]
r=np.random.default_rng(11); B=T.clip(0,255).astype(np.uint8)
kar=np.zeros((H,W),np.uint8)
for _ in range(230): cv2.circle(kar,(int(r.uniform(0,W)*8),int(r.uniform(0,H)*8)),int(r.uniform(1.2,3.6)*8),int(r.uniform(120,235)),-1,cv2.LINE_AA,3)
b2=np.zeros((H,W),np.uint8)
for _ in range(26): cv2.circle(b2,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(r.uniform(6,13)),int(r.uniform(70,130)),-1,cv2.LINE_AA)
kar=np.maximum(kar,cv2.GaussianBlur(b2,(0,0),4))[...,None]/255.; B=(B*(1-kar)+255*kar).astype(np.uint8); cv2.imwrite(str(D/'_zemin.png'),B)
FONT=''.join(f"@font-face{{font-family:{n};font-weight:{w};src:url('{u(f)}')}}" for n,w,f in(('SG','300 700','SpaceGrotesk.ttf'),('BC',700,'BarlowCondensed-Bold.ttf'),('BC',600,'BarlowCondensed-SemiBold.ttf'),('BO',400,'BlackOpsOne-Regular.ttf')))
UC='<path fill="#FFC533" stroke="#13233B" stroke-width=".5" transform="rotate(90 12 12)" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/>'
KT,KH=880,584
b=f'''<style>{FONT}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;color:#fff;background:url('{(D/"_zemin.png").as_uri()}')}}.g{{text-shadow:0 0 4px rgba(0,0,0,.6),0 3px 10px rgba(0,0,0,.7),0 0 34px rgba(0,0,0,.6)}}.k{{font:600 32px/1 BC;letter-spacing:3px;color:#6B7688}}.t{{font:700 56px/1 BC;margin-top:9px;white-space:nowrap}}</style>
<div class="g" style="position:absolute;left:0;right:0;top:258px;text-align:center"><div style="font:700 94px/1.06 SG;letter-spacing:-3.6px;color:#FFD35C;white-space:nowrap">2027'de gideceğin</div><div style="font:700 94px/1.06 SG;letter-spacing:-3.6px;color:#FFD35C">yeri seç</div></div>
<div style="position:absolute;left:50px;top:{KT}px;width:980px;height:{KH}px;transform:rotate(-3deg)"><div style="width:100%;height:100%;filter:drop-shadow(0 26px 44px rgba(0,0,0,.65))"><div style="width:100%;height:100%;background:#FBF8F1;border-radius:26px;overflow:hidden;color:#13233B;-webkit-mask:radial-gradient(circle 24px at 0 88px,#0000 97%,#000) 0 0/51% 100% no-repeat,radial-gradient(circle 24px at 100% 88px,#0000 97%,#000) 100% 0/51% 100% no-repeat">
<div style="background:#0F1E33;height:88px;padding:0 46px;display:flex;align-items:center;justify-content:space-between;font:700 38px SG;letter-spacing:-1px;color:#F5F3EE"><div>ucuzbilet<b style="color:#FFC533">ankara</b></div><span style="font:600 34px BC;letter-spacing:3px;color:#FFC533">YENİ YIL BİLETİN</span></div>
<div style="padding:26px 48px 0;display:flex;align-items:center;justify-content:space-between;white-space:nowrap"><div style="font:700 128px/1 BC">ANKARA</div><svg width="140" height="122" viewBox="0 0 24 24">{UC}</svg><div style="font:700 176px/1 BC;letter-spacing:-3px;color:#C98A00">2027</div></div>
<div style="margin:16px 48px 0;border-top:4px dashed #B9B2A3"></div>
<div style="padding:24px 48px 0;display:flex;gap:44px"><div><div class="k">KALKIŞ</div><div class="t">31 ARALIK 23:59</div><div class="k" style="margin-top:26px">VARIŞ</div><div class="t">1 OCAK 00:00</div></div><div style="margin-left:6px"></div></div></div></div>
<svg style="position:absolute;left:662px;top:{KH-296}px;transform:rotate(-10deg)" width="272" height="272" viewBox="0 0 520 520"><defs><path id="u" d="M 88 260 A 172 172 0 0 1 432 260"/><path id="a" d="M 66 260 A 194 194 0 0 0 454 260"/><mask id="m"><rect width="520" height="520" fill="#fff"/><rect x="14" y="196" width="492" height="128" fill="#000"/></mask></defs><g opacity=".92"><g fill="none" stroke="#1D4FB4" mask="url(#m)"><circle cx="260" cy="260" r="224" stroke-width="14"/><circle cx="260" cy="260" r="146" stroke-width="5"/></g><g fill="#1D4FB4" style="font:700 54px BC;letter-spacing:5px"><text><textPath href="#u" startOffset="50%" text-anchor="middle">DÖNÜŞÜ YOK</textPath></text><text><textPath href="#a" startOffset="50%" text-anchor="middle">ANKARA · ESB</textPath></text></g><rect x="21" y="203" width="478" height="114" rx="14" fill="none" stroke="#1D4FB4" stroke-width="10"/><text x="260" y="285" text-anchor="middle" textLength="390" lengthAdjust="spacingAndGlyphs" fill="#1D4FB4" style="font:74px BO">TEK YÖN</text></g></svg></div>
<div class="g" style="position:absolute;left:0;right:0;top:{KT+KH+36}px;text-align:center;font:700 58px/1.25 SG;letter-spacing:-1.6px">⏸️ Ekranı durdur, biletin çıksın</div>'''
(D/'_kapak.html').write_text('<!doctype html><meta charset=utf-8>'+b,encoding='utf-8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=br.new_page(viewport={'width':W,'height':H}); pg.goto((D/'_kapak.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300); pg.screenshot(path=str(D/'yilbasi_sec_kapak.jpg'),type='jpeg',quality=95); br.close()
c=cv2.imread(str(D/'yilbasi_sec_kapak.jpg')); g=cv2.resize(c[240:1680],(360,480),interpolation=cv2.INTER_AREA); z=np.zeros((960,360,3),np.uint8); z[:480]=g; cv2.imwrite('/tmp/kp.png',np.hstack([cv2.resize(c,(540,960),interpolation=cv2.INTER_AREA),z]))
