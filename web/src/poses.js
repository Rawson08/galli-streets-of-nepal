// Riding and driving poses, worked out once: hips on the seat, hands on the bars, feet on the pegs. Metres, +z ahead, +x to the left of the rider.
import * as THREE from 'three';
import {SPECS} from './specs.js';
import {roll,getUp} from './moves/falls.js';
import {HOLD,shaft,fist} from './umbrella.js';
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,FOOT,KNEE,FP,FY,CHEST} from './moves/nums.js';
const V=THREE.Vector3,Q=THREE.Quaternion,X=new V(1,0,0),Y=new V(0,1,0),PAR=[-1,0,1,2,3,4,3,6,7,8,9,0,11,12,13,3,15,16,17,18,0,20,21,22];
const KIDS=PAR.map((_,i)=>{const o=[];for(let k=i;k<24;k++){let j=k;while(j>i)j=PAR[j];if(j===i)o.push(k)}return o});
// seat = top of the saddle [forward, up], back = pillion's place, grip = [half width, up, forward], peg = [half width, up, forward]
export const TWO={bike:{seat:[-.29,.90],back:[-.55,.70],grip:[.2,.95,.16],lean:.18,crank:[-.09,.29,.16],peg:[.12,.29,-.09],bpeg:[.2,.3,-.45]},
 scooter:{seat:[-.2,.75],back:[-.5,.77],grip:[.25,.95,.29],lean:.02,peg:[.13,.27,.2],bpeg:[.2,.33,-.28]},
 Scooter2:{seat:[-.2,.77],back:[-.5,.79],grip:[.25,.98,.3],lean:.03,peg:[.15,.25,.15],bpeg:[.2,.33,-.28]},
 Pulsar135:{seat:[-.2,.84],back:[-.56,.93],grip:[.34,1.01,.36],lean:.16,peg:[.2,.33,-.1],bpeg:[.21,.42,-.42]},
 TVS_Apache:{seat:[-.3,.85],back:[-.64,.92],grip:[.37,1.06,.27],lean:.15,peg:[.2,.33,-.14],bpeg:[.21,.42,-.46]},
 FZ16:{seat:[-.26,.79],back:[-.58,.86],grip:[.3,1.0,.32],lean:.14,peg:[.2,.31,-.1],bpeg:[.21,.4,-.42]},
 RX100:{seat:[-.32,.86],back:[-.64,.87],grip:[.31,1.03,.31],lean:.08,peg:[.2,.33,-.1],bpeg:[.21,.36,-.45]}};
