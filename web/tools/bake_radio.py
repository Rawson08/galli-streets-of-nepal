# The two radio songs. Melodies, rhythm and arrangement are original (written for Galli). Drums and harmonium are CC0 recordings,
# the flute, plucked string and electric piano are modelled here.
from sndlib import *
import numpy as np
from scipy.signal import fftconvolve
rng=np.random.default_rng(5);mtof=lambda m:440*2**((m-69)/12)
def nz(x):return x/np.abs(x).max()
def add(y,at,x,g=1):  # songs are circular: what rings past the end is heard at the start
    i=int(round(at*SR))%len(y)
    while len(x):k=min(len(x),len(y)-i);y[i:i+k]+=g*x[:k];x=x[k:];i=0
def noise(n):return rng.standard_normal(n)
def flute(notes,beat,vib=1):
    """notes: (midi or None, beats, how). One breath per phrase: tones slide into each other, breath noise rides on the tone"""
    n=int(sum(q[1] for q in notes)*beat*SR);f=np.zeros(n);a=np.zeros(n);v=np.zeros(n);i=0;prev=None
    for k,(m,b,*how) in enumerate(notes):
        L=int(b*beat*SR);e=i+L;L=min(L,n-i)
        if L<=0:break
        s=np.arange(L)/SR
        if m is None:f[i:i+L]=f[i-1] if i else 440;prev=None;i+=L;continue
        how=how[0] if how else '';g=mtof(m)
        if how=='g':bend=2*np.exp(-s/.035)         # quick grace note from above
        elif prev is None:bend=-.9*np.exp(-s/.03)
        else:bend=(prev-m)*np.exp(-(s/.045)**2)*.9  # slide
        f[i:i+L]=g*2**(bend/12);d=L/SR;nx=notes[k+1][0] if k+1<len(notes) else None
        env=np.ones(L);
        if prev is None:env*=1-np.exp(-s/.045)
        else:env*=1-.35*np.exp(-s/.03)             # a touch of the tongue
        if nx is None:env*=np.minimum(1,(d-s)/.12)
        a[i:i+L]=env*(.82+.18*np.sin(np.pi*np.minimum(1,s/max(d,.01))));v[i:i+L]=np.clip((s-.28)/.35,0,1);prev=m;i+=L
    t=np.arange(n)/SR;wob=np.sin(2*np.pi*(5.1*t+.25*np.sin(.9*t)));f=f*(1+.0065*vib*v*wob+.0012*np.interp(t,np.arange(0,n/SR+1,.09),rng.standard_normal(int((n/SR+1)/.09)+2)[:len(np.arange(0,n/SR+1,.09))]));ph=2*np.pi*np.cumsum(f)/SR;a=a*(1+.10*vib*v*wob)
    y=sum(g*np.sin(h*ph+h)*a**(1+.35*h) for h,g in((1,1),(2,.36),(3,.2),(4,.07),(5,.045),(6,.02)))
    br=noise(n);bf=flt(br,900,5200);tone=np.sin(ph)*flt(br,None,260)*9;y=y+a**.7*(.055*bf+.05*tone);return flt(y,220,9000)
