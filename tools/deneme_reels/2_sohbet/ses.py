import numpy as np,wave,subprocess,re
sr=48000; src=open('film.py').read(); ns={}
exec('\n'.join(l for l in src.split('\n') if re.match(r'(MES|YAZ|AC0|SURE)\b|AC0,AC1',l)),ns); N=int(ns['SURE']*sr); a=np.zeros(N+sr)
def ekle(t,x,g): i=int(t*sr); a[i:i+len(x)]+=g*x
def pop(f0,f1,d=.11):
    t=np.arange(int(d*sr))/sr; f=f0+(f1-f0)*(1-np.exp(-t*38)); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*30)*np.minimum(1,t*700)
gelen=np.concatenate([pop(620,900,.09)*.8,pop(930,1180,.13)]); giden=pop(420,760,.12)
rng=np.random.default_rng(3)
def hisir(d):
    n=int(d*sr); x=rng.standard_normal(n); t=np.arange(n)/n; o=np.zeros(n); y=0.
    k=.02+.16*np.sin(np.pi*t)**2
    for i in range(n): y+=k[i]*(x[i]-y); o[i]=y
    return o*np.sin(np.pi*t)**2
for n,t,y in ns['MES']:
    if n=='m1': continue
    if n=='sis': [ekle(t+j*.09,pop(f,f*1.01,.28),.30) for j,f in enumerate((659,831,988))]; continue
    ekle(t,gelen if y<0 else giden,.42)
ekle(15.5,gelen,.34); ekle(17.7,giden,.34); ekle(ns['AC0']-.05,hisir(.55),1.5); ekle(19.2,hisir(.4),1.1); ekle(28.95,pop(523,784,.35),.34)
a=a[:N]; a*=.55/np.abs(a).max(); w=wave.open('ses.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
subprocess.run('ffmpeg -v error -y -i ankara_tayfa_sessiz.mp4 -i ses.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ac 2 -movflags +faststart ankara_tayfa_mesaj_sesli.mp4',shell=True,check=True)
