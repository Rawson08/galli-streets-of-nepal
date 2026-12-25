# Helpers for bake_sound.py: decode, track the pitch of an engine, cut seamless loops.
import os,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,stft,fftconvolve
SR=44100;SRC=os.environ.get('GALLI_SRC','build/src').rstrip('/')+'/sound/'   # <freesound id>/a.mp3

def rd(p,ss=0,t=None,sr=SR):
    p=str(p);p=p if '/' in p else SRC+p+'/a.mp3'
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).astype(float)
def wav(p,x,sr=SR):
    x=np.asarray(x,np.float32);ch=1 if x.ndim==1 else x.shape[1]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac',str(ch),'-i','-','-c:a','pcm_s16le',p],input=x.tobytes(),check=True)
def flt(x,lo=None,hi=None,o=2):
    if lo:x=sosfiltfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi:x=sosfiltfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
rms=lambda x:float(np.sqrt(np.mean(np.square(x))+1e-20))
db=lambda v:20*np.log10(max(v,1e-9))
def track(x,fmin,fmax,K=14,win=.3,hop=.02,jump=.02):
    """pitch line of an engine: strongest comb of harmonics, joined up over time (Viterbi)"""
    d=4;y=flt(x,25,4000)[::d];sr=SR/d;n=int(win*sr);f,t,Z=stft(y,sr,nperseg=n,noverlap=n-int(hop*sr),nfft=32768 if n<32768 else n)
    L=np.log(np.abs(Z)+1e-7);w=max(3,int(60/f[1]));k=np.ones(w)/w;L=np.apply_along_axis(lambda c:c-np.convolve(c,k,'same'),0,L)
    g=np.exp(np.arange(np.log(fmin),np.log(fmax),.004));S=np.zeros((len(g),L.shape[1]))
    for h in range(1,K+1):
        i=np.minimum((g*h/f[1]).round().astype(int),len(f)-1);j=np.minimum((g*(h-.5)/f[1]).round().astype(int),len(f)-1);S+=(L[i]-L[j])/K**.5
    r=max(1,int(jump/.004));C=S[:,0].copy();B=np.zeros(S.shape,int);off=np.arange(-r,r+1)
    for q in range(1,S.shape[1]):
        P=np.stack([np.pad(C,(r,r),constant_values=-1e9)[r+o:r+o+len(C)]-abs(o)*.12 for o in off]);b=P.argmax(0);B[:,q]=np.clip(np.arange(len(C))+off[b],0,len(C)-1);C=P.max(0)+S[:,q]
    p=np.zeros(S.shape[1],int);p[-1]=C.argmax()
    for q in range(S.shape[1]-1,0,-1):p[q-1]=B[p[q],q]
    v=g[p];v=np.convolve(np.pad(v,4,mode='edge'),np.hanning(9)/np.hanning(9).sum(),'valid');return t,v
def steady(x,t,f,a,b,f0,sec,cyc=1,fade=.3):
    """cut x[a..b], stretch it so that the pitch is constant f0, level the loudness, and close it into a loop of whole cycles"""
    T=np.arange(int(a*SR),int(b*SR))/SR;ph=np.cumsum(np.interp(T,t,f))/SR
    N=max(cyc,round(sec*f0/cyc)*cyc);L=round(N*SR/f0);F=int(fade*L);tot=L+F
    P=np.arange(tot)*N/L
    if P[-1]>ph[-1]:raise SystemExit(f'too short: need {P[-1]:.0f} cycles, have {ph[-1]:.0f}')
    ph=ph-ph[0];tt=np.interp(P,ph,T);y=np.interp(tt*SR,np.arange(len(x)),x)
    e=np.sqrt(np.maximum(0,fftconvolve(np.pad(y*y,(SR//8,SR//8),mode='reflect'),np.hanning(SR//4)/np.hanning(SR//4).sum(),'same'))[SR//8:SR//8+len(y)]);y=y/(e+1e-6)
    return close(y,L,F),N*SR/L
def close(y,L,F):
    """join the end to the start: correlated parts keep their level, noise too"""
    a,b=y[:F].copy(),y[L:L+F];c=max(0,min(1,float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-12))))
    u=np.linspace(0,1,F);p=.5+.5*c;out=y[:L].copy();gi,go=u**p,(1-u)**p;out[:F]=a*gi+b*go;return out
def seam(y):
    """how big the step at the loop point is, compared with ordinary steps in the sound (above ~6 would click)"""
    z=np.concatenate([y[-400:],y[:400]]);d=np.abs(np.diff(z,2));return float(d[395:403].max()/np.percentile(np.abs(np.diff(y,2)),99.5))
