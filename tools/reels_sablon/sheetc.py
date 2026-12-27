import json,sys,os
from PIL import Image,ImageDraw
d,out,minh=sys.argv[1],sys.argv[2],int(sys.argv[3])
L=json.load(open(f'{d}/serbest.json')); ok=[x for x in L if (x['h'] or 0)>=minh and not any(y in (x.get('tarih') or '')[:4] for y in ('18','190','191','192','193','194','195','196','197'))]
import re
ok=[x for x in ok if not re.match(r'1[89]',(x.get('tarih') or ''))]
json.dump(ok,open(out+'_ok.json','w'),ensure_ascii=False)
per=64
for p in range(0,len(ok),per):
    S=Image.new('RGB',(8*236,8*196)); D=ImageDraw.Draw(S)
    for i,x in enumerate(ok[p:p+per]):
        f=f"{d}/sheets/s{x['no']}.jpg"; X,Y=(i%8)*236,(i//8)*196
        try: im=Image.open(f).convert('RGB'); im.thumbnail((232,174)); S.paste(im,(X+2,Y+2))
        except Exception as e: pass
        D.text((X+2,Y+178),f"{p+i} {x['w']}x{x['h']} {x['lisans'][:9]} {(x.get('tarih') or '')[:4]} {x['yazar'][:10]}{' VID' if x.get('dur') else ''}",fill='yellow')
    S.save(f'{out}_{p//per}.jpg',quality=85)
print(len(L),len(ok)); 
from collections import Counter
print(Counter(x['lisans'] for x in ok), sum(1 for x in ok if x.get('dur')))
