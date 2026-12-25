# Single clean pieces of horns, gear lever and starters for the driving part: build/src/dl_night/cut
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bake_town as T
from bake_town import *
O='build/src/dl_night/cut/';os.makedirs(O,exist_ok=True);U='build/src/dl_night/usc_sound_effects/SSE_Library_VEHICLES/';R=[]
def out(name,y,note,peak=.7):
    y=y-y.mean();y=y*peak/np.abs(y).max();wav(O+name+'.wav',y);b=y[len(y)//8:-len(y)//8];n=max(4096,len(b));P=np.abs(np.fft.rfft(b*np.hanning(len(b)),n*4))**2;f=np.fft.rfftfreq(n*4,1/SR);q=(f>120)&(f<6000);top=f[q][P[q].argmax()]
    ac=sg.fftconvolve(b,b[::-1])[len(b)-1:];lo,hi=SR//900,SR//110;p=lo+int(ac[lo:hi].argmax());R.append((name,len(y)/SR,SR/p,ac[p]/ac[0],top,20*np.log10(rms(y)+1e-9),note))
def edges(x,thr,mn,gap=.05):
    """where something is going on: starts and ends in seconds"""
    e=np.sqrt(sg.fftconvolve(x*x,np.ones(441)/441,'same').clip(0));on=e>thr;i=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]));o=[]
    for a,b in zip(i[::2],i[1::2]):
        if o and a-o[-1][1]<gap*SR:o[-1][1]=b
        else:o.append([a,b])
    return [(a/SR,b/SR) for a,b in o if (b-a)/SR>=mn]
# electric horn of a tuk-tuk, taken out of the engine noise by its ladder of tones
x=src('51430');z=flt(x,2300,9000);E=edges(z,3.2*np.median(np.sqrt(sg.fftconvolve(z*z,np.ones(441)/441,'same').clip(0))),.18);print('tuk-tuk horn blasts',[(round(a,2),round(b-a,2)) for a,b in E][:40])
g=[(a,b) for a,b in E if b-a>.3];g.sort(key=lambda q:-rms(z[int(q[0]*SR):int(q[1]*SR)]));
def quiet(a):   # the nearest 0.6 s before or after without any horn
    for d in np.arange(.1,9,.1):
        for s0 in(a-d-.6,a+d):
            if s0>.1 and all(s0+.6<p-.08 or s0>q+.12 for p,q in E):return s0
for i,(a,b) in enumerate(g[:5]):
    q0=quiet(a);ns=x[int(q0*SR):int((q0+.6)*SR)];y=clean(flt(x[int(max(0,a-.3)*SR):int((b+.3)*SR)],180),flt(ns,180),1.9,.02);s=int((min(a,.3)-.012)*SR) if a<.3 else int((.3-.012)*SR);out(f'horn_tuktuk_{i+1}',fade(y[s:s+int((b-a+.03)*SR)],.004,.03),f'51430 at {a:.2f} s, engine noise taken out')
# bulb horn of a bicycle rickshaw
x=src('62101',0,130);z=flt(x,250);E=[(a,b) for a,b in edges(z,.09,.08) if .1<b-a<.34];print('bulb horn',len(E));S=[]
for a,b in E:
    i,j=int(a*SR),int(b*SR);bg=max(rms(z[max(0,i-SR//4):max(1,i-SR//50)]),rms(z[j+SR//20:j+SR//4]));S.append((rms(z[i:j])/bg if np.abs(x[i:j]).max()<.985 else 0,a,b))
S.sort(reverse=True);
for i,(q,a,b) in enumerate(S[:6]):out(f'horn_bulb_{i+1}',fade(flt(x[int((a-.01)*SR):int((b+.05)*SR)],110),.004,.04),f'62101 at {a:.2f} s, {20*np.log10(q):.0f} dB over what is round it, not clipped')
# gear lever
x=rd(U+'VEHMisc_Car_gear_shift_lever_CS_USC.wav');z=flt(x,90);E=edges(z,.018,.03,.12);print('gear lever',[(round(a,2),round(b-a,2)) for a,b in E]);E.sort(key=lambda q:-rms(z[int(q[0]*SR):int(q[1]*SR)]))
for i,(a,b) in enumerate(sorted(E[:8])):out(f'gear_lever_{i+1}',fade(z[int((a-.012)*SR):int((min(b,a+.75)+.05)*SR)],.003,.04),f'gear shift lever at {a:.2f} s')
W=['# Horn and gear pieces, cut 25 December 2026 for the driving part','Mono, 44.1 kHz, 16 bit, peak 0.7, ready to be pitched and layered. Made by tools/cut_vehicles.py (branch sound). Chosen by measuring and by looking at spectrograms; nobody has listened to them.','',
'| File | Length s | Pitch Hz (how sure, 1 = steady tone) | Strongest tone Hz | RMS dB | From |','|---|---|---|---|---|---|']+[f'| {n}.wav | {l:.2f} | {f:.0f} ({c:.2f}) | {t:.0f} | {r:.1f} | {s} |' for n,l,f,c,t,r,s in R]+['','## Where they come from','- horn_tuktuk: https://archive.org/details/aporee_51430_58685 , Piotrek Zyla (radio aporee), Public Domain Mark','- horn_bulb: https://archive.org/details/aporee_62101_71475 , Jean-Francois CAVRO (radio aporee), Public Domain Mark. Children talk between the honks in the original: use only these pieces, never a longer stretch.','- gear_lever: https://archive.org/details/SSE_Library_VEHICLES , USC / Sunset Editorial archive (Craig Smith), CC0. An old car in an old mono film recording.','']
M='build/src/sound/baked/horns.txt'
if os.path.exists(M):W+=['## Our own older pieces, measured (read only, do not move)','Folder: build/src/prototype/assets/audio/sfx/ . All made by our own programs, not recorded: where a real recording exists, prefer that one. None is clipped.','','| File | Length s | RMS dB | Peak | Clipped samples | Silence before / after s | Strongest tone Hz |','|---|---|---|---|---|---|---|']+[l for l in open(M).read().splitlines() if l.startswith('| ')]+['']
open(O+'README.md','w',encoding='utf8',newline='\n').write('\n'.join(W));print('\n'.join(W[3:-5]))
