// Light that goes back to where it came from: road signs, number plates, reflectors. A lamp must point at the thing, and the eye must be near the line from the lamp.
// Two or three dot products for each lamp and no real light. The road's own shader (world.js) has a shorter form of it for painted lines and kerbs.
import * as THREE from 'three';
export const CARS=3;
export const RETRO=`
uniform vec4 lampP,carP[${CARS}];uniform vec3 lampD,carD[${CARS}];
float back(vec3 p,vec3 n,vec4 P,vec3 D,float eye){if(P.w<.01)return 0.;vec3 l=p-P.xyz;float d=length(l);if(d>150.||d<.3)return 0.;l/=d;
  float a=1.-dot(normalize(p-cameraPosition),l);return P.w*smoothstep(.80,.985,dot(l,D))*smoothstep(.05,.5,-dot(l,n))*exp(-a*eye)*(1.-smoothstep(110.,150.,d))/(1.+d*d*.0009);}
float retro(vec3 p,vec3 n){float s=back(p,n,lampP,lampD,70.);for(int i=0;i<${CARS};i++)s+=back(p,n,carP[i],carD[i],45.);return min(s,1.3);}`;
export function lamps(U){if(!U.carP){U.carP={value:Array.from({length:CARS},()=>new THREE.Vector4(0,-999,0,0))};U.carD={value:Array.from({length:CARS},()=>new THREE.Vector3(0,0,1))}}return{lampP:U.lampP,lampD:U.lampD,carP:U.carP,carD:U.carD}}
// the lamps of the vehicles nearest to the eye
const best=[];
export function others(U,list,eye,night){lamps(U);best.length=0;if(night>.15)for(const v of list){if(v.fx===undefined||v.type==='bike')continue;const d=Math.hypot(v.x-eye.x,v.z-eye.z);if(d>45)continue;let i=best.length;while(i&&best[i-1][0]>d)i--;best.splice(i,0,[d,v]);if(best.length>CARS)best.pop()}
  for(let i=0;i<CARS;i++){const P=U.carP.value[i],b=best[i];if(!b){P.w=0;continue}const v=b[1],h=v.hl||1;P.set(v.x+v.fx*h,v.y+(h>3?1:.8),v.z+v.fz*h,night*.5*(1-Math.max(0,b[0]-30)/15));U.carD.value[i].set(v.fx,-.12,v.fz).normalize()}}
