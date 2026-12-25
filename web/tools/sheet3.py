import sys,glob;from PIL import Image
o,n,*f=sys.argv[1:];n=int(n);f=[x for x in f if __import__('os').path.getsize(x)];I=[Image.open(x).convert('RGB') for x in f];w=1800//n;I=[i.resize((w,i.height*w//i.width)) for i in I];h=I[0].height;W=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for k,i in enumerate(I):W.paste(i,(k%n*w,k//n*h))
W.save(o,quality=85)
