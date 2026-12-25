# The town by day, night and in the rain, from field recordings (docs/credits_sound.md). Writes public/data/snd/{market,tin,night,dawn,bells}.mp3 and src/snd_map.js
# usage: python tools/bake_town.py [names]      sources: wav copies in build/src/sound/night
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);want=sys.argv[1:];sys.argv=[sys.argv[0],'none']
from sndlib import *
import scipy.io.wavfile as wf,scipy.signal as sg
import bake_sound as B,json
from bake_sound import limit,norm,fade
S='build/src/sound/night/'
def src(i,a=0,d=None):
    sr,x=wf.read(f'{S}{i}.wav',mmap=True);x=np.array(x[int(a*sr):None if d is None else int((a+d)*sr)],dtype=float)/32768;return x.mean(1)
def bands(x):
    out=[];h=SR//4
    for lo,hi in((120,500),(500,1800),(1800,6500)):
        y=flt(x,lo,hi);n=len(y)//h;out.append(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-9)
    return np.array(out)
def even(x,cap=5.):
    """holds back single events (a horn, a lorry): in 30 bands nothing gets much louder than that band usually is"""
    n=2048;f,t,X=sg.stft(x,SR,nperseg=n,noverlap=1536);A=np.abs(X);e=np.geomspace(80,14000,31);G=np.ones_like(A)
    for a,b in zip(e,e[1:]):
        q=(f>=a)&(f<b)
        if not q.any():continue
        v=20*np.log10(np.sqrt((A[q]**2).mean(0))+1e-9);v=np.convolve(np.pad(v,4,mode='edge'),np.ones(9)/9,'valid');G[q]=10**(-np.maximum(0,v-np.median(v)-cap)/20)
    G=sg.convolve2d(G,np.ones((5,5))/25,mode='same',boundary='symm');return sg.istft(X*G,SR,nperseg=n,noverlap=1536)[1][:len(x)]
def beat(x,lo,hi,a,b):
    """the length between a and b seconds after which a beat in this band falls on itself again"""
    e=np.abs(flt(x,lo,hi));e=flt(e,None,20)[::200];e=e-e.mean();c=sg.fftconvolve(e,e[::-1])[len(e)-1:];q=SR/200;return (int(a*q)+int(np.argmax(c[int(a*q):int(b*q)])))/q
def bed(name,x,sec,lufs,lo,hi=None,F=2.8,say=''):
    """the evenest window: in no band a single event that the ear would know again when it comes round"""
    x=flt(x,lo,hi);n=int(sec*SR);f=int(F*SR);E=bands(x);h=SR//4;k=(n+f)//h;c=[]
    for i in range(E.shape[1]-k):
        w=E[:,i:i+k];c.append(sum(20*np.log10(np.percentile(b,99)/np.median(b))+10*b.std()/b.mean() for b in w))
    i=int(np.argmin(c));y=close(x[i*h:i*h+n+f],n,f);y=limit(norm(y,lufs));print(f'{name}: from {i*h/SR:.1f} s{say}, loudest quarter second over the middle {20*np.log10(max((b.max()/np.median(b)) for b in E[:,i:i+k])):.1f} dB, seam {seam(y):.2f}');return y
def clean(x,noise,k=1.6,floor=.06):
    """takes the steady background away (spectral gate, learnt from a piece without the sound)"""
    n=1024;f,t,X=sg.stft(x,SR,nperseg=n,noverlap=768);N=np.abs(sg.stft(noise,SR,nperseg=n,noverlap=768)[2]);p=N.mean(1,keepdims=True)*k;g=np.clip(1-(p/(np.abs(X)+1e-9))**2,floor,1);g=sg.convolve2d(g,np.ones((3,3))/9,mode='same',boundary='symm');return sg.istft(X*g,SR,nperseg=n,noverlap=768)[1][:len(x)]
def piece(i,a,d,lo,hi=None,ns=None,lufs=-20,k=1.6,out=.03,fin=.004):
    x=src(i,a-.3,d+.6);nz=src(i,*ns) if ns else x[:int(.25*SR)];y=clean(flt(x,lo,hi),flt(nz,lo,hi),k)[int(.3*SR):int((.3+d)*SR)];y=fade(y,fin,out);p=np.abs(y).max();return limit(y*(10**(lufs/20))/max(rms(y),1e-6)*1.0,.9)
def far(x,m,seed=1):
    """heard from the end of the street: dull, softened by its own echoes, so that a call is a melody and not words"""
    r=np.random.default_rng(seed);n=int(.85*SR);t=np.arange(n)/SR;h=r.normal(size=n)*np.exp(-t/.2)*(1-np.exp(-t/.03));h=sg.lfilter(*sg.butter(2,1500,fs=SR),h);h/=np.sqrt((h**2).sum());h[0]+=.22/m
    y=sg.fftconvolve(np.r_[x,np.zeros(n)],h)[:len(x)+n];return fade(flt(y,280,1150),.01,.25)
def market():
    a=bed('market',even(src('59106')),25,-20,140,9000);b=bed('station',even(src('60187',100,125)),24,-20,90,9000,say=' (after 100)');P=[('market',a,True,1),('station',b,True,1)]
    c=[('62286',40.3,1.25),('62286',50.65,1.25),('62286',95.6,1.1),('60178',1.0,2.2),('60178',13.4,2.35),('60178',23.0,2.0)]
    for i,(f,s,d) in enumerate(c):P.append((f'call{i}',limit(norm(far(piece(f,s,d,220,6000),1.6,i),-21)),False,1))
    return P,40,32000
