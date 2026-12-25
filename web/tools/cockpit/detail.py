# Close-up wear, repeating every 25 cm. red = scratches and chips, green = grain, blue = dust and stains. usage: python detail.py <out.png>
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter
N=512;r=np.random.default_rng(3)
def noise(b,seed):
    # smooth repeating noise with features about N/b wide
    f=np.fft.fft2(np.random.default_rng(seed).normal(size=(N,N)));k=np.hypot(*np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N));x=np.real(np.fft.ifft2(f*np.exp(-(k/b)**2)*(k>0)));return(x-x.mean())/x.std()
def n01(x,a=-1.6,b=1.6):return np.clip((x-a)/(b-a),0,1)
chips=n01(.55*noise(26,1)+.5*noise(70,2)+.35*noise(9,3),-1.4,1.7)
im=Image.new('L',(N*3,N*3),0);d=ImageDraw.Draw(im)
for i in range(330):
    x,y=r.uniform(0,N,2);a=r.normal(.4,.9);L=r.exponential(26)+5;v=int(r.uniform(50,190));q=r.normal(0,.12)
    for ox in(0,N,2*N):
        for oy in(0,N,2*N):d.line([(x+ox+np.cos(a+q*t)*L*t,y+oy+np.sin(a+q*t)*L*t) for t in np.linspace(0,1,6)],fill=v,width=1)
sc=np.asarray(im.crop((N,N,2*N,2*N)).filter(ImageFilter.GaussianBlur(.45)),float)/255
grain=n01(.75*noise(150,4)+.5*noise(60,5),-2,2);dirt=n01(.8*noise(5,6)+.5*noise(16,7)+.3*noise(60,8),-1.5,1.9)
Image.fromarray((np.stack([np.clip(chips*.72+sc*.9,0,1),grain,dirt],-1)*255).astype(np.uint8)).save(sys.argv[1])