// three-wheelers: the driver in front, passengers behind
export const THREEW={AutoRickshaw:{seat:[.05,.57],grip:[.22,.93,.5],peg:[.14,.3,.62],bench:[-.55,.57],n:2},TukTuk:{seat:[.05,.57],grip:[.22,.93,.5],peg:[.14,.3,.62],bench:[-.55,.57],n:2}};
// face = the bench behind the driver, on it one looks back. [ahead, up]; w = how far from the middle one sits
THREEW.ERick=THREEW.ERick2={seat:[.30,.865],grip:[.29,1.30,.80],peg:[.15,.375,.88],bench:[-1.27,.87],face:[-.24,.87],n:6,w:.33,floor:.44};THREEW.ERick3={seat:[.24,.655],grip:[.28,1.09,.71],peg:[.14,.235,.80],bench:[-1.06,.655],face:[-.17,.655],n:4,w:.21,floor:.30};for(const k of['Open','Box','Cage','Tarp'])THREEW['ELoad'+k]={...THREEW.ERick,face:null,n:0};
// cars, vans and buses: the numbers of the driver's seat come from specs.js [ahead, up, to the right]
export const CAB={};for(const[k,v]of Object.entries(SPECS))if(!v.two&&!THREEW[k]&&v.seat?.h&&!v.seat.hide)CAB[k]={...v.seat};
// the benches of the buses, where they stand in the models: rows = [ahead, to the left] of each place, oy = how much higher than the driver one sits, fl = the floor there
const benches=(k,oy,fl,n,x0,d,X,no)=>{const c=CAB[k];if(!c)return;c.oy=oy;c.fl=fl;c.rows=[];for(let i=0;i<n;i++)for(const x of X)if(!no||!no(i,x))c.rows.push([x0-i*d,x])};
benches('IndianBus',.01,.81,8,3.32,.95,[-.82,-.42,.42,.82],(i,x)=>!i&&x>0);benches('CoachA',.53,1.38,10,3.4,.93,[-.963,-.485,.485,.963]);benches('MidiBus',0,.80,6,1.24,.73,[-.82,-.42,.42,.82]);
const q=new Q,v1=new V,v2=new V;
const turn=(A,i,r)=>{for(const k of KIDS[i])A.q[k].premultiply(r)};
const aim=(A,i,c,d)=>{q.setFromUnitVectors(v1.copy(A.p[c]).sub(A.p[i]).normalize(),d);turn(A,i,q);};
function limb(A,s,a,b,c,T,hint){const l1=A.loc[s][b].length(),l2=A.loc[s][c].length(),t=T.clone().sub(A.p[a]),d=Math.min(l1+l2-.004,Math.max(.08,t.length()));t.normalize();const h=hint.clone().addScaledVector(t,-hint.dot(t)).normalize(),ca=Math.max(-1,Math.min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))),k=t.clone().multiplyScalar(ca*l1).addScaledVector(h,Math.sqrt(1-ca*ca)*l1),e=t.multiplyScalar(d).sub(k).normalize();aim(A,a,b,k.normalize());A.chain(s,a+1);aim(A,b,c,e);A.chain(s,a+1)}
// hip [x,up,forward], lean of the back, hands, feet; yaw turns the whole body (side-saddle)
function sit(A,s,o){const yaw=o.yaw||0,d=o.lean||0;if(yaw)turn(A,0,q.setFromAxisAngle(Y,yaw).clone());const ax=X.clone().applyAxisAngle(Y,yaw);
  // upright first: take the chair's own backward lean out, then lean as wanted
  const up=A.p[4].clone().sub(A.p[0]).normalize(),f=new V(0,0,1).applyAxisAngle(Y,yaw),now=Math.atan2(up.dot(f),up.y);turn(A,0,q.setFromAxisAngle(ax,-now+d*.45).clone());turn(A,1,q.setFromAxisAngle(ax,d*.3).clone());turn(A,2,q.setFromAxisAngle(ax,d*.35).clone());
  turn(A,5,q.copy(A.q[5]).multiply(A.rest[s][5].q.clone().invert()).invert().premultiply(new Q().setFromAxisAngle(ax,(o.look||0))).premultiply(new Q()).clone());if(yaw)turn(A,5,q.setFromAxisAngle(Y,yaw*.45).clone());
  A.p[0].set(...o.hip);A.chain(s);
  for(const[m,th,sh,ft,toe,ua,fa,ha,fi]of[[1,11,12,13,14,7,8,9,10],[-1,20,21,22,23,16,17,18,19]]){const F=o.feet(m);limb(A,s,th,sh,ft,new V(...F),new V(...(o.knee?o.knee(m):[m*.25,.3,1])));
    for(const k of[ft,toe]){A.q[k].copy(A.rest[s][k].q);if(yaw)A.q[k].premultiply(q.setFromAxisAngle(Y,yaw));if(o.tip)A.q[k].premultiply(q.setFromAxisAngle(ax,o.tip))}A.chain(s);
    const H=o.hands(m);limb(A,s,ua,fa,ha,new V(...H),new V(...(o.elbow?o.elbow(m):[m*.55,-1,-.35])));const n=o.fing?new V(...o.fing(m)).normalize():new V(-m*.1,-.25,1).normalize();aim(A,ha,fi,n);A.chain(s);if(!o.flat)turn(A,fi,q.setFromAxisAngle(ax,1.05).clone());A.chain(s)}}
