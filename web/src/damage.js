// What a crash does to the vehicle you drive, and how it is put right again.
// A dent is pushed into the body once, at the moment of the hit; nothing is worked out again later, so a dented car costs no more than a new one.
import * as THREE from 'three';
import {SPECS} from './specs.js';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),r2=x=>Math.round(x*100)/100,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)},rnd=(a,b)=>a+Math.random()*(b-a),v1=new THREE.Vector3,v2=new THREE.Vector3,m1=new THREE.Matrix4;
// d = dents [ahead, up, right, push ahead, push up, push right, size]; hp = engine; flat, wob (bent wheel), pull (-1 left .. 1 right), crack, lamp, off = [part, how loose] ; dirt
// plain access to the numbers of an attribute: array, step, first, size of one unit
const raw=a=>{const A=a.isInterleavedBufferAttribute?a.data.array:a.array;return{a:A,s:a.isInterleavedBufferAttribute?a.data.stride:a.itemSize,o:a.offset||0,q:!a.normalized?1:A instanceof Uint8Array?1/255:A instanceof Int8Array?1/127:A instanceof Uint16Array?1/65535:1/32767}};
const BINS=20,WORK=200;   // corners bent in one step; a corner that is only looked at counts for much less
export const fresh=()=>({d:[],hp:1,flat:0,wob:0,pull:0,crack:0,lamp:0,off:{},dirt:0});
const NEW=fresh();
const WRENCH='<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path fill="currentColor" d="M21 6.500a5.500 5.500 0 0 1-7.300 5.200L6.500 19a2.200 2.200 0 0 1-3.300-3l7.300-7.200A5.500 5.500 0 0 1 17.500 3l-3 3 .5 3 3 .5z"/></svg>';
// where the mirrors of our own models are: above this height and further out than this (and from x to x), so that no piece of the door comes off with them
const MIRROR={WagonR:[.93,.765],Maruti800:[.84,.735],Scorpio:[1.2,.925],Swift:[.75,.866],IndianBus:[1.5,1.27,5.2,5.8],CoachA:[2.2,1.3,5.6,6.3],MidiBus:[1.8,1.15,3.1,3.8],Tipper:[1.8,1.27,3.1,3.9]};
export class Damage{
  constructor(p){this.p=p;this.G=p.G;this.s=fresh();this.t=0;this.pt=0;this.fix=0;this.fly=[];this.shown='';this.own=false;this.puts=0;this.jobs=[];const G=this.G;G.on('begin',()=>setTimeout(()=>{this.star??this.crackMake()},5000));G.on('crash',o=>{if(o.player)this.hit(o)});G.on('stall',()=>{if(this.p.spec){this.s.hp=Math.max(.35,this.s.hp-.05);this.touch()}})}
  // ---- which vehicle: called when the player gets on. rec = the record it was parked with, name = picked by name
  take(rec,named){const p=this.p,sv=this.G.jobs?.save?.d;/* his own car, still as he left it (player.js, kept) */if(p.resume){p.resume=false;this.own=!!rec?.own;this.s=rec?.dmg||fresh();this.jobs.push(this.crackShow());this.sign();return}this.restore();this.own=false;let s=rec?.dmg;if(!s&&named&&sv){this.own=true;try{s=sv.dmg?.[p.type]?JSON.parse(sv.dmg[p.type]):null}catch(e){}}else if(rec?.own)this.own=true;this.s=Object.assign(fresh(),s);this.again();this.sign()}
  // the record of a vehicle that is left somewhere takes its damage with it
  give(rec,w){if(w){if(w.dmg)rec.dmg=w.dmg;if(w.own)rec.own=true;return}if(this.bad>.02||this.s.dirt>.1)rec.dmg=this.s;if(this.own)rec.own=true;this.save()}
  // got off: the shared model is made good again
  off(stay){this.save();if(stay)while(this.jobs.length)this.slice();else this.restore();this.s=fresh();if(!stay)this.plates();this.own=false;this.dirty=false;this.busy=false;this.sign();if(this.fix)this.stop()}
  // a vehicle that was kept as it stood goes back to the shared model
  wipe(v){this.restore(v);this.plates(v)}
  save(){const J=this.G.jobs;if(!this.own||!this.dirty||!J?.save?.d.dmg||!this.p.type)return;this.dirty=false;const s=this.s;J.save.d.dmg[this.p.type]=this.bad<.02&&s.dirt<.1?'':JSON.stringify({...s,hp:r2(s.hp),wob:r2(s.wob),pull:r2(s.pull),dirt:r2(s.dirt)});J.save.put()}
  touch(){this.dirty=true;this.sign()}
  // 0 = like new, 1 = a wreck
  get bad(){const s=this.s;return clamp((1-s.hp)*.8+(s.flat?.3:0)+s.wob*.25+Math.min(.35,s.d.length*.035)+s.crack*.08+Object.keys(s.off).length*.07,0,1)}
  // ---- how it drives
  get power(){const s=this.s;return(.5+.5*s.hp)*(s.flat?.8:1)}
  get top(){const s=this.s;return(.62+.38*s.hp)*(s.flat?.55:1)*(1-.12*s.wob)}
  get lamp(){return this.s.lamp?.45:1}
  // what the steering does by itself, once per step
  steer(dt){const s=this.s,p=this.p,V=Math.abs(p.v);if(!s.pull&&!s.flat&&!s.wob||V<2)return 0;return(s.pull*.09+s.flat*.06+Math.sin(p.rough*2.9)*s.wob*.06)*Math.min(1,V/8)}
  // ---- a hit
  hit(o){const p=this.p,sp=p.spec;if(!sp||o.hard<2.6)return;// below about 15 km/h only the paint suffers
    const s=this.s,soft=o.hard<4.2&&!o.roof;s.mended=0;const f=soft?0:clamp((o.hard-2.4)/(sp.len>6?17:11),.04,1)*(this.G.jobs?.fit?.has('bars')?.67:1),sn=Math.sin(p.h),cs=Math.cos(p.h),X=o.x-p.pos.x,Z=o.z-p.pos.z,x=clamp(X*sn+Z*cs,-sp.len/2,sp.len/2),z=clamp(-(X*cs-Z*sn),-sp.wid/2,sp.wid/2),nx=(o.nx||0)*sn+(o.nz||0)*cs,nz=-((o.nx||0)*cs-(o.nz||0)*sn),front=x>sp.len*.3&&nx<-.4,back=x<-sp.len*.3&&nx>.4,side=Math.abs(nz)>.6;
    if(o.roof){this.dent([0,sp.hgt*.95,(Math.random()-.5)*sp.wid*.5,0,-1,0,.75]);s.crack=2}
    else if(soft){if(!sp.two&&s.d.filter(d=>!d[6]).length<5&&!s.d.some(d=>Math.hypot(d[0]-x,d[2]-z)<.35))this.dent([r2(x),r2(rnd(.35,.5)*Math.min(sp.hgt,2)),r2(z),r2(nx),-.05,r2(nz),0]);this.touch();return}
    else if(!sp.two)this.dent([r2(x),r2(rnd(.3,.45)*Math.min(sp.hgt,2)),r2(z),r2(nx),-.05,r2(nz),r2(f)]);
    if(f>.12)s.hp=Math.max(.25,s.hp-(front?.17:.05)*f-(f>.8?.05:0));if(sp.kind==='cycle')s.hp=1;
    if(front&&f>.25&&!sp.two){if(!s.lamp){s.lamp=1;this.glass(o)}if(f>.42&&s.crack<2){s.crack++;this.glass(o)}}
    if(sp.two){if(f>.5){s.wob=Math.min(1,s.wob+f*.35)}if(f>.35&&!s.lamp&&sp.kind!=='cycle'){s.lamp=1;this.glass(o)}}
    else{if(front&&f>.2)this.loosen('front',f);if(back&&f>.2)this.loosen('back',f);if(side&&f>.12)this.loosen(z>0?'mirR':'mirL',f*1.6);
      if(f>.3&&Math.abs(Math.abs(x)-sp.base/2)<.7&&(side||front)){s.pull=clamp(s.pull+Math.sign(z||1)*f*.7,-1,1);s.wob=Math.min(1,s.wob+f*.4)}}
    if(f>.6&&!s.flat&&Math.random()<.18)this.puncture();if(s.crack){const self=this;this.jobs.push(self.crackShow())}this.touch()}
  puncture(){const s=this.s,G=this.G,p=this.p;if(s.flat||!p.spec)return;s.flat=Math.random()<.5?1:-1;G.emit('part',{x:p.pos.x,y:p.pos.y,z:p.pos.z,kind:'flat',force:.6});G.emit('say',p.spec.two?'Phusss... a puncture! Stop, and the tyre can be mended.':'Phusss... flat tyre! Stop, and it can be mended.',4);this.touch()}
  glass(o){this.G.emit('glass',{x:o.x,y:o.y,z:o.z,force:o.force||.5});this.G.life?.puff?.(o.x,o.y+.3,o.z,'spark',6)}
  // ---- the body
  // every mesh of the body with the way from vehicle space (ahead, up, right) into its own numbers
  meshes(){const p=this.p,v=p.veh;if(!v?.ready||p.type==='bike')return null;if(v.skin)return v.skin;const L=v.skin=[],g=v.body.children[v.body.children.length-1],root=v.body;let glb=null;for(const c of root.children)if(c!==v.hold&&c.getObjectByName?.('body'))glb=c;if(!glb)glb=g;glb.updateWorldMatrix(true,true);const inv=glb.matrixWorld.clone().invert();
    glb.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position)return;for(let q=o;q&&q!==glb;q=q.parent)if(/^w[fr]\d$/.test(q.name)||q.name==='steer'||q.name==='helm')return;const M=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld),k=v1.setFromMatrixColumn(M,0).length();L.push({o,M,I:M.clone().invert(),k:1/k,glass:!!o.material.transparent,P0:null,N0:null,C0:null,bin:null,bent:false,twin:L.some(q=>q.o.geometry.attributes.position===o.geometry.attributes.position)})});return L}
  dent(d){const D=this.s.d;D.push(d);this.press(d);if(D.length>14){const i=D.findIndex(q=>!q[6]);D.splice(Math.max(0,i),1)}}
  // the work is cut into slices of a few thousand corners, one slice a step, so a hit never holds up the picture
  press(d){this.jobs.push(this.push(d))}
  slice(n=1){while(n-->0&&this.jobs.length)try{if(this.jobs[0].next().done)this.jobs.shift()}catch(e){console.warn('dent',e);this.jobs.shift()}}
  // once per model, while he drives off: the numbers as new, and the corners sorted along the length of the vehicle
  *ready(){const L=this.meshes();if(!L)return;const l=this.p.spec.len/2+.3;let left=WORK;for(const m of L){if(m.twin||m.bin)continue;const g=m.o.geometry,P=raw(g.attributes.position),n=g.attributes.position.count,e=m.M.elements,at=new Uint8Array(n),to=new Uint32Array(BINS+1);
      for(let i=0;i<n;i++){const k=i*P.s+P.o,x=(e[0]*P.a[k]+e[4]*P.a[k+1]+e[8]*P.a[k+2])*P.q+e[12];to[1+(at[i]=clamp((x+l)/(2*l)*BINS|0,0,BINS-1))]++;if((left-=.1)<0){left=WORK;yield}}
      for(let i=0;i<BINS;i++)to[i+1]+=to[i];const id=new Uint32Array(n),f=to.slice();for(let i=0;i<n;i++){id[f[at[i]]++]=i;if((left-=.07)<0){left=WORK;yield}}
      m.P0=P.a.slice();yield;if(g.attributes.normal){m.N0=raw(g.attributes.normal).a.slice();yield}m.at=at;m.id=id;m.bin=to}}
  *push(d){const L=this.meshes();if(!L)return;yield*this.ready();let left=WORK;const[x,y,z,dx,dy,dz,f]=d,big=this.p.spec.len>6,l=this.p.spec.len/2+.3,R=(big?.65:.42)+f*(big?.7:.5),side=Math.abs(dz)>.6,deep=!f?0:(.05+.24*f)*(big?1.2:1)*(side?.6:1),cap=big?.42:.3,far=R*1.25+.8*Math.abs(dx),b0=clamp((x-far+l)/(2*l)*BINS|0,0,BINS-1),b1=clamp((x+far+l)/(2*l)*BINS|0,0,BINS-1);
    for(const m of L){if(m.twin)continue;const g=m.o.geometry,i0=m.bin[b0],i1=m.bin[b1+1];if(i1===i0)continue;const aP=g.attributes.position,aN=g.attributes.normal,aC=m.glass?null:g.attributes._crm,P=raw(aP),N=aN&&f?raw(aN):null,C=aC?raw(aC):null,c=v1.set(x,y,z).applyMatrix4(m.I),cx=c.x,cy=c.y,cz=c.z,r=R*m.k*1.25,rr=1/(r*r);
      const e=v2.set(dx,dy,dz).transformDirection(m.I),ex=e.x,ey=e.y,ez=e.z,O=m.P0,k=deep*m.k,K=cap*m.k,u=1/m.k,pq=P.q,pi=1/pq,A=P.a;if(C&&!m.C0)m.C0=C.a.slice();const C0=m.C0;let any=false;
      for(let v=i0;v<i1;v++){const i=m.id[v],p0=i*P.s+P.o,X=O[p0]*pq,Y=O[p0+1]*pq,Z=O[p0+2]*pq,a=X-cx,h=Y-cy,w=Z-cz,al=a*ex+h*ey+w*ez,q=(a*a+h*h*.7+w*w-.85*al*al)*rr;   // what lies behind the skin goes in with it
        if(q>=1||al*u>.75){if((left-=.12)<0){left=WORK;yield}continue}if((left-=1)<0){left=WORK;yield}any=true;
        // the same place gives the same crease, so corners that belong together stay together
        const A1=(X-al*ex)*u,B1=(Y-al*ey)*u,C1=(Z-al*ez)*u,n=Math.sin(A1*13.1+B1*7.7)*Math.sin(B1*17.3-C1*9.1+1)*Math.sin(C1*15.7+A1*5.3+2),t=(1-q)*(1-q)*(1-sm(.3,.75,al*u));
        if(k){const s=k*t*(1+(side?.35:.75)*n)*(side?1+.9*sm(0,.25,al*u):1);let px=A[p0]*pq+ex*s-X,py=A[p0+1]*pq+ey*s+n*k*.18*t-Y,pz=A[p0+2]*pq+ez*s-Z;const l2=px*px+py*py+pz*pz;if(l2>K*K){const j=K/Math.sqrt(l2);px*=j;py*=j;pz*=j}A[p0]=(X+px)*pi;A[p0+1]=(Y+py)*pi;A[p0+2]=(Z+pz)*pi}
        if(N){const M=N.a,n0=i*N.s+N.o,Q=N.q,j=t*(.35+.5*f),a=M[n0]*Q+(n*1.4-ex*.2)*j,b=M[n0+1]*Q+n*.9*j,c2=M[n0+2]*Q+(-n*1.2-ez*.2)*j,L2=1/(Math.sqrt(a*a+b*b+c2*c2)||1)/Q;M[n0]=a*L2;M[n0+1]=b*L2;M[n0+2]=c2*L2}
        // the paint stays on: folds get darker, bare metal shows only along the sharp ridges; a light knock leaves a few streaks
        if(C){const hu=h*u,g=f?sm(.34,.6,n)*Math.min(1,t*3)*(.3+.4*f):Math.abs(hu)<.26?Math.min(1,t*2.6)*sm(-.1,.55,Math.sin(hu*34+n*5))*.8:0,b=f?Math.max(.45,1-Math.min(1,t*1.6)*(.12+.5*f)*(.3+.7*sm(.02,.3,-n))):1,k0=i*C.s+C.o,U=1/C.q;for(let c=0;c<3;c++)C.a[k0+c]=Math.max(C0[k0+c]*.42,C.a[k0+c]*b)*(1-g)+(.5-.02*c)*g*U}}
      if(any){if(k){m.bent=true;aP.needsUpdate=true}if(N)aN.needsUpdate=true;if(C)aC.needsUpdate=true;yield}}this.plates()}
  // number plates follow the metal behind them, and go with a lost bumper
  plates(v=this.p.veh){const s=v===this.p.veh?this.s:NEW;let I=v?.pl;if(I===undefined&&v)I=v.pl=v.body.children.find(o=>o.isInstancedMesh)||null;if(!I)return;I.userData.m0??=I.instanceMatrix.array.slice();const A=I.instanceMatrix.array,O=I.userData.m0;for(let i=0;i<I.count;i++){const o=i*16,x=O[o+12],y=O[o+13],z=O[o+14];let X=0,Z=0;for(const d of s.d){const R=(.42+d[6]*.5)*1.25,q=((x-d[0])**2*.15+(y-d[1])**2*.7+(z-d[2])**2)/(R*R);if(q<1&&d[3]*x<0){const t=(1-q)**2*(.05+.24*d[6]);X+=d[3]*t;Z+=d[5]*t}}const gone=s.off[x>0?'front':'back']>=1;for(let k=0;k<12;k++)A[o+k]=gone?0:O[o+k];A[o+12]=x+clamp(X,-.3,.3);A[o+14]=z+clamp(Z,-.2,.2)}I.instanceMatrix.needsUpdate=true}
  // colours before scratches, for the paint shop (jobs/panel.js calls clean before and rub after painting)
  clean(v=this.p.veh){/* a dent half pressed in would take its dark folds for the colour of the paint: those start again in rub */if(v===this.p.veh){this.cut_=this.jobs.length>0;this.jobs.length=0}for(const m of v?.skin||[])if(m.C0){const a=m.o.geometry.attributes._crm;raw(a).a.set(m.C0);a.needsUpdate=true;m.C0=null}}
  rub(){if(!this.s.d.length&&!this.cut_||!this.p.veh)return;this.cut_=false;this.straight();this.again()}
  straight(v=this.p.veh){for(const m of v?.skin||[])if(m.bent){const g=m.o.geometry,P=g.attributes.position,N=g.attributes.normal;raw(P).a.set(m.P0);P.needsUpdate=true;if(N&&m.N0){raw(N).a.set(m.N0);N.needsUpdate=true}m.bent=false}}
  // for the replay (replay.js): the body as it was just before the big hit, and as it is now
  before(){const v=this.p.veh;this.old=null;if(!v?.skin||this.p.spec?.two)return;this.old={v,off:{...this.s.off},star:!!this.star?.visible,n:this.fly.length};for(const m of v.skin)if(m.P0){const g=m.o.geometry.attributes;m.Pb=this.keep(m.Pb,g.position);if(g.normal)m.Nb=this.keep(m.Nb,g.normal);if(g._crm)m.Cb=this.keep(m.Cb,g._crm)}}
  keep(to,a){const A=raw(a).a;if(!to)return A.slice();to.set(A);return to}
  swap(now,v){const O=this.old;if(!O||O.v!==v||this.p.veh!==v||now===!O.shown)return;O.shown=!now;if(!now)while(this.jobs.length)this.slice();for(const m of v.skin)if(m.Pb){const g=m.o.geometry.attributes;for(const[k,b,n]of[['position','Pb','Pn'],['normal','Nb','Nn'],['_crm','Cb','Cn']]){if(!m[b])continue;if(!now)m[n]=this.keep(m[n],g[k]);raw(g[k]).a.set(now?m[n]:m[b]);g[k].needsUpdate=true}}
    if(this.star){if(!now)O.st=this.star.visible;this.star.visible=now?O.st:O.star}for(const f of this.fly)f.o.visible=now;for(const k in v.parts||{}){const q=v.parts[k];if(q?.mesh){if(!now)q.vis=q.mesh.visible;q.mesh.visible=now?q.vis:(O.off[k]||0)<1}}}
  // the shared model back to new, before another vehicle of the kind uses it
  restore(v=this.p.veh){if(v===this.p.veh)this.jobs.length=0;this.straight(v);this.clean(v);if(v?.parts)for(const k in v.parts)this.back(v,k);if(this.star)this.star.visible=false;if(v?.dust)for(const[m,c]of v.dust)m.color.copy(c);this.shade=0}
  again(){const v=this.p.veh;if(!v)return;const go=()=>{if(this.p.veh!==v)return;for(const d of this.s.d)this.press(d);const self=this;this.jobs.push((function*(){for(const k in self.s.off){const q=yield*self.cut(k);if(q&&self.s.off[k]>=1)q.mesh.visible=false}self.plates();yield*self.crackShow();self.dust()})())};const some=this.s.d.length||this.s.crack||this.s.dirt||Object.keys(this.s.off).length,all=()=>{if(some)go();else if(this.p.veh===v&&!this.p.spec?.two)this.jobs.push(this.ready())};if(v.ready)all();else{const f=v.onready;v.onready=()=>{f?.();all()}}}
  // ---- bumpers and mirrors: their triangles become a piece of their own when they come loose
  *cut(k){let left=WORK;yield*this.ready();const v=this.p.veh,L=this.meshes(),s=this.p.spec;if(!L||s.two)return null;const S=v.parts??={};if(S[k])return S[k].mesh?S[k]:null;const l=s.len/2,w=s.wid/2,mir=k[0]==='m',y0=mir?.75:.12,y1=mir?Math.min(1.35,s.hgt*.78):s.hgt>2.5?.85:.62,zone=MIRROR[this.p.type],want=(x,y,z)=>mir&&zone?(k==='mirR'?z:-z)>zone[1]&&y>zone[0]&&x>(zone[2]??-.2)&&x<(zone[3]??l*.75):mir?(k==='mirR'?z>w-.13:z<-w+.13)&&x>-.2&&x<l*.75&&y>y0&&y<y1:(k==='front'?x>l-.42:x<-l+.42)&&y>y0&&y<y1;let best=null;
    const h=l+.3,lo=clamp(((mir?-.2:k==='front'?l-.42:-l-9)+h)/(2*h)*BINS|0,0,BINS-1),hi=clamp(((mir?zone?.[3]??l*.75:k==='front'?l+9:-l+.42)+h)/(2*h)*BINS|0,0,BINS-1),Q=[0,0,0],O=m=>m.at||L.find(q=>q.at&&q.o.geometry.attributes.position===m.o.geometry.attributes.position)?.at;
    for(const m of L){if(m.glass)continue;const g=m.o.geometry,I=g.index?.array,at=O(m);if(!I||!at)continue;const P=raw(g.attributes.position),e=m.M.elements,F=new Uint8Array(I.length/3);let cx=0,cy=0,cz=0,nb=0;
      for(let i=0;i<I.length;i+=3){const b=at[I[i]];if(b<lo||b>hi){if((left-=.05)<0){left=WORK;yield}continue}if((left-=.5)<0){left=WORK;yield}let ok=true,X=0,Y=0,Z=0;for(let j=0;j<3&&ok;j++){const o=I[i+j]*P.s+P.o,x=P.a[o]*P.q,y=P.a[o+1]*P.q,z=P.a[o+2]*P.q;Q[0]=e[0]*x+e[4]*y+e[8]*z+e[12];Q[1]=e[1]*x+e[5]*y+e[9]*z+e[13];Q[2]=e[2]*x+e[6]*y+e[10]*z+e[14];X+=Q[0]/3;Y+=Q[1]/3;Z+=Q[2]/3;if(!want(Q[0],Q[1],Q[2]))ok=false}if(ok){F[i/3]=1;nb+=3;cx+=X;cy+=Y;cz+=Z}}
      if(nb>(best?.nb||(mir?30:90)))best={m,F,nb,c:[cx,cy,cz].map(q=>q/(nb/3))}}
    if(best){const I=best.m.o.geometry.index.array,B=new I.constructor(best.nb),A=new I.constructor(I.length-best.nb);let a=0,b=0;for(let i=0;i<I.length;i+=3){const T=best.F[i/3]?B:A;let n=T===B?b:a;T[n++]=I[i];T[n++]=I[i+1];T[n++]=I[i+2];if(T===B)b=n;else a=n;if((left-=.08)<0){left=WORK;yield}}best.A=new THREE.BufferAttribute(A,1);best.B=new THREE.BufferAttribute(B,1)}
    if(!best){S[k]={mesh:null};return null}const{m,A,B,c}=best,g=m.o.geometry,q=new THREE.BufferGeometry;for(const n in g.attributes)q.setAttribute(n,g.attributes[n]);q.setIndex(B);const old=g.index;g.setIndex(A);const mesh=new THREE.Mesh(q,m.o.material),hang=new THREE.Group;hang.name='loose';mesh.castShadow=false;mesh.receiveShadow=true;mesh.frustumCulled=false;const a=v1.set(c[0],c[1],c[2]).applyMatrix4(m.I).clone();hang.position.copy(a);mesh.position.copy(a).negate();hang.add(mesh);m.o.add(hang);
    return S[k]={mesh,hang,home:a,old,from:m,c,axis:v2.set(0,0,1).transformDirection(m.I).clone(),up:new THREE.Vector3(1,0,0).transformDirection(m.I)}}
  back(v,k){const q=v.parts[k];if(q?.mesh){const g=q.from.o.geometry,A=g.index,B=q.mesh.geometry.index,all=new(g.attributes.position.count>65535?Uint32Array:Uint16Array)(A.count+B.count);all.set(A.array);all.set(B.array,A.count);g.setIndex(new THREE.BufferAttribute(all,1));q.hang.removeFromParent()}delete v.parts[k]}
  loosen(k,f){const self=this;this.jobs.push(self.loose_(k,f))}
  *loose_(k,f){const s=this.s,o=s.off[k]||0;if(o>=1)return;if(!(yield*this.cut(k)))return;s.off[k]=Math.min(1,o+f*.9);if(s.off[k]>=.85)this.fall(k);else this.G.emit('part',{x:this.p.pos.x,y:this.p.pos.y,z:this.p.pos.z,kind:'loose',force:f})}
  // it drops off, hops along the road and lies there for a while
  fall(k){const v=this.p.veh,q=v?.parts?.[k],p=this.p;this.s.off[k]=1;if(!q?.mesh||!q.mesh.visible)return;q.mesh.updateWorldMatrix(true,false);const G0=q.mesh.geometry,I0=G0.index,g2=new THREE.BufferGeometry,to=new Map,ix=[];for(let i=0;i<I0.count;i++){const a=I0.getX(i);if(!to.has(a))to.set(a,to.size);ix.push(to.get(a))}for(const n in G0.attributes){const a=G0.attributes[n],b=new THREE.BufferAttribute(new a.array.constructor(to.size*a.itemSize),a.itemSize,a.normalized);for(const[f,t]of to)for(let c=0;c<a.itemSize;c++)b.setComponent(t,c,a.getComponent(f,c));g2.setAttribute(n,b)}g2.setIndex(ix);const m=new THREE.Mesh(g2,q.mesh.material);const o=new THREE.Group;q.hang.getWorldPosition(o.position);m.matrixAutoUpdate=false;m.matrix.copy(q.mesh.matrixWorld).premultiply(m1.makeTranslation(-o.position.x,-o.position.y,-o.position.z));m.frustumCulled=false;o.add(m);p.scene.add(o);q.mesh.visible=false;this.plates();
    const s=Math.sin(p.h),e=Math.cos(p.h);this.fly.push({o,m,vx:s*p.v*.6+rnd(-1,1),vz:e*p.v*.6+rnd(-1,1),vy:rnd(1.2,2.4),w:rnd(-6,6),t:0,y:o.position.y,done:false});if(this.fly.length>2)this.drop(0);this.G.emit('part',{x:o.position.x,y:o.position.y,z:o.position.z,kind:k[0]==='m'?'mirror':'bumper',force:.8});this.touch()}
  drop(i){const f=this.fly.splice(i,1)[0];f.o.removeFromParent();f.m.geometry.dispose()}
  // ---- cracked windscreen: one small picture on the glass
  crackMake(){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.strokeStyle='#fff';let k=5;const R=()=>(k=k*16807%2147483647)/2147483647;const A=[];for(let i=0;i<13;i++)A.push(i/13*6.283+R()*.3);for(const a of A){let x=128,y=128,h=a;g.lineWidth=2.2;g.globalAlpha=.95;g.beginPath();g.moveTo(x,y);const n=4+R()*6|0;for(let j=0;j<n;j++){h+=(R()-.5)*.45;x+=Math.cos(h)*14;y+=Math.sin(h)*14;g.lineTo(x,y)}g.stroke()}for(const r of[14,30,52]){g.lineWidth=1.4;g.globalAlpha=.75;g.beginPath();A.forEach((a,i)=>{const q=r*(.8+R()*.4);g[i?'lineTo':'moveTo'](128+Math.cos(a)*q,128+Math.sin(a)*q)});g.closePath();g.stroke()}const t=new THREE.CanvasTexture(c);this.star=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:t,transparent:true,opacity:.8,depthWrite:false,side:THREE.DoubleSide,forceSinglePass:true,polygonOffset:true,polygonOffsetFactor:-4}));this.star.renderOrder=6;this.star.frustumCulled=false}
  *crackShow(){const v=this.p.veh,s=this.s,sp=this.p.spec;if(!s.crack||!sp||sp.two||!v?.ready){if(this.star)this.star.visible=false;return}
    this.star??this.crackMake();
    const st=this.star;st.visible=false;const a=v.pane??=yield*this.pane();if(!a.length||this.p.veh!==v)return;this.wrapOf(v).add(st);st.position.set(a[0],a[1],a[2]);st.quaternion.setFromUnitVectors(v1.set(0,0,1),v2.set(a[3],a[4],a[5]));const z=(s.crack>1?1:.6)*Math.min(.9,sp.hgt*.4);st.scale.set(z,z,1);st.visible=true}
  // where the windscreen is: a line from ahead, looked for once per model. [ahead, up, right, and which way the glass faces]
  *pane(){const sp=this.p.spec,oy=sp.hgt*.76,oz=sp.wid*.16;let best=-9,out=[],left=500;for(const m of this.meshes()||[]){if(!m.glass)continue;const I=m.o.geometry.index,P=m.o.geometry.attributes.position,e=m.M.elements,y=[0,0,0],z=[0,0,0],x=[0,0,0];if(!I)continue;for(let i=0;i<I.count;i+=3){if(--left<0){left=500;yield}for(let j=0;j<3;j++){const q=I.getX(i+j),a=P.getX(q),b=P.getY(q),c=P.getZ(q);x[j]=e[0]*a+e[4]*b+e[8]*c+e[12];y[j]=e[1]*a+e[5]*b+e[9]*c+e[13];z[j]=e[2]*a+e[6]*b+e[10]*c+e[14]}
        const d=(y[1]-y[0])*(z[2]-z[0])-(y[2]-y[0])*(z[1]-z[0]);if(Math.abs(d)<1e-9)continue;const u=((oy-y[0])*(z[2]-z[0])-(y[2]-y[0])*(oz-z[0]))/d,w=((y[1]-y[0])*(oz-z[0])-(oy-y[0])*(z[1]-z[0]))/d;if(u<0||w<0||u+w>1)continue;const X=x[0]+u*(x[1]-x[0])+w*(x[2]-x[0]);if(X<=best)continue;best=X;v1.set(x[1]-x[0],y[1]-y[0],z[1]-z[0]).cross(v2.set(x[2]-x[0],y[2]-y[0],z[2]-z[0])).normalize();if(v1.x<0)v1.negate();out=[X+v1.x*.012,oy+v1.y*.012,oz+v1.z*.012,v1.x,v1.y,v1.z]}}return out}
  wrapOf(v){let g=null;for(const c of v.body.children)if(c!==v.hold&&c.getObjectByName?.('body'))g=c;return g||v.body}
  // ---- dust on the paint
  dust(){const v=this.p.veh;if(!v?.ready)return;const k=Math.round(this.s.dirt*8)/8;if(k===(this.shade||0)&&v.dusted===k)return;if(!v.dust){v.dust=new Map;for(const m of this.meshes()||[])if(!m.glass&&m.o.material.color)v.dust.set(m.o.material,m.o.material.color.clone())}for(const[m,c]of v.dust)m.color.setRGB(c.r*(1-.2*k),c.g*(1-.31*k),c.b*(1-.46*k));this.shade=v.dusted=k}
  // ---- once per step
  tick(dt){const p=this.p,s=this.s,G=this.G,sp=p.spec;this.t+=dt;if(this.jobs.length)this.slice();
    for(let i=this.fly.length;i--;){const f=this.fly[i],o=f.o.position;f.t+=dt;if(!f.done){f.vy-=9.8*dt;o.x+=f.vx*dt;o.z+=f.vz*dt;o.y+=f.vy*dt;f.o.rotation.y+=f.w*dt;f.o.rotation.x+=f.w*.3*dt;const g=p.w.height(o.x,o.z,o.y+.6);if(g===null||p.w.inside(o.x,o.y+.3,o.z)){f.vx=f.vz=0}if(g!==null&&o.y<g+.12){o.y=g+.12;f.vy=f.vy<-1.4?-f.vy*.35:0;f.vx*=.6;f.vz*=.6;f.w*=.5;if(!f.vy&&Math.hypot(f.vx,f.vz)<.1){f.done=true;f.o.rotation.x=0}}}if(f.t>50||(o.x-p.pos.x)**2+(o.z-p.pos.z)**2>6400)this.drop(i)}
    if(!sp){if(this.fix)this.stop();return}const V=Math.abs(p.v);
    // loose parts rattle, and give up on a bad road
    for(const k in s.off){const l=s.off[k],q=p.veh?.parts?.[k];if(!q?.mesh||l>=1)continue;const a=(l*.22+Math.sin(p.rough*5.1)*.05*Math.min(1,V/6)*(p.on?1:2));q.hang.quaternion.setFromAxisAngle(q.axis,k==='front'?-a:a);if(V>4&&Math.random()<dt*l*(p.on?.012:.05))this.fall(k)}
    if((this.pt-=dt)>0)return;const T=.25;this.pt=T;
    // smoke from the bonnet
    if(s.hp<.6&&sp.kind!=='cycle'&&!p.crash.roll.lying){const f=sp.kind==='bus'||sp.kind==='truck'||sp.two?sp.len*(sp.two?.05:.46):sp.kind==='auto'?-sp.len*.4:sp.len*.36;if(s.hp<.35||Math.random()<(.6-s.hp)*3)G.life?.puff?.(p.pos.x+Math.sin(p.h)*f,p.pos.y+(sp.two?.6:.95),p.pos.z+Math.cos(p.h)*f,s.hp<.38?'smoke':'steam',s.hp<.3?2:1)}
    // dust and thorns off the road, the river takes the dust away
    const wet=p.wet?.h||0;if(wet>.12&&s.dirt>.3){s.dirt=Math.max(0,s.dirt-.09);if(s.dirt<.31){s.dirt=0;G.emit('say','Washed clean in the Tinau. Free car wash!',3)}this.dirty=true;this.dust()}else if(!p.on&&V>3&&wet<.05){const m=V*T;if(s.dirt<1){s.dirt=Math.min(1,s.dirt+m/(G.jobs?.fit?.has('flaps')?1800:900));this.dust();this.dirty=true}if(this.own!==null&&!s.flat&&!G.jobs?.active&&Math.random()<m/6000)this.puncture()}
    this.sign();   // parts come loose a moment after the hit
    if((this.puts+=T)>6){this.puts=0;this.save()}
    this.repair(T,V)}
  // ---- putting it right
  stop(){this.fix=0;this.busy=false;this.G.ui?.action?.('_fix',null)}
  tyreShop(){const l=this.G.life,p=this.p;if(!l?.id)return false;const g=l.geo[l.id.tyres];for(const L of p.near.list)for(const b of L.polys)if(b.it?.g===g)return true;return false}
  repair(T,V){const s=this.s,G=this.G,U=G.ui,p=this.p,need=s.flat||s.hp<.62||s.wob>.3||Math.abs(s.pull)>.3||Object.values(s.off).some(v=>v<1&&v>.3)||this.bad>=.16&&!s.mended;if(!U?.action)return;
    if(this.busy){this.left-=T;if(V>.6){this.busy=false;G.emit('say','Hey, wait! It is not ready yet.',2.5);return}if(Math.random()<.5)G.emit('part',{x:p.pos.x,y:p.pos.y,z:p.pos.z,kind:'tool',force:.4});if(this.left<=1.6&&!this.done)this.mend();if(this.left<=0){this.busy=false;const J=G.jobs;if(this.pay&&J){J.pay?.(-this.pay)}G.emit('say',this.pay?'Tyre wala: "Pakka! Like new. Ride well, bhai."':this.bad<.16?'Tok! Dents out, parts tight. Good as before, almost.':'Better! Wire, tape and a bit of luck. The rest is for the garage.',3.5);G.emit('fixed',{});this.touch();this.save();this.stop()}return}
    if(!need||V>.4||p.crash.roll.lying){if(this.fix){this.stop()}this.still=0;return}if((this.still=(this.still||0)+T)<.7)return;const shop=this.tyreShop()&&(G.jobs?.save?.d.money||0)>=30,label=shop?'Tyre wala: mend it, Rs 30':s.flat?'Mend the tyre':'Fix it by the road';if(this.fix===label)return;this.fix=label;U.action('_fix',label,()=>{if(this.busy)return;this.pay=shop?30:0;this.busy=true;this.done=false;this.left=shop?2.5:3.5;U.action('_fix',null);this.fix=0;G.emit('say',s.flat?'Tok tok... off with the tyre...':'Tok tok tok...',2)},'wrench')}
  // the moment one sees it: dents knocked out, loose parts tight, glass taped, the dirt wiped off
  mend(){const s=this.s,G=this.G,p=this.p.pos,all=this.pay,h=this.p.h,l=this.p.spec.len*.4;this.done=true;this.restore();s.flat=0;s.lamp=0;s.dirt=0;s.mended=1;s.wob*=all?0:.25;s.pull*=all?0:.25;s.hp=Math.max(s.hp,all?1:.92);s.crack=all?0:Math.max(0,s.crack-1);for(const k in s.off)if(all||s.off[k]<1)delete s.off[k];
    s.d=all?[]:s.d.filter(d=>d[6]>0).sort((a,b)=>b[6]-a[6]).slice(0,2).map(d=>{const q=d.slice();q[6]=r2(q[6]*.3);return q});this.plates();this.again();this.dirty=true;this.sign();G.life?.puff?.(p.x+Math.sin(h)*l,p.y+.6,p.z+Math.cos(h)*l,'dust',7);G.life?.puff?.(p.x+Math.sin(h)*l,p.y+.8,p.z+Math.cos(h)*l,'spark',6);G.emit('part',{x:p.x,y:p.y,z:p.z,kind:'bumper',force:.7})}
  // what the garage asks for making everything new
  get price(){const b=this.bad;return b<.02&&this.s.dirt<.15?0:Math.max(10,Math.round((this.p.spec?.two?90:this.p.spec?.len>6?420:260)*b/10+1)*10)}
  renew(){this.restore();this.s=fresh();this.plates();this.dirty=true;if(this.G.jobs)this.G.jobs.painted=null;this.sign();this.save()}
  // the small sign beside the speed: nothing, yellow, red
  sign(){const b=this.p.spec?this.bad:0,k=b<.16?'':b<.45?'y':'r';if(k===this.shown&&this.el)return;this.shown=k;if(!this.el){const h=document.querySelector('#spd');if(!h)return;this.el=document.createElement('i');this.el.id='cond';this.el.style.cssText='position:absolute;left:100%;top:50%;transform:translate(5px,-50%);width:22px;height:22px;border-radius:50%;display:grid;place-items:center;color:#1a1536';this.el.innerHTML=WRENCH;h.append(this.el)}this.el.hidden=!k;this.el.style.display=k?'grid':'none';this.el.style.background=k==='r'?'#ff6b57':'#ffd166'}
}
