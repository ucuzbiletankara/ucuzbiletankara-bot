import glob,os,sys
from PIL import Image,ImageOps
Image.MAX_IMAGE_PIXELS=None; I=[]
for f in sorted(sum([glob.glob(a) for a in sys.argv[2:]],[])):
    n=os.path.basename(f).split('.')[0]
    try: im=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    except Exception as e: print('HATA',n); continue
    o=im.size
    if im.height>2900 and im.width>im.height: im=im.resize((round(im.width*2900/im.height),2900),Image.LANCZOS)
    im.save(f"/home/claude/{'kln' if n[0]=='k' else 'sato'}/src/{n}.jpg",quality=95); print(n,o,im.size); t=im.copy(); t.thumbnail((480,420)); I.append(t)
S=Image.new('RGB',(5*484,((len(I)+4)//5)*424))
for i,t in enumerate(I): S.paste(t,((i%5)*484,(i//5)*424))
S.save(sys.argv[1],quality=86); print(S.size)
