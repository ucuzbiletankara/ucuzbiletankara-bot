"""Ortak kurulum: python3 proje.py KLASOR  (KLASOR/ayar.json okur) -> bilet, sahneler, yazılar, ses, dışa aktarım"""
import json,sys,subprocess,re,os
D=sys.argv[1]; adim=sys.argv[2] if len(sys.argv)>2 else 'hepsi'; A=json.load(open(f'{D}/ayar.json')); H='/home/claude/hal'; ad=A['ad']; os.chdir(D)
r=lambda *a,**k:subprocess.run(a,check=True,**k)
for f in ('bilet.py','ses.py','sheet.py'): r('cp',f'{H}/{f}','.')
r('sh','-c',f'cp {H}/ses/*.mp3 ses/')
s=open(f'{H}/bilet_anim.py').read()
s=s.replace('src/kartpostal.jpg','src/'+A['zemin']); s=re.sub(r'^C0,C1=.*',f"C0,C1={A['c'][0]},{A['c'][1]}",s,flags=re.M)
if A.get('konfeti'):
    s=s.replace("    for i in range(N): p.stdin.write(cv2.cvtColor(kare(i),cv2.COLOR_BGR2RGB).tobytes())","    from build import Konfeti\n    kf=Konfeti()\n    for i in range(N):\n        f=kare(i)\n        if i>=CIK0: kf.draw(f,(i-CIK0)/FPS)\n        p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())"); assert 'kf.draw' in s
open('bilet_anim.py','w').write(s)
b=open(f'{H}/build.py').read(); open('build.py','w').write(b[:b.index("if __name__=='__main__':")])
s=open(f'{H}/run.py').read().replace(H,D).replace('hallstatt_reels',ad+'_reels'); open('run.py','w').write(s)
json.dump(A['bilet'],open('bilet.json','w'),ensure_ascii=False,indent=1)
if adim in('bilet','hepsi'): r('python3','bilet.py',stderr=subprocess.DEVNULL); r('python3','bilet_anim.py','on.jpg','0','32','60','215')
sys.path.insert(0,D); from build import vid,pan,sabit
def sahne(i,x):
    o=f'seg/{i:02d}.mp4'
    if x['tip']=='vid': vid(o,x['f'],x['ss'],3.15,x=x['x'],gr=x.get('gr'))
    else: pan(o,x['f'],3.15,x['c'][0],x['c'][1],konfeti=x.get('konfeti',False))
if adim=='hepsi': r('python3','bilet_anim.py','seg/00.mp4')
if adim=='hepsi' or adim.startswith('sahne'):
    sec=[int(a) for a in adim[6:].split(',')] if adim.startswith('sahne:') else range(1,8)
    for i in sec: sahne(i,A['sahneler'][i-1])
if adim!='bilet':
    open('list.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(8))); r('ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','edit.mp4')
    n=[int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'seg/{i:02d}.mp4']).decode().strip().strip(',')) for i in range(8)]
    T=[4.7333]; k=0
    for x in n: k+=x; T.append(round(k/30,4))
    P=[dict(kind='label',text=f'<span style="font-size:64px">{a}</span>',sub=c,t0=T[i],t1=T[i+1],**({'top':t[0]} if t else {})) for i,(a,c,*t) in enumerate(A['yazi'])]
    for i,x,top in A['orta']: P.append(dict(kind='center',t0=round(T[i]+.45,4),t1=T[i+1],text=f'<span style="font-size:62px">{x}</span>',top=top))
    json.dump(P,open('plan.json','w'),ensure_ascii=False,indent=1); print(n,sum(n)/30)
    r('python3','run.py',stderr=subprocess.DEVNULL); sure=sum(n)/30
    ts=[1.2,2.2]+[round(T[i]+1.9,2) for i in range(8)]; ts[2]=6.6
    r('python3','sheet.py',f'{ad}_reels.mp4','v.jpg',','.join(map(str,ts))); r('python3','ses.py',f'{sure:.4f}')