const arms=(A,s,m,p,e,f)=>{const[ua,fa,ha,fi]=m>0?[7,8,9,10]:[16,17,18,19];limb(A,s,ua,fa,ha,p,e);aim(A,ha,fi,f.normalize());A.chain(s)},stickHand=(A,s,z)=>{const k=A.leg[s]/.8;arms(A,s,-1,new V(-.25*k,.87*k,z*k),new V(-1,-.4,-.7),new V(.05,-.35,1))};
// the steps of somebody in a sari: short, feet close to the ground, so that no heel comes out behind the cloth
export const sariStep=(A,s)=>{const h=A.p[0],k=A.leg[s]/.8,F=[];for(const[m,th,sh,ft,toe]of[[1,11,12,13,14],[-1,20,21,22,23]]){const f=A.p[ft],y=A.rest[s][ft].p.y;F.push([th,sh,ft,toe,new V(h.x+(f.x-h.x)*.9,y+Math.max(0,f.y-y)*.22,h.z+(f.z-h.z)*.66),m])}
  h.y+=.012*k;A.chain(s);for(const[th,sh,ft,toe,T,m]of F){const a=A.q[ft].clone(),b=A.q[toe].clone();limb(A,s,th,sh,ft,T,new V(m*.12,.2,1));A.q[ft].copy(a).slerp(A.rest[s][ft].q,.72);A.q[toe].copy(b).slerp(A.rest[s][toe].q,.72);A.chain(s)}
  let y=1e9;for(const o of A.soles(s))y=Math.min(y,o.y);for(const p of A.p)p.y-=y};
// an umbrella in the right hand: the arm keeps still while he walks, the shaft sways a little, the other arm swings as ever. The fist stands square on the shaft
const uD=new Q,uR=new Q,uu=new V,uf=new V,up_=new V,um=new THREE.Matrix4,umbrella=(sway,bob)=>(A,s,t)=>{const r=A.rest[s],k=r[16].p.y/1.428,w=t*6.28319,h=HOLD.wrist;limb(A,s,16,17,18,new V(h[0]*k+A.p[3].x*.5,A.p[16].y*.35+(r[16].p.y+A.p[3].y-r[3].p.y)*.65+(h[1]+bob*Math.sin(w*2))*k,A.p[3].z-r[3].p.z+r[16].p.z*.5+h[2]*k),new V(...HOLD.elbow));
  shaft(uu,HOLD.lean+sway*.6*Math.sin(w*2+.6),sway*Math.sin(w+.4));fist(uu,uf,up_);uD.setFromRotationMatrix(um.makeBasis(uf,up_,uu));/* the same three ways of the hand at rest */const d=r[19].p.clone().sub(r[18].p).normalize(),n=new V(0,0,1).cross(d);n.addScaledVector(d,-n.dot(d)).normalize();uD.multiply(uR.setFromRotationMatrix(um.makeBasis(d,n,d.clone().cross(n))).invert());A.q[18].copy(uD).multiply(r[18].q);A.q[19].copy(uD).multiply(r[19].q).premultiply(uR.setFromAxisAngle(uu,HOLD.curl));A.chain(s)};
// walks with something else to do for the arms: [name, which walk, what the arms do]
export const walks=()=>[
  ['walkBehind','slow',(A,s,t)=>{const k=A.leg[s]/.8;for(const m of[1,-1])arms(A,s,m,new V(-m*.02,A.p[0].y+(.05+.012*m)*k,A.p[0].z-.19*k),new V(m,.1,-.8),new V(-m,-.5,.05))}],
  ['umbrella','idle',umbrella(.012,.002)],['walkUmbrella',{m:'walk2',f:'slow'},umbrella(.03,.006)],
  ['walkStick','slow',(A,s,t)=>stickHand(A,s,.2+.11*Math.sin(t*6.28319))],
  ['walkCart','slow',(A,s,t)=>{const k=A.leg[s]/.8;for(const m of[1,-1])arms(A,s,m,new V(m*.19,1.06,A.p[0].z+.30),new V(m,-.9,-.4),new V(-m*.25,-.2,1))}],
  ['walkHead','slow',(A,s,t)=>{const k=A.leg[s]/.8,h=A.p[5];arms(A,s,-1,new V(h.x-.17*k,h.y+.2*k,h.z+.05*k),new V(-1,.1,.3),new V(.5,.8,.1))}]];
