"""Sizes and places of the reworked cars, and their one shared grey sheet (shade | kind of surface). Our own lamps and grille net are drawn here.
usage: python -I tools/variety/carspec.py     (needs Pillow and numpy, not bpy) -> build/cars.png"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from glbread import Glb
A=np.asarray
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')).replace('\\','/')
SRC='build/src/dl_cars/pack/generic_passenger_car_pack.glb';OLD='build/src/dl_cars/hatch/1980s_hatchback.glb'
SW,SH=2048,2560
# name: node, body picture, wheel picture, cell, length, width without mirrors, height, wheel cell
CARS=dict(Compact=('Compact Body',4,2,0,3.50,1.50,1.50,0),Hatch=('Hatchback Body',11,13,1,3.86,1.68,1.49,1),Sedan=('Sedan Body',27,29,2,4.24,1.67,1.46,5),Wagon=('Wagon Body',37,29,3,4.20,1.65,1.52,5),VanHire=('minivan body',17,15,4,4.55,1.72,1.93,2),Mpv=('minivan body',17,15,4,4.60,1.77,1.74,2),PickupD=('Pickup Body',25,23,5,5.10,1.79,1.80,4),Suv=('SUV Body',35,23,6,4.50,1.79,1.82,4),Jeep=('Offroad Body',21,19,7,3.92,1.72,1.80,3))
ORM={0:5,1:12,2:28,3:38,4:18,5:26,6:36,7:22};WORM={0:3,1:14,2:16,3:20,4:24,5:30}
cell=lambda i:(i%2*1024,i//2*512,1024,512)
wcell=lambda i:(i*256,2048,256,256)
OPT_=(1536,2048,512,512)
# the lamps of the picture we do not use, as places for our own: x0,y0,x1,y1 of 1024, kind, colour
LAMPS=[(364,20,564,220,'ring','red'),(583,20,783,220,'ring','amber'),(806,20,1006,220,'ring','clear'),(10,174,393,446,'beam','clear'),(10,457,393,602,'beam','clear'),(10,613,393,666,'flute','clear'),(10,677,393,797,'beam','clear'),(10,811,393,1006,'beam','clear'),(411,414,631,634,'proj','clear'),(411,648,631,868,'round','clear'),(652,259,1010,446,'prism','clear'),(652,471,1010,655,'prism','amber'),(652,680,1010,861,'prism','red'),(414,875,606,1006,'prism','clear'),(613,875,808,1006,'prism','amber'),(815,875,1010,1006,'prism','red')]
TINT=dict(red=(.62,.02,.02),amber=(.85,.27,.015),clear=(.86,.88,.90))
def lamp_sheet():
    y,x=np.mgrid[0:1024,0:1024].astype(float);out=np.full((1024,1024),.08)
    for a,b,c,d,k,_ in LAMPS:
        u=(x-a)/(c-a)*2-1;v=(y-b)/(d-b)*2-1;w=c-a;h=d-b;r=np.hypot(u,v);px,py=x-a,y-b;edge=np.minimum(np.minimum(px,w-px),np.minimum(py,h-py));ins=edge>0
        if k in('ring','round','proj'):ins=r<1;edge=(1-r)*w/2
        if k=='ring':
            f=.62+.16*np.cos(r*34)+.14*np.cos(np.arctan2(v,u)*20)*(r>.3);f=np.where(r<.24,.95,f)
        elif k=='round':f=.55+.30*np.cos(np.arctan2(v,u)*2)*r+.13*np.cos(px*.42);f=np.where(r<.16,1,f);f=np.where((r>.16)&(r<.24),.35,f)
        elif k=='proj':f=.20+.25*np.clip(1-abs(r-.72)*8,0,1);f=np.where(r<.58,.32+.5*np.clip(1-np.hypot(u+.18,v+.22)*2.2,0,1),f)
        elif k=='flute':f=.60+.22*np.cos(px*.30)
        elif k=='prism':f=.58+.17*np.cos(px*.36)+.17*np.cos(py*.36);f=f*np.where(abs(((py/h*3)%1)-.5)>.46,.6,1)
        else:
            f=.50+.12*np.cos(px*.22)
            for cu,s in((-.45,.42),(.48,.34)):
                q=np.hypot((u-cu)*w/h,v);f=np.where(q<s*2,.42+.42*np.clip(1-abs(q-s*1.7)*5,0,1)+.1*np.cos(np.arctan2(v,(u-cu))*14),f);f=np.where(q<s*.55,.95,f)
        f=np.where(edge<7,.32,f);out=np.where(ins,f,out)
    return np.clip(out,0,1)
def sheet():
    from PIL import Image
    g=Glb(SRC);R=np.zeros((SH,SW),np.uint8);G=np.full((SH,SW),128,np.uint8)
    def put(bi,oi,c,paint=True):
        x,y,w,h=c;b=A(g.image(bi).resize((w,h),Image.LANCZOS),float)/255;o=A(g.image(oi).resize((w,h),Image.BOX),float)/255;big=A(g.image(oi).resize((w,h),Image.BOX),float)/255;l=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4);mx=l.max(2);chrome=(o[...,2]>.55);pt=paint&(o[...,0]>.75)&(o[...,1]<.32)&~chrome;v=mx.copy()
        if pt.any():v[pt]=np.clip(mx[pt]/max(1e-4,np.percentile(mx[pt],88))*.92,0,1)
        R[y:y+h,x:x+w]=np.clip(np.sqrt(v),0,1)*255;G[y:y+h,x:x+w]=np.where(chrome,0,np.where(pt,255,128))
    for n,(nd,b,w,c,*_,wc) in CARS.items():put(b,ORM[c],cell(c));put(w,WORM[wc],wcell(wc),False)
    x,y,w,h=OPT_;R[y:y+h,x:x+w]=A(Image.fromarray((lamp_sheet()*255).astype(np.uint8)).resize((w,h),Image.LANCZOS));G[y:y+h,x:x+w]=128
    # our own grille net: round holes in rows, moved by half
    yy,xx=np.mgrid[0:256,0:256].astype(float);row=np.floor(yy/16);u=((xx+row%2*8)%16)-8;v=yy%16-8;r=np.hypot(u,v);R[2304:2560,0:256]=np.clip(np.where(r<5.6,.06,.34+.16*np.clip((r-5.6)/3,0,1)),0,1)*255
    # two halves one under the other: shade, kind (paint, dull, metal)
    im=np.concatenate([R,G]);os.makedirs(ROOT+'/build',exist_ok=True);Image.fromarray(im).save(ROOT+'/build/cars.png')
    print('sheet',im.shape)
if __name__=='__main__':sheet()
