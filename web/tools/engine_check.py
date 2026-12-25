# Measures build/listen/*.wav from engine_test.mjs: firing frequency against rpm, repetition, clicks, loudness per part; draws build/fit/check.png
import sys,os,json,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import numpy as np,scipy.io.wavfile as wf,scipy.signal as sg
from scipy.signal import fftconvolve
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B=os.path.join(H,'..','build');SR=44100
def rep(x,lo=.8,hi=30,win=2.):
    """does a stretch of 2 s come back later? Best match over all later moments, after taking away the steady tones (they match anywhere). A loop scores 1, a living engine far less.
    second value: how alike neighbouring firings are, 1 = like a machine gun"""
    n=len(x);f,t,S=sg.stft(x,SR,nperseg=512,noverlap=384);S=np.log(np.abs(S[2:130])+1e-5);S=S-S.mean(1,keepdims=True);S=S/(S.std()+1e-9);w=int(win*SR/128);best=0;at=0
    for s in np.linspace(0,max(0,S.shape[1]-2*w-2),5).astype(int):
        A=S[:,s:s+w];na=np.sqrt((A*A).sum())
        for l in range(int(lo*SR/128),min(int(hi*SR/128),S.shape[1]-s-w)):
            C=S[:,s+l:s+l+w];q=(A*C).sum()/(na*np.sqrt((C*C).sum())+1e-9)
            if q>best:best=q;at=l*128/SR
    return best,at
def edge(x):
    """clicks where one block of 128 samples meets the next: roughness there against elsewhere (1 = none)"""
    d=np.abs(np.diff(x,3));n=len(d)//128*128;m=d[:n].reshape(-1,128).mean(0);e=np.r_[m[-3:],m[:1]].max();return e/np.median(m)
def phone(x):
    b=sg.butter(3,280,'highpass',fs=SR,output='sos');return 10*np.log10((sg.sosfilt(b,x)**2).mean()+1e-12)
if __name__=='__main__':
    J=sorted(glob.glob(B+'/fit/*.json'));fig,ax=plt.subplots(len(J),1,figsize=(24,3*len(J)))
    for a,j in zip(ax,J):
        m=json.load(open(j));sr,x=wf.read(f"{B}/listen/engine_{m['type']}.wav");x=x/32768;L=np.array(m['log']);M=m['marks']+[['',L[-1,0]]];cut={k:x[int((t+.0)*SR):int(M[i+1][1]*SR)] for i,(k,t) in enumerate(m['marks'])}
        db=lambda k:'%6.1f'%(10*np.log10((cut[k]**2).mean()+1e-12))
        # firing line: strongest peak near the expected frequency, all through the drive
        ok=[]
        if m['cyl']:
            n=8192
            for t in np.arange(2,L[-1,0]-1,.25):
                i=int(t*60);r=L[i-5:i+6,1]
                if r.std()/r.mean()>.01:continue
                f=L[i,1]/60/m['rev']*m['cyl'];s=x[int(t*SR)-n//2:int(t*SR)+n//2]
                if len(s)<n:continue
                X=np.abs(np.fft.rfft(s*np.hanning(n),n*4));F=np.fft.rfftfreq(n*4,1/SR)
                # any of the first four multiples may be the loudest: test the comb
                c=np.arange(.85,1.15,.004);v=[sum(np.log(X[int(round(f*q*h*n*4/SR))]+1e-6) for h in(1,2,3,4,5,6)) for q in c];ok.append(c[int(np.argmax(v))])
        k=np.array(ok)
        r1=rep(cut['idle'][int(1.5*SR):]);p=cut['pull'];r2=rep(p[-7*SR:]);r3=rep(cut['limiter'][SR//2:]);
        print(f"{m['type']:13}{m['key']:8} fire {'%.3f+-%.3f'%(np.median(k),np.percentile(np.abs(k-np.median(k)),80)) if len(k) else '-':13} repeat idle {r1[0]:.2f}@{r1[1]:.1f}s top {r2[0]:.2f}@{r2[1]:.1f}s limiter {r3[0]:.2f}  dB idle{db('idle')} pull{db('pull')} letgo{db('letgo')} half{db('half')} hill{db('hill')} limiter{db('limiter')} phone idle {phone(cut['idle'][SR:]):.1f} pull {phone(cut['pull']):.1f} edge {edge(x):.2f}")
        f,t,S=sg.spectrogram(x,SR,nperseg=4096,noverlap=3072);q=f<2500;a.pcolormesh(t,f[q],10*np.log10(S[q]+1e-11),vmin=-90,vmax=-35,cmap='magma',rasterized=True);a.set_ylabel(m['type'])
        for n_,t_ in m['marks']:a.axvline(t_,color='w',lw=.6);a.text(t_,2250,n_,color='w')
    plt.tight_layout();plt.savefig(B+'/fit/check.png',dpi=45)
