"""Damga sesleri: gerçek kayıt (Freesound 'Office stamp', whammy, CC0) + hafif tok vuruş ('Thump', mpuffenbarger, CC0). Çıktı: ses/damga.wav
python3 ses.py SURE_SN"""
import re,subprocess,sys,wave,numpy as np
SR=48000; dur=float(sys.argv[1]); src=open('bilet_anim.py').read()
V=[int(x) for x in re.search(r'VUR=(\d+); VUR2=(\d+)',src).groups()]
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
a=rd('ses/office_stamp_whammy_cc0.mp3'); th=rd('ses/thump_mpuffenbarger_cc0.mp3')
def vurus(t0):   # t0 civarındaki en sert ana hizala; 60 ms öncesi (yaklaşma) + 480 ms sonrası
    i=int((t0-.03)*SR); k=i+int(np.argmax(np.abs(a[i:i+int(.12*SR)]))); s=a[k-int(.06*SR):k+int(.48*SR)].copy()
    s[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR)); s[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))**2; return s/np.abs(s).max(),int(.06*SR)
kt=int(np.argmax(np.abs(th)>.3)); tok=th[kt:kt+int(.28*SR)].copy(); tok/=np.abs(tok).max(); tok*=np.linspace(1,0,len(tok))**1.5
o=np.zeros(int(dur*SR)+SR)
for f,t0,g in ((V[0],1.16,.92),(V[1],3.11,1.0)):
    s,k=vurus(t0); p=int(f/30*SR); o[p-k:p-k+len(s)]+=g*s*2.6; o[p:p+len(tok)]+=g*tok*.55
o=np.tanh(o*1.15); o=o[:int(dur*SR)]; o*=.70/np.abs(o).max()
w=wave.open('ses/damga.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((o*32767).astype('<i2')[:,None],2,1).tobytes()); w.close(); print('ses',V,[round(v/30,3) for v in V])
