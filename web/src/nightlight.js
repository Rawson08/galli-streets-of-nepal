// How much light street lamps and shop fronts throw at a place, seen from above: a small picture of the 256 m round the player (4 m a point), painted anew when the
// lamps near him change. Vehicles, steam and dust look themselves up in it. One look a corner, no draw, no real lights.
import * as THREE from 'three';
import {lamps as YARD} from './lanes_data.json';
const N=64,M=4,D=new Uint8Array(N*N*4),A=new Float32Array(N*N*3),t=new THREE.DataTexture(D,N,N);t.minFilter=t.magFilter=THREE.LinearFilter;
// slO: middle x, z, height of the ground there, strength. slN: how much of the daylight is gone
export const SL={slT:{value:t},slO:{value:new THREE.Vector4(0,0,0,0)},slN:{value:0}};
export const SL_V='uniform sampler2D slT;uniform vec4 slO;uniform float slN;vec3 streetLight(vec3 p){vec2 q=(p.xz-slO.xy)*.00390625;return slO.w>0.&&max(abs(q.x),abs(q.y))<.49?textureLod(slT,q+.5,0.).rgb*slO.w:vec3(0.);}\n// a body also gets the sky and what the town throws back\nvec3 bodyLight(vec3 p){return streetLight(p)*.72+slN*vec3(.095,.108,.140);}\n';
// for soft discs that have no light of their own: dark in the dark
export const SL_DIM='mix(vec3(1.),vec3(.045,.05,.065)+STREET*1.1,slN)';
// ---- the same light for everything else: ground, walls, people, goods. All standard materials share three's pieces of shader, so one piece here serves them all, and one
// place gives them the numbers. By day it is skipped. Vehicles look themselves up in lampglass.js (OWN_SL).
const C=THREE.ShaderChunk;
C.lights_pars_begin+=`
#if defined(STANDARD)&&!defined(OWN_SL)
#define TOWN_LIGHT
uniform highp sampler2D slT;uniform highp vec4 slO;uniform highp float slN;
#endif`;
C.lights_fragment_end+=`
#ifdef TOWN_LIGHT
if(slO.w>.01){vec3 tp=cameraPosition-vViewPosition*mat3(viewMatrix);vec2 tq=(tp.xz-slO.xy)*.00390625;if(max(abs(tq.x),abs(tq.y))<.49){vec4 tl=textureLod(slT,tq+.5,0.);
float up=(normal*mat3(viewMatrix)).y,hi=tp.y-slO.z-(tl.a*255.-128.)*.25;   // the lamps hang at 6 m; what is higher gets little
reflectedLight.indirectDiffuse+=material.diffuseColor*tl.rgb*(slO.w*TOWN_K*(.62+.38*up)*(1.-smoothstep(3.,8.5,hi)));}}
#endif`.replace('TOWN_K','1.05');
{const P=THREE.MeshStandardMaterial.prototype;Object.defineProperty(P,'onBeforeCompile',{configurable:true,get(){return this._obc},set(f){const g=function(s,r){Object.assign(s.uniforms,SL);return f.call(this,s,r)};g.toString=()=>f.toString();Object.defineProperty(this,'_obc',{value:g,writable:true,configurable:true})}});
  const plain=function(s){Object.assign(s.uniforms,SL)};plain.toString=()=>'';Object.defineProperty(P,'_obc',{value:plain,writable:true})}   // materials without a change of their own
let ox=0,oz=0;const Hw=new Float32Array(N*N),Hy=new Float32Array(N*N);
function drop(x,z,r,R,G,B,y){const c=(x-ox)/M+N/2-.5,d=(z-oz)/M+N/2-.5,e=Math.ceil(r*2/M),q=M*M/(r*r);for(let j=Math.max(1,Math.ceil(d-e));j<=Math.min(N-2,d+e);j++)for(let i=Math.max(1,Math.ceil(c-e));i<=Math.min(N-2,c+e);i++){const w=Math.exp(-((i-c)**2+(j-d)**2)*q),o=(j*N+i)*3;Hw[j*N+i]+=w;Hy[j*N+i]+=w*y;A[o]+=R*w;A[o+1]+=G*w;A[o+2]+=B*w}}
// lamps: [{x,z,white}], life: the shops that are open (life.js)
export function paint(x,z,lamps,life,y0=0){ox=Math.round(x/M)*M;oz=Math.round(z/M)*M;A.fill(0);Hw.fill(1e-6);Hy.fill(0);for(const l of lamps)l.white?drop(l.x,l.z,7,.38,.46,.54,l.y-y0):drop(l.x,l.z,7,.60,.37,.15,l.y-y0);
  // tubes under the eaves of the market halls, bulbs at its gate: [x, ground, z, r, g, b, reach]
  for(const l of YARD||[])if(Math.abs(l[0]-ox)<120&&Math.abs(l[2]-oz)<120)drop(l[0],l[2],l[6],l[3],l[4],l[5],l[1]-y0);
  for(const l of life?.hot||[])if(Math.abs(l[0]-ox)<120&&Math.abs(l[2]-oz)<120)drop(l[0],l[2],l[6],l[3],l[4],l[5],l[1]-y0);   // bulbs over the food carts (food.js)
  // open shops: the light falls out over pavement and road. S: middle of the front, open: [2.. when open, direction out, width]
  const F=life?.fronts;if(F?.S)for(let i=0;i<F.n;i++){const x=F.S[i*3],z=F.S[i*3+2],o=F.open,k=i*4;if(o[k]<1||Math.abs(x-ox)>120||Math.abs(z-oz)>120)continue;const w=Math.min(1.5,o[k+3]/3),y=F.S[i*3+1]-y0;drop(x+o[k+1]*2,z+o[k+2]*2,5,.20*w,.175*w,.135*w,y)}
  for(let i=0,o=0;i<N*N;i++){for(let k=0;k<3;k++){const v=A[i*3+k];D[o++]=255*v/(1+v*.9)}D[o++]=Math.max(0,Math.min(255,128+4*Hy[i]/Hw[i]))}t.needsUpdate=true;SL.slO.value.x=ox;SL.slO.value.y=oz;SL.slO.value.z=y0}
