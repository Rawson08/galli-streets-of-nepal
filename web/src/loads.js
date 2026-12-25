// What the delivery e-rickshaws carry: gas cylinders, water jars, sacks, vegetables, cartons, plastic goods, rods with a red rag. All loads are in one mesh and one draw call:
// every corner knows its kind and its number in the pile, every place says which kind and how many it wants, the rest folds away.
import * as THREE from 'three';
import {B} from './life_props.js';
export const LOADS=['gas','jars','sacks','veg','cartons','plastic','rods'];
// frame of a load: x ahead, y up, z right, on the floor of the bed, middle of the bed; made for a bed of 1.5 x 1 m
const RED={col:0xb8241c,rough:.42},BLUE={col:0x1d4f9e,rough:.42},ROPE={col:0xb59a62,rough:.95},IRON={col:0x55524c,rough:.6},rope=(b,x,y,w=.5)=>{b.tube([x,.06,-w],[x,y,-w*.92],.009,ROPE,3);b.tube([x,y,-w*.92],[x,y,w*.92],.009,ROPE,3);b.tube([x,y,w*.92],[x,.06,w],.009,ROPE,3)};
export const gas=(b,x,z,c)=>{b.lathe(x,.03,z,[[.125,0],[.152,.045],[.155,.09],[.155,.40],[.142,.46],[.075,.505]],10,c);b.lathe(x,0,z,[[.115,0],[.115,.05]],8,{...c,rough:.7},false);b.lathe(x,.21,z,[[.1562,0],[.1562,.055]],10,{col:0xe9e4d6,rough:.6},false);b.lathe(x,.515,z,[[.098,0],[.102,.105]],8,c,false);b.lathe(x,.53,z,[[.022,0],[.028,.06]],5,{col:0xa88a3c,rough:.35})};
const PILE={
  // number by number, so that a job can take them out one after the other
  gas:{n:12,one:(b,i)=>gas(b,-.56+(i%4)*.365,-.335+(i/4|0)*.335,i*7%5<3?RED:BLUE)},
  jars:{n:16,one:(b,i)=>{const l=i<12?0:1,k=l?i-12:i,x=l?-.36+(k%2)*.36:-.54+(k%4)*.345,z=l?-.17+(k/2|0)*.34:-.33+(k/4|0)*.33;b.lathe(x,l*.42,z,[[.13,0],[.142,.03],[.136,.16],[.144,.19],[.136,.31],[.055,.385],[.05,.425]],9,{col:i%5===2?0x9ccfe4:0x6fb2d8,rough:.1});b.lathe(x,l*.42+.42,z,[[.055,0],[.055,.03]],7,{col:0x2b62b0,rough:.5})}},
  sacks:{n:10,one:(b,i)=>{const l=i<4?0:i<8?1:2,k=i-l*4,X=-.42+(k%2)*.78+(l%2?.06:-.03),Z=l===2?.02:-.25+(k/2|0)*.49,y=l*.185,t=(i*5%4-1.5)*.05,ct=Math.cos(t),st=Math.sin(t),col=[0xf2efe6,0xe6d8b8,0xdfe6ea,0xf0e4c8][i%4],stripe=[0x2f6fa8,0xa8322a,0x2f7a46,0x8a5a2a][i%4],R=[[-.36,.055],[-.33,.17],[-.2,.225],[0,.235],[.2,.225],[.33,.17],[.36,.055]];/* a lying sack: thick in the middle, drawn in at both ends, a coloured band round it */
    const N=8,ring=([x,w])=>Array.from({length:N},(_,q)=>{const a=q/N*6.2832+.39,z=Math.sign(Math.cos(a))*Math.abs(Math.cos(a))**.7*w,h=Math.sign(Math.sin(a))*Math.abs(Math.sin(a))**.7*Math.min(.1,w*.55);return[X+x*ct+z*st,y+.1+h,Z-x*st+z*ct]});for(let r=0;r<6;r++){const A=ring(R[r]),C=ring(R[r+1]);for(let q=0;q<N;q++){const e=(q+1)%N;b.quad(A[q],C[q],C[e],A[e],{rough:.95,col:r===2?stripe:col})}}}},
  veg:{n:8,one:(b,i)=>{const l=i<6?0:1,k=l?i-6:i,x=-.5+(k%3)*.5+l*.25,z=l?0:-.25+(k/3|0)*.5,y=l*.27,c=['h_tomato','h_cauli','h_onion','h_potato','basketveg','h_cauli','h_tomato','basketveg'][i];for(const[a,w,s,d]of[[-.23,.46,-.23,.03],[-.23,.46,.2,.03]])b.box(x+a,y,z+s,w,.24,d,{cell:'crate',rough:.8});for(const a of[-.23,.2])b.box(x+a,y,z-.2,.03,.24,.4,{col:0x9a7448,rough:.85},null,'lrt');b.heap(x-.2,y+.17,z-.2,.4,.4,.13,c,{},4)}},
  cartons:{n:9,one:(b,i)=>{const S=[[-.72,0,-.48,.5,.36,.46],[-.2,0,-.48,.42,.42,.46],[.24,0,-.48,.48,.34,.5],[-.72,0,.02,.46,.4,.44],[-.24,0,.02,.5,.36,.44],[.28,0,.06,.44,.42,.4],[-.62,.41,-.3,.5,.3,.4],[-.08,.43,-.3,.42,.34,.44],[-.5,.41,.14,.4,.26,.32]][i],c={col:[0xb58a58,0xc49a68,0xa87e50][i%3],rough:.9};b.box(...S,c);b.quad([S[0],S[1]+S[4]+.002,S[2]+S[5]*.56],[S[0]+S[3],S[1]+S[4]+.002,S[2]+S[5]*.56],[S[0]+S[3],S[1]+S[4]+.002,S[2]+S[5]*.44],[S[0],S[1]+S[4]+.002,S[2]+S[5]*.44],{col:0xd9c49a,rough:.5})}},
  plastic:{n:6,one:(b,i)=>{if(i<2){/* stacked chairs, one tower each */const x=-.45+i*.52,z=-.22,o={col:i?0xb3272b:0x2a5fa8,rough:.45};for(let k=0;k<4;k++){b.box(x-.22,.40+k*.07,z-.22,.44,.025,.42,o);b.box(x-.22,.42+k*.07,z-.24,.44,.40,.025,o,null,'fkt')}for(const a of[-.19,.19])for(const c of[-.19,.17])b.tube([x+a,0,z+c],[x+a*.95,.42,z+c],.02,o,4)}else{const k=i-2,x=-.55+k*.34,C=[0x2b62c4,0xc7302f,0x1f8f4a,0xe0a81a];for(let q=0;q<4;q++)b.lathe(x,q*.10,.27,[[.10,0],[.148,.23],[.158,.24]],8,{col:C[(k+q)%4],rough:.4},q===3)}}},
  rods:{n:9,one:(b,i)=>{const z=-.34+i*.085,y=.03+(i*5%3)*.035;b.tube([.70,y,z],[-1.62-(i*7%4)*.06,y+.03,z*.8],.017,i%3===1?{col:0xc9cbd0,rough:.4,kind:90}:IRON,5);if(i===4)b.quad([-1.70,.06,.0],[-1.70,.06,.16],[-1.68,-.24,.15],[-1.68,-.22,.01],{kind:255,col:0xc01818,rough:.9},undefined,[0,0,.5,.6]);if(i===5)b.quad([-1.72,.08,-.06],[-1.72,.08,.08],[-1.75,-.16,.06],[-1.74,-.2,-.05],{kind:255,col:0xd02020,rough:.9},undefined,[0,0,.5,.6])}}
};
const TIE={gas:b=>{rope(b,-.38,.57);rope(b,.36,.57)},jars:b=>rope(b,0,.88),sacks:b=>rope(b,-.05,.6),veg:b=>rope(b,.05,.62),cartons:b=>{rope(b,-.4,.74);rope(b,.12,.79)},plastic:b=>rope(b,-.2,.72),rods:b=>{rope(b,.3,.13);rope(b,-.5,.14)}};
// which load a vehicle carries: by its number, always the same. bed = middle of the floor; [kind,count]
const BED={ELoadOpen:{at:[-.87,.835,0],k:[0,1,2,4,5,6,1,3]},ELoadCage:{at:[-.87,.835,0],k:[0,0,0,1]},ELoadTarp:{at:[-.87,.835,0],k:[3,2,3,4]}};
export const cargo=(type,no)=>{const b=BED[type];if(!b)return null;const h=(no*2654435761>>>0)/4294967296,k=b.k[h*b.k.length|0],n=PILE[LOADS[k]].n,e=h*97%1;return e<.12?null:[k,e<.4?Math.ceil(n*(.45+e)):n]};
export const bedOf=type=>BED[type]?.at;
export const pile=k=>PILE[LOADS[k]].n;
// one cylinder alone (for the hands, for one that rolls away)
export const alone=(kind='gas',i=0)=>{const b=new B;PILE[kind].one(b,i);const g=b.bake();let x=0,z=0,lo=[9,9],hi=[-9,-9];for(let j=0;j<g.n;j++)for(const[a,c]of[[0,0],[1,2]]){lo[a]=Math.min(lo[a],g.pos[j*3+c]);hi[a]=Math.max(hi[a],g.pos[j*3+c])}x=(lo[0]+hi[0])/2;z=(lo[1]+hi[1])/2;for(let j=0;j<g.n;j++){g.pos[j*3]-=x;g.pos[j*3+2]-=z}return geo([g])};
export const geo=(L,id)=>{const n=L.reduce((s,g)=>s+g.n,0),m=L.reduce((s,g)=>s+g.ni,0),G=new THREE.BufferGeometry,P=new Float32Array(n*3),N=new Float32Array(n*3),U=new Uint16Array(n*2),C=new Uint8Array(n*4),A=new Uint8Array(n*4),K=id&&new Float32Array(n*2),I=new Uint16Array(m);let v=0,q=0;L.forEach((g,j)=>{P.set(g.pos,v*3);N.set(g.nor,v*3);U.set(g.uv,v*2);C.set(g.col,v*4);A.set(g.ap,v*4);if(K)for(let i=0;i<g.n;i++){K[(v+i)*2]=id[j][0];K[(v+i)*2+1]=id[j][1]}for(let i=0;i<g.ni;i++)I[q+i]=g.ix[i]+v;v+=g.n;q+=g.ni});
  const a=(k,d,s,nm)=>G.setAttribute(k,new THREE.BufferAttribute(d,s,nm));a('position',P,3);a('normal',N,3);a('uv',U,2,true);a('aC',C,4,true);a('aP',A,4,true);if(K)a('aL',K,2);G.setIndex(new THREE.BufferAttribute(I,1));return G};
