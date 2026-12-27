import sys,subprocess
from PIL import Image
v,o,ts=sys.argv[1],sys.argv[2],sys.argv[3].split(','); I=[]
for i,t in enumerate(ts):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i',v,'-frames:v','1','-vf','scale=360:-2',f'/tmp/q{i}.jpg']); I.append(Image.open(f'/tmp/q{i}.jpg'))
c=6; S=Image.new('RGB',(c*364,((len(I)+c-1)//c)*644))
for i,im in enumerate(I): S.paste(im,((i%c)*364,(i//c)*644))
S.save(o,quality=86)