def pluck(f,d,bright=.5,seed=1,damp=.996):
    r=np.random.default_rng(seed);n=int(SR/f-.5);b=r.uniform(-1,1,n);b=flt(np.tile(b,3),None,1200+6000*bright)[n:2*n];b-=np.roll(b,n//5)*.7;N=int(d*SR);y=np.zeros(N+n+2);y[:n]=b;c=SR/f-.5-n
    s=n
    while s<N+n:
        e=min(s+n-1,N+n);i=np.arange(s,e);p=np.where(i-n-1>=0,y[np.maximum(i-n-1,0)],0);q=np.where(i-n-2>=0,y[np.maximum(i-n-2,0)],0);o=y[i-n];y[i]=damp*(.5*((1-c)*o+c*p)+.5*((1-c)*p+c*q));s=e
    return nz(y[:N])*np.minimum(1,(N-np.arange(N))/(.06*SR))
def kit():
    d=lambda a,l,src='479246':(lambda x:x*np.minimum(1,(len(x)-np.arange(len(x)))/(.05*SR))*np.minimum(1,np.arange(len(x))/60))(rd(src,a,l))
    return dict(dhin=nz(flt(d(1.425,.32),50)),dha=nz(flt(d(2.495,.3),50)),na=nz(flt(d(.555,.24),180)),ta=nz(flt(d(1.975,.2),250)),ka=nz(flt(d(1.8,.1),200)),ti=nz(flt(d(.015,.3,'418377'),250)))
def harm(m,d,cache={}):
    """a harmonium reed (real), moved to the pitch asked for"""
    if not cache:
        for f,a in((65.4,2),(69.3,13),(73.4,24),(77.8,34),(82.4,43)):cache[f]=rd('330410',a,6)
    f=mtof(m);b=min(cache,key=lambda q:abs(np.log2(f/q)-round(np.log2(f/q))));o=round(np.log2(f/b));x=cache[b];r=f/b;n=int(d*SR);p=np.arange(n)*r%(len(x)-SR);y=np.interp(p,np.arange(len(x)),x)
    # a second reading, half way along, hides the place where the recording starts again
    p2=(np.arange(n)*r+(len(x)-SR)/2)%(len(x)-SR);w=.5-.5*np.cos(2*np.pi*p/(len(x)-SR));y=y*w+np.interp(p2,np.arange(len(x)),x)*(1-w);s=np.arange(n)/SR
    return y*np.minimum(1,s/.12)*np.minimum(1,(d-s)/.18)
def room(y,sec,mixv,lo=300,hi=5000,seed=3):
    n=int(sec*3*SR);r=np.random.default_rng(seed);ir=r.standard_normal(n)*np.exp(-np.arange(n)/(sec*SR/2.2));ir[:int(.012*SR)]=0;ir=flt(ir,lo,hi);ir/=np.sqrt((ir**2).sum());z=np.fft.irfft(np.fft.rfft(y)*np.fft.rfft(ir,len(y)),len(y)) if n<=len(y) else y;return y+mixv*z
def master(y,r=-17,c=.82,air=1.1):
    y=flt(np.concatenate([y[-SR:],y,y[:SR]]),70,15000);y=y+air*flt(y,2200,o=1);e=np.sqrt(np.maximum(0,fftconvolve(y*y,np.hanning(4001)/np.hanning(4001).sum(),'same')));g=np.minimum(1,(1.3*rms(y)/(e+1e-9))**.45);y=y*g;y=y[SR:-SR]*10**(r/20)/rms(y);k=c*.6;a=np.abs(y);return np.sign(y)*np.where(a>k,k+(c-k)*np.tanh((a-k)/(c-k)),a)
def folk():
    """'Tinau ko bato' (The Tinau road): 6/8 in D, madal, plucked string, harmonium, bansuri; 32 bars"""
    q=.216;bar=6*q;N=32;y=np.zeros(int(N*bar*SR));dr=y.copy();st=y.copy();fl=y.copy();ha=y.copy();ba=y.copy();K=kit();D=62
    human=lambda:rng.uniform(-.006,.006)
    pat=[[('dhin',0,1),('ka',1,.35),('na',2,.7),('dha',3,.7),('na',4,.8),('ti',5,.4)],[('dhin',0,1),('ti',1.5,.3),('na',2,.7),('na',3,.55),('dha',4,.8),('na',5,.7)]]
    fill=[('na',0,.8),('na',.5,.5),('na',1,.8),('dhin',2,.9),('na',3,.8),('ti',3.5,.5),('na',4,.8),('dhin',5,1)]
    for b in range(N):
        P=fill if b%8==7 else pat[b%2]
        for n,p,g in P:add(dr,b*bar+p*q+human(),K[n],g*rng.uniform(.85,1.05)*(.75 if b<2 else 1))
    I,IV,V,vi=(0,4,7),(5,9,12),(7,11,14),(9,12,16)
    A=[I,vi,IV,I];A2=[I,vi,V,I];Bc=[I,IV,I,V];Br=[I,IV,V,I];ch=[I,I,IV,I]+A+A2+Bc+A2+Br+Bc+A2
    jh=lambda l:nz(sum(np.sin(2*np.pi*f*np.arange(int(l*SR))/SR) for f in(4120,5230,6890,8410,9950))*np.exp(-np.arange(int(l*SR))/(l*.22*SR)))   # jhyali, the small cymbals
    for b in range(2,N):
        for p,l,g in((0,.4,.10),(3,.14,.07),(4,.1,.04),(5,.1,.045)):add(dr,b*bar+p*q+human(),jh(l),g*rng.uniform(.8,1.1))
    for b,c in enumerate(ch):
        r=D-12+c[0]
        while r>50:r-=12
        for p,g in((0,1),(3,.7)):add(ba,b*bar+p*q,pluck(mtof(r+(7 if p==3 and b%2 else 0)),.75,.15,seed=3,damp=.993),g)
        for k,p in enumerate((0,1,2,3,4,5)):
            t=[c[0],c[1],c[2],c[0]+12,c[2],c[1]][k];s=pluck(mtof(D+t),1.1,.55,seed=10+k%3);add(st,b*bar+p*q+human(),s,(.75 if p in(0,3) else .5)*(1 if b<4 or 20<=b<24 else .72))
        if b>=4:
            for t in c:add(ha,b*bar,harm(D+t-(12 if t>7 else 0),bar+.12),.5)
    F=74
    a1=[(7,2),(9,1),(7,2,'g'),(4,1),(2,2),(4,1),(7,3),(9,2),(12,1),(9,2,'g'),(7,1),(4,2),(2,1),(4,3)]
    a2=[(7,2),(9,1),(7,2,'g'),(4,1),(2,2),(4,1),(7,3),(9,1),(7,1),(4,1),(2,2,'g'),(-3,1),(0,5),(None,1)]
    bb=[(12,3),(14,2,'g'),(12,1),(9,2),(7,1),(9,3),(7,2),(9,1),(7,1),(4,1),(2,1),(2,4),(None,2)]
    for s,b in((a1,4),(a2,8),(bb,12),(a2,16),(bb,24),(a2,28)):add(fl,b*bar,flute([(None if n[0] is None else F+n[0],n[1],*(n[2:])) for n in s],q),1)
    # the string plays its own tune in the break
    for m,p in((12,0),(9,2),(7,3),(9,5),(12,6),(14,8),(12,9),(9,11),(7,12),(4,14),(2,15),(4,17),(7,18),(4,20),(2,21),(0,22)):
        for z,g in((0,1),(.02,.4)):add(st,(20*bar)+p*q+z,pluck(mtof(F-12+m),1.2,.8,seed=21),g*1.1)
    y=room(.95*dr,.35,.18)+room(.44*st,.8,.3)+room(.21*fl,1.4,.42)+.42*flt(nz(ha),180,2600)*.38+.42*flt(ba,None,900);return master(y)
def lofi():
    """'Jhari' (Rain on the roof): slow 4/4, electric piano, bansuri far away, dusty drums; 12 bars"""
    q=60/76;bar=4*q;N=12;L=int(N*bar*SR);z=lambda:np.zeros(L);dr,ep,fl,ba,pad=z(),z(),z(),z(),z();K=kit();t=np.arange(int(.35*SR))/SR
    kick=np.sin(2*np.pi*(48*t+9*(1-np.exp(-t/.03))))*np.exp(-t/.13);kick[:60]*=np.linspace(0,1,60);sn=flt(noise(len(t)),700,5200);sn=nz(sn)*np.exp(-t/.06)*.5+.6*np.pad(K['ti'],(0,len(t)))[:len(t)];hat=flt(noise(3500),6500)*np.exp(-np.arange(3500)/700);hat=nz(hat)
    sw=.17*q/2*2
    for b in range(N):
        o=b*bar
        for p,g in((0,1),(1.5,.55),(2.5,.8)) if b%4!=3 else((0,1),(2.5,.8),(3.5,.5)):add(dr,o+p*q+(sw if p%1 else 0),kick,g)
        for p in(1,3):add(dr,o+p*q+.012,sn,.55)
        for h in range(8):add(dr,o+h*q/2+(sw if h%2 else 0),hat,(.42 if h%2 else .26)*rng.uniform(.6,1.1))
        if b%2:add(dr,o+3.5*q+sw,K['na'],.22);add(dr,o+3.75*q,K['ka'],.16)
    def rhodes(m,d,g):
        s=np.arange(int(d*SR))/SR;f=mtof(m);w=np.exp(-s/1.4);y=np.sin(2*np.pi*f*s+(1.1*np.exp(-s/.5)+.15)*np.sin(2*np.pi*f*s))+.18*np.sin(2*np.pi*f*14*s)*np.exp(-s/.05);return g*y*w*(1-np.exp(-s/.004))*np.minimum(1,(d-s)/.1)*(1+.12*np.sin(2*np.pi*4.3*s))
    ch=[(41,(57,60,64,67)),(40,(55,59,62,67)),(38,(53,57,60,64)),(43,(53,57,59,64))]*2+[(45,(55,60,64,67)),(38,(53,57,60,64)),(41,(57,60,64,67)),(43,(53,57,62,65))]
    for b,(r,c) in enumerate(ch):
        o=b*bar
        for p,l,g in((0,1.9,1),(2.5,1.4,.6)):
            if not p:
                for m in c[:3]:add(pad,o,harm(m,bar+.2),1)
            for k,m in enumerate(c):add(ep,o+p*q+(sw if p%1 else 0)+k*.012,rhodes(m,l*q,g))
        for p,l,g,x in((0,1.4,1,0),(1.5,.45,.6,0),(2.5,1.2,.9,7 if b%2 else 12)):
            s=np.arange(int(l*q*SR))/SR;add(ba,o+p*q,(np.sin(2*np.pi*mtof(r+x*(x!=12))*s)+.35*np.sin(4*np.pi*mtof(r+x*(x!=12))*s))*(1-np.exp(-s/.01))*np.exp(-s/.8)*np.minimum(1,(l*q-s)/.05),g)
    p1=[(76,1.5),(79,.5,'g'),(81,2),(79,1),(76,1),(74,2),(None,8)];p2=[(72,1),(74,.5),(76,1.5,'g'),(74,1),(72,1),(69,3),(None,8)];p3=[(84,1.5),(81,.5),(79,1,'g'),(76,1),(74,1),(76,.5),(79,.5),(76,2),(74,1),(72,3),(None,4)]
    for s,b in((p1,0),(p2,4),(p3,8)):add(fl,b*bar,flute(s,q,.8),1)
    cr=noise(L)*.0;i=rng.integers(0,L,70);cr[i]=rng.uniform(-1,1,70)*.5;cr=flt(cr,800,6000)
    y=.85*room(dr,.25,.12)+.13*room(flt(ep,120,3800),.9,.3)+.15*room(flt(fl,None,5200),2,.8)+.36*ba+.3*cr+.1*flt(nz(pad),250,1800);return master(y,-18)
def go(pack):
    for n,f in(('radio1',folk),('radio2',lofi)):
        x=f();print(n,'peak %.2f'%np.abs(x).max(),'rms %.1f'%db(rms(x)),'seam %.1f'%seam(x));pack(n,[(n,x,True,1)],56)
