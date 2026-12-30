"""toplam.py çıktısının devamına basılı bilet: liste -> liste söner -> bilet alttan gelir, AKTARMASIZ mührü vurulur (sesli).
python3 toplam_bilet.py KLASOR on|hepsi   (ayar.json'da "bilet": {...}, "liste_sn", "bilet_sn")"""
import json,os,re,subprocess,sys,wave,math
from pathlib import Path
import cv2,numpy as np
D=Path(sys.argv[1]).resolve(); adim=sys.argv[2]; T=Path(__file__).resolve().parent; A=json.load(open(D/'ayar.json')); os.chdir(D); W,H,FPS=1080,1920,30
for k in('_ov','bilet','ses'): Path(k).mkdir(exist_ok=True)
LS,BS=A['liste_sn'],A['bilet_sn']; N=round((LS+BS)*FPS); G0=round(LS*FPS); VUR=G0+24
json.dump({**A['bilet'],'vizesiz':False},open('bilet.json','w'),ensure_ascii=False); subprocess.run(['cp',str(T/'bilet.py'),'.'],check=True); subprocess.run(['python3','bilet.py'],check=True,stderr=subprocess.DEVNULL)
s=open(T/'bilet_anim.py').read(); a,b=s.index('# --- arka plan'),s.index('# --- kağıt'); s=s[:a]+s[b:s.index("if __name__=='__main__':")]
s=re.sub(r"^D1=.*$","D1=Damga('bilet/muhur.png',452,264,338,-13,(176,76,24)); D2=D1",s,flags=re.M); g={'__name__':'bilet'}; exec(compile(s,'bilet_anim','exec'),g)
# yazılar: toplam.py'nin katmanları
src=open(T/'toplam.py').read(); src=src[:src.index('def yap(')]; q={'__name__':'t'}; sys.argv=['toplam.py',str(D),'yazi']; exec(compile(src,'toplam','exec'),q); K=q['K']
L=[(cv2.resize(cv2.imread(f'y{i}.png',cv2.IMREAD_UNCHANGED),(W,H),interpolation=cv2.INTER_AREA),t) for i,(_,t) in enumerate(K)]
def bas(fr,im,op):
    ys,xs=np.where(im[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; p=im[y0:y1,x0:x1]; al=cv2.merge([p[...,3]]*3); al=al if op>=1 else cv2.convertScaleAbs(al,alpha=op); r=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(r,255-al,scale=1/255.),cv2.multiply(p[...,:3],al,scale=1/255.))
ez=lambda v:1-(1-min(max(v,0),1))**3
def kare(i,src):
    fr=src.copy(); t=i/FPS; sol=1-ez((t-LS+.12)/.22)
    if sol>0:
        for im,a in L:
            o=1. if a==0 else min(1,max(0,(t-a)/.18)); 
            if o*sol>0: bas(fr,im,o*sol)
    j=i-G0
    if j>=0:
        e=ez(j/13); asma=math.exp(-j/9)*math.sin(j/3.2); cy=910+(1-e)*1500; rz=-3+9*(1-e)+1.6*asma; bsk=math.exp(-((i-VUR)/2.0)**2) if i>=VUR-1 else 0; s_=.86*(1-.022*bsk); y=g['TEMIZ'] if i<VUR else g['YUZ1']
        fr=g['koy'](fr,y,g['durus'](540,cy+5*bsk,s_,rz+.35*math.sin(j/26),1.5+2*bsk,-2+1.6*math.sin(j/30)),1.)
    return fr
kl,ss,gr,kr=A['aday'][A['secim']]
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',kl,'-vf',f"{kr}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},{gr},fps=30,setsar=1,format=yuv420p",'-frames:v',str(N),'-an','-c:v','libx264','-crf','12','-preset','fast','zemin.mp4'],check=True,stderr=subprocess.DEVNULL)
def oku():
    p=subprocess.Popen(['ffmpeg','-v','error','-i','zemin.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); m=0
    while len(b:=p.stdout.read(W*H*3))==W*H*3: m+=1; yield np.frombuffer(b,np.uint8).reshape(H,W,3)
    assert m==N,(m,N)
if adim=='on':
    bak=[0,round((K[-1][1]+.5)*30),G0+5,G0+20,VUR+1,N-3]; I=[cv2.resize(kare(i,s),(405,720),interpolation=cv2.INTER_AREA) for i,s in enumerate(oku()) if i in bak]; cv2.imwrite('on.jpg',np.hstack(I),[1,92]); print('süre',N/FPS); sys.exit()
ad=A['ad']; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-an','-c:v','libx264','-crf','13','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','ham.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i,s in enumerate(oku()): p.stdin.write(cv2.cvtColor(kare(i,s),cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); assert p.wait()==0
SR=48000; dur=N/FPS; rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(T/'ses'/f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
a=rd('office_stamp_whammy_cc0.mp3'); th=rd('thump_mpuffenbarger_cc0.mp3'); kt=int(np.argmax(np.abs(th)>.3)); tok=th[kt:kt+int(.28*SR)].copy(); tok/=np.abs(tok).max(); tok*=np.linspace(1,0,len(tok))**1.5; o=np.zeros(int(dur*SR)+SR); i=int(1.13*SR); k=i+int(np.argmax(np.abs(a[i:i+int(.12*SR)]))); s=a[k-int(.06*SR):k+int(.48*SR)].copy(); s[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR)); s[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))**2; s/=np.abs(s).max(); z=int(VUR/30*SR); o[z-int(.06*SR):z-int(.06*SR)+len(s)]+=s*2.6; o[z:z+len(tok)]+=tok*.55; o=np.tanh(o*1.15)[:int(dur*SR)]; o*=.7/np.abs(o).max()
w=wave.open('ses/damga.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close()
R='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart'.split()
for y,vf,crf in(('instagram_1080p','null','17'),('youtube_4k','scale=2160:3840:flags=lanczos','16')): subprocess.run(['ffmpeg','-v','error','-y','-i','ham.mp4','-i','ses/damga.wav','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',*R,f'{ad}_{y}.mp4'],check=True,stderr=subprocess.DEVNULL)
print('bitti',dur,N)
