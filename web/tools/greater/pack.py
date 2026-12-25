"""adds build/greater.png below goods.webp (street life) and a row of stickers below plates.webp; called by tools/bake_greater.mjs"""
import json
import numpy as np
from PIL import Image,ImageFilter
C=json.load(open('build/greater_cells.json'));S=Image.open('build/greater.png').convert('RGBA');A=S.crop((0,0,2048,512));O='build/src/greater_nepal_pc/'
S.save(O+'greater_nepal_sheet.png');json.dump({'W':2048,'H':576,'cells':C,'stickers':[[1024+i*128,512,128,64] for i in range(4)]},open(O+'greater_nepal_cells.json','w'),indent=1)
P='public/data/l/';J=json.load(open(P+'cells.json'));H=J.get('H0',J['H']);g=Image.open(P+'goods.webp').convert('RGBA').crop((0,0,2048,H))
a=np.asarray(A).copy();m=a[...,3]<8;b=np.asarray(A.convert('RGBa').filter(ImageFilter.GaussianBlur(9))).astype(float) if False else None
B=np.dstack([np.asarray(Image.fromarray((a[...,i].astype(float)*a[...,3]/255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype(float) for i in range(3)]);w=np.asarray(Image.fromarray(a[...,3]).filter(ImageFilter.GaussianBlur(9))).astype(float)
a[...,:3][m]=np.clip(B*255/np.maximum(w,1)[...,None],0,255)[m]   # colour under the holes, so that edges do not go dark
o=Image.new('RGBA',(2048,H+512));o.paste(g,(0,0));o.paste(Image.fromarray(a),(0,H));J['H0']=H;J['H']=H+512
J['cells']={k:v for k,v in J['cells'].items() if not k.startswith('gn_')};J['cells'].update({k:[v[0],v[1]+H,v[2],v[3]] for k,v in C.items()})
o.save(P+'goods.webp',quality=78,alpha_quality=70,method=6,exact=True);json.dump(J,open(P+'cells.json','w'),separators=(',',':'))
f='public/data/k/plates.webp';i=Image.open(f).convert('RGB').crop((0,0,512,1024));n=Image.new('RGB',(512,1088));n.paste(i,(0,0));n.paste(S.crop((1024,512,1536,576)).convert('RGB'),(0,1024));n.save(f,quality=84,method=6)
