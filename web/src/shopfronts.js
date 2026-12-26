// Open shops. Each is one flat card in the wall; the room behind it is worked out for every dot: shelves whose goods really stand out (a ray walks into the room), a counter with a top, somebody behind it.
// Far off: small pictures of all 28 kinds in one sheet (data/l/shops.webp). Within some metres: one sharp sheet per kind (data/l/s/N.webp, tools/bake_shop_pack.py), a few at a time, laid over the small one softly.
import {DAY} from './hours.js';const O=DAY.shutters;
import * as THREE from 'three';
import {bits} from './slim.js';
import {solid} from './see.js';
// 0 grocery 1 clothes 2 phones 3 pharmacy 4 fruit 5 hardware 6 tea 7 sweets 8 shoes 9 cosmetics 10 electronics 11 books 12 jewellery 13 salon 14 pots 15 sarees 16 grain 17 bags 18 eatery 19 electrical 20 toys 21 tailor 22 motorbike parts 23 bakery 24 flowers and things for the prayer 25 furniture 26 watches and glasses 27 copies, photos, office
export const CTR=[0,6,1,1,3,7,4,2,-1,1,-1,9,8,-1,7,10,0,-1,-1,1,9,-1,9,2,-1,-1,11,9];
// height of the counter's top and how deep it is (0 = none: heaps, racks), and what it is made of
const TOP=[[.955,.5],[.95,.5],[1.125,.55],[0,0],[.735,.6],[0,0],[0,0],[0,0],[.95,.5],[.80,.58],[.90,.6],[.95,.5]];
// counters somebody can stand behind
export const STAND=c=>c>=0&&(c<6||c>7);
const CAP=2800,K=28,N=18;   // N numbers a shop: x y z angle kind counter top mirror width depth counter-distance glass keeper keeper-x height out(1 = the wall stands a little before the map's) dye closing-hour(99 = stays open)
export class Shopfronts{
  constructor(G,u){this.G=G;this.u=u;const low=G.q.low;this.L=low?4:8;this.near=low?9:12;this.at=new Array(this.L).fill(-1);this.lay=new Float32Array(K).fill(-1);this.fade=new Float32Array(K);this.busy=false;this.S=new Float32Array(CAP*3);this.kind=new Uint8Array(CAP);this.open=new Float32Array(CAP*4);this.late=0;this.end=new Float32Array(CAP).fill(99);this.from=new Float32Array(CAP);this.early=0;this.move=[];this.top=new Float32Array(CAP);this.n=0}
  init(map,keep){const g=new THREE.InstancedBufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,1,0,0,1,1,0,0,1,0],3));g.setAttribute('normal',new THREE.Float32BufferAttribute([0,0,1,0,0,1,0,0,1,0,0,1],3));g.setIndex([0,1,2,0,2,3]);
    this.a=['iA','iB','iC'].map(n=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(CAP*4),4);g.setAttribute(n,a);return a});
    const t=this.tex=new THREE.DataArrayTexture(null,1024,1152,this.L);t.colorSpace=THREE.SRGBColorSpace;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=2;t.source.dataReady=false;t.needsUpdate=true;this.made=false;
    const m=new THREE.MeshStandardMaterial({roughness:.6}),u=this.u,steps=this.G.q.low?12:22;solid(m);this.uni={shopT:{value:map},keepT:{value:keep},shopN:{value:t},lay:{value:this.lay},fadeK:{value:this.fade},room:u.room,T:u.T};
    m.customProgramCacheKey=()=>'lifeshop';m.onBeforeCompile=s=>{Object.assign(s.uniforms,this.uni);
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nattribute vec4 iA,iB,iC;uniform float lay[${K}],fadeK[${K}];varying vec3 vL;flat varying vec3 vE;flat varying vec4 vA,vB,vC4;flat varying vec2 vH;uniform float T;flat varying vec4 vK;`).replace('#include <begin_vertex>',`vec3 transformed=vec3(position.x*iB.x,position.y*iC.z,0.);vH=iC.zw;vL=transformed;vA=iA;vB=iB;vC4=vec4(iC.xy,lay[int(iA.x+.5)],fadeK[int(iA.x+.5)]);
{mat3 r=mat3(modelMatrix)*mat3(instanceMatrix);vE=transpose(r)*(cameraPosition-(modelMatrix*instanceMatrix[3]).xyz);}
// what the keeper does: turned away and busy (row 0), eyes on whoever comes near (1), now and then he talks with his hands (2) or reaches out to the goods (3)
if(iC.x>-.5){float h=fract(iC.y*7.13+iB.y*3.7),len=9.+h*7.,q=T/len+h*17.,c=floor(q),f=(q-c)*len,w=smoothstep(0.,.3,f)*smoothstep(2.8,2.5,f),n=smoothstep(5.2,4.7,length(vE.xz-vec2(iC.y,0.)));vK=w>0.?vec4(step(.5,n),fract(c*.618+h)<.5?2.:3.,w,0.):vec4(0.,1.,n,0.);vK.w=T+h*40.;}else vK=vec4(0.);`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
precision highp sampler2DArray;uniform sampler2D shopT,keepT;uniform sampler2DArray shopN;uniform float room,T;varying vec3 vL;flat varying vec3 vE;flat varying vec4 vA,vB,vC4;flat varying vec2 vH;flat varying vec4 vK;
// cloth, bags and toys are of other colours in the next shop
vec3 dye(vec3 c){float s=smoothstep(.62,.86,1.-min(c.r,min(c.g,c.b))/max(max(c.r,max(c.g,c.b)),.01));return vH.y<.5?c:mix(c,vH.y<1.5?c.brg:vH.y<2.5?c.gbr:c.rbg*.92,s);}
vec2 back(vec2 p){return vec2((mod(vA.x,4.)+clamp(p.x,.006,.994))*.25,(floor(vA.x*.25)+1.-clamp(p.y,.006,.994))*.11520737);}
vec3 fine(vec2 p,float l){return textureLod(shopN,vec3(clamp(p.x,.002,.998),(1.-clamp(p.y,.004,.996))*.52777778,vC4.z),l).rgb;}
// how far things stand out from the back wall at this place of the picture, in metres
float tall(vec2 p,float l){return p.y>.995?0.:textureLod(shopN,vec3(clamp(p.x,.004,.996)*.5,.77777778+(1.-clamp(p.y,.008,.992))*.22222222,vC4.z),l).g;}
// the picture is 3 m wide and goes on from its beginning in a wider shop; the walls at the sides show another piece of it
vec2 onB(vec3 p){return vec2(fract((p.x-vB.x*.5+vA.w)/3.+.5),p.y/2.36);}
vec2 onS(vec3 p,float s){return vec2(s>0.?.88+p.z/3.:.12-p.z/3.,p.y/2.36);}
// at the sides one looks along the shelves: heights are softened there, and big round things (tyres) stay flat
float low(vec3 p,float s){return abs(vA.x-22.)<.5&&p.y<.85?0.:min(tall(onS(p,s),2.6),.5);}`)
       .replace('#include <map_fragment>',`vec3 inner=vec3(0.);float glassy=0.;{
 float W=vB.x,D=vB.y,Z=vB.z,top=vA.z;vec3 e=vL-vE;float far=length(e);vec3 d=e/far;d.z=min(d.z,-1e-3);vec3 q=1./d;float pix=length(fwidth(d))*.6;
 float tz=-D*q.z,sx=d.x>0.?1.:-1.,tx=max(((d.x>0.?W:0.)-vL.x)*q.x,0.),ty=max(((d.y>0.?vH.x-.07:0.)-vL.y)*q.y,0.);
 float t=min(tz,min(tx,ty)),dep;int hit=tz<tx&&tz<ty?0:tx<ty?1:2;float steep=0.;
 bool close=vC4.z>=0.&&vC4.w>.01;
 if(close&&far<11.){ // walk into the room until something stands in the way
  float kb=vC4.w*smoothstep(11.,7.,far),ks=.14*kb,a=min(t,min((kb-D)*q.z,max(((sx>0.?W-ks:ks)-vL.x)*q.x,0.))),h=(t-a)/${steps}.,a0=a,b=a;bool got=false;float who=0.;
  for(int i=1;i<=${steps};i++){b=min(t,a0+h*float(i));vec3 p=vL+d*b;float zb=p.z+D,xs=sx>0.?W-p.x:p.x;
   if(zb<kb&&zb<tall(onB(p),0.)*kb){got=true;who=0.;break;}
   if(xs<ks&&p.z<-.04&&xs<low(p,sx)*ks*smoothstep(.04,.3,-p.z)){got=true;who=1.;break;}a=b;}
  if(got){for(int i=0;i<6;i++){float m=(a+b)*.5;vec3 p=vL+d*m;bool in_=who<.5?p.z+D<tall(onB(p),0.)*kb:(sx>0.?W-p.x:p.x)<low(p,sx)*ks*smoothstep(.04,.3,-p.z);if(in_)b=m;else a=m;}
   t=b;hit=who<.5?0:1;vec3 p=vL+d*t,o=p+vec3(who<.5?-d.x:0.,-d.y,who<.5?0.:-d.z)*.02;float h0=who<.5?tall(onB(p),0.):low(p,sx),h1=who<.5?tall(onB(o),0.):low(o,sx);steep=smoothstep(.04,.2,h0-h1);}
 }
 vec3 p=vL+d*t,c;dep=-p.z;float lod=log2(max((far+t)*pix*341.,1e-3))-.35;
 if(hit==0||(hit==1)){vec2 uv=hit==0?onB(p):onS(p,sx);if(uv.y>1.)c=vec3(.62,.6,.54);else{c=vec3(0.);if(vC4.w<.99)c=textureLod(shopT,back(uv),clamp(lod-1.7,0.,5.)).rgb;if(close)c=mix(c,fine(uv,max(lod,0.)),vC4.w);c=dye(c);}
  c*=(hit==0?.96:.62+.1*p.z/D)*(1.-.38*steep);}
 else if(d.y>0.){float l=smoothstep(.16,.1,abs(p.z+D*.45))*step(abs(p.x-W*.5),.62);c=mix(vec3(.42,.42,.39),vec3(3.2,3.1,2.8),l);}
 else{vec2 f=fract(p.xz*1.6),w2=fwidth(vL.xy*1.6)*2.+.006;float g=smoothstep(.0,w2.x,abs(f.x-.5)*-2.+1.-.02)*smoothstep(.0,w2.x,abs(f.y-.5)*-2.+1.-.02);vec3 fc=fract(vC4.y*7.3)<.35?vec3(.30,.27,.235):fract(vC4.y*7.3)<.65?vec3(.27,.12,.085):vec3(.21,.21,.20);c=mix(fc*.4,fc*(.9+.2*fract(sin(dot(floor(p.xz*1.6),vec2(12.9,78.2)))*437.5)),g)*(1.-.35*dep/D);
  if(vA.y>-.5)c*=1.-.45*smoothstep(.35,.0,abs(-p.z-Z-.2)-.25)*step(abs(p.x-W*.5),1.25);}
 // somebody behind the counter, breathing and shifting a little
 if(vC4.x>-.5){float kz=vA.y>-.5&&(vA.y<5.5||vA.y>7.5)?Z+.72:D-.62,tk=-kz*q.z;vec3 pk=vL+d*tk;float br=sin(vK.w*1.7),x=(pk.x-vC4.y-sin(vK.w*.7)*.014*pk.y)*(1.-.014*br*smoothstep(.95,1.2,pk.y)*smoothstep(1.55,1.35,pk.y))/.9+.5,y=pk.y*(1.-.004*br*smoothstep(.9,1.4,pk.y))/1.85+.005;
  if(tk<t&&kz<D-.25&&x>.02&&x<.98&&y>0.&&y<1.){vec2 ku=vec2((vC4.x+x)*.125,(1.-clamp(y,.004,.996))*.25);vec4 k=vK.z<.99?texture2D(keepT,ku+vec2(0.,vK.x*.25)):vec4(0.);if(vK.z>.01)k=mix(k,texture2D(keepT,ku+vec2(0.,vK.y*.25)),vK.z);if(k.a>.5){c=k.rgb*.8;t=tk;dep=kz;}}}
 // the counter: front, then its top
 if(vA.y>-.5){int n=int(vA.y+.5);float tc=-Z*q.z;vec3 pc=vL+d*tc;vec2 uc=vec2((pc.x-W*.5)/3.+.5,pc.y/1.3125);bool front=false;
  if(tc<t&&uc.x>0.&&uc.x<1.&&uc.y>0.&&uc.y<1.){vec2 a=vec2((mod(vA.y,4.)+clamp(uc.x,.006,.994))*.25,.80645161+(floor(vA.y*.25)+1.-clamp(uc.y,.012,.988))*.06451613);vec4 k=texture2D(shopT,a);
   if(close&&vC4.w>.5&&n==int(vD)){float l=max(lod-log2((far+t)/(far+tc)),0.);k=vec4(textureLod(shopN,vec3(clamp(uc.x,.003,.997),.52777778+(1.-clamp(uc.y,.008,.992))*.25,vC4.z),l).rgb,smoothstep(.12,.32,textureLod(shopN,vec3(.5+clamp(uc.x,.004,.996)*.5,.77777778+(1.-clamp(uc.y,.01,.99))*.22222222,vC4.z),max(l-1.,0.)).g));}
   if(k.a>.5){c=k.rgb;t=tc;dep=Z;front=true;}}
  vec2 tp=${TOP.map((q,i)=>i<TOP.length-1?`n==${i}?vec2(${q[0].toFixed(3)},${q[1].toFixed(2)}):`:`vec2(${q[0].toFixed(1)},${q[1].toFixed(1)})`).join('')};
  if(!front&&tp.x>0.&&d.y<0.){float th=(tp.x-vL.y)*q.y;vec3 ph=vL+d*th;if(th>0.&&th<t&&-ph.z>Z&&-ph.z<Z+tp.y&&abs(ph.x-W*.5)<1.1){c=(n==0||n==9||n==10?vec3(.30,.18,.10):n==1||n==8||n==11?vec3(.40,.46,.48):vec3(.44,.44,.45))*(.8+.25*smoothstep(Z+tp.y,Z,-ph.z));t=th;dep=-ph.z;}}}
 // daylight reaches in from the street, the tube light under the ceiling does the rest: bright on what is near it, dim in the corners and below
 {vec3 pl=vL+d*t;float ld=length((pl-vec3(clamp(pl.x,W*.5-.6,W*.5+.6),2.45,-D*.45))*vec3(1.,.9,1.));c*=mix(.50+.6*exp(-max(dep,0.)*.75),1.,.35)*(.56+.95/(.75+ld*ld*.42));if(mod(vA.x,3.)<.5)c*=vec3(1.05,.98,.86);}inner=c;float shut=step(top,vL.y),rail=step(vL.x,.05)+step(W-.05,vL.x);
 vec3 slat=vec3(.42,.44,.45)*(.72+.28*sin(vL.y*78.));if(vL.y>top&&vL.y<top+.07)slat=vec3(.2,.21,.22);if(vL.y<top)inner*=smoothstep(-.02,.35,top-vL.y)*.45+.55;
 if(vB.w>.5){float x=vL.x/W;float fr=step(abs(x-.34),.012)+step(abs(x-.66),.012)+step(abs(vL.y-2.1),.03)+step(vL.y,.07);glassy=1.-min(fr,1.);if(fr>.5){shut=1.;slat=vec3(.5,.52,.54);}}
 if(rail>.5){shut=1.;slat=vec3(.3,.31,.32);}
 diffuseColor.rgb=mix(vec3(0.),slat,shut);inner*=1.-shut;glassy*=1.-shut;}`.replace('int(vD)',`(${CTR.map((c,i)=>i<K-1?`vA.x<${i}.5?${c}:`:c).join('')})`))
       .replace('#include <roughnessmap_fragment>','float roughnessFactor=glassy>.5?.07:.7;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=inner*room;').replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nif(glassy<.5&&diffuseColor.r<.001)material.specularColor*=0.;')};
    const I=this.mesh=new THREE.InstancedMesh(g,m,CAP);I.name='shops';I.frustumCulled=false;I.count=0;I.receiveShadow=true;I.visible=false;this.G.scene.add(I);return I}
  // all shops of the tiles that are there, in the buffers
  place(done){const W=this.G.world,M=new THREE.Matrix4,I=this.mesh,[A,B,C]=this.a.map(a=>a.array),out=this.G.q.part?.158:.062;let n=0;for(const t of W.tiles.values()){const L=done.get(t.key);if(!L||!t.g.visible)continue;const S=L.shops;for(let i=0;i<S.length&&n<CAP;i+=N){const c=Math.cos(S[i+3]),s=Math.sin(S[i+3]),q=n*4,off=S[i+15]?out:-.012;M.set(s,0,c,S[i]+c*off,0,1,0,S[i+1],-c,0,s,S[i+2]+s*off,0,0,0,1);I.setMatrixAt(n,M);
      for(let k=0;k<4;k++){A[q+k]=S[i+4+k];B[q+k]=S[i+8+k]}C[q]=S[i+12];C[q+1]=S[i+13];C[q+2]=S[i+14];C[q+3]=S[i+16];this.S[n*3]=S[i]+s*S[i+8]/2;this.S[n*3+1]=S[i+1];this.S[n*3+2]=S[i+2]-c*S[i+8]/2;this.kind[n]=S[i+4];this.end[n]=S[i+17];this.top[n]=S[i+6];this.from[n]=this.dawn(S[i],S[i+2],S[i+4]);const up=this.up(n);if(!up)A[q+2]=.02;this.open.set([A[q+2],c,s,S[i+8]],n*4);n++}}this.move.length=0;this.again?.();
    this.n=I.count=n;I.instanceMatrix.needsUpdate=true;for(const a of this.a)a.needsUpdate=true}
  // the clock stands still at night (light.js), so closing time comes by itself: a minute of play is an hour. By day everything is open
  hour(){const h=this.G.light?.time??12;return h<6?24.5:h+(h>19?this.late/60:0)}
  // the morning: every shop has its own minute between 6:15 and 7:30. Tea, sweets, bakeries and pharmacies are up before everybody else, but not in the bazaar of Amarpath.
  // The clock of the game stands: who stays there from 6 to 7:30 sees them go up all the same, a minute of play is an hour
  dawn(x,z,k){if((k===3||k===6||k===7||k===23)&&(x-73)**2+(z+90)**2>16900)return 0;const h=Math.sin(x*12.9898+z*78.233)*43758.5;return O.first+(h-Math.floor(h))*(O.last-O.first)}
  // which goods stand outside by now: those of the shops that opened before the last quarter of an hour; by day all
  step(){const t=this.G.light?.time??12;return t>=O.dark&&t<O.last+.1?Math.floor((t+this.early/60)*4)/4:99}
  up(i){const t=this.G.light?.time??12;return t>=O.dark&&t<O.last+.1?t+this.early/60>=this.from[i]:this.hour()<this.end[i]}
  // some shops pull their shutter down in the evening: 1.4 s, with a rattle (G.emit 'shutter'). Far ones just are shut when one comes near
  close(){const t=this.G.light?.time??12,many=t<O.last+.1?3:1,c=this.G.cam.position;let far=false;for(let i=0;i<this.n;i++){const up=this.up(i),is=this.open[i*4]>.1;if(up===is||this.move.some(m=>m.i===i))continue;const x=this.S[i*3],z=this.S[i*3+2];
      if(Math.hypot(x-c.x,z-c.z)<45){if(this.move.length>many)continue;this.move.push({i,up,t:0});this.G.emit('shutter',{x,z,up})}else{this.a[0].array[i*4+2]=this.open[i*4]=up?this.top[i]:.02;far=true}}
    if(far){this.a[0].needsUpdate=true;this.again?.()}}
  pull(dt){for(const m of this.move){m.t=Math.min(1,m.t+dt/1.4);const e=m.t*m.t*(3-2*m.t),k=m.up?e:1-e;this.a[0].array[m.i*4+2]=Math.max(.02,this.top[m.i]*k);if(m.t===1){this.open[m.i*4]=m.up?this.top[m.i]:.02;m.done=true;this.again?.()}}this.a[0].needsUpdate=true;this.move=this.move.filter(m=>!m.done)}
  // open shops within 30 m, nearest first: their light falls on the pavement after dark (lamps.js)
  light(p){const o=[];for(let i=0;i<this.n;i++){const x=this.S[i*3],z=this.S[i*3+2],d=Math.hypot(x-p.x,z-p.z);if(d<30&&this.open[i*4]>2)o.push({d,x:x+this.open[i*4+1]*1.2,z:z+this.open[i*4+2]*1.2,y:this.S[i*3+1],a:this.open[i*4+1],b:this.open[i*4+2],w:this.open[i*4+3]*.62,warm:this.kind[i]%3===0})}return o.sort((a,b)=>a.d-b.d)}
  // which kinds stand near the eye? the sharp sheets of the nearest ones are fetched and laid into the array
  look(){const c=this.G.cam.position,S=this.S,R=this.near,best=this.best??=new Float32Array(K);best.fill(1e9);for(let i=0;i<this.n;i++){const x=S[i*3]-c.x,z=S[i*3+2]-c.z,y=S[i*3+1]-c.y;if(x>R||x<-R||z>R||z<-R||y>6||y<-9)continue;const d=x*x+z*z;if(d<best[this.kind[i]])best[this.kind[i]]=d}
    if(this.busy)return;let k=-1,b=R*R;for(let i=0;i<K;i++)if(best[i]<b&&this.lay[i]<0&&!(this.bad?.[i]>performance.now())){b=best[i];k=i}if(k<0)return;
    // a free layer, or that of the kind which is furthest away now
    let l=this.at.indexOf(-1);if(l<0){let w=b*1.5+4;for(let i=0;i<this.L;i++)if(best[this.at[i]]>w){w=best[this.at[i]];l=i}if(l<0)return}
    this.busy=true;this.fetch(k,l).catch(e=>{(this.bad??={})[k]=performance.now()+8000;console.warn('shop picture',k,e)}).finally(()=>this.busy=false)}
  async fetch(k,l){const im=await bits('data/l/s/'+k+'.webp'),R=this.G.R,t=this.tex,o=this.at[l];if(o>=0){this.lay[o]=-1;this.fade[o]=0}if(!this.made){this.made=true;R.initTexture(t)}
    const p=new THREE.Texture(im);t.generateMipmaps=true;R.copyTextureToTexture(p,t,null,new THREE.Vector3(0,0,l));p.dispose();im.close?.();this.at[l]=k;this.fade[k]=0;this.lay[k]=l}
  frame(dt){const now=this.G.light?.time??12;if(now>19)this.late+=dt;else this.late=0;if(now>=6&&now<O.last+.1)this.early+=dt;else this.early=0;if(this.move.length)this.pull(dt);for(const k of this.at)if(k>=0&&this.fade[k]<1)this.fade[k]=Math.min(1,this.fade[k]+dt*3);if((this.t=(this.t||0)-dt)<0){this.t=.2;this.look();this.close()}}
}