def tin():
    a=src('55111',268,75);b=src('32732',4,44);n=int(26*SR);x=bed('tin (shed)',a,26,-23,170,11000);y=bed('tin (roof)',b,26,-25,220,11000);return[('tin',limit(norm(x+y,-20)),True,1)],40,32000
def night():
    P=[('night',bed('night',src('64030',75,185),28,-24,700),True,1)]
    for i,s in enumerate((5.38,16.24,152.6,162.42)):P.append((f'frog{i}',limit(norm(piece('55132',s,.34,900,6500,k=2.2),-22)),False,1))
    return P,32,24000
def dawn():
    x=src('55110',14,46);L=beat(x,620,820,27.5,30);print(f'dawn: loop {L:.2f} s, whole beats of the bird');P=[('dawn',bed('dawn',x,L,-23,420),True,1)]
    for i,(s,d) in enumerate(((423.68,.42),(424.38,.46),(430.62,.42),(431.55,.45),(556.45,.42),(545.8,.42))):P.append((f'caw{i}',limit(norm(piece('55110',s,d,650,7500,k=2),-20)),False,1))
    for i,(s,d) in enumerate(((60.4,2.0),(70.7,1.7),(75.1,2.1))):P.append((f'song{i}',limit(norm(piece('55110',s,d,2700,9500,k=2),-22)),False,1))
    return P,40,32000
def bells():
    x=flt(src('51432',84,56),330,9000);e=np.sqrt(sg.fftconvolve(flt(x,2500)**2,np.hanning(500),'same').clip(0));e-=e.mean();c=sg.fftconvolve(e,e[::-1])[len(e)-1:];a,b=int(24*SR),int(27*SR);L=a+int(np.argmax(c[a:b]));p=int(.2*SR)+int(np.argmax(c[int(.2*SR):int(.6*SR)]));f=int(1.2*SR)
    # the loop is a whole number of strikes; start where it matches best
    best=min(range(0,len(x)-L-f,SR//20),key=lambda i:np.abs(e[i:i+f]-e[i+L:i+L+f]).mean());y=close(x[best:best+L+f],L,f);y=limit(norm(y,-22));print(f'bells: strike every {p/SR:.3f} s, loop {L/SR:.3f} s = {L/p:.2f} strikes, likeness {c[L]/c[0]*len(e)/(len(e)-L):.2f}, seam {seam(y):.2f}');return[('bells',y,True,1)],32,32000
def voice():
    """conductors and sellers (made on this PC with Indic Parler-TTS, Apache-2.0; tools/voice_pick.json), then cows and a goat (recorded)"""
    R='build/src/prototype/assets/';J=json.load(open(H+'/voice_pick.json',encoding='utf8'));L=json.load(open(R+'voice/manifest.json',encoding='utf8'))['lines'];by={};P=[];T={}
    for k,v in L.items():by.setdefault(k.split('|')[0],[]).append(v)
    for c,l in J.items():
        for q in l:
            x=flt(rd(R+'voice/'+by[c][q[0]][q[1]][0]),120);e=np.sqrt(sg.fftconvolve(x*x,np.ones(882)/882,'same').clip(0));on=e>e.max()*.03
            if len(q)>3:   # only the first shouts: up to the end of the last wanted pause
                stop={59:1.7,60:1.0,29:1.83}[q[0]];x=x[:int(stop*SR)];on=on[:len(x)]
            i=np.flatnonzero(on);y=fade(x[max(0,i[0]-900):min(len(x),i[-1]+2600)],.008,.05);n=f'{c[-5:]}{len([1 for p in P if p[0].startswith(c[-5:])])}';P.append((n,limit(norm(y,-19)),False,1));T.setdefault(c,[]).append([n,q[1],q[2]])
    for n,f in(('cow0','cow_moo_1'),('cow1','cow_moo_2'),('cow2','cow_moo_3'),('goat','goat_1')):P.append((n,limit(norm(fade(rd(R+f'audio/real/sfx/{f}.ogg'),.005,.08),-20)),False,1))
    open(H+'/../src/voice_text.js','w',encoding='utf8',newline='\n').write('// Written by tools/bake_town.py: the voices in voice.mp3, who says it (m or f), and the words in Roman letters.\nexport default '+json.dumps(T,separators=(',',':'))+';\n');return P,32,24000
if __name__=='__main__':
    for k in want or['market','tin','night','dawn','bells','voice']:
        P,r,sr=globals()[k]();B.pack(k,P,r,sr)
    m={f[:-5]:json.load(open(f'{B.W}/{f}')) for f in sorted(os.listdir(B.W)) if f.endswith('.json') and os.path.exists(f'{B.OUT}/{f[:-5]}.mp3')}
    open(os.path.join(H,'..','src','snd_map.js'),'w',newline='\n').write('// Written by tools/bake_sound.py and bake_town.py: where each sound is in its file [start s, length s, 1 = loop or 0].\nexport default '+json.dumps(m,separators=(',',':'))+';\n')
