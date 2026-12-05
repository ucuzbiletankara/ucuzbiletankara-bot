import subprocess
C='dl/clips/'
V="fps=30,setsar=1,format=yuv420p"
def vid(i,f,ss,d,x=0.5):
    # 4K yatay -> 9:16 kırp; dikey -> ölçekle
    w=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width','-of','csv=p=0',C+f]))
    sat = ',eq=saturation=1.7' if f.startswith('252') else ''
    vf = (f"crop=ih*9/16:ih:(iw-ih*9/16)*{x}:0," if w>2000 else "") + f"scale=1080:1920:flags=lanczos{sat},{V}"
    run(['-ss',str(ss),'-t',str(d),'-i',C+f,'-vf',vf],i)
def vband(i,f,ss,d):
    # 1080p yatay video: kırpmadan tam genişlik bant + bulanık arka plan (netlik korunur)
    fc=("[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18[bg];"
        "[0]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,"+V)
    run(['-ss',str(ss),'-t',str(d),'-i',C+f,'-filter_complex',fc],i)
def img(i,f,d,vert=False):
    n=int(d*30)
    if vert:
        vf=f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,zoompan=z='1+0.06*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps=30,{V}"
        run(['-loop','1','-i',C+f,'-vf',vf,'-frames:v',str(n)],i); return
    fc=(f"[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18[bg];"
        f"[0]scale=2160:-2:flags=lanczos,zoompan=z='1+0.07*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x720:fps=30[fg];"
        f"[bg][fg]overlay=0:(H-h)/2:shortest=1,{V}")
    run(['-loop','1','-i',C+f,'-filter_complex',fc,'-frames:v',str(n)],i)
def run(a,i):
    subprocess.run(['ffmpeg','-loglevel','error','-y',*a,'-an','-r','30','-c:v','libx264','-crf','12','-preset','medium',f'seg/{i:02d}.mp4'],check=True); print('seg',i)
S=[('vb','29395.mp4',2,2.6),('v','141635.mp4',3,3.0,0.5),('vb','29404.mp4',4,2.5),('i','4573150.jpg',2.2),('i','2386965.jpg',2.2),('i','3702141.jpg',2.2),('vb','29396.mp4',5,2.2),('iv','4668125.jpg',2.2),('i','4580364.jpg',2.2),('iv','6320627.jpg',2.0),('i','6370769.jpg',2.0),('i','4823529.jpg',2.0),('i','1761613.jpg',2.0),('i','8410353.jpg',2.8)]
for i,s in enumerate(S):
    if s[0]=='v': vid(i,*s[1:])
    elif s[0]=='vb': vband(i,*s[1:])
    elif s[0]=='iv': img(i,s[1],s[2],True)
    else: img(i,s[1],s[2])
open('list.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(len(S))))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','edit.mp4'],check=True)
