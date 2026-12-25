# Makes public/data/snd/*.mp3 and src/snd_map.js from the recordings listed in docs/credits_sound.md.
# usage: python -I tools/bake_sound.py [eng fx amb radio]   (nothing = all; the map is always rewritten)
import sys,os,json,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from sndlib import *
import numpy as np
from scipy.signal import find_peaks,fftconvolve
W=os.path.join(H,'..','build','snd');OUT=os.path.join(H,'..','public','data','snd');AUD=os.environ.get('GALLI_AUDIO',os.path.join(H,'..','..','Data','audio')).rstrip('/')+'/'   # also needs ffmpeg and GALLI_SRC (its sound/<freesound id>/a.mp3)

os.makedirs(W,exist_ok=True);os.makedirs(OUT,exist_ok=True);rng=np.random.default_rng(7);what=sys.argv[1:] or['fx','amb','radio']   # 'eng' (engine loops) is no longer used: engine_core.js makes them live
def norm(x,r):return x*10**(r/20)/rms(x)
def limit(x,c=.9):  # soft knee so that peaks never pass c
    a=np.abs(x);k=c*.6;y=np.where(a>k,k+(c-k)*np.tanh((a-k)/(c-k)),a);return np.sign(x)*y
def fade(x,a=.004,b=.03):
    x=x.copy();n,m=int(a*SR),int(b*SR);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**2;return x
def warm(x,drive=1.6,lo=45):  # gives a small phone speaker overtones to play in place of the bass it cannot
    x=flt(x/rms(x)*.25,lo);y=np.tanh(x*drive*2)/drive;return flt(y+.35*flt(y,900),lo,13000)
# ---------------------------------------------------------------- engine loops
def engines():
    L={}
    def eng(name,src,ss,dur,lo,hi,a,b,sec,cyc,rpm_per_hz,f0=None,drive=1.6,up=0,**k):
        x=rd(src,ss,dur);x=x+up*flt(x,350);t,f=track(x,lo,hi,**k);m=(t>=a)&(t<=b);f0=f0 or float(np.median(f[m]));y,ff=steady(x,t,f,a,b,f0,sec,cyc);y=limit(norm(warm(np.tile(y,3),drive)[len(y):2*len(y)],-15));L[name]=(y,round(ff*rpm_per_hz))
        print(f'{name:9} pitch {f[m].min():.1f}-{f[m].max():.1f} Hz -> {ff:.1f} = {ff*rpm_per_hz:.0f} rpm, {len(y)/SR:.2f} s, seam {seam(y):.1f}')
    eng('moto0','516621',30,20,14,26,2,18,1.7,1,120)
    eng('moto1','574322',11,19,14,60,7.45,9.35,1.35,1,120)
    eng('moto2','574322',11,19,14,60,12.1,14.7,1.7,1,120)
    eng('auto0','353664',84,13,12,40,2,11.5,1.6,1,120)
    eng('auto1','177754',18,14,30,60,1.5,12.5,1.6,1,120)
    eng('auto2','177754',32,11,40,90,6.2,9.8,1.4,1,120)
    eng('car0','865222',0,5,20,34,.3,4.7,1.7,2,30)
    eng('car1','865222',10,9.5,38,150,2.6,4.8,1.15,2,30,jump=.03)
    eng('car2','865222',10,9.5,38,150,6.6,8.4,1.1,2,30,jump=.03)
    eng('dies0','443319',2,9,10,17,.5,8.5,1.8,2,60)
    eng('dies1','438077',19,10,30,50,1.2,9.2,1.7,2,50)
    eng('bus1','66792',49,9.5,25,50,1.2,7.6,1.7,2,52,up=2.6,drive=2.4)
    def loop(name,x,sec,r,fd=.35):
        n=round(sec*SR);F=int(n*fd);assert len(x)>=n+F,name;y=close(x[:n+F],n,F);L[name]=(limit(norm(y,r)),1);print(f'{name:9} {sec} s, seam {seam(y):.1f}')
    loop('elec',flt(rd('697379',3,4),120),2.2,-17)
    loop('skid',flt(rd('71740',3.9,1.75),500),1.2,-15)
    x=flt(rd('494328',2.7,4.2),1200);loop('wheel',x,1.6,-20)
    loop('chain',flt(rd('751077',7.2,5),500,9000),2,-22)
    x=flt(rd('406380',5.5,5),90);loop('flap',x,2.6,-17)
    pack('eng',[(k,v[0],True,v[1]) for k,v in L.items()],64)
