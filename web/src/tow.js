// Pushing a car by hand and pulling one on a rope. The moved vehicle is an ordinary loose one of crash.js, so it bumps into things like any other.
import * as THREE from 'three';
import {SPECS} from './specs.js';
import {Vehicles} from './vehicles.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,wrap=a=>a-Math.round(a/6.28318531)*6.28318531,L=3.3,RINGS=12,SIDES=4;
export class Tow{
  constructor(p){this.p=p;this.G=p.G;this.o=null;this.t=0;this.still=0;this.pushT=0;this.far=0;this.board='';const G=this.G;for(const e of['exit','enter','mode'])G.on(e,()=>{if(this.o)this.cut();this.offer(null)})}
  spec(o){return SPECS[Vehicles.type(this.p.w.obj[o.k].name)]}
  // left and parked vehicles near the player, four or three wheels, standing on them
  each(f){const p=this.p,C=p.crash,W=p.w,go=o=>{if(!C.light(o)||Math.abs(o.tip||0)>.3||Math.abs(o.x-p.pos.x)+Math.abs(o.z-p.pos.z)>16||Math.abs(o.y-p.pos.y)>1.2)return;const s=this.spec(o);if(s&&!s.two)f(o,s)};for(const o of W.extra)go(o);for(const o of p.near.recs)if(!W.taken.has(o.id))go(o)}
  body(o){const C=this.p.crash;return o.body||C.free(o,C.asRec(o))}
  // ---- the rope
  rear(){const p=this.p,l=p.spec.len/2;return[p.pos.x-Math.sin(p.h)*l,p.pos.z-Math.cos(p.h)*l]}
  find(){const p=this.p,[X,Z]=this.rear(),m=p.spec.mass*3;let best=3.6,hit=null;this.each((o,s)=>{if(s.mass>m)return;const h=o.r+Math.PI/2;for(const k of[1,-1]){const x=o.x+Math.sin(h)*k*s.len/2-X,z=o.z+Math.cos(h)*k*s.len/2-Z,d=Math.hypot(x,z);if(d<best&&x*Math.sin(p.h)+z*Math.cos(p.h)<.3){best=d;hit={o,k}}}});return hit}
  offer(label,fn){if(this.board===(label||''))return;this.board=label||'';this.G.ui?.action?.('tow',label,fn,'rope')}
  tie(o,k){const b=this.body(o);this.o=b.o;this.k=k;this.far=0;this.G.emit('part',{x:o.x,y:o.y,z:o.z,kind:'tool',force:.4});this.G.emit('say','Tied. Pull away slowly.',2.5);this.G.emit('tow',b.o)}
  cut(why){const o=this.o;this.o=null;if(this.mesh)this.mesh.visible=false;if(o?.body)o.body.tow=0;if(why)this.G.emit('say',why,3);if(o)this.G.emit('tow',null)}
  // once per step, before the loose things move (crash.js)
  tick(dt){const p=this.p,G=this.G,s=p.spec;if(p.crash.list.length)for(const b of p.crash.list)if(b.tow)b.tow=0;
    if((this.t-=dt)<0){this.t=.25;this.still=s&&!s.two&&Math.abs(p.v)<.5?this.still+.25:0;if(this.o)this.offer(Math.abs(p.v)<1.5?'Untie the rope':null,()=>{this.cut();this.offer(null);this.still=-1.5});else{const f=this.still>1.2&&(!G.jobs?.active||G.jobs.active.tows)?this.find():null;this.offer(f?'Tie the rope: '+this.spec(f.o).label:null,()=>{const q=this.find();if(q)this.tie(q.o,q.k);this.offer(null)})}}
    if(this.o)this.pull(dt);if(p.mode==='walk')this.hands(dt);else this.push=0}
  pull(dt){const p=this.p,o=this.o;if(!p.w.extra.includes(o)||!p.spec)return this.cut();const b=this.body(o),f=Math.sin(b.h),e=Math.cos(b.h),k=this.k,[X,Z]=this.rear(),x=X-b.x-f*k*b.hl,z=Z-b.z-e*k*b.hl,d=Math.hypot(x,z)||1,nx=x/d,nz=z/d,pf=Math.sin(p.h),pe=Math.cos(p.h),a=pf*nx+pe*nz;b.tow=1;b.still=0;b.pin=0;this.d=d;
    if(Math.abs(o.tip||0)>.6)return this.cut('It fell over. The rope is off.');
    if(d>L){const rel=p.v*a-(b.vx*nx+b.vz*nz)+Math.min(3,(d-L)*5);if(rel>0){const J=rel/(1/p.spec.mass+1/b.m);b.vx+=nx*J/b.m;b.vz+=nz*J/b.m;p.v-=a*J/p.spec.mass}}
    // somebody sits at the wheel: he brakes when the rope hangs loose, and steers after you
    const v=(b.vx*f+b.vz*e)*k;if(d<L-.5&&v>p.v*.9){const q=Math.max(0,1-3.5*dt);b.vx*=q;b.vz*=q}
    b.w=clamp(Math.max(0,v)*Math.sin(wrap(Math.atan2(nx,nz)-(k>0?b.h:b.h+Math.PI)))*1.5/Math.max(2.4,b.hl*1.6),-1.6,1.6);this.far=d>L+2.4?this.far+dt:0;if(d>L+6||this.far>.8)return this.cut('Phat! The rope broke. Back up and tie it again.')}
  // ---- by hand: on foot, against the nose or the tail, the stick held towards it
  hands(dt){const p=this.p,c=this.G.ctl,m=Math.hypot(c.x,c.y);let hit=null;if(m>.5&&!p.air&&p.stun<=0&&p.tumble<=0&&!(p.swim>.5)&&!this.G.moves?.busy){const a=c.cam+Math.atan2(-c.x,c.y),ax=Math.sin(a),az=Math.cos(a);this.each((o,s)=>{if(s.mass>2100)return;const h=o.r+Math.PI/2,f=Math.sin(h),e=Math.cos(h),dx=p.pos.x-o.x,dz=p.pos.z-o.z,al=dx*f+dz*e,la=dx*e-dz*f,k=al>0?-1:1,hl=p.w.obj[o.k].half[0]*o.s;if(Math.abs(al)<hl-.6||Math.abs(al)>hl+.75||Math.abs(la)>s.wid/2+.1||(ax*f+az*e)*k<.8)return;hit={o,s,k,la,al,hl,f,e,turn:(ax*e-az*f)*k}})}
    if(!hit){this.pushT=0;this.push=0;return}this.at=hit;this.kh=Math.atan2(hit.f*hit.k,hit.e*hit.k);this.go=Math.max(0,((hit.o.body?.vx||0)*hit.f+(hit.o.body?.vz||0)*hit.e)*hit.k+clamp((Math.abs(hit.al)-hit.hl-.47)*7,-.7,1.6));/* at arm's length: the body never sinks into the metal */{const w=hit.hl+.46-Math.abs(hit.al),q=w>0?Math.min(w,2.5*dt+Math.max(0,w-.2)):0;p.pos.x-=hit.f*hit.k*q;p.pos.z-=hit.e*hit.k*q}this.push=1;if((this.pushT+=dt)<.12)return;const b=this.body(hit.o),f=Math.sin(b.h),e=Math.cos(b.h),k=hit.k,v=(b.vx*f+b.vz*e)*k,top=clamp(1500/hit.s.mass,.75,1.7)*(c.run?1.15:.85);b.tow=1;b.still=0;b.pin=0;this.push=1;this.kh=b.h+(k<0?Math.PI:0);
    if(v<top){const q=Math.min(top-v,(v<.5?2600:1500)/hit.s.mass*dt);b.vx+=f*k*q;b.vz+=e*k*q}
    // from the left corner it goes to the right
    b.w=clamp(-hit.la*.35+hit.turn*.9,-.5,.5)*Math.max(0,v)*k*(k>0?1:-1);this.moved=(this.moved||0)+Math.max(0,v)*dt;if(this.last!==b.o){this.last=b.o;this.moved=0}}
  // ---- the picture of the rope: one small mesh, only while it is tied
  frame(){const o=this.o,p=this.p;if(!o||!p.spec||this.G.replay?.on){if(this.mesh)this.mesh.visible=false;return}
    let m=this.mesh;if(!m){const g=new THREE.BufferGeometry,I=[];g.setAttribute('position',new THREE.BufferAttribute(new Float32Array((RINGS+1)*SIDES*3),3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array((RINGS+1)*SIDES*3),3).setUsage(THREE.DynamicDrawUsage));for(let i=0;i<RINGS;i++)for(let j=0;j<SIDES;j++){const a=i*SIDES+j,b=i*SIDES+(j+1)%SIDES;I.push(a,b,a+SIDES,b,b+SIDES,a+SIDES)}g.setIndex(I);m=this.mesh=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0xd9a441,roughness:.95,side:THREE.DoubleSide}));m.frustumCulled=false;p.scene.add(m)}
    m.visible=true;const h=o.r+Math.PI/2,hl=this.spec(o).len/2,R=p.root,r=R.rotation.y,l=p.spec.len/2-.1,ax=R.position.x-Math.sin(r)*l,ay=R.position.y+.42,az=R.position.z-Math.cos(r)*l,bx=o.x+Math.sin(h)*this.k*(hl-.1),by=o.y+.42,bz=o.z+Math.cos(h)*this.k*(hl-.1),d=Math.hypot(bx-ax,bz-az)||1,sag=Math.min(.36,Math.sqrt(Math.max(0,L+.25-d))*.4),sx=(bz-az)/d,sz=-(bx-ax)/d,P=m.geometry.attributes.position,N=m.geometry.attributes.normal,A=P.array,B=N.array;m.position.set(ax,ay,az);
    for(let i=0,n=0;i<=RINGS;i++){const u=i/RINGS,y=(by-ay)*u-sag*4*u*(1-u);for(let j=0;j<SIDES;j++,n+=3){const q=j*1.5708,c=Math.cos(q),w=Math.sin(q);B[n]=sx*c;B[n+1]=w;B[n+2]=sz*c;A[n]=(bx-ax)*u+sx*c*.022;A[n+1]=y+w*.022;A[n+2]=(bz-az)*u+sz*c*.022}}P.needsUpdate=N.needsUpdate=true}
}
