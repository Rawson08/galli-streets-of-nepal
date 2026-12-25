import sys;from PIL import Image
o,*f=sys.argv[1:];I=[Image.open(x).convert('RGB') for x in f];w=900;I=[i.resize((w,i.height*w//i.width)) for i in I];h=I[0].height;W=Image.new('RGB',(w*2,h*((len(I)+1)//2)))
for k,i in enumerate(I):W.paste(i,(k%2*w,k//2*h))
W.save(o,quality=88)
