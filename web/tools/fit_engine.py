# Gives the made engines the colour of real ones: compares long-time spectra with the CC0 recordings in docs/credits_sound.md and writes src/engine_tone.js.
# usage: python -I tools/fit_engine.py   (needs node)
import sys,os,subprocess,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from sndlib import *
W=os.path.join(H,'..','build','fit');os.makedirs(W,exist_ok=True);T=os.path.join(H,'..','src','engine_tone.js')
# tone: engine to fit, and [recording, start, seconds, rpm there, load, weight]
J={'single':('pulsar',[('574322',18.5,1.9,3934,1,1),('574322',23.1,2.6,4179,.55,.7),('516621',32,15,2221,0,.4)]),
 'two':('rx100',[('148868',6.5,3.2,5400,1,1),('148868',18,5,3600,.3,.4)]),
 'scooter':('scooter',[('450702',21,3,2690,.7,1),('450702',4,3,2500,.7,.6)]),
 'auto':('auto',[('177754',19.5,11,3300,.8,1),('177754',38,3.6,4900,1,.7),('353664',86,9,1500,0,.5)]),
 'car':('four',[('865222',12.6,2.2,1887,.9,1),('865222',16.6,1.8,2906,1,1),('865222',.3,4.5,821,0,.4)]),
 'diesel':('jeep',[('443319',11.9,1.1,1700,1,1),('443319',3,8,809,0,.8)]),
 'bus':('bus',[('875299',6.1,1.6,1500,1,1),('875299',.5,3.8,640,0,.4),('66792',50,6,1700,1,.3)]),
 'truck':('truck',[('637914',5,6,1700,1,1),('438077',20.2,8,1986,.8,.7)])}
def ltas(x):
    n=8192;w=np.hanning(n);P=np.mean([np.abs(np.fft.rfft(x[i:i+n]*w))**2 for i in range(0,max(1,len(x)-n),n//4)],0) if len(x)>n else np.abs(np.fft.rfft(x*np.hanning(len(x)),n))**2
    return P
F=np.fft.rfftfreq(8192,1/SR);G=np.geomspace(50,16000,70)
def smooth(P,o=.42):
    r=2**(o/2);return np.array([10*np.log10(P[(F>=g/r)&(F<=g*r)].mean()+1e-15) if ((F>=g/r)&(F<=g*r)).any() else -150 for g in G])
def fir(db_,sr,n):
    """shortest filter with these levels (minimum phase)"""
    N=4096;f=np.fft.rfftfreq(N,1/sr);m=np.interp(np.log(np.maximum(f,20)),np.log(G),db_);l=m/20*np.log(10);c=np.fft.irfft(l,N);c[1:N//2]*=2;c[N//2+1:]=0;h=np.fft.irfft(np.exp(np.fft.rfft(c)),N)[:n];w=np.ones(n);k=n//3;w[-k:]=.5+.5*np.cos(np.linspace(0,np.pi,k));return h*w
def dump(jobs):
    subprocess.run(['node',os.path.join(H,'engine_dump.mjs')]+[','.join(map(str,j)) for j in jobs],check=True);return [np.fromfile(j[4],np.float32).astype(float) for j in jobs]
one={'full':[1],'lite':[1]};tone={k:dict(one) for k in J};trim={}
def write():
    r=lambda h:'['+','.join('%.4g'%v for v in h)+']'
    open(T,'w',newline='\n').write('// Written by tools/fit_engine.py: the colour of real engines (short filters, for the full and the cheap version) and the level of each.\nexport const TONE={'+','.join(f"{k}:{{full:{r(v['full'])},lite:{r(v['lite'])}}}" for k,v in tone.items())+'};\nexport const TRIM='+json.dumps(trim,separators=(',',':'))+';\n')
write();import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;fig,ax=plt.subplots(2,4,figsize=(22,9));ax=ax.ravel()
acc={k:0 for k in J}
for turn in range(3):   # short filters cannot follow everything at once: look at what is left and correct again
  for a,(k,(e,rs)) in zip(ax,J.items()):
    syn=dump([(e,r[3],r[4],3,f'{W}/{k}{i}.f32') for i,r in enumerate(rs)]);D=0;S=0;real=[]
    for x,(i,s,d,rpm,l,w) in zip(syn,rs):
        q=smooth(ltas(rd(i,s,d)));m=(G>150)&(G<6000);q-=q[m].mean();y=smooth(ltas(x));y-=y[m].mean();D=D+w*(q-y);S+=w;real.append((q,y))
    acc[k]=np.clip(acc[k]+(1,.8,.6)[turn]*D/S,-34,24);D=acc[k].copy();lo=G<90;D[lo]=np.minimum(D[lo],6);tone[k]={'full':fir(D,SR,128),'lite':fir(D,SR/2,48)}
    if not turn:a.semilogx(G,real[0][0],'k',label='real');a.semilogx(G,real[0][1],'r:',label='made, before');a.set_title(k);a.set_ylim(-40,30);a.J=(k,e,rs,real[0][0])
  write()
for a in ax:
    k,e,rs,q=a.J;x=dump([(e,rs[0][3],rs[0][4],3,f'{W}/{k}_after.f32')])[0];y=smooth(ltas(x));y-=y[(G>150)&(G<6000)].mean();a.semilogx(G,y,'b',label='made, fitted');a.legend();print(k,'mean difference from the recording, 80-9000 Hz: %.1f dB'%np.abs(y-q)[(G>80)&(G<9000)].mean())
plt.tight_layout();plt.savefig(f'{W}/fit.png',dpi=55)
# same level for all when pulling at three quarters of the revs
E=json.loads(subprocess.run(['node','--input-type=module','-e',f"import {{ENGINES}} from 'file:///{H.replace(chr(92),'/')}/../src/engine_core.js';console.log(JSON.stringify(ENGINES))"],capture_output=True,check=True,text=True).stdout)
Js=[(k,v['idle']+.7*(v['red']-v['idle']),1,3,f'{W}/lv_{k}.f32') for k,v in E.items()]
for j,x in zip(Js,dump(Js)):trim[j[0]]=round(float(10**((-17-db(rms(x)))/20)),5)
write();print(trim)
