# Is it water or static? Measures build/listen/water_*.wav and draws build/fit/water.png. The splash used before is rebuilt here for comparison.
import sys,os,glob;H=os.path.dirname(os.path.abspath(__file__));import numpy as np,scipy.io.wavfile as wf,scipy.signal as sg
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
SR=44100;B=os.path.join(H,'..','build')
def old(rs):
    n=int(SR*1.4);t=np.arange(n)/SR;w=rs.uniform(-1,1,n);l=sg.lfilter([.35],[1,-.65],w);m=sg.lfilter([.12],[1,-.88],l);d=(l-m)*np.minimum(1,t*160)*np.exp(-t*7)*1.5
    for _ in range(26):
        t0=.02+rs.random()*.55;f=380+rs.random()*1500;q=t[:int(.05*SR)];j=int(t0*SR);d[j:j+len(q)]+=.16*np.exp(-t0*3.2)*np.sin(6.283*f*(1+q*5)*q)*np.exp(-q*90)*np.minimum(1,q*900)
    return d
def tonal(x):
    """share of the energy (300 Hz to 7 kHz) in narrow peaks, over 12 ms windows: static is low, ringing bubbles high"""
    f,t,S=sg.stft(x,SR,nperseg=1024,noverlap=768);S=np.abs(S)**2;q=(f>300)&(f<7000);S=S[q];e=S.sum(0);k=e>np.percentile(e,60);S=S[:,k];i=np.argsort(S,0)[::-1][:12];return float(np.median(np.take_along_axis(S,i,0).sum(0)/S.sum(0)))
def flat(x):
    f,t,S=sg.stft(x,SR,nperseg=1024,noverlap=768);S=np.abs(S)**2+1e-14;q=(f>300)&(f<7000);S=S[q];e=S.sum(0);S=S[:,e>np.percentile(e,60)];return float(np.median(np.exp(np.log(S).mean(0))/S.mean(0)))
def alike(x,every=None):
    """how alike the splashes of one file are to each other: fine picture of each 0.35 s after a start, best pair"""
    e=np.convolve(np.abs(x),np.ones(400)/400,'same');p,_=sg.find_peaks(e,height=np.percentile(e,85),distance=int(.28*SR));V=[]
    for i in p:
        a=x[max(0,i-1500):i+14000]
        if len(a)<15000:continue
        S=np.log(np.abs(sg.stft(a[:15000],SR,nperseg=512,noverlap=256)[2])[3:90]+1e-4);S-=S.mean(1,keepdims=True);V.append(S.ravel()/np.linalg.norm(S))
    if len(V)<3:return None
    C=np.array(V)@np.array(V).T;np.fill_diagonal(C,-1);return float(C.max()),len(V)
rs=np.random.default_rng(3);o=old(rs);steps=np.zeros(SR*10)
for i in range(18):
    r=1.4*(.9+.2*rs.random());y=np.interp(np.arange(0,len(o),r),np.arange(len(o)),o);j=int((.3+i*.52)*SR);y=y[:len(steps)-j];steps[j:j+len(y)]+=y
print('%-22s tonal %.2f flat %.3f alike %s'%('OLD splash, walking',tonal(steps),flat(steps),alike(steps)));print('%-22s tonal %.2f flat %.3f'%('white noise',tonal(rs.normal(size=SR*5)),flat(rs.normal(size=SR*5))))
F=sorted(glob.glob(B+'/listen/water_*.wav'));fig,ax=plt.subplots(len(F)+1,1,figsize=(22,3*len(F)+3))
for a,(n,x) in zip(ax,[('old',steps)]+[(os.path.basename(f)[6:-4],wf.read(f)[1][:,0]/32768) for f in F]):
    if n!='old':
        b=sg.butter(3,280,'highpass',fs=SR,output='sos');print('%-22s tonal %.2f flat %.3f alike %s rms %.1f phone %.1f peak %.2f'%(n,tonal(x),flat(x),alike(x),10*np.log10((x**2).mean()),10*np.log10((sg.sosfilt(b,x)**2).mean()),np.abs(x).max()))
    y=x[:int(5*SR)];f,t,S=sg.spectrogram(y,SR,nperseg=512,noverlap=448);q=f<7000;a.pcolormesh(t,f[q],10*np.log10(S[q]+1e-11),vmin=-95,vmax=-45,cmap='magma',rasterized=True);a.set_ylabel(n)
plt.tight_layout();plt.savefig(B+'/fit/water.png',dpi=45)