# ---------------------------------------------------------------- one-shots
def pitch(x,r):return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
def cut(src,a,b,r=-16,lo=60,hi=None,fa=.003,fb=.06,sp=1,peak=.9):
    x=rd(src,a,b-a);x=flt(x,lo,hi);x=pitch(x,sp) if sp!=1 else x;return limit(norm(fade(x,fa,fb),r),peak)
def onsets(x,gap,thr):
    e=np.sqrt(np.convolve(x*x,np.ones(400)/400,'same'))[::100];p,_=find_peaks(e,height=thr*e.max(),distance=int(gap*SR/100));return p*100
def spectrum_of(src,a,b,n=40):
    """strengths of the overtones of a steady note"""
    x=rd(src,a,b-a);X=np.abs(np.fft.rfft(x*np.hanning(len(x)),1<<18));f=np.fft.rfftfreq(1<<18,1/SR);best=max(np.arange(150,700,.5),key=lambda g:sum(np.log(X[int(g*h/f[1])-3:int(g*h/f[1])+4].max()+1e-6)-np.log(X[int(g*(h-.5)/f[1])-3:int(g*(h-.5)/f[1])+4].max()+1e-6) for h in range(1,13))+ (0))
    A=np.array([X[int(best*h/f[1])-12:int(best*h/f[1])+13].max() if best*h<16000 else 0 for h in range(1,n+1)]);return best,A/A.max()
AIR=None
def reed(f,d,g=1):
    """one trumpet of a pressure horn: overtones measured from a real bus horn, the pitch settles as the air arrives"""
    global AIR
    if AIR is None:AIR=spectrum_of('371450',1.9,3.2);print('bus horn note %.0f Hz, overtones'%AIR[0],np.round(AIR[1][:12],2))
    n=int((d+.05)*SR);t=np.arange(n)/SR;y=np.zeros(n)
    for det,gg in((1,1),(1.0045,.7)):
        ff=f*det*(1-.07*np.exp(-t/.018))*(1+.0025*np.sin(2*np.pi*23*t+det*9));ph=2*np.pi*np.cumsum(ff)/SR
        for h in range(1,40):
            if f*h>14000:break
            fh=f*h;a=np.interp(fh,AIR[0]*np.arange(1,41),AIR[1]);y+=gg*a*np.sin(ph*h+h*h*.7)*(1-np.exp(-t/(.006+.004*h**.5)))
    e=np.minimum(1,(d+.05-t)/.045).clip(0);return y*e*g/8
def tune(notes,base,beat,top=False):
    n=sum(b for _,b in notes)*beat;y=np.zeros(int((n+.35)*SR));p=0
    for s,b in notes:
        if s is not None:
            z=reed(base*2**(s/12),b*beat*.9);
            if top:z=z+.6*reed(base*2**((s+top)/12),b*beat*.9)
            i=int(p*SR);y[i:i+len(z)]+=z
        p+=b*beat
    # a little street echo off the houses
    e=y.copy()
    for d,g in((.061,.22),(.097,.15),(.148,.09)):k=int(d*SR);e[k:]+=g*flt(y,300,3500)[:-k]
    return limit(norm(fade(e,.002,.05),-14))
def bellish(f,d,part=((1,1,1),(2.76,.45,.5),(5.4,.22,.3),(8.9,.1,.15)),g=1):
    t=np.arange(int(d*SR))/SR;return g*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(d*.3*k)) for r,a,k in part)*(1-np.exp(-t/.0015))
def pluck(f,d,bright=.5,g=1,seed=1):  # a plucked string (Karplus-Strong)
    r=np.random.default_rng(seed);n=int(SR/f);b=r.uniform(-1,1,n);b=flt(np.tile(b,3),None,1500+6000*bright)[n:2*n];N=int(d*SR);y=np.zeros(N+n);y[:n]=b
    fr=SR/f-n;rho=.996
    for s in range(n,N+n,n-1):
        e=min(s+n-1,N+n);i=np.arange(s,e);y[i]=rho*((1-fr*.5-.25)*y[i-n]+(fr*.5+.25)*y[i-n-1]) if s>n else rho*.5*(y[i-n]+y[np.maximum(i-n-1,0)])
    return g*y[:N]/np.abs(y).max()*np.minimum(1,(N-np.arange(N))/(.05*SR))
