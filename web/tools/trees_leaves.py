# Cuts single leaves out of the CC0 leaf scans (ambientCG), tip up, colour spread under the edge. usage: python -I tools/trees_leaves.py <folder with the unpacked sets> <out>
import sys,os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
SETS={'LeafSet022':('m',0),'LeafSet023':('p',90),'LeafSet002':('h',0),'LeafSet003':('s',0),'LeafSet018':('b',0),'LeafSet014':('c',0),'LeafSet026':('w',90),'Foliage001':('g',0),'Foliage002':('d',0),'Foliage003':('f',0)}
for n,(k,rot) in SETS.items():
    q=f'{S}/{n}/{n}_1K-JPG_';c=np.asarray(Image.open(q+'Color.jpg').convert('RGB')).astype(np.float32);a=np.asarray(Image.open(q+'Opacity.jpg').convert('L')).astype(np.float32)/255
    lab,cnt=nd.label(nd.binary_closing(a>.4,iterations=2));sz=nd.sum(a>.4,lab,range(1,cnt+1));i=0
    for j,s in enumerate(nd.find_objects(lab)):
        if sz[j]<1500:continue
        m=(lab[s]==j+1);al=a[s]*m;col=c[s];ok=nd.binary_erosion(al>.8,iterations=2);
        if ok.sum()<200:ok=al>.6
        idx=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);col=col[tuple(idx)]
        im=Image.fromarray(np.dstack([col,al*255]).astype(np.uint8),'RGBA')
        if rot:im=im.rotate(rot,expand=True)
        im.save(f'{O}/{k}{i}.png');print(k+str(i),im.size,'mean',col.mean((0,1)).astype(int));i+=1
for n,k in(('Bark007','bark0'),('Bark012','bark1')):Image.open(f'{S}/{n}/{n}_1K-JPG_Color.jpg').convert('RGB').resize((512,512)).save(f'{O}/{k}.png')
