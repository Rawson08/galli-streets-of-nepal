# Levels and spectra of the engines that have no recording of their own to follow (tractor, e-rickshaw, electric car and micro) against the others.
# usage: python tools/new_engines.py     draws build/look/new_engines.png
import os,sys,subprocess;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from sndlib import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.signal import welch,spectrogram
W=H+'/../build/fit';J=[]
R={'thump':(560,1750),'truck':(600,2500),'elec':(0,3200),'erick':(0,2700),'ecar':(0,9400),'evan':(0,8200),'pulsar':(1400,9200)}
for k,(a,b) in R.items():
    for n,(q,l) in {'idle':(0,0),'half':(.4,.5),'pull':(.7,1)}.items():J.append((k,a+q*(b-a),l,4,f'{W}/ne_{k}_{n}.f32'))
subprocess.run(['node',H+'/engine_dump.mjs']+[','.join(map(str,j)) for j in J],check=True)
fig,ax=plt.subplots(len(R),1,figsize=(20,3*len(R)))
for q,j in enumerate(J):
    x=np.fromfile(j[4],np.float32).astype(float);f,p=welch(x,SR,nperseg=8192);o=[round(10*np.log10(p[(f>c/1.41)&(f<c*1.41)].sum()+1e-15)) for c in(63,125,250,500,1000,2000,4000,8000)]
    print(f'{j[0]:8}{j[4].split("_")[-1][:-4]:6} level {db(rms(x)):6.1f} dB  peak {np.abs(x).max():.2f}  octaves 63..8k',o)
    if q%3==2:
        y=np.r_[np.fromfile(J[q-2][4],np.float32),np.fromfile(J[q-1][4],np.float32),x];F,T,S=spectrogram(y,SR,nperseg=1024,noverlap=768);a=ax[q//3];k=F<5000;S=10*np.log10(S[k]+1e-13);v=np.percentile(S,99.8);a.pcolormesh(T,F[k],S,vmin=v-60,vmax=v,cmap='magma',rasterized=True);a.set_title(f'BROWSER {j[0]}: idle, half, pulling',loc='left')
plt.tight_layout();plt.savefig(H+'/../build/look/new_engines.png',dpi=45)
