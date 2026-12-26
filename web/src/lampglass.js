// The lamps of vehicles: the glass of the model itself lights up, in its own outline. lampshapes.json has the outlines of every model as seen straight from the
// front (f) and from behind (r), in cm: [side, height, ...] corners or [[side, height, half width, half height]] for round ones (-1: the lower half only).
// L low beam, H high beam, P housing, side and fog lamp, T tail and brake, B indicator, R reverse. They become small masks (one picture for front and one for back), and
// the shader looks a face up by its place on the vehicle: so the same outlines serve every distance, the parked ones and the player's own.
import * as THREE from 'three';
import {SL,SL_V} from './nightlight.js';
import SH from './lampshapes.json';
const ALIAS={HiAce:'Micro2',JeepPolice:'JeepLong',OldTaxi:'Sedan',WagonTaxi:'Wagon',EHatch:'Compact',ECar:'Hatch',SchoolVan:'VanHire',Ambulance:'VanHire',PoliceVan:'VanHire',Vino:'scooter'},NAMES=Object.keys(SH),N=NAMES.length;
let S=128;   // points along each side of a mask; phones take half (OwnLamps)
export {SL_V};export const shape=t=>SH[ALIAS[t]||t];
export const lampNo=t=>NAMES.indexOf(ALIAS[t]||t)+1;
// which picture is being put together: only what was drawn in it may have a light (lamps.js)
export const NOW={k:0};
// bits of the state: which lamps are on, and which head lamp is broken (right, left)
export const LOW=1,HIGH=2,BRAKE=4,LEFT=8,RIGHT=16,BACK=32,BAD_R=64,BAD_L=128;
const CH={f:{L:0,H:1,B:2,P:3},r:{T:1,B:2,R:3}};
// ---- masks
function face(D,k,list,side,box){const o=k*S*S*4,w=1/box[2]/S*100;for(const s of list){const c=CH[side][s[0]],e=Array.isArray(s[1])?s[1]:null,p=e?null:s.slice(1).map((v,i)=>i%2===0&&v===0?-3:v),half=e&&s[2];let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;if(e){x0=e[0]-e[2];x1=e[0]+e[2];y0=e[1]-e[3];y1=e[1]+e[3]}else for(let i=0;i<p.length;i+=2){x0=Math.min(x0,p[i]);x1=Math.max(x1,p[i]);y0=Math.min(y0,p[i+1]);y1=Math.max(y1,p[i+1])}
    const bx=(Math.max(x0,-(s[1]===0?x1:1e9))+x1)/2,cx=x0<0&&!e?0:bx,cy=(y0+y1)/2,rx=Math.max(1.5,(x1-(x0<0&&!e?0:x0))*(x0<0&&!e?1:.5)),ry=Math.max(1.5,(y1-y0)/2),A=Math.max(0,Math.floor((x0-box[0]*100)/w)-1),Z=Math.min(S-1,Math.ceil((x1-box[0]*100)/w)+1),C=Math.max(0,Math.floor((y0-box[1]*100)/w)-1),E=Math.min(S-1,Math.ceil((y1-box[1]*100)/w)+1);
    for(let j=C;j<=E;j++)for(let i=A;i<=Z;i++){const x=box[0]*100+(i+.5)*w,y=box[1]*100+(j+.5)*w;let d;// distance to the edge, inside +
        if(e){const u=(x-e[0])/e[2],v=(y-e[1])/e[3];d=(1-Math.hypot(u,v))*Math.min(e[2],e[3]);if(half)d=Math.min(d,(y-e[1])*half)}else{let m=1e9,t=false;for(let a=0,b=p.length-2;a<p.length;b=a,a+=2){const ax=p[a],ay=p[a+1],ex=p[b]-ax,ey=p[b+1]-ay,q=Math.max(0,Math.min(1,((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey||1)));m=Math.min(m,Math.hypot(x-ax-ex*q,y-ay-ey*q));if((ay>y)!==(p[b+1]>y)&&x<ex*(y-ay)/ey+ax)t=!t}d=t?m:-m}
        const cov=Math.max(0,Math.min(1,.5+d/w));if(!cov)continue;const r=Math.hypot((x-cx)/rx,(y-cy)/ry),head=c<2&&side==='f',low=s[0]==='P'?.16:head?.30:.42,I=(low+(1-low)*Math.exp(-r*r*(head?2.6:1.5))*(s[0]==='P'?.2:1))*(.72+.28*Math.min(1,Math.max(0,d)/1.2)),n=o+(j*S+i)*4;
        for(let q=0;q<4;q++)D[n+q]=D[n+q]*(1-cov)+(q===c?I*255*cov:0)}}}
function boxOf(list){if(!list.length)return[0,-99,1];let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const s of list){const e=Array.isArray(s[1])?s[1]:null,p=e?[e[0]-e[2],e[1]-e[3],e[0]+e[2],e[1]+e[3]]:s.slice(1);for(let i=0;i<p.length;i+=2){x0=Math.min(x0,p[i]);x1=Math.max(x1,p[i]);y0=Math.min(y0,p[i+1]);y1=Math.max(y1,p[i+1])}}x0=Math.max(0,x0-2);y0-=2;const z=Math.max(x1+2-x0,y1+2-y0)/100;return[x0/100,y0/100,1/z]}
// -> the pictures and numbers of all models (also written out for the PC version: tools/lamps/masks.mjs)
export function masks(){const K=[],at=[],B=[],C=[];NAMES.forEach(n=>{const m=SH[n];['f','r'].forEach((s,j)=>{const t=s+JSON.stringify(m[s]),b=boxOf(m[s]);let k=K.findIndex(q=>q[0]===t);if(k<0)k=K.push([t,m[s],s,b])-1;at.push(k);B.push([...b,m.x[j]])});C.push([m.warm??.5,m.pow??1,m.paint||0,m.two||0])});const D=new Uint8Array(S*S*4*K.length);K.forEach((q,k)=>face(D,k,q[1],q[2],q[3]));return{S,N,NAMES,D,B,C,at,layers:K.length}}
// a sticker nobody would put there: over the glass of a lamp. Its corners fall together, so it is gone
const CAR={Mpv:'Innova',VanHigh:'HighAmbulance'};
export function offGlass(r,n){const m=SH[CAR[n]||n];if(!m)return r;const B=['f','r'].map(s=>m[s].filter(q=>q[0]!=='P').map(q=>{const e=q[1],X=q.filter((_,i)=>i%2),Y=q.filter((_,i)=>i&&i%2===0);return Array.isArray(e)?[e[0]-e[2],e[0]+e[2],e[1]-e[3],e[1]+e[3]]:[Math.min(...X),Math.max(...X),Math.min(...Y),Math.max(...Y)]}));r.traverse(o=>{const p=o.geometry?.attributes.position,k=o.geometry?.attributes._vt;if(!p||!k)return;const S=[],hit=[];for(let i=0;i<p.count;i++){const t=k.getZ(i);if(t!==7&&t!==15)continue;S.push(i);const x=p.getX(i),y=p.getY(i)*100,z=Math.abs(p.getZ(i))*100;if(Math.abs(x)>1&&B[x>0?0:1].some(b=>z>b[0]&&z<b[1]&&y>b[2]&&y<b[3]))hit.push([x,y/100,p.getZ(i)])}
  if(hit.length)for(const i of S)if(hit.some(h=>Math.hypot(h[0]-p.getX(i),h[1]-p.getY(i),h[2]-p.getZ(i))<.15))p.setXYZ(i,hit[0][0],hit[0][1],hit[0][2]);if(hit.length&&globalThis.__stick)__stick(n,hit)});return r}
