// How much light street lamps and shop fronts throw at a place, seen from above: a small picture of the 256 m round the player (4 m a point), painted anew when the
// lamps near him change. Vehicles, steam and dust look themselves up in it. One look a corner, no draw, no real lights.
import * as THREE from 'three';
const N=64,M=4,D=new Uint8Array(N*N*4),A=new Float32Array(N*N*3),t=new THREE.DataTexture(D,N,N);t.minFilter=t.magFilter=THREE.LinearFilter;
// slO: middle x, z, 1/size, strength. slN: how much of the daylight is gone
export const SL={slT:{value:t},slO:{value:new THREE.Vector4(0,0,1/(N*M),0)},slN:{value:0}};
export const SL_V='uniform sampler2D slT;uniform vec4 slO;uniform float slN;vec3 streetLight(vec3 p){vec2 q=(p.xz-slO.xy)*slO.z;return slO.w>0.&&max(abs(q.x),abs(q.y))<.49?textureLod(slT,q+.5,0.).rgb*slO.w:vec3(0.);}\n// a body also gets the sky and what the town throws back\nvec3 bodyLight(vec3 p){return streetLight(p)*.72+slN*vec3(.095,.108,.140);}\n';
// for soft discs that have no light of their own: dark in the dark
export const SL_DIM='mix(vec3(1.),vec3(.045,.05,.065)+STREET*1.1,slN)';
let ox=0,oz=0;
function drop(x,z,r,R,G,B){const c=(x-ox)/M+N/2-.5,d=(z-oz)/M+N/2-.5,e=Math.ceil(r*2/M),q=M*M/(r*r);for(let j=Math.max(1,Math.ceil(d-e));j<=Math.min(N-2,d+e);j++)for(let i=Math.max(1,Math.ceil(c-e));i<=Math.min(N-2,c+e);i++){const w=Math.exp(-((i-c)**2+(j-d)**2)*q),o=(j*N+i)*3;A[o]+=R*w;A[o+1]+=G*w;A[o+2]+=B*w}}
// lamps: [{x,z,white}], life: the shops that are open (life.js)
export function paint(x,z,lamps,life){ox=Math.round(x/M)*M;oz=Math.round(z/M)*M;A.fill(0);for(const l of lamps)l.white?drop(l.x,l.z,7,.38,.46,.54):drop(l.x,l.z,7,.60,.37,.15);
  if(life?.done)for(const L of life.done.values()){const S=L.shops;if(!S)continue;for(let i=0;i<S.length;i+=12)if(Math.abs(S[i]-ox)<120&&Math.abs(S[i+2]-oz)<120)drop(S[i],S[i+2],5,.20,.18,.14)}
  for(let i=0,o=0;i<N*N;i++){for(let k=0;k<3;k++){const v=A[i*3+k];D[o++]=255*v/(1+v*.45)}D[o++]=255}t.needsUpdate=true;SL.slO.value.x=ox;SL.slO.value.y=oz}
