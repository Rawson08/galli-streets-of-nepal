# Radio programmes cut into short pieces that join without a gap, and the sounds of the player's hands (doors, glass, coins, metal).
# usage: python tools/bake_acts.py [radio] [acts]     writes public/data/snd/<station>_<n>.mp3, acts.mp3, src/snd_map.js, src/stations.js
import sys,os;H=os.path.dirname(os.path.abspath(__file__));todo=sys.argv[1:] or['radio','acts']
import bake_town as T
from bake_town import *
G='build/src/prototype/assets/audio/';U='build/src/dl_night/usc_sound_effects/SSE_Library_VEHICLES/';X=.3
def radio():
    out={}
    for key,f in(('dohori','lok_dohori'),('beats','hits_butwal'),('lofi','lofi_thamel'),('rock','rock_fm')):
        x=rd(G+f'radio/{f}.wav');x=limit(norm(flt(x,60,10500),-17),.88);n=round(len(x)/SR/24);L=len(x)/n;y=np.r_[x,x[:int(X*SR)+9]];tot=0
        for i in range(n):
            a=round(i*L);z=y[a:round((i+1)*L)+int(X*SR)];B.pack(f'{key}_{i}',[('p',z,False,1)],32,24000);tot+=os.path.getsize(f'{B.OUT}/{key}_{i}.mp3')
        out[key]=[n,round(L/SR,6)];print(key,n,'pieces of',round(L/SR,2),'s,',tot>>10,'KB, a piece',tot//n>>10,'KB')
    open(H+'/../src/stations.js','w',newline='\n').write('// Written by tools/bake_acts.py: how many pieces a radio programme has and how long each one is (s). The pieces overlap by '+str(X)+' s.\nexport default '+json.dumps(out,separators=(',',':'))+';\nexport const LAP='+str(X)+';\n')
def acts():
    R='build/src/sound/';D=rd(U+'VEHDoor_Car_door_movement_CS_USC.wav')
    def c(x,a,b,r,lo=70,hi=None,o=.04):return limit(norm(fade(flt(x,lo,hi)[int(a*SR):int(b*SR)],.003,o),r),.9)
    click=c(D,5.4,5.5,-18,200);sh=np.zeros(int(1.5*SR));t=0;i=0
    while t<1.3:   # a rolling shutter: slats over the edge, slow, then fast, then slow
        k=int(t*SR);q=click*(.55+.45*np.random.default_rng(i).random());sh[k:k+len(q)]+=q[:len(sh)-k];t+=.05+.045*abs(t-.7)/.7;i+=1
    P=[('latch',c(D,2.24,2.55,-18)),('rattle',c(D,7.08,7.6,-19)),('slam',c(D,8.24,8.95,-16)),('close',c(rd(R+'488053/a.mp3'),.015,.33,-15,50)),('glass',c(rd(R+'592388/a.mp3'),.12,1.75,-18,1400,None,.5)),('clang',c(rd(R+'386798/a.mp3'),.0,.85,-17,140,None,.2)),('coins',c(rd(R+'847351/a.mp3'),.01,.285,-21,1200)),('shutter',limit(norm(sh,-19),.9))]
    P.append(('school',c(rd(R+'635681/a.mp3'),.12,.74,-14,150,None,.03)))   # two short toots of a small bus
    B.pack('acts',[(n,x,False,1) for n,x in P],48,32000)
if __name__=='__main__':
    for w in todo:globals()[w]()
    m={f[:-5]:json.load(open(f'{B.W}/{f}')) for f in sorted(os.listdir(B.W)) if f.endswith('.json') and os.path.exists(f'{B.OUT}/{f[:-5]}.mp3')}
    open(H+'/../src/snd_map.js','w',newline='\n').write('// Written by tools/bake_sound.py, bake_town.py and bake_acts.py: where each sound is in its file [start s, length s, 1 = loop or 0].\nexport default '+json.dumps(m,separators=(',',':'))+';\n')