let U=null;

// the numbers of a model stand in a small picture, one row each: box in front, box behind, colour and power, which masks. A phone has no room for so many uniforms
function table(m){const T=new Float32Array(N*16);for(let i=0;i<N;i++){const m0=SH[NAMES[i]];T.set(m.B[i*2],i*16);T.set(m.B[i*2+1],i*16+4);T.set(m.C[i],i*16+8);T[i*16+12]=m.at[i*2];T[i*16+13]=m.at[i*2+1];T[i*16+14]=m0.lift||0;/* how far back the glass reaches; below 0: no amber behind */T[i*16+15]=(m0.x2||99)*(m0.r.some(q=>q[0]==='B')?1:-1)}const t=new THREE.DataTexture(T,4,N,THREE.RGBAFormat,THREE.FloatType);t.needsUpdate=true;return t}
export function lampU(){if(U)return U;const m=masks(),t=new THREE.DataArrayTexture(m.D,S,S,m.layers);t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;t.onUpdate=()=>{t.onUpdate=null;t.source.data={width:S,height:S,depth:m.layers,data:null,lent:true}};return U={...SL,lmK:{value:new THREE.Vector4(1,1,1,1)},lmP:{value:new THREE.Vector4(0,0,0,0)},lmD:{value:new THREE.Vector3(0,0,-1)},lmT:{value:t},lmB:{value:table(m)}}}
// ---- shader. vLm: xyz = where the vehicle points, as the camera sees it; w = number of the model * 256 + state
export const LAMP_F=`
#define OWN_SL
#ifndef LAMP_BAD
#define LAMP_BAD 0.
#define LAMP_AGE 0.
#define LAMP_CAR 0.
#endif
precision highp sampler2DArray;uniform sampler2DArray lmT;uniform highp sampler2D lmB;uniform vec4 lmK,lmP;uniform vec3 lmD;flat varying vec4 vLm;varying vec3 vSl;
#define ON(b) (mod(floor(st/b),2.)>.5)
vec3 lampGlass(vec3 P,vec3 V,inout vec3 dif,inout float rg,inout float mt){vec2 q=vec2(P.z,P.y),dx=dFdx(q),dy=dFdy(q);float no=floor(vLm.w/256.),st=mod(vLm.w,256.);float up=.46+.54*max(0.,dot(normalize(vNormal),(viewMatrix*vec4(0.,1.,0.,0.)).xyz));vec3 K=vSl*up,K0=.06*min(vSl,vec3(.12))*up,E;   // street lamps and shops, mostly from above

 if(lmP.w>0.&&LAMP_CAR>.5){vec3 o=-vViewPosition-lmP.xyz;float a=dot(o,lmD);if(a>.4){vec3 c=o-lmD*a;float r=dot(c,c)/(a*a*.10+.35);K+=vec3(1.,.86,.64)*lmP.w*exp(-r)*clamp(.25+.75*dot(normalize(vNormal),-normalize(o)),0.,1.)*2.2/(1.+a*a*.012);}}
 E=dif*K+K0;if(no<.5)return E;float lift=1.+texelFetch(lmB,ivec2(3,int(no)-1),0).z;E*=lift;   // a model with a very dark picture gets more
 bool fr=P.x>0.;int L=int(no)-1,i=fr?0:1;vec4 B=texelFetch(lmB,ivec2(i,L),0),C=texelFetch(lmB,ivec2(2,L),0);float s=fr?1.:-1.,sz=P.z<0.?-1.:1.;vec2 u=(vec2(abs(P.z),P.y)-B.xy)*B.z;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.||P.x*s<B.w)return E;float x2=texelFetch(lmB,ivec2(3,L),0).w;if(!fr&&-P.x>abs(x2))return E;bool turn=sz>0.?ON(16.):ON(8.);
 vec4 m=textureGrad(lmT,vec3(u,texelFetch(lmB,ivec2(3,L),0)[i]),dx*vec2(sz,1.)*B.z,dy*vec2(sz,1.)*B.z);float all=m.r+m.g+m.b+m.a;if(all<.02)return E;

 float cv=smoothstep(.03,.22,all),l=dot(dif,vec3(.33)),mx=max(dif.r,max(dif.g,dif.b)),grey=1.-smoothstep(.15,.5,(mx-min(dif.r,min(dif.g,dif.b)))/max(mx,.02)),fd=dot(V,vLm.xyz)*s,see=smoothstep(-.08,.18,fd),toMe=.30+.70*pow(clamp(fd,0.,1.),4.);bool bad=fr&&(C.w>.5?ON(64.)||ON(128.):sz>0.?ON(64.):ON(128.));float now=bad?LAMP_BAD:1.;vec3 G=vec3(0.);
 // the glass itself: smooth, and in the colour of its lamp where the model has only grey there
 rg=mix(rg,.12,cv*.8);mt=mix(mt,0.,cv*.7);float ki=smoothstep(.04,.25,m.b);dif=mix(dif,vec3(.62,.21,.012)*(.45+.8*min(l,.7)),ki*max(grey,max(max(step(dif.g*.6,dif.b),step(dif.r,dif.g*1.4)),1.-smoothstep(.05,.12,dif.g/max(dif.r,.01)))));   // also where the paint of the body has run over the glass
 if(fr){float h=max(m.r,m.g),kp=smoothstep(.03,.15,h+m.a)*C.z;dif=mix(dif,vec3(.035)+vec3(.50,.52,.55)*pow(max(h,m.a*.5),1.3),kp);if(bad)dif*=.45;
  if(ON(1.)){vec3 hc=mix(vec3(.82,.91,1.),vec3(1.,.63,.27),min(1.,C.x+.35*LAMP_AGE));float pl=min(dot(dif,vec3(.33)),.8),pt=.07+1.5*pl*pl+.25*pl;G+=hc*C.y*now*toMe*lmK.x*(pt*(pow(m.r,1.5)*6.+m.g*(ON(2.)?6.*m.g:.35)+m.a*1.2)+pow(max(m.r,ON(2.)?m.g:0.),7.)*2.2);}}
 else{float kt=smoothstep(.04,.25,m.g);dif=mix(dif,vec3(.36,.012,.010)*(.45+.9*min(l,.7)),kt*max(grey,smoothstep(.3,.5,max(dif.g,dif.b)/max(dif.r,.01))));dif=mix(dif,vec3(l),smoothstep(.04,.25,m.a));float pt=.35+1.6*min(mx,.55);if(ON(1.))G+=vec3(1.,.0,.003)*m.g*pt*.26*lmK.y;if(ON(4.)||x2<0.&&turn)G+=vec3(1.,.004,.006)*(m.g*.9+pow(m.g,5.)*.6)*pt*1.15*lmK.z;if(ON(32.))G+=vec3(1.,.93,.80)*m.a*2.6*(.4+l);}
 if(turn)G+=vec3(1.,.33,.0)*(m.b*1.3+pow(m.b,5.)*1.1)*(.4+1.1*min(mx,.55))*lmK.w;
 return (dif*K+K0)*lift+G*see*cv;}   // dif is the colour of the glass by now, not the paint
`;
export const LAMP_USE='#include <emissivemap_fragment>\ntotalEmissiveRadiance+=lampGlass(LAMP_P,normalize(vViewPosition),diffuseColor.rgb,roughnessFactor,metalnessFactor)';
// a number between 0 and 1 (how much of the vehicle is there) and its lamps travel together
export const packFade=(no,st,f)=>no?2+no*256+st+f*.98:f;
// A parked vehicle changes its detail dot by dot over some metres of the way (10 on good computers, where it is 26 m away): below 0 = the fine shape, goes away with the distance; below -1e5 = the plain one, comes in at the very dots the fine one leaves.
// PARK = where the player is (x, z), his height squared, and the distance at which it happens
export const PARK={value:new THREE.Vector4(0,0,0,26)},side=(f,n)=>n?-f-(n>1?1e5:0):f;
export const UNPACK='float lampF_=0.,fadeF_=abs(fade),pk_=0.;if(fade<0.){pk_=1.;if(fadeF_>1e5){pk_=2.;fadeF_-=1e5;}}if(fadeF_>1.5){lampF_=floor(fadeF_-2.);fadeF_=min(1.,fract(fadeF_)/.98+.002);}if(pk_>.5){vec2 q_=instanceMatrix[3].xz-PARK.xy;fadeF_=clamp((PARK.w+1.-sqrt(dot(q_,q_)+PARK.z))/(PARK.w*.38),0.,1.);if(pk_>1.5)fadeF_-=2.;}';
// ---- the player's own: every material of the model gets the lamps; each corner keeps its place on the vehicle (lp), however the handlebar turns
export function lampOwn(v,root,type){const no=lampNo(type);const u=v.lampU??={uLs:{value:no*256},uLf:{value:new THREE.Vector3(0,0,1)}};v.lampNo=no;root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),M=new THREE.Matrix4,p=new THREE.Vector3,made=new Map;
  root.traverse(o=>{if(!o.isMesh)return;let wheel=!no;for(let q=o;q&&q!==root;q=q.parent)if(/^w[fr]\d/.test(q.name))wheel=true;const g=o.geometry,a=g.attributes.position;M.multiplyMatrices(inv,o.matrixWorld);const L=new Float32Array(a.count*3);if(!wheel)for(let i=0;i<a.count;i++)p.fromBufferAttribute(a,i).applyMatrix4(M).toArray(L,i*3);g.setAttribute('lp',new THREE.BufferAttribute(L,3));
    let m=made.get(o.material);if(!m){const b=o.material,own=b.userData.lamp?b:b.clone();if(own!==b){own.onBeforeCompile=b.onBeforeCompile;own.customProgramCacheKey=b.customProgramCacheKey;own.userData={...b.userData}}m=lampMat(own,u);made.set(b,m)}o.material=m})}