def mix(parts,sec):
    y=np.zeros(int(sec*SR))
    for at,x in parts:i=int(at*SR);k=min(len(x),len(y)-i);y[i:i+k]+=x[:k]
    return y
def fx():
    S={};h=lambda s:523.25*2**(s/12)
    S['bell']=cut('188032',.04,1.3,-15,900,peak=.8)
    S['beep']=cut('721413',.05,.33,-14,200,fb=.05)
    S['horn']=cut('164626',.8,1.3,-14,180,fb=.05) ;S['horn2']=cut('517673',.03,.62,-14,180,fb=.07)
    # pressure horns: short tunes of my own
    S['air1']=tune([(0,1),(4,1),(7,1),(4,1),(9,1),(7,2.6)],392,.105)
    S['air2']=tune([(7,1),(None,.25),(7,1),(None,.25),(2,1),(5,1),(0,1),(2,1),(-3,3)],440,.1,5)
    S['air3']=tune([(0,1.5),(-5,1.5),(0,1),(2,1),(5,2.8)],311,.12,7)
    S['air4']=tune([(0,1.6),(None,.4),(0,3.2)],294,.12,4)
    S['hiss']=cut('823069',4.08,5.1,-17,700,fb=.4)
    S['door']=cut('842580',.15,.6,-17,50,fb=.2)
    S['kick']=cut('574322',10.93,12.5,-15,60,fb=.35);S['start']=limit(norm(fade(warm(rd('362944',11.95,1.5),2),.01,.4),-16));S['diesel']=cut('443319',.15,1.7,-15,45,fb=.5);S['autost']=limit(norm(fade(warm(rd('339682',5.75,1.6),2),.01,.5),-16))
    S['hit1']=cut('332056',0,.3,-13,55,fb=.08);S['hit2']=cut('386798',0,.95,-14,55,fb=.3)
    S['thud']=limit(norm(fade(mix([(0,.9*rd('504626',.36,.75)),(.02,.5*rd('673424',1.07,.5))],.8),.002,.25),-13))
    S['chute']=cut('596522',.28,2.2,-15,60,fb=.6)
    for name,src,n,thr,gap,lo in(('sa','851919',5,.45,.45,90),('sd','637557',5,.4,.45,110)):
        x=flt(rd(src),lo);p=[i for i in onsets(x,gap,thr) if i>.1*SR and i<len(x)-.4*SR][:n+2]
        for k,i in enumerate(p[:n]):
            z=x[i-int(.05*SR):i+int(.24*SR)];S[name+str(k)]=limit(norm(fade(z,.01,.1),-20),.7)
        print(name,len(p),'steps')
    S['coin']=cut('336571',.02,.45,-18,1200,fb=.15)
    S['dog1']=cut('328730',.72,1.9,-17,150,fb=.15);S['dog2']=cut('328730',4.0,4.75,-17,150,fb=.2);S['crow']=cut('56234',.18,2.35,-18,500,7500,.05,.3);S['rooster']=cut('43382',.0,2.75,-18,300,fb=.1)
    S['temple']=cut('199901',11.25,15.6,-17,120,7000,.004,2.2);S['ghanti']=cut('131348',.02,1.7,-18,400,None,.002,.8)
    # interface and job sounds, in one scale so that they sit together: madal, plucked string, small bell
    na=flt(rd('418377',.045,.35),200);ge=flt(rd('479246',1.425,.32),50);na=na/np.abs(na).max();ge=ge/np.abs(ge).max()
    S['tap']=limit(norm(fade(mix([(0,na*.8)],.07),.001,.04),-22),.5)
    S['check']=limit(norm(mix([(0,bellish(h(7),.5)),(.07,bellish(h(12),.6))],.65),-18))
    S['pickup']=limit(norm(mix([(0,na*.5),(0,pluck(h(0),.4)),(.09,pluck(h(4),.4,seed=2)),(.18,pluck(h(7),.6,seed=3))],.8),-17))
    S['drop']=limit(norm(mix([(0,ge*.6),(0,pluck(h(7),.4)),(.1,pluck(h(4),.4,seed=2)),(.2,pluck(h(12),.7,seed=3)),(.2,bellish(h(12),.7,g=.35))],1),-17))
    S['money']=limit(norm(mix([(0,S['coin']*2),(.07,S['coin'][::-1][:0]),(.09,bellish(h(12),.4,g=.35)),(.16,bellish(h(16),.6,g=.35))],.8),-18))
    b=.13;S['win']=limit(norm(mix([(0,ge),(0,pluck(h(0),.4)),(b,pluck(h(2),.4,seed=2)),(b,na*.6),(2*b,pluck(h(4),.4,seed=3)),(3*b,pluck(h(7),.4,seed=4)),(3*b,na*.7),(4*b,ge),(4*b,pluck(h(9),.4,seed=5)),(5*b,na*.7),(5*b,na*.4),(6*b,ge),(6*b,pluck(h(12),1.1,seed=6)),(6*b,pluck(h(4),1.1,seed=7,g=.7)),(6*b,pluck(h(7),1.1,seed=8,g=.7)),(6*b,bellish(h(12),1,g=.4))],2),-16))
    S['fail']=limit(norm(mix([(0,pluck(h(4),.5,.3)),(.2,pluck(h(3),.5,.3,seed=2)),(.4,pluck(h(-3),1,.25,seed=3)),(.4,ge*.8)],1.3),-17))
    S['buzz']=limit(norm(fade(sum(np.sign(np.sin(2*np.pi*f*np.arange(int(.18*SR))/SR)) for f in(311,392)),.002,.03),-18))
    S={k:v for k,v in S.items()};pack('fx',[(k,v,False,1) for k,v in S.items()],64)
