// The Tinau: bed, water, stones, plants, splashes. Its ground, level and current come in pieces of 512 m from public/data/river/{i}.bin, i = floor(z/512) (tools/make_river.py, make_river_long.py); near(x,z) loads and drops them.
// The light that is focused on the bed, and the way rings spread from a splash, follow "Sierra Water" by Rehan (MIT, see docs/credits_river.md), made much lighter for phones.
//
// For the other parts: depth(x,z) metres of water there (0 or less = dry) · level(x,z) height of the water, null where there is none · flow(x,z,out) current in m/s
// splash(x,z,size) a splash of any size, 0.1 a step .. 3 a fall from the sky · wading = water round the player's legs in metres · G.weather.rain (0..1) brings rings, and higher, browner water
import {RU,ROOF} from './roofs.js';
import {Swim,DEEP} from './swim.js';
import * as THREE from 'three';
// X0..X1 = the strip that holds the river; the tables for the shaders have room for all five pieces, ZT = their north end
const X0=-512,X1=-48,ZT=-1536,NZ=5,PZ=512,WX=X1-X0,TILT=.0108,BASE=3.3,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,sm=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)},damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));
const hash=(a,b,c=0)=>{let h=Math.imul(a+7919*c,374761393)^Math.imul(b+104729*c,668265263);h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
// bridge piers in the bed: x, z (turned with the bridge), half sizes; measured by the landmarks part
export const PIERS=[[-315.09,-248.54],[-277.47,-244.88],[-239.45,-241.19],[-199.19,-237.27],[-159.07,-233.37]].map(([x,z])=>({x,z,c:.9953,n:-.0968,hx:.8,hz:2}));
const WASH=[-285,-222,6.5,8.5];   // people wash clothes here: no stones, no driftwood
// ---- what everything standing in the water needs to know. rvT: level and ground above a sloping plane, current x, z. rvN: slope of ripples, focused light, froth
export const WET=`
uniform sampler2D rvT,rvN;uniform vec4 rvK;uniform vec4 rvG;uniform vec3 rvS;
vec4 rvAt(vec2 p){vec4 r=textureLod(rvT,(p-vec2(${X0}.,${ZT}.))*rvG.xy+rvG.zw,0.);r.xy+=${BASE}-${TILT}*p.y;r.x+=rvK.y;return r;}
bool rvIn(vec2 p){return p.x<${X1}.;}
// light gathered by the ripples: two moving layers, the darker of the two wins
float rvLight(vec2 p,float t){return min(texture2D(rvN,p*.33+vec2(.030,.052)*t).b,texture2D(rvN,vec2(p.y,-p.x)*.29+vec2(-.041,.023)*t+.37).b);}
// how far the picture of the bed is pushed aside by the ripples above it
vec2 rvBend(vec3 p,float d){vec2 s=texture2D(rvN,p.xz*.31+vec2(.035,-.11)*rvK.x).rg-.5;return s*min(d,.7)*.62;}
void rvWet(vec3 p,float n,float far,inout vec3 c,inout float ro){vec4 r=rvAt(p.xz);float d=r.x-p.y;if(d<-.4||r.x-r.y<-1.)return;
  float w=smoothstep(-.13-.12*n,-.015,d);c*=mix(vec3(1.),vec3(.44,.42,.40),w);ro=mix(ro,.24,w*.85);
  if(d>0.){vec3 V=normalize(cameraPosition-p);float vy=sqrt(1.-(1.-V.y*V.y)*.565),path=d*(1.15+1./vy);c*=exp(-path*mix(vec3(.50,.23,.29),vec3(2.2,2.7,4.2),rvK.z));
    float k=smoothstep(.015,.22,d)*exp(-d*.55)*(1.-smoothstep(28.,75.,far))*rvS.z*(1.-rvK.z);if(k>.01)c*=1.+k*(rvLight(p.xz-rvS.xy*d,rvK.x)*3.1-.62);}}
`;
const NONE={st:[],gr:[]},SOW={M:new THREE.Matrix4,Q:new THREE.Quaternion,E:new THREE.Euler,P:new THREE.Vector3,Z:new THREE.Vector3};
export class River{
  constructor(world){this.w=world;const q=world.q;this.low=q.low;this.weak=q.low&&!q.shadow;this.high=!q.low&&q.shadow>2048;this.data=null;this.wading=0;this.rise=0;this.storm=0;this.piers=PIERS;
    const one=(a,T=THREE.UnsignedByteType)=>{const t=new THREE.DataTexture(a,1,1);t.needsUpdate=true;return t};
    // rvK: time, rise of the water, how brown it is, rain. rvS: how the sun's rays lean in the water (x, z), strength
    this.u={rvT:{value:one(new Uint8Array([0,255,0,0]))},rvN:{value:null},rvK:{value:new THREE.Vector4(0,0,0,0)},rvG:{value:new THREE.Vector4(1/WX,1/(NZ*PZ),0,0)},rvS:{value:new THREE.Vector3(0,0,1)},rvE:{value:Array.from({length:this.weak?4:this.low?6:12},()=>new THREE.Vector4(0,0,99,0))},rvM:{value:one(new Uint8Array([0,0,0,0]))}};
    this.ev=0;this.pieces=new Map;this.asked=new Set;this.big=[];this.jobs=new Map;this.cells=new Map;this.group=new THREE.Group;world.scene.add(this.group);this.tmp={x:0,z:0}}
  // one square picture that repeats: r,g = slope of ripples, b = light they focus on the bed, a = froth. Drawn once by the graphics chip
  bake(R,only){const n=this.weak?256:512,rt=new THREE.WebGLRenderTarget(n,n,{depthBuffer:false,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter,wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping});rt.texture.anisotropy=this.low?2:8;
    // waves that fit the square a whole number of times
    let s=5;const r=()=>(s=(s*16807)%2147483647)/2147483647,W=[];while(W.length<26){const i=W.length,m=i<8?1.5+r()*2:i<17?3.5+r()*3.5:7+r()*8,a=r()*6.283,x=Math.round(Math.cos(a)*m),z=Math.round(Math.sin(a)*m*1.15);if(!x&&!z)continue;const k=Math.hypot(x,z);W.push(`vec4(${x}.,${z}.,${(r()*6.283).toFixed(3)},${(1/k**1.55*(.6+.8*r())).toFixed(4)})`)}
    const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),this.bakeM??=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,vertexShader:'in vec3 position;out vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`precision highp float;in vec2 u;out vec4 o;const vec4 W[26]=vec4[26](${W});
vec2 h2(vec2 p,float n){p=mod(p,n);return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
// slope and curvature of the first n waves
void wave(vec2 p,int n,out vec2 g,out vec3 H){g=vec2(0.);H=vec3(0.);for(int i=0;i<n;i++){vec2 k=W[i].xy*6.2831853;float a=dot(k,p)+W[i].z,A=W[i].w;g+=k*cos(a)*A;H-=vec3(k.x*k.x,k.x*k.y,k.y*k.y)*sin(a)*A;}}
float cells(vec2 p,float n){p*=n;vec2 i=floor(p),f=p-i;float a=9.,b=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),d=g+h2(i+g,n)-f;float q=dot(d,d);if(q<a){b=a;a=q;}else b=min(b,q);}return sqrt(b)-sqrt(a);}
void main(){vec2 g;vec3 H;wave(u,26,g,H);vec2 sl=clamp(g*.055,-.5,.5)+.5;
  // follow the ray that arrives here back to the surface, then ask how much it was squeezed (Sierra Water: regularised focal area)
  float L=.0026;vec2 q=u;for(int i=0;i<5;i++){wave(q,17,g,H);q=u-L*g;}wave(q,17,g,H);vec3 J=vec3(1.+L*H.x,L*H.y,1.+L*H.z);float det=J.x*J.z-J.y*J.y,tr=J.x*J.x+2.*J.y*J.y+J.z*J.z,v=.012;float f=1./sqrt(det*det+v*(tr+v));
  float c=clamp(f*.17,0.,1.);
  float e=1.-smoothstep(.02,.34,cells(u,9.)),e2=1.-smoothstep(.02,.30,cells(u+.13,21.)),e3=1.-smoothstep(.0,.35,cells(u+.4,47.));o=vec4(sl,c,clamp(e*.45+e2*.38+e3*.27,0.,1.));}`}));m.frustumCulled=false;
    const old=R.getRenderTarget();R.setRenderTarget(rt);R.render(m,new THREE.OrthographicCamera(-1,1,1,-1,0,1));R.setRenderTarget(old);m.geometry.dispose();if(only)rt.dispose();else{this.bakeM.dispose();this.bakeM=null}return rt.texture}
  // ---- questions
  at(A,x,z,s,w,z0){const a=clamp((x-X0)/s,0,w-1.001),b=clamp((z-z0)/s,0,A.length/w-1.001),i=a|0,j=b|0,f=a-i,g=b-j,k=j*w+i;return(A[k]*(1-f)+A[k+1]*f)*(1-g)+(A[k+w]*(1-f)+A[k+w+1]*f)*g}
  of(z){return this.pieces.get(Math.floor(z/PZ))?.D}
  has(x,z){const D=this.of(z);if(!D)return false;const i=Math.round(x-X0),j=Math.round(z-D.z0);return i>=0&&j>=0&&i<D.w-1&&j<D.h&&!!D.use[j*D.w+i]}
  bed(x,z){const D=this.of(z);return D?this.at(D.g,x,z,1,D.w,D.z0)/100:-99}
  surf(x,z){const D=this.of(z);return D?this.at(D.l,x,z,4,D.lw,D.z0)/200+this.rise:-99}
  depth(x,z){return this.has(x,z)?this.surf(x,z)-this.bed(x,z):-9}
  level(x,z){return this.depth(x,z)>0?this.surf(x,z):null}
  flow(x,z,o){const D=this.of(z);o.x=o.z=0;if(this.has(x,z)){o.x=this.at(D.fx,x,z,2,D.fw,D.z0)/40;o.z=this.at(D.fz,x,z,2,D.fw,D.z0)/40}return o}
  // ---- pieces. The world calls near() with the place that matters; load(i) asks for a piece, which arrives in got(); drop(i) says that it is not needed any more
  near(x,z,load,drop){const w=this.w.w,b=w.bounds,za=b?b[2]:-w.half,zb=b?b[3]:w.half,L=this.w.alt>25?1e5:this.low?600:900,dx=Math.max(0,x-X1);this.nx=x;this.nz=z;
    for(let i=ZT/PZ;i<ZT/PZ+NZ;i++){if((i+1)*PZ<=za||i*PZ>=zb)continue;let d=Math.hypot(dx,Math.max(0,i*PZ-z,z-(i+1)*PZ));const to=this.w.destination;if(to)d=Math.min(d,Math.hypot(Math.max(0,to.x-X1),Math.max(0,i*PZ-to.z,to.z-(i+1)*PZ)));if(d<L){if(!this.asked.has(i)){this.asked.add(i);load(i)}else if(d<30){const p=this.pieces.get(i);if(p?.job&&this.here())this.work(p,45)}}else if(d>L+300&&this.asked.has(i)){this.asked.delete(i);this.leave(i);drop?.(i)}}}
  got(i,D){if(!D){this.asked.delete(i);return}if(!this.asked.has(i)||this.pieces.has(i))return;const p={i,D,z0:D.z0,z1:D.z0+D.h-1,group:new THREE.Group,big:[]};this.pieces.set(i,p);this.data=D;p.group.visible=false;this.group.add(p.group);p.job=this.build(p);p.ms=0;
    // at once when he is there already; else a little in every picture
    if(this.nx<X1+120&&this.nz>p.z0-60&&this.nz<p.z1+60&&this.here())this.work(p,45)}
  // is the player himself where the picture is taken? Only then the ground of the river comes in big pieces of work; the camera of the title and of the opening flight can wait for it
  here(){const G=this.G,p=G?.started&&G.player?.pos;return!!p&&Math.hypot(p.x-this.nx,p.z-this.nz)<90}
  work(p,ms){const t=performance.now();let d=0;while(d<ms&&p.job){if(p.job.next().done)p.job=null;d=performance.now()-t}p.ms+=d;p.built=Math.round(p.ms);return d}
  get busy(){if(this.pieces.size<this.asked.size)return true;for(const p of this.pieces.values())if(p.job)return true;return false}
  leave(i){const p=this.pieces.get(i);if(!p)return;this.pieces.delete(i);p.gone=true;this.group.remove(p.group);p.bedM?.geometry.dispose();p.water?.geometry.dispose();this.big=this.big.filter(b=>!p.big.includes(b));for(const k of this.cells.keys())if(Math.floor(k/64/32)-1===i)this.cells.delete(k)
    // the tables forget it
    if(this.tab){const{W,A,M,S,F}=this.tab,a=(p.z0-ZT)/S,n=(p.z1-p.z0)/S;for(let k=a*W;k<(a+n)*W;k++)A[k*4]=this.none;M.fill(0,(p.z0-ZT)*F*WX*F,(p.z1-ZT)*F*WX*F);this.send(p)}
    this.data=this.pieces.size?[...this.pieces.values()][0].D:null;this.moved=[1e9,0,0]}
  // the changed rows go to the graphics chip, not the whole tables
  send(p){const{W,A,M,S,F,t,m}=this.tab,R=this.w.R,a=(p.z0-ZT)/S,n=(p.z1-p.z0)/S,put=(A,k,w,r0,r,t,fmt,ty)=>{const s=new THREE.DataTexture(A.subarray(r0*w*k,(r0+r)*w*k),w,r,fmt,ty);s.unpackAlignment=1;s.needsUpdate=true;R.copyTextureToTexture(s,t,null,new THREE.Vector2(0,r0));s.dispose()};
    put(A,4,W,a,n,t,THREE.RGBAFormat,THREE.HalfFloatType);put(M,1,WX*F,(p.z0-ZT)*F,(p.z1-p.z0)*F,m,THREE.RedFormat,THREE.UnsignedByteType)}
  tables(){const S=this.low?2:1,F=this.low?1:2,W=WX/S+1,H=NZ*PZ/S,A=new Uint16Array(W*H*4),M=new Uint8Array(WX*F*NZ*PZ*F);this.none=THREE.DataUtils.toHalfFloat(-9);for(let k=0;k<A.length;k+=4)A[k]=this.none;
    const t=new THREE.DataTexture(A,W,H,THREE.RGBAFormat,THREE.HalfFloatType),m=new THREE.DataTexture(M,WX*F,NZ*PZ*F,THREE.RedFormat);for(const x of[t,m]){x.minFilter=x.magFilter=THREE.LinearFilter;x.unpackAlignment=1;x.needsUpdate=true;this.w.R.initTexture(x)}
    this.u.rvT.value=t;this.u.rvM.value=m;this.u.rvG.value.set(1/(W*S),1/(H*S),.5/W,.5/H);this.tab={S,F,W,A,M,t,m}}
  // ---- everything that is drawn of one piece, worked out in steps
  *build(p){const D=p.D;if(!this.u.rvN.value){yield;this.u.rvN.value=this.bake(this.w.R);yield}if(!this.tab)this.tables();const{S,W,A:T}=this.tab,H=(D.h-1)/S,half=THREE.DataUtils.toHalfFloat,r0=(p.z0-ZT)/S;
    // level and ground for the shaders. The shape of the bed under the water decides where the shore is, so both come from the same grid as the ground
    for(let j=0;j<H;j++)for(let i=0;i<W;i++){if(!i&&!(j&7))yield;const x=X0+i*S,z=p.z0+j*S,k=((r0+j)*W+i)*4,q=BASE-TILT*z,u=D.use[j*S*D.w+i*S],l=u?this.at(D.l,x,z,4,D.lw,D.z0)/200:q-9,g=u?D.g[j*S*D.w+i*S]/100:q;T[k]=half(u?Math.max(l,g-1.4)-q:-9);T[k+1]=half(g-q);T[k+2]=half(u?this.at(D.fx,x,z,2,D.fw,D.z0)/40:0);T[k+3]=half(u?this.at(D.fz,x,z,2,D.fw,D.z0)/40:0)}if(p.gone)return;
    yield*this.boulders(p);yield*this.foamMap(p);if(p.gone)return;this.send(p);yield;yield*this.bedMesh(p,S);yield;yield*this.waterMesh(p);if(!this.stoneMat){this.stones();this.reeds();this.drops()}if(p.gone){p.bedM.geometry.dispose();p.water.geometry.dispose();return}
    p.group.visible=true;this.w.dirty=true;this.moved=[1e9,0,0];this.pk=null;const T_=this.w.w?.tile;if(T_)for(const t of this.w.tiles.values())this.tile(t,T_)}
  // The ground, in squares of 64 m, each worked out at two or three finenesses over the same points. pick() puts together what is needed from here: one draw
  *bedMesh(p,S){const D=p.D,Z0=p.z0,W=Math.floor((D.w-1)/S)+1,H=Math.floor((D.h-1)/S)+1,id=new Int32Array(W*H).fill(-1),P=[],N=[],B=p.bedB=[];let n=0;const g=(i,j)=>D.g[clamp(j,0,D.h-1)*D.w+clamp(i,0,D.w-1)]/100,u=(i,j)=>i>=0&&j>=0&&i<D.w&&j<D.h&&D.use[j*D.w+i];
    const v=(i,j)=>{const k=j/S*W+i/S;if(id[k]>=0)return id[k];let edge=0;for(const[x,z]of[[2,0],[-2,0],[0,2],[0,-2]])if(i+x>=0&&i+x<D.w&&j+z>=0&&j+z<D.h&&!u(i+x,j+z))edge=1;const y=g(i,j),ends=j===0||j===D.h-1?2:1;const dx=(u(i-1,j)?g(i-1,j):y)-(u(i+1,j)?g(i+1,j):y),dz=((u(i,j-1)?g(i,j-1):y)-(u(i,j+1)?g(i,j+1):y))*ends,l=Math.hypot(dx,2,dz);P.push(X0+i,y-(edge?.05:0),Z0+j);N.push(dx/l*127,2/l*127,dz/l*127,-100);return id[k]=n++};
    const sk=(I,a,b,x,z,o)=>{const c=n;for(const k of[a,b]){P.push(P[k*3]+x*o,P[k*3+1]-.7,P[k*3+2]+z*o);N.push(N[k*4],N[k*4+1],N[k*4+2],-100);n++}I.push(a,b,c,c,b,c+1)};
    const steps=[S,S*2,4].filter((s,i,A)=>s<=4&&A.indexOf(s)===i),full=(i,j,s)=>u(i,j)&&u(i+s,j)&&u(i,j+s)&&u(i+s,j+s);
    for(let cj=0;cj<D.h-1;cj+=64)for(let ci=0;ci<D.w-1;ci+=64){yield;const L=[];let y0=1e9,y1=-1e9;for(const s of steps){const I=[];for(let j=cj;j<Math.min(cj+64,D.h-s);j+=s)for(let i=ci;i<Math.min(ci+64,D.w-s);i+=s){if(i===ci&&!(j&15))yield;if(!full(i,j,s))continue;const a=v(i,j),q=v(i+s,j),r=v(i,j+s),t=v(i+s,j+s);if((i/s+j/s)&1)I.push(a,r,q,q,r,t);else I.push(a,r,t,a,t,q);const y=P[a*3+1];if(y<y0)y0=y;if(y>y1)y1=y;
        // round the outside a skirt goes out and down under the map's ground, so that no light shows through the seam; between squares of unlike fineness it goes straight down
        const e=(i2,j2,a,b,x,z,at)=>{if(!full(i2,j2,s))sk(I,a,b,x,z,.9);else if(at)sk(I,a,b,x,z,0)};e(i-s,j,r,a,-1,0,i===ci);e(i+s,j,q,t,1,0,i+s===ci+64);e(i,j-s,a,q,0,-1,j===cj);e(i,j+s,t,r,0,1,j+s===cj+64)}L.push(new Uint32Array(I))}
      if(L[0].length)B.push({L,x:X0+ci+32,z:Z0+cj+32,k:-1})}
    // driftwood lies on the same mesh, so it costs no draw of its own
    yield;const w={P,N,I:[],C:[]};this.wood(w,p);if(p.i===-1)this.deck(w);this.feet(w,p);p.extra=new Uint32Array(w.I);let max=p.extra.length;yield;const C=new Uint8Array(P.length/3*4);for(let i=0;i<n*4;i++)C[i]=(i&3)===3?10:128;C.set(w.C,n*4);yield;const pos=new Float32Array(P);yield;const nor=Int8Array.from(N);yield;for(const b of B)max+=b.L[0].length;
    const o=this.w.geo({pos,nor,col:C,ix:new Uint32Array(max)});o.index.setUsage(THREE.DynamicDrawUsage);
    const m=p.bedM=new THREE.Mesh(o,this.w.solid);m.receiveShadow=true;m.frustumCulled=false;m.matrixAutoUpdate=false;p.group.add(m);this.pick(p,null)}
  // which squares, and how fine, from this place looking this way; null = everything at its finest
  pick(p,c,h=0,wide=true){const X=p.bedM.geometry.index,A=X.array,near=this.weak?34:this.low?46:70;let n=0,ch=!c,rd=c?1e9:0;const fx=Math.sin(h),fz=Math.cos(h);for(const b of p.bedB){let k=0;if(c){const dx=b.x-c.x,dz=b.z-c.z,d=Math.hypot(Math.max(0,Math.abs(dx)-32),Math.max(0,Math.abs(dz)-32),wide?Math.max(0,c.y-20):0);if(d<rd)rd=d;k=d<near?0:d<near*2.4?1:2;k=Math.min(k,b.L.length-1);
        // behind the camera: the angle is generous, for the picture may turn a little before the next choice
        if(!wide&&d>8){const f=dx*fx+dz*fz,s=Math.abs(dx*fz-dz*fx);if(f+46<0||s-46>(f+46)*2.2)k=-1}}if(k!==b.k){b.k=k;ch=true}}p.rd=rd;
    if(!ch)return;for(const b of p.bedB)if(b.k>=0){A.set(b.L[b.k],n);n+=b.L[b.k].length}p.any=n>0;if(!n)return;A.set(p.extra,n);n+=p.extra.length;p.bedM.geometry.setDrawRange(0,n);X.clearUpdateRanges();X.addUpdateRange(0,n);X.needsUpdate=true}
  // under the piers: round footings of concrete, down into the pools
  feet(o,c){for(const p of PIERS){if(p.z<c.z0||p.z>=c.z1||!this.has(p.x,p.z))continue;const b=o.P.length/3,m=this.low?10:16,y=this.surf(p.x,p.z)-.12-this.rise;for(let i=0;i<=m;i++){const a=i/m*6.28319,c=Math.cos(a),s=Math.sin(a);for(const[r,h]of[[0,y],[2.25,y],[2.3,y-4]]){o.P.push(p.x+c*r,h,p.z+s*r);o.N.push(...(h===y?[0,127,0]:[c*127,0,s*127]),60);o.C.push(132,130,122,1)}if(i){const e=b+i*3;o.I.push(e-3,e+1,e-2,e-2,e+1,e+2,e-2,e+2,e-1)}}}}
  // the road over the Danav at the north end stands on nothing in the map: a wall of stone and cement down each side
  deck(o){const a=[-454.3,-52.8],c=[-486.2,-54.6],l=Math.hypot(c[0]-a[0],c[1]-a[1]),ux=(c[0]-a[0])/l,uz=(c[1]-a[1])/l;for(const g of[1,-1]){const b=o.P.length/3,more=g>0?[]:[[-486,-50.84,6.46],[-488,-51.14,6.51],[-490,-51.54,6.57],[-498,-53.6,6.8]],m=15+more.length;for(let i=0;i<=m;i++){const s=i*2-1,[x,z,y]=more[i-16]||[a[0]+ux*s-uz*3.72*g,a[1]+uz*s+ux*3.72*g,5.42+s*.036];for(const h of[y,2.4]){o.P.push(x,h,z);o.N.push(-uz*g*127,0,ux*g*127,40);o.C.push(150,146,138,1)}if(i){const e=b+i*2;if(g>0)o.I.push(e-2,e-1,e,e,e-1,e+1);else o.I.push(e-2,e,e-1,e,e+1,e-1)}}}}
  // bleached branches left by the last flood, at the upstream end of bars
  wood(o,c){let n=0;const sd=3+(c.i+1)*40,max=this.low?9:18;for(let k=0;k<4000&&n<max;k++){const x=X0+hash(k,1,sd)*WX,z=c.z0+6+hash(k,2,sd)*(c.z1-c.z0-12),d=this.depth(x,z);if(d>-.12||d<-.75||hash(k,3,3)>.35||Math.abs(x-WASH[0])<12&&Math.abs(z-WASH[1])<14||this.nearPier(x,z,4))continue;this.flow(x,z,this.tmp);n++;const L=1.4+hash(k,4,3)*2.8,r=.05+.075*hash(k,5,3),a0=hash(k,6,3)*6.283;
      const limb=(x,y,z,a,up,L,r,tip)=>{const seg=this.low?3:5,M=this.low?5:7,b=o.P.length/3;let px=x,py=y,pz=z,A=a,U=up;for(let i=0;i<=seg;i++){const t=i/seg,R=r*mix(1,tip,t);const fx=Math.cos(A)*Math.cos(U),fy=Math.sin(U),fz=Math.sin(A)*Math.cos(U),sx=-Math.sin(A),sz=Math.cos(A),ux=-fy*Math.cos(A),uy=Math.cos(U),uz=-fy*Math.sin(A);for(let j=0;j<M;j++){const q=j/M*6.283,c=Math.cos(q),s=Math.sin(q),k=1+.18*Math.sin(j*2.4+i);const nx=sx*c+ux*s,ny=uy*s,nz=sz*c+uz*s;o.P.push(px+nx*R*k,py+ny*R*k,pz+nz*R*k);o.N.push(nx*127,ny*127,nz*127,20);const v=(i&1?164:148)+14*Math.sin(j*3+i);o.C.push(v,v*.93,v*.82,1);if(i<seg){const e=b+i*M+j,f=b+i*M+(j+1)%M;o.I.push(e,e+M,f,f,e+M,f+M)}}
          if(i<seg){const h=L/seg;px+=fx*h;py+=fy*h;pz+=fz*h;A+=(hash(i,n,7)-.5)*.5;const g=this.has(px,pz)?this.bed(px,pz)+R*.6:py;U=up>.3?U*.8:clamp((g-py)/h*1.2,-.5,.5)}}};
      limb(x,this.bed(x,z)+r*.7,z,a0,.05,L,r,.35);for(let q=0;q<2+(hash(k,8,3)*3|0);q++){const t=.25+.6*hash(k,q,9);limb(x+Math.cos(a0)*L*t,this.bed(x,z)+r*1.1,z+Math.sin(a0)*L*t,a0+(q&1?1:-1)*(.5+.7*hash(k,q,8)),.45+.5*hash(k,q,6),L*.38,r*.5,.3)}}}
  nearPier(x,z,r){for(const p of PIERS)if((p.x-x)**2+(p.z-z)**2<r*r)return true;return false}
  // big stones that a person has to walk round or climb: known to World.collide as low blocks
  *boulders(c){const B=c.big,o={x:0,z:0};for(let j=Math.floor((c.z0+512)/6)-1;j<(c.z1+512)/6;j++)for(let i=0;i<WX/6;i++){if(!i&&!(j&7))yield;const x=X0+(i+.15+.7*hash(i,j,21))*6,z=(j+.15+.7*hash(i,j,22))*6-512;if(z<c.z0||z>=c.z1||!this.has(x,z))continue;const d=this.depth(x,z);if(d<-.8||d>.95||this.nearPier(x,z,5)||Math.abs(x-WASH[0])<WASH[2]+2&&Math.abs(z-WASH[1])<WASH[3]+2)continue;this.flow(x,z,o);const s=Math.hypot(o.x,o.z),p=d>0?.045+.10*sm(.7,1.5,s):.028;if(hash(i,j,23)>p)continue;const r=.42+.62*hash(i,j,24)**2.2;B.push({x,z,y:this.bed(x,z)-r*.18,r,sx:r*(1+.35*hash(i,j,25)),sy:r*(.62+.3*hash(i,j,26)),sz:r*(.8+.2*hash(i,j,27)),a:hash(i,j,28)*6.283,s:hash(i,j,29)})}
    for(const b of B){const v=new Float32Array(16),c=Math.cos(b.a),s=Math.sin(b.a);for(let k=0;k<8;k++){const t=k*.7854,x=Math.cos(t)*b.sx*.86,z=Math.sin(t)*b.sz*.86;v[k*2]=b.x+x*c+z*s;v[k*2+1]=b.z-x*s+z*c}const X=[...v].filter((_,i)=>!(i&1)),Z=[...v].filter((_,i)=>i&1);b.poly={v,y:b.y,h:b.sy*.93,slab:0,river:true,x0:Math.min(...X),x1:Math.max(...X),z0:Math.min(...Z),z1:Math.max(...Z)}}this.big=this.big.concat(B)}
  // called by World for every tile that arrives
  tile(t,T){const x=t.tx*T,z=t.tz*T,c=this.pieces.get(Math.floor(z/PZ));if(t.rv||!c||!c.big.length)return;t.rv=true;for(const p of PIERS)if(p.x>=x&&p.x<x+T&&p.z>=z&&p.z<z+T&&this.has(p.x,p.z)){const v=new Float32Array(16);for(let k=0;k<8;k++){v[k*2]=p.x+Math.cos(k*.7854)*2.3;v[k*2+1]=p.z+Math.sin(k*.7854)*2.3}t.polys.push({v,y:this.surf(p.x,p.z)-1.52-this.rise,h:1.4,slab:0,river:true,x0:p.x-2.3,x1:p.x+2.3,z0:p.z-2.3,z1:p.z+2.3})}for(const b of c.big)if(b.x>=x&&b.x<x+T&&b.z>=z&&b.z<z+T)t.polys.push(b.poly)}
  // where the water is broken for good: behind and in front of stones and piers, and where it is fast and shallow
  *foamMap(p){const S=this.tab.F,Z0=p.z0,W=WX*S,H=(p.z1-p.z0)*S,A=this.tab.M.subarray((Z0-ZT)*S*W,(p.z1-ZT)*S*W),o={x:0,z:0};
    for(let j=0;j<H/S/2;j++)for(let i=0;i<WX/2;i++){if(!i&&!(j&7))yield;const x=X0+i*2+1,z=Z0+j*2+1;if(!this.has(x,z))continue;const d=this.surf(x,z)-this.bed(x,z);if(d<=-.1)continue;this.flow(x,z,o);const f=Math.hypot(o.x,o.z)/Math.sqrt(9.8*Math.max(d,.06)),v=clamp((f-.62)*1.35,0,.95)*sm(-.05,.08,d);if(v<=0)continue;for(let b=0;b<2*S;b++)for(let a=0;a<2*S;a++)A[(j*2*S+b)*W+i*2*S+a]=v*200}
    // soften the squares
    const B=new Uint8Array(A);for(let pass=0;pass<2;pass++){yield;const Q=pass?A:B,F=pass?B:A;for(let j=S;j<H-S;j++)for(let i=S;i<W-S;i++){if(i===S&&!(j&31))yield;const k=j*W+i;Q[k]=(F[k]*4+(F[k-S]+F[k+S]+F[k-W*S]+F[k+W*S])*3)/16}}
    const stamp=(x,z,r,k)=>{const d=this.depth(x,z);if(d<.03)return;this.flow(x,z,o);const v=Math.hypot(o.x,o.z);if(v<.12)return;const fx=o.x/v,fz=o.z/v,g=k*sm(.15,1.1,v),L=r*(2.2+3.2*v),n=Math.ceil((L+r)*S),ci=Math.round((x-X0)*S),cj=Math.round((z-Z0)*S);for(let j=-n;j<=n;j++)for(let i=-n;i<=n;i++){const a=(cj+j)*W+ci+i;if(ci+i<0||ci+i>=W||a<0||a>=A.length)continue;const px=i/S,pz=j/S,l=px*fx+pz*fz,c=Math.abs(pz*fx-px*fz);if(l<-r*1.5||l>L)continue;
        let m;if(l<0)m=(1-sm(.10,.42,Math.abs(Math.hypot(l,c)/r-1.12)))*.8;else{const e=r*(.95+.28*l/r*.5);m=(1-l/L)*(Math.exp(-(((c-e)/(r*.32+.1))**2))*.95+.45*(c<e?1:0)*Math.exp(-l/r*.7))}A[a]=Math.max(A[a],Math.min(255,m*g*255))}};
    yield;for(const b of p.big)stamp(b.x,b.z,b.r*1.05,1);for(const c of PIERS)if(c.z>=Z0&&c.z<p.z1)stamp(c.x,c.z,1.5,.95);if(!this.weak)for(let j=(Z0+512)/16;j<(p.z1+512)/16;j++)for(let i=0;i<WX/16;i++){if(!(i%4))yield;if(p.gone)return;const s=this.cell(i,j).st;for(let o=0;o<s.length;o+=21)if(s[o+4]>.2)stamp(s[o+1],s[o+3],s[o+4],.75)}}
  // the level is known every 4 m, so the surface needs no finer mesh; where the shore runs is decided per pixel
  *waterMesh(p){const D=p.D,Z0=p.z0,S=4,W=Math.floor((D.w-1)/S)+1,H=Math.floor((D.h-1)/S)+1,id=new Int32Array(W*H).fill(-1),P=[],I=[],R=p.rowW=[];let n=0;const lv=(a,b)=>D.l[b*D.lw+a]/200;
    const v=(a,b)=>{const k=b*W+a;if(id[k]>=0)return id[k];P.push(X0+a*S,lv(a,b),Z0+b*S);return id[k]=n++};
    for(let b=0;b<H-1;b++){if(!(b&3))yield;R.push(I.length);for(let a=0;a<W-1;a++){let all=true,wet=false;for(let j=0;j<=S&&all;j++)for(let i=0;i<=S;i++){const k=(b*S+j)*D.w+a*S+i;if(!D.use[k]){all=false;break}if(!wet&&this.at(D.l,X0+a*S+i,Z0+b*S+j,4,D.lw,Z0)/200-D.g[k]/100>-.5)wet=true}if(!all||!wet)continue;const A=v(a,b),B=v(a+1,b),C=v(a,b+1),E=v(a+1,b+1);I.push(A,C,B,B,C,E)}}R.push(I.length);
    const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(P),3));g.setIndex(I);const m=p.water=new THREE.Mesh(g,this.wm??=this.waterMat());m.frustumCulled=false;m.matrixAutoUpdate=false;m.receiveShadow=true;m.renderOrder=-.5;p.group.add(m);this.w.water=m.material;if(this.high)m.onBeforeRender=(R,sc,cam)=>this.grab(R,cam)}
  waterMat(){const M=new THREE.MeshStandardMaterial({transparent:true,depthWrite:false,color:0xffffff,roughness:.1,envMapIntensity:1.15,normalMap:null});const high=this.high,n=this.u.rvE.value.length;if(high)M.defines={...M.defines,REFR:1};
    this.rf={rfC:{value:null},rfD:{value:null},rfV:{value:new THREE.Vector4},rfP:{value:new THREE.Matrix4},rfI:{value:new THREE.Matrix4}};
    M.onBeforeCompile=s=>{Object.assign(s.uniforms,this.u,this.rf,RU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec4 rvK;varying vec3 vP;').replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);').replace('#include <begin_vertex>','vec3 transformed=position;transformed.y+=rvK.y;vP=transformed;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
${WET}
${ROOF}uniform sampler2D rvM;uniform vec4 rvE[${n}];varying vec3 vP;float dp,foam,aS,fr;vec3 wN;
#ifdef REFR
uniform sampler2D rfC,rfD;uniform vec4 rfV;uniform mat4 rfP,rfI;
float eyeZ(vec2 u){float z=textureLod(rfD,u,0.).r*2.-1.;return rfP[3][2]/(z+rfP[2][2]);}   // distance in front of the camera
#endif
float rh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}`)
      .replace('#include <color_fragment>',`{vec4 rv=rvAt(vP.xz);dp=rv.x-rv.y;if(dp<=.0)discard;vec2 p=vP.xz,fl=rv.zw;float t=rvK.x,sp=length(fl),vd=length(vViewPosition);
      // the pattern travels with the current; two copies, half a turn apart, take over from each other so that it never tears
      float ph=t*.62,a=fract(ph),b=fract(ph+.5),w=abs(1.-2.*a);vec2 A=p-fl*(a-.5)*1.6,B=p-fl*(b-.5)*1.6+3.7;
      vec4 n1=mix(texture2D(rvN,A*.19),texture2D(rvN,B*.19),w),n2=mix(texture2D(rvN,A*.67),texture2D(rvN,B*.67),w);
      vec2 mu=(p-vec2(${X0}.,${ZT}.))/vec2(${WX}.,${NZ*PZ}.);float fm=texture2D(rvM,mu).r*(1.+.5*rvK.y),rough=clamp(sp*.55-.12+fm*.9,0.,1.4);
      vec2 g=(n1.rg-.5)*(.16+.62*rough)+(n2.rg-.5)*(.12+.50*rough);
      g+=fm*.55*vec2(.30,.95)*cos(p.y*2.5+p.x*.8+n1.r*9.+t*.7);foam=0.;
      // rings from splashes: a packet of waves runs outwards, longer waves faster (Sierra Water, simplified), and froth stays for a moment
      for(int i=0;i<${n};i++){vec4 e=rvE[i];if(e.z>4.)continue;vec2 d=p-e.xy;float q=dot(d,d),R=e.w*(.35+2.6*e.z)+.4;if(q>R*R)continue;float r=sqrt(q)+1e-3,c=r-e.w*(.15+1.45*e.z),k=9./(.35+.65*e.w);float env=exp(-c*c*k*k*.055)*exp(-e.z*1.5)*smoothstep(4.,2.6,e.z);g+=d/r*sin(c*k*2.2)*env*.55*min(1.,.5+e.w);foam+=exp(-q/(e.w*e.w*(.12+.5*e.z)))*exp(-e.z*1.35)*min(1.2,e.w)*(.35+n2.a);}
      if(rvK.w>.01&&roofY(p)<vP.y+1.5){/* no drops under a bridge */for(int i=0;i<2;i++){vec2 q=p*(2.1+1.3*float(i))+float(i)*7.3,c=floor(q),f=q-c;float h=rh(c),tt=fract(t*(.9+.5*h)+h*17.),r;vec2 d=f-.5-(vec2(h,rh(c+9.))-.5)*.5;r=length(d);float z=(r-tt*.42)*34.;if(h<rvK.w*.9)g+=d/(r+.01)*sin(z)*exp(-z*z*.09)*(1.-tt)*.55*(1.-smoothstep(12.,38.,vd));}}
      float fade=1./(1.+vd*.012);g*=fade;wN=normalize(vec3(-g.x,1.,-g.y));
      // white water: only where the current breaks, torn into threads and bubbles
      float fr0=n2.a*.62+n1.a*.42,lace=(1.-smoothstep(.0,.055,dp))*smoothstep(.05,.7,sp)*.42;fm=clamp(fm+lace,0.,1.);foam=clamp(foam+smoothstep(.80-fm*.74,1.08-fm*.62,fr0+.06+.10*fm)*smoothstep(.10,.32,fm),0.,1.);
      float br=rvK.z,V=max(.06,normalize(cameraPosition-vP).y),k=dp*(.55+.75/sqrt(1.-(1.-V*V)*.565));
      // how much is mirrored: a wave always shows the eye some of its steep side, so even at a flat angle moving water mirrors less than half (Bruneton, by the steepness of the waves)
      {float sg=.11+.09*min(rough,1.);fr=(.02+.98*pow(1.-max(dot(wN,normalize(cameraPosition-vP)),0.),5.*exp(-2.69*sg))/(1.+22.7*pow(sg,1.5)))*(1.-foam);}
      vec3 clear=mix(vec3(.098,.120,.100),vec3(.060,.090,.066),smoothstep(.05,.8,dp)),mud=vec3(.232,.196,.150)*(.86+.28*n1.a);
      clear=mix(clear,vec3(.026,.046,.026),smoothstep(.6,2.2,dp));aS=1.-exp(-k*mix(1.05+.9*smoothstep(15.,120.,vd),7.5,br));diffuseColor.rgb=mix(mix(clear,mud,br),vec3(.80,.83,.82),foam);aS=max(aS,foam*.92);}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.07+.13*smoothstep(10.,140.,length(vViewPosition)),.8,foam);')
      .replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(wN,0.)).xyz);')
      // the banks, trees and houses stand in front of the low sky: what is reflected near the horizon is darker than the sky picture alone
      .replace('#include <lights_fragment_end>',`{float fadeR=1./(1.+length(vViewPosition)*.05);vec3 iv=normalize(vP-cameraPosition),rr=reflect(iv,normalize(vec3(wN.x*.42*fadeR,1.,wN.z*.42*fadeR)));rr.y=abs(rr.y);float bk=1.-smoothstep(.035,.17+.05*texture2D(rvN,vec2(atan(rr.x,rr.z)*1.9,.3)).a,rr.y);vec3 bank=irradiance*vec3(.075,.082,.052);radiance=mix(radiance,bank,bk*.72*smoothstep(900.,200.,length(vViewPosition)));
      #ifdef REFR
      // what is really there, where the picture shows it
      vec3 vp=-vViewPosition,vr=normalize((viewMatrix*vec4(rr,0.)).xyz);float st=.35+length(vp)*.03,l=st,l0=0.;vec4 hit=vec4(0.);for(int i=0;i<16;i++){vec3 q=vp+vr*l;if(q.z>-.2)break;vec4 c=rfP*vec4(q,1.);vec2 u=c.xy/c.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float dz=-q.z-eyeZ(u);if(dz>0.){
        // between the last two steps lies the place; halve four times
        float a=l0,b=l;vec2 h=u;float e=dz;for(int k=0;k<4;k++){float m=(a+b)*.5;vec3 o=vp+vr*m;vec4 d=rfP*vec4(o,1.);vec2 v=d.xy/d.w*.5+.5;float f=-o.z-eyeZ(v);if(f>0.){b=m;h=v;e=f;}else a=m;}
        if(e<st*.35+.25){vec2 ed=smoothstep(0.,.08,h)*smoothstep(1.,.92,h);hit=vec4(min(textureLod(rfC,h,0.).rgb,vec3(6.)),ed.x*ed.y*(1.-smoothstep(st*.15+.1,st*.35+.25,e)));break;}}l0=l;l+=st;st*=1.32;}radiance=mix(radiance,hit.rgb,hit.a*(1.-foam));
      #endif
       }
#include <lights_fragment_end>
       reflectedLight.indirectSpecular=radiance*fr;`)
      .replace('#include <opaque_fragment>',`{vec3 spc=min(totalSpecular,vec3(5.))*(1.-foam*.8),dif=totalDiffuse;float edge=smoothstep(0.,.03,dp);
      #ifdef REFR
      vec2 u=gl_FragCoord.xy*rfV.xy;float z0=-(-vViewPosition).z,zb=eyeZ(u);vec2 of=(viewMatrix*vec4(wN.x,0.,wN.z,0.)).xy*min(zb-z0,1.2)*.42/z0*rfV.zw;vec2 u2=clamp(u+of,vec2(.001),vec2(.999));if(eyeZ(u2)<z0+.02)u2=u;vec3 bg=textureLod(rfC,u2,0.).rgb;
      outgoingLight=mix(bg,bg*(1.-aS)*(1.-fr)+dif*aS+spc,edge);gl_FragColor=vec4(outgoingLight,1.);
      #else
      float l=max(spc.r,max(spc.g,spc.b)),A=clamp(max(1.-(1.-aS)*(1.-fr),min(l*.6,1.)),.02,1.);gl_FragColor=vec4((dif*aS+spc)/A,A*edge);
      #endif
      }`)};return M}
  // desktop: a copy of the picture so far, for what is seen through the water and mirrored in it
  grab(R,cam){const fr=R.info.render.frame;if(this.gf===fr&&this.gc===cam)return;this.gf=fr;this.gc=cam;const gl=R.getContext(),src=R.getRenderTarget(),pr=src&&R.properties.get(src),fb=pr&&(pr.__webglMultisampledFramebuffer||pr.__webglFramebuffer),M=this.wm,ok=!!(src&&src.samples>0&&src.depthTexture&&fb);if(ok!==!!M.defines.REFR){M.defines={...M.defines};if(ok)M.defines.REFR=1;else delete M.defines.REFR;M.needsUpdate=true}if(!ok)return;
    const w=src.width,h=src.height;let c=this.copy;if(!c||c.width!==w||c.height!==h||c.dt!==src.depthTexture.type){c?.dispose();c=this.copy=new THREE.WebGLRenderTarget(w,h,{type:src.texture.type,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false});c.dt=src.depthTexture.type;c.depthTexture=new THREE.DepthTexture(w,h,src.depthTexture.type);c.depthTexture.format=src.depthTexture.format;R.initRenderTarget(c);this.rf.rfC.value=c.texture;this.rf.rfD.value=c.depthTexture}
    const cf=R.properties.get(c).__webglFramebuffer;R.state.bindFramebuffer(gl.READ_FRAMEBUFFER,fb);R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER,cf);gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST);R.state.bindFramebuffer(gl.READ_FRAMEBUFFER,null);R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER,fb);
    this.rf.rfV.value.set(1/w,1/h,cam.projectionMatrix.elements[0]*.5,cam.projectionMatrix.elements[5]*.5);this.rf.rfP.value.copy(cam.projectionMatrix)}
  // ---- stones: always the same stone in the same place, worked out for each 16 m square when it is first needed
  cell(i,j,ms=0){const key=j*64+i;const c=this.cells.get(key);if(c)return c;const pc=this.pieces.get(Math.floor(j/32)-1);if(!pc)return NONE;let q=this.jobs.get(key);if(q?.pc!==pc)this.jobs.set(key,q=Object.assign(this.sow(i,j,pc),{pc}));const t0=ms?performance.now():0;while(!q.next().done)if(ms&&performance.now()-t0>ms)return null;this.jobs.delete(key);return this.cells.get(key)||NONE}
  // the same in small steps. st, gr: 21 numbers for each stone or tuft: its number, x, y, z, radius, matrix
  *sow(i,j,pc){const st=[],gr=[],S=this.weak?1.25:this.low?1.1:.82,n=Math.ceil(16/S),{M,Q,E,P,Z}=SOW,put=(o,a,b,c,d,e)=>{const k=o.length;o.push(a,b,c,d,e);for(let t=0;t<16;t++)o[k+5+t]=M.elements[t]};
    for(let b=0;b<n;b++){if(b)yield;for(let a=0;a<n;a++){const u=i*n+a,v=j*n+b,x=X0+i*16+(a+hash(u,v,1))*S,z=j*16-512+(b+hash(u,v,2))*S;if(!this.has(x,z))continue;const d=this.depth(x,z),near=Math.exp(-(((d+.05)/.2)**2)),clump=.35+1.3*(hash(u>>2,v>>2,3)*.5+hash(u>>3,v>>3,4)*.5);
      if(d<1.5&&hash(u,v,5)<clump*(d>.02?.30+.25*near-.12*sm(.3,.7,d):.42+.42*near-.18*sm(.6,1.1,-d))&&!(Math.abs(x-WASH[0])<WASH[2]&&Math.abs(z-WASH[1])<WASH[3]&&hash(u,v,6)>.12)){const h=hash(u,v,7),r=.05+.055*h+.10*h**4+.20*h**14+(d>.05?.025:0),e=1+.55*hash(u,v,8),f=.5+.32*hash(u,v,9);E.set((hash(u,v,10)-.5)*.5,hash(u,v,11)*6.283,(hash(u,v,12)-.5)*.5);M.compose(P.set(x,this.bed(x,z)+r*f*.42,z),Q.setFromEuler(E),Z.set(r*e,r*f,r*(1.02-.15*h)));put(st,hash(u,v,13)+Math.floor(clamp(.2+r*4.6,0,1)*50),x,P.y,z,r)}
      // tall grass in clumps on the dry bars and along the banks
      else if(d<-.24){const k=hash(u>>2,v>>2,31)*.6+hash(u>>4,v>>4,32)*.4,e=hash(u,v,33);if(k>.60-.20*sm(.45,1.0,-d)&&e<(k-.45+.16*sm(.45,1.,-d))*(this.low?2.6:1.5)&&!this.nearPier(x,z,3)&&!(Math.abs(x-WASH[0])<WASH[2]+2&&Math.abs(z-WASH[1])<WASH[3]+2)){const h=(.7+.75*hash(u,v,34))*(this.weak?1.45:this.low?1.25:1);E.set(0,hash(u,v,35)*6.283,0);M.compose(P.set(x,this.bed(x,z)-.04,z),Q.setFromEuler(E),Z.set(h*(.8+.5*e),h,h*(.8+.5*e)));put(gr,hash(u,v,36),x,P.y,z,0)}}}}
    for(const b of pc.big)if(Math.floor((b.x-X0)/16)===i&&Math.floor((b.z+512)/16)===j){E.set(0,b.a,0);M.compose(P.set(b.x,b.y+b.sy*.36,b.z),Q.setFromEuler(E),Z.set(b.sx,b.sy*.64,b.sz));put(st,b.s+50,b.x,b.y,b.z,b.r)}
    this.cells.set(j*64+i,{st:Float32Array.from(st),gr:Float32Array.from(gr)})}
  stones(){const mat=this.stoneMat=new THREE.MeshStandardMaterial({roughness:.92});const mk=(d,cap,cast)=>{const g=new THREE.IcosahedronGeometry(1,d);g.deleteAttribute('uv');g.setAttribute('sd',new THREE.InstancedBufferAttribute(new Float32Array(cap),1));const m=new THREE.InstancedMesh(g,mat,cap);m.count=0;m.frustumCulled=false;m.castShadow=cast;m.receiveShadow=true;m.renderOrder=-1;this.group.add(m);return m};
    this.R=this.weak?26:this.low?36:this.high?95:62;this.stA=this.low?null:mk(2,this.high?1500:700,true);this.stB=mk(1,this.weak?250:this.low?800:this.high?7000:3200,false);this.at0={value:new THREE.Vector4(0,0,this.R,0)};
    const shape=`vec3 k1=vec3(1.9,1.1,-1.4),k2=vec3(-1.2,2.3,1.7),k3=vec3(3.1,-1.6,2.7);float s1=sd*37.,s2=sd*91.,s3=sd*53.;`;
    mat.onBeforeCompile=s=>{Object.assign(s.uniforms,this.u,{at0:this.at0});s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nattribute float sd;uniform vec4 at0;varying vec3 vP,vO;varying float vS,vB;`).replace('#include <beginnormal_vertex>',`float si=fract(sd);${shape.replace(/sd/g,'si')}float d1=dot(position,k1)+s1,d2=dot(position,k2)+s2,d3=dot(position,k3)+s3;float bump=1.+.13*sin(d1)+.09*sin(d2)+.045*sin(d3);vec3 gr=.13*cos(d1)*k1+.09*cos(d2)*k2+.045*cos(d3)*k3;vec3 objectNormal=normalize(position*bump-(gr-position*dot(gr,position)));`)
      .replace('#include <begin_vertex>','vec3 transformed=position*bump;vO=position;vS=si;vec3 io=instanceMatrix[3].xyz;float lim=at0.z*floor(sd)*.02;transformed*=1.-smoothstep(lim*.84,lim,distance(io.xz,at0.xy));vP=(instanceMatrix*vec4(transformed,1.)).xyz;vB=position.y;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${WET}\nvarying vec3 vP,vO;varying float vS,vB;`).replace('#include <color_fragment>',`float far=length(vViewPosition),ro=.92;{float h=fract(vS*7.31),q=fract(vS*13.7);
      // cream and pinkish quartzite, some grey, a few rusty ones
      vec3 c=h<.60?mix(vec3(.56,.44,.33),vec3(.70,.60,.47),q):h<.86?mix(vec3(.30,.29,.27),vec3(.45,.43,.40),q):h<.95?vec3(.36,.225,.15)*(.8+.5*q):vec3(.17,.17,.165);
      vec3 an=abs(vO);vec2 uv=an.y>.6?vO.xz:an.x>an.z?vO.zy:vO.xy;float n=texture2D(rvN,uv*.31+vS*3.).r;vec2 g1=texture2D(rvN,uv*.13+vS*9.).rg,g2=texture2D(rvN,uv.yx*1.3+vS*2.).rg;c*=clamp(.96+.9*(n-.5)+.8*(g1.x-.5)+.75*(g2.x+g2.y-1.),.5,1.4);c=mix(c,c*vec3(.70,.67,.62),smoothstep(.45,.75,texture2D(rvN,uv*.09+vS*5.).r)*.8);
      c*=mix(.42,1.,smoothstep(-.75,.35,vB));rvWet(vP,n,far,c,ro);diffuseColor.rgb*=c;}`).replace('#include <roughnessmap_fragment>','float roughnessFactor=ro;')}}
  reeds(){const n=this.weak?12:this.low?14:22,P=[],N=[],C=[],I=[];let s=11;const r=()=>(s=(s*16807)%2147483647)/2147483647;
    for(let k=0;k<n;k++){const a=r()*6.283,d=.03+r()*.16,l=.25+r()*.75,h=.55+.55*r(),w=.011+.009*r(),c=Math.cos(a),z=Math.sin(a),b=P.length/3,straw=r()<.3,seg=this.low?2:3,plume=!this.low&&k%7===0;for(let i=0;i<=seg;i++){const t=i/seg,o=d+l*t*t*.62,y=h*(t-.16*t*t*l),W=w*(1-t*.92)*(plume&&t>.6?2.4:1);P.push(c*o-z*W,y,z*o+c*W,c*o+z*W,y,z*o-c*W);const g=straw?[.42,.33,.16]:[.12+.10*t,.185+.10*t,.05+.03*t],f=.42+.7*t;for(let q=0;q<2;q++){N.push(c*.45,.9,z*.45);C.push(...g.map(v=>v*f))}if(i){const e=b+i*2;I.push(e-2,e-1,e,e,e-1,e+1)}}}
    const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);const cap=this.weak?190:this.low?320:this.high?2600:1200,m=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.85});m.onBeforeCompile=s=>{Object.assign(s.uniforms,this.u,{at0:this.at1});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec4 rvK,at0;varying float vI;').replace('#include <begin_vertex>','vec3 transformed=position;vec3 io=instanceMatrix[3].xyz;vI=fract(io.x*.37+io.z*.73);float sw=position.y*position.y;transformed.xz+=sw*vec2(.10,.07)*(sin(rvK.x*1.3+io.x*.35+io.z*.22)+.4*sin(rvK.x*3.1+io.x*1.7));transformed*=1.-smoothstep(at0.z*.85,at0.z,distance(io.xz,at0.xy));');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vI;').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=mix(vec3(.8,.92,.8),vec3(1.35,1.12,.95),vI);').replace('#include <normal_fragment_begin>','vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')};
    this.R1=this.weak?42:this.low?50:this.high?100:70;this.at1={value:new THREE.Vector4(0,0,this.R1,0)};const o=this.reed=new THREE.InstancedMesh(g,m,cap);o.count=0;o.frustumCulled=false;o.receiveShadow=true;o.castShadow=this.high;this.group.add(o)}
  // stones and plants round this place
  place(x,z,part=3){const lists=[[this.R,0],[this.R1,1]].filter(l=>part>>l[1]&1),A=this.stA,B=this.stB,G=this.reed;let a=0,b=0,g=0;const nearR=this.high?24:14;for(const[R,k]of lists){const i0=Math.max(0,Math.floor((x-R-X0)/16)),i1=Math.min(WX/16-1,Math.floor((x+R-X0)/16)),j0=Math.floor((z-R+512)/16),j1=Math.floor((z+R+512)/16),R2=R*R*.12;let keep=1;
      // more grass than there is room for: all of it nearby, and evenly less further off
      if(k){let n1=0,n2=0;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const s=this.cell(i,j).gr;for(let o=0;o<s.length;o+=21){const d=(s[o+1]-x)**2+(s[o+3]-z)**2;if(d<R2)n1++;else if(d<R*R)n2++}}keep=(G.instanceMatrix.count-n1)/Math.max(1,n2)}
      for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const c=this.cell(i,j),s=k?c.gr:c.st;for(let o=0;o<s.length;o+=21){const dx=s[o+1]-x,dz=s[o+3]-z,d=dx*dx+dz*dz;const Q=k?R:R*Math.floor(s[o])*.02;if(d>Q*Q)continue;let m,q;if(k){if(d>=R2&&s[o]>keep||g>=G.instanceMatrix.count)continue;m=G;q=g++}else if(A&&d<nearR*nearR*(s[o+4]>.4?4:1)&&a<A.instanceMatrix.count){m=A;q=a++}else{if(b>=B.instanceMatrix.count)continue;m=B;q=b++}const e=m.instanceMatrix.array;for(let t=0;t<16;t++)e[q*16+t]=s[o+5+t];if(!k)m.geometry.attributes.sd.array[q]=s[o]}}}
    for(const[m,n]of[[A,a],[B,b],[G,g]]){if(!m||!(part>>(m===G?1:0)&1))continue;m.count=n;m.visible=n>0;if(!n)continue;for(const t of[m.instanceMatrix,m.geometry.attributes.sd])if(t){t.clearUpdateRanges();t.addUpdateRange(0,n*t.itemSize);t.needsUpdate=true}}if(part&1){this.at0.value.x=x;this.at0.value.y=z}if(part&2){this.at1.value.x=x;this.at1.value.y=z}}
  // ---- drops
  drops(){const n=this.dn=this.weak?70:this.low?110:320,g=new THREE.InstancedBufferGeometry,q=new THREE.PlaneGeometry(2,2);g.index=q.index;g.setAttribute('position',q.attributes.position);this.dp=new Float32Array(n*8);const ib=this.db=new THREE.InstancedInterleavedBuffer(this.dp,8);ib.setUsage(THREE.DynamicDrawUsage);g.setAttribute('a',new THREE.InterleavedBufferAttribute(ib,4,0));g.setAttribute('b',new THREE.InterleavedBufferAttribute(ib,4,4));g.instanceCount=0;this.dv=[];this.dl={value:new THREE.Color(1,1,1)};
    const m=this.dm=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{L:this.dl},vertexShader:'attribute vec4 a,b;varying vec2 u;varying float o,k;void main(){u=position.xy;o=b.w;k=a.w;vec4 v=viewMatrix*vec4(a.xyz,1.);vec2 d=(viewMatrix*vec4(b.xyz,0.)).xy;float l=length(d);d=l>.01?d/l:vec2(0.,1.);float s=max(a.w,-v.z*.0011);v.xy+=(vec2(d.y,-d.x)*u.x+d*u.y*(1.+min(l*.16,1.6)))*s;gl_Position=projectionMatrix*v;}',fragmentShader:'uniform vec3 L;varying vec2 u;varying float o,k;void main(){float r=dot(u,u);if(r>1.)discard;float s=smoothstep(.08,.14,k);gl_FragColor=vec4(L*mix(.55+.9*exp(-6.*dot(u-vec2(-.3,.35),u-vec2(-.3,.35))),.85,s),o*mix(.85*(1.-r*r),.15*(1.-r)*(1.-r),s));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));m.frustumCulled=false;m.visible=false;this.group.add(m)}
  drop(x,y,z,vx,vy,vz,s,life){if(this.dv.length>=this.dn)return;this.dv.push([x,y,z,vx,vy,vz,s,life,life])}
  // a splash: rings on the water, drops, and a sound. size .1 = a step, 1 = a bike at speed, 3 = a fall from the sky
  splash(x,z,k=.3,vx=0,vz=0,loud=1,kind='step'){const y=this.level(x,z);if(y===null)return false;const e=this.u.rvE.value[this.ev=(this.ev+1)%this.u.rvE.value.length];e.set(x,z,0,Math.min(4,.35+k*1.2));const f=this.focus,d=f?Math.hypot(x-f.x,z-f.z):0;if(d<70){const n=Math.min(this.dn*.8,(4+k*60)*(this.low?.6:1))|0,q=Math.sqrt(k),R=Math.random;for(let i=0;i<n;i++){const a=R()*6.283,c=Math.cos(a),s=Math.sin(a);
      // a big one throws up a crown of clots at the rim, a jet in the middle, fine drops everywhere and a little mist
      const t=k>.6?i%8:9,mist=t===0,clot=t===1||t===2||t===3,jet=t===4,o=jet?.08*k:k*(.18+.22*R()),u=mist?.5+1.2*R():jet?.4*R():(clot?1.1+.9*R():.4+1.5*R())*q*1.6,up=mist?.8+1.2*R():jet?(2.6+1.9*R())*q*1.5:(clot?1.7+1.2*R():1+2.6*R())*q*1.6;
      this.drop(x+c*o,y+.02,z+s*o,c*u+vx*.35,up,s*u+vz*.35,mist?.16+.12*R():clot||jet?(.018+.034*R())*Math.min(2.1,.5+k*.55):.008+.014*R()*Math.min(1.6,.6+k),mist?.5+.4*R():.6+.6*R()+k*.2)}}
    if(loud){this.sound(x,z,k*loud);this.G?.emit?.('splash',{x,z,size:k,loud,kind,depth:this.depth(x,z)})}return true}
  sound(x,z,k){const S=this.G?.sound,ac=S?.ac;if(S?.water)return S.water(x,z,k);if(!ac||!S.live||S.off||ac.state!=='running'||ac.currentTime-(this.sT||0)<.06)return;const at=S.at?.(x,z,3+k*6,45+k*45)||{g:1,p:0};if(at.g<.02)return;this.sT=ac.currentTime;
    if(!this.sB){const n=ac.sampleRate*1.4|0,b=this.sB=ac.createBuffer(1,n,ac.sampleRate),d=b.getChannelData(0);let l=0,m=0;for(let i=0;i<n;i++){const t=i/ac.sampleRate,w=Math.random()*2-1;l+=(w-l)*.35;m+=(l-m)*.12;d[i]=(l-m)*Math.min(1,t*160)*Math.exp(-t*7)*1.5}for(let q=0;q<26;q++){const t0=.02+Math.random()*.55,f=380+Math.random()*1500,a=.16*Math.exp(-t0*3.2);for(let i=0;i<.05*ac.sampleRate;i++){const t=i/ac.sampleRate,j=(t0*ac.sampleRate|0)+i;if(j<n)d[j]+=a*Math.sin(6.283*f*(1+t*5)*t)*Math.exp(-t*90)*Math.min(1,t*900)}}}
    const s=ac.createBufferSource(),g=ac.createGain(),f=ac.createBiquadFilter(),p=S.pan(clamp(at.p,-1,1),S.sfx);s.buffer=this.sB;s.playbackRate.value=mix(1.5,.62,Math.min(1,k/2))*(.9+.2*Math.random());f.type='lowpass';f.frequency.value=1200+6500*at.g;g.gain.value=Math.min(1.1,.22+.5*Math.sqrt(k))*at.g;s.connect(f);f.connect(g);g.connect(p);s.start();s.onended=()=>{g.disconnect();p.disconnect()}}
  // ---- the game's clock
  attach(G){this.G=G;G.river=this;this.swimmer=new Swim(this);this.swimmer.attach(G);G.on('land',e=>{const d=this.depth(e.x,e.z);if(d>.05&&d<=DEEP){this.splash(e.x,e.z,clamp(e.speed/(e.chute?9:12),.4,3.2)*sm(.03,.25,d));if(e.speed>13&&d>.3){G.player.stun=Math.min(G.player.stun,.7)}}})}
  tick(dt){const G=this.G,D=this.data;if(!D||!G?.player)return;this.swimmer.tick(dt);this.swim=G.player.swim||0;this.under=(G.player.under||0)>.12;const p=G.player,x=p.pos.x,z=p.pos.z,d=this.depth(x,z),in_=d>.04&&p.pos.y<this.surf(x,z)-.02&&p.mode!=='fall'&&p.mode!=='chute'&&!p.carry;this.wading=in_?Math.min(d,this.surf(x,z)-p.pos.y):0;
    if(in_){const h=this.wading,v=Math.hypot(p.vx,p.vz);if(p.mode==='walk'){if(!p.air){const k=Math.exp(-36*sm(.05,.75,h)*dt);p.vx*=k;p.vz*=k}this.stride=(this.stride||0)+v*dt;if(v>.4&&this.stride>.55){this.stride=0;this.side=!this.side;const s=this.side?.13:-.13;this.splash(x+Math.cos(p.h)*s,z-Math.sin(p.h)*s,clamp(.05+v*.045+h*.12,.06,.5),p.vx,p.vz)}}
      else{const s=p.spec,V=Math.abs(p.v),drag=(s?.two?1.5+5*sm(.25,.6,h):.9+1.6*sm(.4,.8,h))*h/(s?.wid>1.9?.9:.45);p.v*=Math.exp(-drag*(.25+V*.13)*dt);this.stride=(this.stride||0)+V*dt;if(V>.8&&this.stride>Math.max(.5,V*.11)){this.stride=0;const L=(s?.len||1.8)*.36,W=s?.two?0:(s?.wid||0)*.42;for(const o of W?[-1,1]:[0])this.splash(x+Math.sin(p.h)*L+Math.cos(p.h)*W*o,z+Math.cos(p.h)*L-Math.sin(p.h)*W*o,clamp(V*.075*(.5+h),.1,1.3),Math.sin(p.h)*V*.6,Math.cos(p.h)*V*.6,o<1?1:0,'wheel')}}}
    // the others: a few at a time
    if((this.oT=(this.oT||0)-dt)<0){this.oT=.12;this.others(G.crowd?.list,.55,.14);this.others(G.traffic?.list,.9,.8);this.others(G.life?.animals?.live,.45,.12)}}
  others(L,step,k){if(!L)return;const f=this.focus,R=this.low?28:55;for(const o of L){if(!o||o.x===undefined||o.x>X1||f&&(Math.abs(o.x-f.x)>R||Math.abs(o.z-f.z)>R))continue;const s=this.seen??=new WeakMap,l=s.get(o);if(!l){s.set(o,{x:o.x,z:o.z});continue}const m=Math.hypot(o.x-l.x,o.z-l.z);if(m<step)continue;l.x=o.x;l.z=o.z;if(m<4&&this.depth(o.x,o.z)>.04&&(o.y===undefined||o.y<this.surf(o.x,o.z)))this.splash(o.x,o.z,k)}}
  frame(dt){const D=this.data,G=this.G;{/* seen from the air a missing piece is a hole in the valley: then a third of each picture's time goes into it, whatever the pace */let q=G&&!G.started?9:this.low?2.5:4;if(this.w.alt>25)q=clamp(dt*330,q*1.6,40);for(const p of this.pieces.values())if(p.job){q-=this.work(p,q);if(q<=0)break}}if(!D||!G||!this.stoneMat)return;const u=this.u,K=u.rvK.value,L=G.light,f=this.focus=G.camera?.focus||G.player.pos,cam=G.cam.position,rain=clamp(+G.weather?.rain||0,0,1);
    // the camera stays above the water
    {const y=this.level(cam.x,cam.z);if(y!==null&&cam.y<y+.16&&G.cam.position.y>y-4){cam.y=y+.16;G.cam.updateMatrixWorld()}}
    // rain fills the river slowly, and it falls again slowly
    this.storm=damp(this.storm,rain,rain>this.storm?.05:.02,dt);const st=this.force??this.storm;this.rise=.34*sm(.15,1,st);K.x=G.time%3600;K.y=this.rise;K.z=sm(.08,.75,st);K.w=rain;
    for(const e of u.rvE.value)e.z=Math.min(99,e.z+dt);const s=L.dir,c=Math.sqrt(1-(1-s.y*s.y)*.565);u.rvS.value.set(s.x*.752/c*.6,s.z*.752/c*.6,(1-L.night)*sm(.02,.3,s.y));
    const alt=Math.max(0,cam.y-f.y);const X=alt>40?cam.x:f.x,Z=alt>40?cam.z:f.z,m=this.moved;if(Math.hypot(X-m[0],Z-m[1])>(this.low?4:5)||(alt>130)!==m[2]){this.moved=[X,Z,alt>130];this.then=false;if(alt>130||X>X1+this.R1){this.stB.count=0;this.stB.visible=this.reed.visible=false;if(this.stA)this.stA.visible=false}else{const far=Math.hypot(X-m[0],Z-m[1])>30;this.place(X,Z,far?3:1);this.then=!far}}else if(this.then){this.then=false;this.place(m[0],m[1],2)}
    // squares that will be needed soon, one per picture, so that riding along never waits for them
    if(X<X1+50){const i=Math.floor((X-X0)/16),j=Math.floor((Z+512)/16),n=Math.ceil(this.R1/16)+2,q=this.nq=((this.nq||0)+1)%((2*n+1)**2);let a=q;for(let t=0;t<24;t++,a++){const x=i-n+a%(2*n+1),y=j-n+(a/(2*n+1)|0);if(x>=0&&x<WX/16&&!this.cells.has(y*64+x)&&this.pieces.has(Math.floor(y/32)-1)){this.nq=this.cell(x,y,this.low?.35:.8)?a:q-1;break}this.nq=a%((2*n+1)**2)}}
    // only the rows in front of the camera
    const ce=G.cam.matrixWorld.elements,h=Math.atan2(-ce[8],-ce[10]),cz=Math.cos(h),z=cam.z,wide=alt>60||Math.abs(cz)<.8;/* first choose the squares, then show the bed: the other way round it was missing for one picture after a cut */const q=this.pk??=[1e9,0,0,0];if(Math.abs(cam.x-q[0])+Math.abs(cam.z-q[1])>6||Math.abs(((h-q[2]+Math.PI)%6.28319+6.28319)%6.28319-Math.PI)>.2||(alt>60)!==q[3]){q[0]=cam.x;q[1]=cam.z;q[2]=h;q[3]=alt>60;for(const p of this.pieces.values())if(p.group.visible)this.pick(p,cam,h,alt>60)}for(const p of this.pieces.values()){if(!p.group.visible||!p.water)continue;const R=p.rowW,n=R.length-1,a=clamp(((wide||cz<0?-1e5:z-24)-p.z0)/4|0,0,n),b=clamp(Math.ceil(((wide||cz>0?1e5:z+24)-p.z0)/4),0,n);const off=this.low&&alt<14&&p.rd>380;p.bedM.visible=p.any&&!off;p.water.visible=R[b]>R[a]&&!off;   // far off on a phone the town hides it anyway
     p.water.geometry.setDrawRange(R[a],R[b]-R[a])}
    // drops
    const v=this.dv;if(v.length){const A=this.dp;let k=0;for(let i=0;i<v.length;i++){const q=v[i];q[7]-=dt;if(q[7]<=0){v[i]=v[v.length-1];v.pop();i--;continue}const big=q[6]>.08;q[4]-=(big?3:9.8)*dt;q[0]+=q[3]*dt;q[1]+=q[4]*dt;q[2]+=q[5]*dt;if(big){q[6]+=dt*.35;q[3]*=1-2*dt;q[5]*=1-2*dt}else if(q[4]<0){const y=this.level(q[0],q[2]);if(y!==null&&q[1]<y){q[7]=0;continue}}A.set([q[0],q[1],q[2],q[6],q[3],q[4],q[5],Math.min(1,q[7]/q[8]*2.2)],k*8);k++}this.dm.geometry.instanceCount=k;this.dm.visible=k>0;this.db.clearUpdateRanges();this.db.addUpdateRange(0,k*8);this.db.needsUpdate=true;this.dl.value.copy(L.haze).multiplyScalar(.75).add(this.sunC??=new THREE.Color);this.sunC.copy(L.color).multiplyScalar(L.sun.intensity*.10)}else this.dm.visible=false}
}