function lampMat(m,u){const f=m.onBeforeCompile,k=m.customProgramCacheKey?.()||'',clear=m.transparent;m.onBeforeCompile=(s,r)=>{f?.call(m,s,r);Object.assign(s.uniforms,lampU(),u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 lp;uniform float uLs;uniform vec3 uLf;flat varying vec4 vLm;varying vec3 vLp,vSl;\n'+SL_V).replace('#include <begin_vertex>','#include <begin_vertex>\nvLp=lp;vSl=bodyLight((modelMatrix*vec4(position,1.)).xyz);vLm=vec4(normalize(mat3(viewMatrix)*uLf),uLs);');
    s.fragmentShader=s.fragmentShader.replace('void main() {','varying vec3 vLp;\n'+LAMP_F+'\nvoid main() {').replace('#include <emissivemap_fragment>',LAMP_USE.replace('LAMP_P','vLp')+(clear?'/max(diffuseColor.a,.2);':';'))};m.customProgramCacheKey=()=>k+'|lamp'+(clear?1:0);m.needsUpdate=true;return m}
const W=new THREE.Vector3;
// what the player's lamps do now. dt in seconds
export class OwnLamps{
  constructor(G){this.G=G;this.st=0;if(G.q.low&&!U)S=64}
  frame(dt,night){const G=this.G,p=G.player,v=p.mode==='drive'?p.veh:null;if(this.v&&this.v!==v&&this.v.lampU)this.v.lampU.uLs.value=this.v.lampNo*256;this.v=v;this.st=0;const u=v?.lampU;lampU().lmP.value.w=0;if(!u)return;const c=G.ctl||{},V=p.v||0,bad=p.dmg?.s?.lamp;
    // the switches of the driver's place say what is on (switches.js): head lamp and high beam, indicators, hazard lights, reverse
    const w=p.hands?.sw,b=w?w.beam:night>.12?1:0;let s=0;if(b)s|=LOW|(b>1.2?HIGH:0);if((c.brake||0)>.05&&V>-.2||c.hand&&!p.spec.two||Math.abs(V)<.05&&!((c.gas||0)>.05))s|=BRAKE;if(w?w.back>.3:V<-.2)s|=BACK;if(w?.lit)s|=w.hazard?LEFT|RIGHT:w.blink>0?LEFT:RIGHT;if(bad)s|=BAD_R;this.st=s;
    u.uLs.value=v.lampNo*256+s;const L=lampU(),c2=G.cam;if(c2&&s&LOW){const h=p.visH??p.h,m=shape(v.type)||{},k=p.spec.len*.42;c2.updateMatrixWorld();W.set(p.vis.x+Math.sin(h)*k,p.vis.y+.8,p.vis.z+Math.cos(h)*k).applyMatrix4(c2.matrixWorldInverse);L.lmP.value.set(W.x,W.y,W.z,(m.pow??1)*(bad?.5:1)*Math.min(1,night)*(b>1.2?1.5:1));L.lmD.value.set(Math.sin(h),-.02,Math.cos(h)).transformDirection(c2.matrixWorldInverse)}const e=v.body.matrixWorld.elements;u.uLf.value.set(e[0],e[1],e[2]).normalize()}
}
