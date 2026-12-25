"""Second half of bring.mjs: shades the corners (what lies deep or under the car is darker) and writes build/own/<name>.own for pack.mjs"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
name=sys.argv[1];b=open(f'build/own/{name}.raw','rb').read();n=struct.unpack('<I',b[:4])[0];H=json.loads(b[4:4+n]);D=np.frombuffer(b[4+n:],'<f4')
two=H['info'].get('two',not H['info'].get('helm'))
def nm(m):return m if m in('paint',) else 'glass' if m=='glass' and H['mats'][m]['blend'] else 'x_'+m
for m,v in H['mats'].items():
    if nm(m) not in('paint','glass'):mat(nm(m),v['c'],v['r'],v['m'])
    elif m=='paint':mat('paint',v['c'],.30,.0)
if two and 'x_gunmetal' not in MAT:MAT['x_gunmetal']=MAT.get('x_graphite') or next(iter(MAT.values()))
G={}
for q,(k,L) in enumerate(H['levels'].items()):
    g=G[k]=Geo(q)
    for part,m,t,at in L:
        d=D[at//4:at//4+t*18].reshape(t,3,6);g.L.append((part,nm(m),d[...,:3].astype(float),d[...,3:].astype(float),None))
    if two and q:   # light wheels: tyre, rim, ten arms or a plain disc
        for part,w in(('wf0',.052),('wr1',.068)):
            x,y,z=H['info']['wheels'][part];R=y;i0=g.mark();r=R*.70;s_=18 if q==1 else 10
            g.lathe([(r,-w*.8),(R*.93,-w),(R,-w*.35),(R,w*.35),(R*.93,w),(r,w*.8)] if q==1 else [(r,-w*.7),(R,-w*.5),(R,w*.5),(r,w*.7)],(0,0,0),(0,0,1),'x_rubber',s_,hard=50)
            g.lathe([(r*.99,-w*.8),(r*.86,0),(r*.99,w*.8)] if q==1 else [(r,-w*.2),(r*.8,0),(r,w*.2)],(0,0,0),(0,0,1),'x_black_plastic',s_ if q==1 else 8)
            for k in range(5 if q==1 else 3):
                a=2*math.pi*k/(5 if q==1 else 3);e=A([math.cos(a),math.sin(a),0]);f=A([-e[1],e[0],0])
                for d in((-1,1) if q==1 else (0,)):g.box(e*r*.47+f*d*.022,(r*.92,.017 if q==1 else .03,.022),'x_black_plastic',0,rot((0,0,1),a+d*.10),skip='xX')
            g.lathe([(.045,-w*.75),(.045,w*.75),(0,w*.8)] if q==1 else [(.05,-w*.6),(0,-w*.6)],(0,0,0),(0,0,1),'x_gunmetal',8 if q==1 else 5)
            if q==1:
                g.lathe([(r*1.005,w*.83),(r*.965,w*.84)],(0,0,0),(0,0,1),'paint',s_);g.lathe([(r*.965,-w*.84),(r*1.005,-w*.83)],(0,0,0),(0,0,1),'paint',s_)
                g.lathe([(r*.60,-w*.72),(r*.38,-w*.72)],(0,0,0),(0,0,1),'x_chrome',14)
            g.move(i0,t=(x,y,z));g.tag(i0,part)
write(f'build/own/{name}.own',G,H['info'])