# ---------------------------------------------------------------- places
def ambience():
    B=[]
    def bed(name,src,sec,r,lo,hi=None):
        x=flt(rd(AUD+src),lo,hi);F=int(2.6*SR);n=int(sec*SR);h=SR//4;e=np.array([rms(x[i:i+h]) for i in range(0,len(x)-h,h)]);k=(n+F)//h
        # the calmest window: no loud single event that the ear would notice coming round again
        best=min(range(0,len(e)-k),key=lambda i:e[i:i+k].max()/np.median(e[i:i+k])+.5*e[i:i+k].std()/e[i:i+k].mean());y=close(x[best*h:best*h+n+F],n,F);y=limit(norm(y,r));B.append((name,y,True,1));print(f'{name} from {best*h/SR:.1f} s, seam {seam(y):.1f}, peak/median {db(e[best:best+k].max()/np.median(e[best:best+k])):.1f} dB')
    bed('chowk','amb_traffic.wav',26,-19,90);bed('bazaar','amb_bazaar.wav',24,-19,110);bed('lane','amb_village.wav',27,-22,150)
    pack('amb',B,48,32000)
# ---------------------------------------------------------------- one file, with a click at 0.1 s to line the decoded sound up on every browser
PAD=.12
def pack(file,items,kbps,rate=None):
    y=[np.zeros(int(.2*SR))];y[0][int(.1*SR)]=.95;M={};at=.2
    for name,x,loop,ref in items:
        if loop:p=int(PAD*SR);z=np.concatenate([x[-p:],x,x[:p]]);z=np.concatenate([fade(z,.005,.005),np.zeros(int(.03*SR))]);M[name]=[round(at+PAD/2,5),round(len(x)/SR,6),ref]
        else:z=np.concatenate([x,np.zeros(int(.06*SR))]);M[name]=[round(at,5),round(len(x)/SR,4),0]
        y.append(z);at+=len(z)/SR
    y.append(np.zeros(int(.1*SR)));y=np.concatenate(y);w=f'{W}/{file}.wav';wav(w,y);json.dump(M,open(f'{W}/{file}.json','w'))
    subprocess.run(['ffmpeg','-y','-v','error','-i',w]+(['-ar',str(rate)] if rate else [])+['-map_metadata','-1','-c:a','libmp3lame','-b:a',f'{kbps}k','-compression_level','0',f'{OUT}/{file}.mp3'],check=True);print(file,f'{len(y)/SR:.1f} s',os.path.getsize(f'{OUT}/{file}.mp3')>>10,'KB')
if __name__=='__main__':
    if 'eng' in what:engines()
    if 'fx' in what:fx()
    if 'amb' in what:ambience()
    if 'radio' in what:
        import bake_radio;bake_radio.go(pack)
    m={f[:-5]:json.load(open(f'{W}/{f}')) for f in sorted(os.listdir(W)) if f.endswith('.json')}
    open(os.path.join(H,'..','src','snd_map.js'),'w',newline='\n').write('// Written by tools/bake_sound.py: where each sound is in its file [start s, length s, engine speed in rpm (loops) or 0].\nexport default '+json.dumps(m,separators=(',',':'))+';\n')
    print('total KB',sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))>>10)
