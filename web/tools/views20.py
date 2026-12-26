# Labelled sheets for views20.mjs. sheet: views20.py out.jpg columns pic=caption ...    two rounds: views20.py old-folder new-folder [names] -> new-folder/compare_high.jpg, compare_low.jpg
import sys,glob,os
from PIL import Image,ImageDraw,ImageFont
def font(n):
    try:return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    except OSError:return ImageFont.load_default()
def sheet(out,cols,P,W=None):
    W=W or 2400//cols;F=font(max(15,W//36));T=[]
    for f,c in P:
        i=Image.open(f).convert('RGB');i=i.resize((W,round(i.height*W/i.width)),Image.LANCZOS);n=Image.new('RGB',(W,i.height+F.size+14),(24,26,30));n.paste(i,(0,0));d=ImageDraw.Draw(n);b=d.textbbox((0,0),'BROWSER',font=F);d.rectangle((0,0,b[2]+16,b[3]+12),fill=(190,20,45));d.text((8,5),'BROWSER',font=F,fill='white');d.text((10,i.height+5),c,font=F,fill=(245,240,225));T.append(n)
    H=max(t.height for t in T);o=Image.new('RGB',(W*cols,H*-(-len(T)//cols)))
    for k,t in enumerate(T):o.paste(t,(k%cols*W,k//cols*H))
    o.save(out,quality=88)
if __name__=='__main__':
    a=sys.argv[1:]
    if os.path.isdir(a[0]):
        for q in('high','low'):
            P=[]
            for f in sorted(glob.glob(f'{a[1]}/{q}_*.jpg')):
                g=f'{a[0]}/{os.path.basename(f)}';n=os.path.basename(f)[len(q)+1:-4]
                if os.path.exists(g) and(len(a)<3 or any(n.startswith(k) for k in a[2].split(','))):P+=[(g,f'{n} before'),(f,f'{n} after')]
            if P:sheet(f'{a[1]}/compare_{q}.jpg',2,P,1000)
    else:sheet(a[0],int(a[1]),[tuple(p.split('=',1)) for p in a[2:]])
