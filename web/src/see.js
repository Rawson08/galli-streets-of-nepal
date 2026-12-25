// Whatever stands between the camera and the player is cut away in a narrow opening, just wide enough to see him: people, carts, vehicles, trees. Built into every lit material, before anything is compiled.
// Walls, ground and water are left out (define NOSEE): the camera keeps clear of those by itself.
import * as THREE from 'three';
const C=THREE.ShaderChunk,L=THREE.ShaderLib;
// a = the player's middle as the camera sees it, and how close to him the clearing ends; b = its radius at the player, how near the camera everything goes
export const SEE={a:{x:0,y:0,z:-1e4,w:0},b:{x:0,y:0,z:0,w:0}};
for(const k of['physical','standard','lambert','phong'])if(L[k]){L[k].uniforms.seeA={value:SEE.a};L[k].uniforms.seeB={value:SEE.b}}
C.logdepthbuf_pars_fragment+=`
#if defined(STANDARD)&&!defined(NOSEE)
uniform vec4 seeA,seeB;
#endif
`;
C.logdepthbuf_fragment+=`
#if defined(STANDARD)&&!defined(NOSEE)
if(seeB.w>0.){vec3 q=-vViewPosition;float D=length(seeA.xyz),al=dot(q,seeA.xyz)/D;if(al<seeA.w+.3||length(q)<seeB.y){float off=length(q-seeA.xyz*(al/D)),r=seeB.x*(.25+.75*al/D),k=(1.-smoothstep(r*.97,r*1.01,off))*(1.-smoothstep(seeA.w-.05,seeA.w+.15,al));k=max(k,1.-smoothstep(seeB.y*.96,seeB.y,length(q)))*seeB.w;
if(k>.01&&k>fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))discard;}}
#endif
`;
export const solid=m=>{if(m&&!m.defines?.NOSEE)m.defines={...m.defines,NOSEE:''}};
