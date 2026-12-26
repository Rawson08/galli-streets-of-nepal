// The player's body as a puppet: 60 numbers say where hips, spine, head, hands and feet are; two-bone limbs do the rest.
// Everything is in the character's own frame: +x left, +y up, +z ahead, metres, feet on y = 0. No garbage: this runs once per picture.
const T=window.__galli.G.THREE,V=T.Vector3,Q=T.Quaternion,clamp=(x,a,b)=>x<a?a:x>b?b:x;
// places in the list of numbers. Pairs are left, right
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,PALM,GRIP,CLAV,FOOT,KNEE,FP,FY,TOE,CHEST,N,stand} from './nums.js';export * from './nums.js';
// BODY: pitch (forward +), yaw (left +), roll (left side up +) of the pelvis with all that hangs on it. SPINE: the same, spread over the back.
// HEAD: pitch (down +), yaw, roll in the character's frame. HAND: wrists. FING: way the fingers point. PALM: way the palm faces. FOOT: ankles (.102 above the sole).
// FP: foot pitch (toes down +). FY: foot yaw. TOE: 1 = toes stay flat while the heel lifts. CHEST: 1 = the arm's numbers are measured from the chest
const ax=new V(1,0,0),ay=new V(0,1,0),az=new V(0,0,1),a=new V,b=new V,c=new V,d=new V,h=new V,e=new V,t=new V,H=new V,q=new Q,q1=new Q,q2=new Q,m=new T.Matrix4;
// rotation whose x axis is d and whose y axis is as near to h as it can be
const basis=(o,d,h)=>{b.copy(h).addScaledVector(d,-h.dot(d));if(b.lengthSq()<1e-8)b.set(d.y,-d.x,0);b.normalize();c.crossVectors(d,b);return o.setFromRotationMatrix(m.makeBasis(d,b,c))};
const eul=(o,x,y,z)=>{o.setFromAxisAngle(ay,y);if(x)o.multiply(q1.setFromAxisAngle(ax,x));if(z)o.multiply(q1.setFromAxisAngle(az,z));return o};
const SIDES=['L','R'];
export class Puppet{
  constructor(R){this.R=R;const j=R.j;this.p=stand();
    // the shape of the body at rest, in the character's frame
    const keep=R.rest.map(b=>[b[0],b[0].position.clone(),b[0].quaternion.clone()]);for(const b of R.rest){b[0].position.copy(b[1]);b[0].quaternion.copy(b[2])}
    const par=R.o.parent,inv=new T.Matrix4,oy=R.o.position.y;R.o.position.y=0;par.updateWorldMatrix(true,false);R.o.updateWorldMatrix(false,true);inv.copy(par.matrixWorld).invert();const M=new T.Matrix4,s=new V;
    const B=this.B={},take=(k,o)=>{M.copy(inv).multiply(o.matrixWorld);const r={o,p:new V,q:new Q,D:new Q,P:new V,W:new Q};M.decompose(r.p,r.q,s);this.unit=1/s.x;B[k]=r},find=n=>{let r;R.o.traverse(o=>{if(o.name===n)r=o});return r};
    for(const k in j)take(k,j[k]);for(const S of SIDES){take('cl'+S,j['ua'+S].parent);take('toe'+S,j['foot'+S].children.find(o=>o.isBone));take('mid'+S,R.mid[S]);take('f1'+S,find(`Bip01_${S}_Finger1`));take('f4'+S,find(`Bip01_${S}_Finger4`))}
    take('root',j.hips.parent);const O=(x,y)=>B[x].p.clone().sub(B[y].p),L=this.L={},len=(x,y)=>O(x,y).length();
    for(const S of SIDES){L['ua'+S]=len('fa'+S,'ua'+S);L['fa'+S]=len('hand'+S,'fa'+S);L['th'+S]=len('sh'+S,'th'+S);L['sh'+S]=len('foot'+S,'sh'+S)}
    // for every limb bone: its way and its hinge at rest
    const al=(k,to,h)=>{B[k].inv=basis(new Q,O(to,k).normalize(),h).clone().invert()};
    for(const S of SIDES){const u=O('fa'+S,'ua'+S),f=O('hand'+S,'fa'+S),h1=new V().crossVectors(u,f).normalize();al('ua'+S,'fa'+S,h1);al('fa'+S,'hand'+S,h1);const h2=new V(1,0,0);al('th'+S,'sh'+S,h2);al('sh'+S,'foot'+S,h2);
      const dir=O('mid'+S,'hand'+S).normalize(),ac=O('f1'+S,'f4'+S),pn=S==='L'?new V().crossVectors(dir,ac):new V().crossVectors(ac,dir);pn.normalize();B['hand'+S].fd=dir.clone();B['hand'+S].pn=pn.clone().addScaledVector(dir,-pn.dot(dir)).normalize();B['hand'+S].inv=basis(new Q,dir,pn).clone().invert();
      // fingers curl about an axis fixed in each finger's own frame
      const cu=new V().crossVectors(dir,pn).normalize();B['hand'+S].f=R.fing[S].map(([o,k])=>{M.copy(inv).multiply(o.matrixWorld);M.decompose(a,q2,s);return{o,k,r:R.rest.find(b=>b[0]===o)[2],ax:cu.clone().applyQuaternion(q2.clone().invert())}});B['hand'+S].g=-1}
    this.rootInv=B.root.q.clone().invert();R.o.position.y=oy;for(const b of keep){b[0].position.copy(b[1]);b[0].quaternion.copy(b[2])}}
  // the bones the puppet does not move go back to rest; called when it takes over from a clip
  take(){for(const b of this.R.rest){b[0].position.copy(b[1]);b[0].quaternion.copy(b[2])}this.B.handL.g=this.B.handR.g=-1}
  // child follows its parent's turn; D = its own turn
  hang(r,p,D){r.P.copy(r.p).sub(p.p).applyQuaternion(p.D).add(p.P);r.D.copy(D);r.W.copy(D).multiply(r.q)}
  put(r,p){r.o.quaternion.copy(q.copy(p.W).invert().multiply(r.W))}
  // bones whose parent bends when they must not
  shift(r,p){r.o.position.copy(r.P).sub(p.P).applyQuaternion(q.copy(p.W).invert()).multiplyScalar(this.unit)}
  limb(u,f,w,l1,l2,t,hint){const o=u.P;d.copy(t).sub(o);const D=clamp(d.length(),.12,l1+l2-.003);d.normalize();h.copy(hint).addScaledVector(d,-hint.dot(d));if(h.lengthSq()<1e-6)h.set(0,0,1);h.normalize();const ca=clamp((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1),sa=Math.sqrt(1-ca*ca);
    // way of the upper bone (e), of the lower one (a), and the hinge both turn on (h)
    e.copy(d).multiplyScalar(ca).addScaledVector(h,sa);a.copy(d).multiplyScalar(D).addScaledVector(e,-l1).normalize();h.cross(d).normalize();
    basis(q2,e,h);u.D.copy(q2).multiply(u.inv);u.W.copy(u.D).multiply(u.q);f.P.copy(o).addScaledVector(e,l1);basis(q2,a,h);f.D.copy(q2).multiply(f.inv);f.W.copy(f.D).multiply(f.q);w.P.copy(f.P).addScaledVector(a,l2)}
  apply(p=this.p){const B=this.B,L=this.L;B.root.W.copy(B.root.q);eul(B.hips.D,p[BODY],p[BODY+1],p[BODY+2]);B.hips.P.set(p[0],p[1],p[2]);B.hips.W.copy(B.hips.D).multiply(B.hips.q);
    const s=(k,par,f)=>{eul(q2,p[SPINE]*f,p[SPINE+1]*f,p[SPINE+2]*f);B[k].D.copy(B[par].D).multiply(q2);this.hang(B[k],B[par],B[k].D)};s('s0','hips',.26);s('s1','s0',.37);s('s2','s1',.37);
    eul(B.head.D,p[HEAD],p[HEAD+1],p[HEAD+2]);B.neck.D.copy(B.s2.D).slerp(B.head.D,.5);this.hang(B.neck,B.s2,B.neck.D);this.hang(B.head,B.neck,B.head.D);
    const S2=B.s2;for(let i=0;i<2;i++){const S=SIDES[i],m=i?-1:1,o=i*3,w=p[CHEST+i],cl=B['cl'+S],ua=B['ua'+S],fa=B['fa'+S],hd=B['hand'+S],th=B['th'+S],sh=B['sh'+S],ft=B['foot'+S],to=B['toe'+S];
      // shoulders lift when the arms go up
      cl.D.copy(S2.D).multiply(q1.setFromAxisAngle(az,m*p[CLAV+i]));this.hang(cl,S2,cl.D);this.hang(ua,cl,cl.D);
      t.set(p[HAND+o],p[HAND+o+1],p[HAND+o+2]);H.set(p[ELB+o],p[ELB+o+1],p[ELB+o+2]);if(w>.001){a.copy(t).applyQuaternion(S2.D).add(S2.P);t.lerp(a,w);a.copy(H).applyQuaternion(S2.D);H.lerp(a,w)}
      this.limb(ua,fa,hd,L['ua'+S],L['fa'+S],t,H);
      a.set(p[FING+o],p[FING+o+1],p[FING+o+2]);H.set(p[PALM+o],p[PALM+o+1],p[PALM+o+2]);if(w>.001){e.copy(a).applyQuaternion(S2.D);a.lerp(e,w);e.copy(H).applyQuaternion(S2.D);H.lerp(e,w)}a.normalize();
      basis(q2,a,H);hd.D.copy(q2).multiply(hd.inv);hd.W.copy(hd.D).multiply(hd.q);
      // half of the hand's turn about the forearm is made by the forearm
      e.copy(hd.P).sub(fa.P).normalize();q2.copy(fa.D).invert().premultiply(hd.D);let an=2*Math.atan2(q2.x*e.x+q2.y*e.y+q2.z*e.z,q2.w);if(an>Math.PI)an-=2*Math.PI;if(an<-Math.PI)an+=2*Math.PI;q2.setFromAxisAngle(e,clamp(an,-2.4,2.4)*.55);fa.D.premultiply(q2);fa.W.copy(fa.D).multiply(fa.q);
      this.hang(th,B.hips,B.hips.D);t.set(p[FOOT+o],p[FOOT+o+1],p[FOOT+o+2]);H.set(p[KNEE+o],p[KNEE+o+1],p[KNEE+o+2]);this.limb(th,sh,ft,L['th'+S],L['sh'+S],t,H);
      const fp=p[FP+i];eul(ft.D,fp,p[FY+i],0);ft.W.copy(ft.D).multiply(ft.q);eul(to.D,fp>0?fp*(1-p[TOE+i]):fp,p[FY+i],0);to.W.copy(to.D).multiply(to.q);
      const gr=p[GRIP+i];if(Math.abs(gr-hd.g)>.015){hd.g=gr;for(const f of hd.f)f.o.quaternion.copy(f.r).multiply(q2.setFromAxisAngle(f.ax,f.k*gr*1.25))}}
    // into the skeleton
    B.hips.o.position.copy(B.hips.P).sub(B.root.p).applyQuaternion(this.rootInv).multiplyScalar(this.unit);this.put(B.hips,B.root);this.put(B.s0,B.hips);this.put(B.s1,B.s0);this.put(B.s2,B.s1);this.put(B.neck,B.s2);this.put(B.head,B.neck);
    for(const S of SIDES){const cl=B['cl'+S],ua=B['ua'+S],fa=B['fa'+S],hd=B['hand'+S],th=B['th'+S],sh=B['sh'+S],ft=B['foot'+S];this.put(cl,B.neck);this.shift(cl,B.neck);this.put(ua,cl);this.put(fa,ua);this.put(hd,fa);this.put(th,B.s0);this.shift(th,B.s0);this.put(sh,th);this.put(ft,sh);this.put(B['toe'+S],ft)}}
}