const M=new THREE.Matrix4;
export class Loads{
  constructor(G,cap=10){this.G=G;this.cap=cap;this.n=0;this.m=null}
  // built when the street's picture sheet is there
  make(){const L=this.G.life;if(this.m||!L?.stuff||!L.mats?.[0]?.map)return!!this.m;const g=[],id=[];LOADS.forEach((k,j)=>{for(let i=0;i<PILE[k].n;i++){const b=new B;PILE[k].one(b,i);g.push(b.bake());id.push([j,i])}const b=new B;TIE[k](b);g.push(b.bake());id.push([j,-1])});
    const e=geo(g,id);e.setAttribute('iL',this.a=new THREE.InstancedBufferAttribute(new Float32Array(this.cap*2),2).setUsage(THREE.DynamicDrawUsage));const m=L.stuff(L.mats[0].map,400),f=m.onBeforeCompile;m.customProgramCacheKey=()=>'loads';m.onBeforeCompile=s=>{f(s);s.vertexShader=s.vertexShader.replace('attribute vec4 aC,aP;','attribute vec4 aC,aP;attribute vec2 aL,iL;').replace('vec3 transformed=position;','vec3 transformed=position*(abs(aL.x-iL.x)<.5&&(aL.y<0.?iL.y>2.5:aL.y<iL.y-.5)?1.:0.);')
      // places in the world come from the instance here
      .replaceAll('modelMatrix*vec4(position,1.)','modelMatrix*instanceMatrix*vec4(position,1.)').replaceAll('modelMatrix*vec4(transformed,1.)','modelMatrix*instanceMatrix*vec4(transformed,1.)')};
    const o=this.m=new THREE.InstancedMesh(e,m,this.cap);o.instanceMatrix.setUsage(THREE.DynamicDrawUsage);o.count=0;o.visible=false;o.frustumCulled=false;o.castShadow=!!this.G.q.shadow&&!this.G.q.low;o.receiveShadow=true;o.name='loads';this.G.scene.add(o);return true}
  begin(){this.n=0}
  // T = matrix of the vehicle (array, column by column; nose +x), bed = [x,y,z,scale along]
  add(T,o,bed,kind,count,mine){/* two places are kept for the player's own and the parked ones */if(this.n>=this.cap-(mine?0:2)||!count||!this.make())return;const i=this.n++;M.fromArray(T,o);const e=M.elements;for(let r=0;r<3;r++)e[12+r]+=e[r]*bed[0]+e[4+r]*bed[1]+e[8+r]*bed[2];M.toArray(this.m.instanceMatrix.array,i*16);this.a.array[i*2]=kind;this.a.array[i*2+1]=count}
  end(){const m=this.m;if(!m)return;m.count=this.n;m.visible=this.n>0;if(this.n){m.instanceMatrix.needsUpdate=true;this.a.needsUpdate=true}}
}