const FALLN=30;export const FALL=1.7,BACK=1.45,REC={at:null};
export function poses(){const L=[];
  for(const[k,b]of Object.entries(TWO)){const hip=[0,b.seat[1]+.095,b.seat[0]],hands=m=>[m*b.grip[0],b.grip[1]+.035,b.grip[2]-.085],base={hip,lean:b.lean,look:b.lean*.2,hands};
    const foot=(m,x)=>[m*x[0],x[1]+.115,x[2]-.1],w=k==='bike'?.1:.32;
    if(b.crank)L.push([k,12,(A,s,t)=>sit(A,s,{...base,knee:m=>[m*.1,.2,1],feet:m=>{const a=t*6.28319+(m>0?0:Math.PI);return[m*.115,b.crank[1]+Math.cos(a)*b.crank[2]+.105,b.crank[0]+Math.sin(a)*b.crank[2]-.09]}})]);
    else L.push([k,1,(A,s)=>sit(A,s,{...base,knee:m=>[m*w,.2,1],feet:m=>foot(m,b.peg)})]);
    // waiting: the left foot is on the road
    L.push([k+'_stop',1,(A,s)=>sit(A,s,{...base,lean:b.lean*.6,knee:m=>[m*.5,.1,1],feet:m=>m>0?[.27,.095,b.seat[0]+.16]:foot(m,b.peg)})]);
    // on the horn: the thumb reaches in, the elbow comes out, the head goes up
    L.push([k+'_horn',1,(A,s)=>sit(A,s,{...base,lean:b.lean*.25,look:-.24,elbow:m=>m>0?[1.2,.25,-.25]:[m*.55,-1,-.35],hands:m=>[m*b.grip[0]-(m>0?.035:0),b.grip[1]+.035,b.grip[2]-.085],knee:m=>[m*.5,.1,1],feet:m=>m>0?[.27,.095,b.seat[0]+.16]:foot(m,b.peg)})]);
    const bh=[0,b.back[1]+.095,b.back[0]];
    L.push([k+'_back',1,(A,s)=>sit(A,s,{hip:bh,lean:.06,hands:m=>[m*.13,bh[1]+.12,bh[2]+.33],flat:1,fing:m=>[-m*.15,-.35,1],knee:m=>[m*.5,.25,1],feet:m=>foot(m,b.bpeg)})]);
    L.push([k+'_side',1,(A,s)=>sit(A,s,{hip:[.02,bh[1],bh[2]+.03],yaw:Math.PI/2,lean:.02,flat:1,hands:m=>m>0?[.3,bh[1]+.1,bh[2]-.02]:[.16,bh[1]+.13,bh[2]+.17],fing:m=>[1,-.3,m*.3],elbow:m=>[-.3,-1,-m*.55],knee:()=>[1,.4,0],feet:m=>[.4+(m>0?.05:0),bh[1]-.62,bh[2]+.02-m*.09]})])}
  for(const[k,b]of Object.entries(THREEW)){const hip=[0,b.seat[1]+.095,b.seat[0]];L.push([k,1,(A,s)=>sit(A,s,{hip,lean:.05,hands:m=>[m*b.grip[0],b.grip[1]+.035,b.grip[2]-.085],knee:m=>[m*.4,.5,1],feet:m=>[m*b.peg[0],b.peg[1]+.095,b.peg[2]-.05]})]);
    const h=[0,b.bench[1]+.095,b.bench[0]];L.push([k+'_back',1,(A,s)=>sit(A,s,{hip:h,lean:-.08,flat:1,hands:m=>[m*.12,h[1]+.12,h[2]+.32],fing:m=>[-m*.2,-.3,1],knee:m=>[m*.15,.6,1],feet:m=>[m*.11,b.floor?b.floor+.095:Math.max(.42,h[1]-.38),h[2]+.5]})])}
  for(const[k,b]of Object.entries(CAB)){const n=1/(b.s||1),h=[0,b.h[1]*n,b.h[0]*n],lean=Math.max(-.3,b.lean||0);L.push([k,1,(A,s)=>sit(A,s,{hip:h,lean,look:-lean*.5,hands:m=>[m*b.g[2]*n,b.g[1]*n+.02,b.g[0]*n-.09],knee:m=>[m*.35,.8,1],feet:m=>[m*b.f[2]*n,b.f[1]*n,b.f[0]*n]})]);
    /* a palm on the wheel; in buses and trucks he pulls the cord under the roof */const up=/Bus|Coach|Tata|Truck|Tipper/.test(k);L.push([k+'_horn',1,(A,s)=>sit(A,s,{hip:h,lean:lean+(up?.02:.20),look:-lean*.5-.16,hands:m=>m>0?[b.g[2]*n,b.g[1]*n+.02,b.g[0]*n-.09]:up?[-.17,b.g[1]*n+.60,b.g[0]*n-.20]:[-.01,b.g[1]*n+.01,b.g[0]*n-.07],elbow:m=>m>0?[.75,-.8,-.35]:up?[-1,-.4,.1]:[-1,.25,-.1],knee:m=>[m*.35,.8,1],feet:m=>[m*b.f[2]*n,b.f[1]*n,b.f[0]*n]})]);
    L.push([k+'_ride',1,(A,s)=>sit(A,s,{hip:h,lean:lean*.8,look:-lean*.4,flat:1,hands:m=>[m*.12,h[1]+.13,h[2]+.3],fing:m=>[-m*.2,-.3,1],knee:m=>[m*.15,.8,1],feet:m=>[m*.12,b.f[1]*n,h[2]+Math.max(.5,(b.f[0]-b.h[0])*n*.9)]})])}
  // standing gestures, built on the first moment of standing still: hands together, and an officer directing traffic
  const stand=(A,s,o)=>{A.p[0].y-=0;for(const[m,ua,fa,ha,fi]of[[1,7,8,9,10],[-1,16,17,18,19]]){const h=o.hands(m,A.p[3],s);if(!h)continue;limb(A,s,ua,fa,ha,h.p,h.e);aim(A,ha,fi,h.f);A.chain(s)}};
  L.push(['namaste',14,(A,s,t)=>{const b=Math.sin(Math.min(1,t*1.25)*Math.PI)*.3;turn(A,2,q.setFromAxisAngle(X,b*.4).clone());turn(A,4,q.setFromAxisAngle(X,b).clone());A.chain(s);const k=A.leg[s]/.8;stand(A,s,{hands:(m,c)=>({p:new V(m*.028*k,c.y-.06*k,c.z+.2*k),e:new V(m*1,-.5,-.15),f:new V(-m*.1,1,.2).normalize()})})},7,'idle']);
  L.push(['direct',40,(A,s,t)=>{const w=t<.5?1:0,u=Math.sin(t*2*Math.PI*4)*.5+.5,look=Math.sin(t*6.28319)*.7;turn(A,4,q.setFromAxisAngle(Y,look).clone());A.chain(s);stand(A,s,{hands:(m,c)=>{const stop=(m>0)===(w>0),a=stop?0:u;return stop?{p:new V(m*.42,c.y+.3,c.z+.3),e:new V(m,-.5,-.2),f:new V(0,1,-.12).normalize()}:{p:new V(m*(.62-.3*a),c.y-.02+.12*a,c.z+.12+.2*a),e:new V(m*.6,-1,-.1),f:new V(m*(1-1.6*a),.25+a*.4,.25).normalize()}}})},7,'idle']);
  // filming with the phone held up in front of the face; pushing with both hands; clapping
  L.push(['film',24,(A,s,t)=>{const u=Math.sin(t*6.28319),k=A.leg[s]/.8;turn(A,4,q.setFromAxisAngle(Y,u*.05).clone());A.chain(s);stand(A,s,{hands:(m,c)=>m>0?null:{p:new V(.0*k+u*.012,c.y+.13*k+u*.006,c.z+.36*k),e:new V(-.8,-1,-.1),f:new V(.05,1,-.05).normalize()}})},8,'idle']);
  L.push(['push',20,(A,s,t)=>{const u=.5+.5*Math.sin(t*6.28319),k=A.leg[s]/.8;turn(A,1,q.setFromAxisAngle(X,.22+.1*u).clone());turn(A,2,q.setFromAxisAngle(X,.12).clone());turn(A,4,q.setFromAxisAngle(X,-.2).clone());A.chain(s);stand(A,s,{hands:(m,c)=>({p:new V(m*.2*k,c.y-.12*k,c.z+(.36+.07*u)*k),e:new V(m,-.8,-.3),f:new V(-m*.1,.9,.4).normalize()})})},14,'idle']);
  // pulling a shop's shutter down, from over the head to the knees
  L.push(['pull',14,(A,s,t)=>{const u=Math.min(1,t*1.08),e=u*u*(3-2*u),k=A.leg[s]/.8;turn(A,0,q.setFromAxisAngle(X,.45*e).clone());turn(A,1,q.setFromAxisAngle(X,.35*e).clone());turn(A,2,q.setFromAxisAngle(X,.2*e).clone());turn(A,4,q.setFromAxisAngle(X,-.35+.1*e).clone());A.chain(s);stand(A,s,{hands:(m,c)=>({p:new V(m*.2*k,(1.86-1.3*e)*k,(.36+.2*e)*k),e:new V(m,-.35,-.25),f:new V(-m*.05,.95-1.5*e,.5).normalize()})})},10,'idle']);
  L.push(['clap',16,(A,s,t)=>{const u=Math.abs(Math.sin(t*6.28319*2)),k=A.leg[s]/.8;stand(A,s,{hands:(m,c)=>({p:new V(m*(.035+.13*u)*k,c.y+.0*k,c.z+.27*k),e:new V(m,-.7,-.1),f:new V(-m*.35,.75,.55).normalize()})})},16,'idle']);
  // a sip or a bite now and then, standing and on a stool; stirring in a pan
  const step=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t)},sip=(A,s,t)=>{const u=step(.22,.36,t)*(1-step(.5,.66,t)),k=A.leg[s]/.8;turn(A,4,q.setFromAxisAngle(X,-.10*u+.05*(1-u)).clone());A.chain(s);const H=A.p[5];stand(A,s,{hands:(m,c)=>m>0?null:{p:new V(-.13*k,c.y-.15*k,c.z+.21*k).lerp(new V(-.05*k,H.y-.04*k,H.z+.2*k),u),e:new V(-1,-.8+.3*u,-.1),f:new V(.35,.25+.35*u,.8-.3*u).normalize()}})};
  L.push(['sip',40,sip,6,'idle'],['sipSit',40,sip,5.5,'sit']);
  L.push(['stir',30,(A,s,t)=>{const a=t*6.28319*2,k=A.leg[s]/.8;turn(A,2,q.setFromAxisAngle(X,.16).clone());turn(A,4,q.setFromAxisAngle(X,.18+.05*Math.sin(t*6.28319)).clone());A.chain(s);stand(A,s,{hands:(m,c)=>m>0?{p:new V(.24*k,c.y-.22*k,c.z+.3*k),e:new V(1,-.6,-.4),f:new V(-.2,-.2,1).normalize()}:{p:new V((-.16+.05*Math.sin(a))*k,(c.y-.13*k)+.012*Math.cos(a),c.z+(.36+.045*Math.cos(a))*k),e:new V(-1,-.5,-.3),f:new V(.1,-.5,.8).normalize()}})},9,'idle']);
  // sweeping the front of a shop with a short grass broom, bent over, the other hand on the back
  L.push(['sweep',30,(A,s,t)=>{const u=Math.sin(t*6.28319),k=A.leg[s]/.8;turn(A,0,q.setFromAxisAngle(X,.22).clone());turn(A,1,q.setFromAxisAngle(X,.38).clone());turn(A,2,q.setFromAxisAngle(X,.25).clone());turn(A,4,q.setFromAxisAngle(X,-.3).clone());A.chain(s);for(const[m,th,sh,ft]of[[1,11,12,13],[-1,20,21,22]])limb(A,s,th,sh,ft,new V(m*.13*k,.1*k,(m>0?.12:-.14)*k),new V(m*.2,.2,1));for(const i of[13,14,22,23])A.q[i].copy(A.rest[s][i].q);A.chain(s);
    stand(A,s,{hands:(m,c)=>m>0?{p:new V(.1*k,A.p[0].y+.2*k,A.p[0].z-.1*k),e:new V(1,.2,-.6),f:new V(-.8,.1,-.3).normalize()}:{p:new V((-.12+u*.2)*k,(.62+.02*u*u)*k,(.5+.03*u)*k),e:new V(-1,.2,-.2),f:new V(u*.15,-.75,.6).normalize()}})},22,'idle']);
  // sitting on a doorstep: hip .30 m up, arms on the knees, the feet on the ground in front
  // in the store: a child that pulls at a hand, someone who tries a shoe on, someone who eats popcorn in the cinema
  L.push(['tug',18,(A,s,t)=>{const u=.5+.5*Math.sin(t*6.28319*2),k=A.leg[s]/.8;turn(A,0,q.setFromAxisAngle(X,-.16-.12*u).clone());turn(A,4,q.setFromAxisAngle(X,-.12).clone());A.chain(s);stand(A,s,{hands:(m,c)=>({p:new V((m*.05+.03)*k,c.y+.10*k,c.z+(.40-.05*u)*k),e:new V(m,-.7,-.2),f:new V(-m*.1,.3,1).normalize()})})},10,'idle']);
  L.push(['cart',30,(A,s,t)=>{const u=Math.sin(t*6.28319);turn(A,4,q.setFromAxisAngle(Y,u*.25).clone());A.chain(s);stand(A,s,{hands:m=>({p:new V(m*.19,1.06,A.p[0].z+.30),e:new V(m,-.9,-.4),f:new V(-m*.25,-.2,1).normalize()})})},7,'idle']);
  L.push(['shoe',24,(A,s,t)=>{const u=Math.sin(t*6.28319),k=A.leg[s]/.8;sit(A,s,{hip:[0,.55,0],lean:.62+.03*u,look:.32,flat:1,hands:m=>[.1+m*.06,.27*k+.02*u*m,.47*k],fing:m=>[-m*.2,-.8,.5],knee:m=>[m*.28,.8,1],feet:m=>m>0?[.13,.13,.52*k]:[-.13,.05,.40]})},6]);
  L.push(['munch',40,(A,s,t)=>{const u=Math.pow(.5-.5*Math.cos(t*6.28319),2),k=A.leg[s]/.8;sit(A,s,{hip:[0,.55,0],lean:.02,look:.02,flat:1,hands:m=>m>0?[.09,.80*k,.26*k]:[-.04+.02*u,(.89+.17*u)*k,(.27-.08*u)*k],fing:m=>m>0?[-.8,.1,.4]:[.55,.1+.2*u,.4-.5*u],elbow:m=>[m*.7,-1,-.2],knee:m=>[m*.2,.4,1],feet:m=>[m*.12,.05,.44]})},9]);
  L.push(['sitStep',24,(A,s,t)=>{const u=Math.sin(t*6.28319),k=A.leg[s]/.8;sit(A,s,{hip:[0,.395,0],lean:.32+.02*u,look:-.12+.07*u,flat:1,hands:m=>[m*.1,.47*k+.02,.40],fing:m=>[-m*.6,-.55,.6],knee:m=>[m*.3,.9,1],feet:m=>[m*.13,.095,.44+m*.03]})},5]);
  // leaning on a stick
  L.push(['stick',30,(A,s,t)=>{const u=Math.sin(t*6.28319);turn(A,1,q.setFromAxisAngle(X,.07+.01*u).clone());turn(A,4,q.setFromAxisAngle(Y,u*.25).clone());A.chain(s);stickHand(A,s,.17)},6,'idle']);
  // falling off a bike as the player does it: the same numbers (moves/falls.js), first the roll, then lying and getting up. FALL seconds in all; fallenB = thrown off backwards.
  // Written by hand at first; once the recorded moves are there (REC.at), friend.js has these rows worked out again
  const p=new Float32Array(60),at=(o,m,z)=>new V(p[o+(m>0?0:3)],p[o+1+(m>0?0:3)],p[o+2+(m>0?0:3)]).multiplyScalar(z),ey=new THREE.Euler,eu=(x,y,z)=>new Q().setFromEuler(ey.set(x,y,z,'YXZ'));
  for(const back of[false,true])L.push([back?'fallenB':'fallen',FALLN,(A,s,t)=>{const u=Math.min(1,t*FALLN/(FALLN-1)),z=A.leg[s]/A.leg[0],rec=REC.at;if(rec)rec(p,u,back);else if(u<.53)roll(p,u/.53);else getUp(p,(u-.53)/.47);
    const R=eu(p[BODY],p[BODY+1],p[BODY+2]);turn(A,0,R);
    if(rec){/* the back bends in the body's own frame, the head is given as it stands in the end */const D=R.clone();for(const k of[1,2,3]){const S=eu(p[SPINE]/3,p[SPINE+1]/3,p[SPINE+2]/3),w=D.clone().multiply(S).multiply(D.clone().invert());turn(A,k,w);D.multiply(S)}const w=eu(p[HEAD],p[HEAD+1],p[HEAD+2]).multiply(D.invert());turn(A,4,new Q().slerp(w,.5));turn(A,5,w.clone().multiply(new Q().slerp(w,.5).invert()))}
    else{const ax=X.clone().applyQuaternion(R);for(const k of[1,2,3])turn(A,k,q.setFromAxisAngle(ax,p[SPINE]/3).clone());turn(A,4,q.setFromAxisAngle(ax,Math.max(-1,Math.min(1,p[HEAD]-p[BODY]-p[SPINE]))).clone())}
    A.p[0].set(p[HIP]*z,p[HIP+1]*z,p[HIP+2]*z);A.chain(s);
    for(const[m,th,sh,ft,toe,ua,fa,ha,fi]of[[1,11,12,13,14,7,8,9,10],[-1,20,21,22,23,16,17,18,19]]){const i=m>0?0:1,c=rec&&p[CHEST+i]>.5,D=c?A.q[3].clone().multiply(A.rest[s][3].q.clone().invert()):null,W=(v,pos)=>c?(v.applyQuaternion(D),pos?v.add(A.p[3]):v):v;limb(A,s,th,sh,ft,at(FOOT,m,z),at(KNEE,m,1));const F=eu(p[FP+i],rec?p[FY+i]:0,0);for(const k of[ft,toe])A.q[k].copy(A.rest[s][k].q).premultiply(F);A.chain(s);limb(A,s,ua,fa,ha,W(at(HAND,m,z),1),W(at(ELB,m,1)));aim(A,ha,fi,W(at(FING,m,1)).normalize());A.chain(s)}},FALLN,'idle']);
  return L}
