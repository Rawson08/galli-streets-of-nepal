"""usage: python grid.py <folder> <out.jpg> name..."""
import sys
from PIL import Image
f,o,*n=sys.argv[1:];W=Image.new('RGB',(1920,540*((len(n)+1)//2)))
for i,k in enumerate(n):W.paste(Image.open(f'{f}/{k}.png').convert('RGB').resize((960,540)),(i%2*960,i//2*540))
W.save(o,quality=90)
