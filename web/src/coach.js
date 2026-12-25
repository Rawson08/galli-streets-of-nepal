// The night coaches: five made-up companies, each with its paint, its name on both sides and a destination board. All boards of all coaches are one draw call.
import * as THREE from 'three';
export const COMPANY=[[.006,.166,.21],[.62,.62,.6],[.42,.018,.022],[.05,.003,.012],[.016,.17,.055]];   // teal, white, red, maroon, green
// ahead, up, to the right, width, height, turned (0 front, 1 right, -1 left), lean back, column
// the midi buses run in the district: only a board over the windscreen, rows 5 to 7 of the picture
const MIDI=[[3.402,2.55,0,.80,.112,0,0,1]];
const AT=[[5.845,2.907,0,1.13,.205,0,.2,1],[.55,1.71,1.262,4.0,.48,1,0,0],[.55,1.71,-1.262,4.0,.48,-1,0,0]],PER=AT.length;
const VAN=[[-.874,1.60,.640,1.32,.165,1,0,0],[-.874,1.60,-.640,1.32,.165,-1,0,0]];   // the closed delivery e-rickshaw: a shop's name on both sides, rows 5 to 7
const put=L=>L.map(([x,y,z,w,h,t,l])=>{const m=new THREE.Matrix4().makeRotationY(t>0?0:t<0?Math.PI:Math.PI/2);if(l)m.premultiply(new THREE.Matrix4().makeRotationZ(l));return m.scale(new THREE.Vector3(w,h,1)).setPosition(x,y,z)}),LOCAL=put(AT),LM=put(MIDI),LV=put(VAN),A=new THREE.Matrix4;
let mat=null;const material=q=>{if(mat)return mat;mat=new THREE.MeshStandardMaterial({roughness:.4,metalness:0,visible:false,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2});
  mat.onBeforeCompile=s=>{s.uniforms.night=q.U.night;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 pick;varying vec2 vQ;varying float vFd,vBd;').replace('#include <begin_vertex>','#include <begin_vertex>\nvFd=pick.z;vBd=pick.x;vQ=vec2(pick.x>.5?(2.+uv.x)/3.:uv.x*2./3.,1.-(pick.y+1.-uv.y)/8.);');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float night;varying vec2 vQ;varying float vFd,vBd;').replace('#include <map_fragment>','if(vFd<.99&&fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))>=vFd)discard;diffuseColor*=texture2D(map,vQ);').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=diffuseColor.rgb*vBd*night*1.6;')};
  mat.customProgramCacheKey=()=>'coach';mat.map=new THREE.Texture;new THREE.TextureLoader().load('data/k/coach.webp',t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=q.low?4:8;mat.map=t;mat.visible=true;mat.needsUpdate=true});return mat};
export class Boards{
  constructor(G,cap){this.cap=cap;this.n=0;const g=new THREE.PlaneGeometry(1,1);this.P=new Float32Array(cap*PER*3);g.setAttribute('pick',this.a=new THREE.InstancedBufferAttribute(this.P,3).setUsage(THREE.DynamicDrawUsage));const m=this.m=new THREE.InstancedMesh(g,material({low:G.q.low,U:G.world.U}),cap*PER);m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.count=0;m.visible=false;m.frustumCulled=false;m.receiveShadow=true;m.name='coach names'}
  add(M,o,no,fade=1,type='CoachA'){const mi=type==='MidiBus',va=type==='ELoadBox',at=va?VAN:mi?MIDI:AT,lo=va?LV:mi?LM:LOCAL,k=this.n,who=mi||va?5+(no>>2)%3:(no>>2)%5;if(k+at.length>this.cap*PER)return;const b=A.fromArray(M,o);this.n+=at.length;for(let i=0;i<at.length;i++){const c=(k+i)*3;T.multiplyMatrices(b,lo[i]).toArray(this.m.instanceMatrix.array,(k+i)*16);this.P[c]=at[i][7];this.P[c+1]=who;this.P[c+2]=fade}}
  end(){const m=this.m,n=this.n;m.count=n;m.visible=n>0;if(n){m.instanceMatrix.needsUpdate=true;this.a.needsUpdate=true}this.n=0}
}
const T=new THREE.Matrix4;
export const ownBoards=(G,type,no=0)=>{const b=new Boards(G,1);b.add(new THREE.Matrix4().elements,0,no,1,type);b.end();/* another vehicle of the kind has another name */b.m.userData.no=n=>{b.add(new THREE.Matrix4().elements,0,n,1,type);b.end()};return b.m};
