// Makes the pieces of the inside of the department store. Coordinates are those of the map, metres; everything of one floor goes into one mesh with one picture sheet.
// Light is worked out here once (lighter under the lamps, darker at the foot of walls and things), so the inside needs no real lamps.
import S from './mall_sheet.json';
let THREE;export const use=T=>{THREE=T};   // the game's own copy of three.js
export const O=[412,0,888];   // the meshes stand round this point
const SH=[.80,1,.74];   // how bright a side, a top, a front is
export class Kit{
  constructor(n=2048,lit=null){this.room(n);this.n=0;this.gl=0;this.lit=lit}
  // the lists grow by themselves; plain number lists would cost a stop of 20 ms when the mesh is made
  room(n){const o=this.P?[this.P,this.U,this.C,this.I]:null;this.max=n;this.P=new Float32Array(n*3);this.U=new Float32Array(n*2);this.C=new Uint16Array(n*4);this.I=new Uint32Array(n*1.5);if(o)[this.P,this.U,this.C,this.I].forEach((a,i)=>a.set(o[i]))}
  // four corners, against the clock as seen from its front. c = colour, or four of them; u = part of the picture [u0,v0,u1,v1] in 0..1 of its cell
  q(a,b,c,d,cell,col=[1,1,1],u,sh){const s=S[cell],[p,r,w,t]=u||[0,0,1,1],X=v=>s[0]+(s[2]-s[0])*v,Y=v=>s[1]+(s[3]-s[1])*v,k=this.n;if(k+4>this.max)this.room(this.max*2);const P=this.P,U=this.U,C=this.C,I=this.I;let i=k*3;for(let j=0;j<4;j++){const v=j===0?a:j===1?b:j===2?c:d;P[i++]=v[0]-O[0];P[i++]=v[1]-O[1];P[i++]=v[2]-O[2]}i=k*2;const x0=X(p),x1=X(w),y0=Y(t),y1=Y(r);U[i]=U[i+6]=x0;U[i+2]=U[i+4]=x1;U[i+1]=U[i+3]=y0;U[i+5]=U[i+7]=y1;const g=this.lit&&Math.max(col[0],col[1],col[2])<1.36?this.lit:0;i=k*4;for(let j=0;j<4;j++){const l=(sh?sh[j]:1)*16383.75;let r=l,q=l,h=l;if(g){const v=j===0?a:j===1?b:j===2?c:d,e=g(v[0],v[1],v[2]);r*=e[0];q*=e[1];h*=e[2]}C[i++]=Math.min(65535,col[0]*r);C[i++]=Math.min(65535,col[1]*q);C[i++]=Math.min(65535,col[2]*h);C[i++]=(1-this.gl)*65535}i=k*1.5;I[i]=I[i+3]=k;I[i+1]=k+1;I[i+2]=I[i+4]=k+2;I[i+5]=k+3;this.n+=4}
  // a box; faces: n (-z) s (+z) w (-x) e (+x) t b. cell may be {n:..,rest:..}
  box(x0,y0,z0,x1,y1,z1,col=[1,1,1],cell='white',f='nsewt',lo=.82){const c=k=>typeof cell==='string'?cell:cell[k]||cell.x||'white',m=(k,a)=>col.map(v=>v*k),L=[lo,lo,1,1];
    if(f.includes('s'))this.q([x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1],c('s'),m(SH[2]),0,L);if(f.includes('n'))this.q([x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0],c('n'),m(SH[2]),0,L);
    if(f.includes('e'))this.q([x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],c('e'),m(SH[0]),0,L);if(f.includes('w'))this.q([x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],c('w'),m(SH[0]),0,L);
    if(f.includes('t'))this.q([x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0],c('t'),m(SH[1]));if(f.includes('b'))this.q([x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],c('b'),m(.5))}
  // a banner of cloth from the ceiling, readable from both sides
  banner(n,x,y,z,w,h,a=0,wire=.4){const d=.012,c=[1.12,1.12,1.12],s='b_'+n;c.fill(1.3);if(a){this.plate(s,x+d,y,z,w,h,'e',c);this.plate(s,x-d,y,z,w,h,'w',c)}else{this.plate(s,x,y,z+d,w,h,'s',c);this.plate(s,x,y,z-d,w,h,'n',c)}const q=a?[x-.02,z-w/2-.04,x+.02,z+w/2+.04]:[x-w/2-.04,z-.02,x+w/2+.04,z+.02];this.box(q[0],y+h,q[1],q[2],y+h+.04,q[3],[.5,.5,.5]);for(const t of[-.4,.4]){const X=a?x:x+w*t,Z=a?z+w*t:z;this.box(X-.008,y+h,Z-.008,X+.008,y+h+wire,Z+.008,[.4,.4,.4],'white','nsew')}}
  // a hanging sign, readable from both sides; along x (a=0) or along z (a=1)
  sign(k,x,y,z,w,a=0,wire=.5){const h=w*72/256,d=.03,c=[1.25,1.25,1.25];if(a){this.q([x+d,y,z+w/2],[x+d,y,z-w/2],[x+d,y+h,z-w/2],[x+d,y+h,z+w/2],'s_'+k,c);this.q([x-d,y,z-w/2],[x-d,y,z+w/2],[x-d,y+h,z+w/2],[x-d,y+h,z-w/2],'s_'+k,c);if(wire)for(const s of[-.4,.4])this.box(x-.01,y+h,z+w*s-.01,x+.01,y+h+wire,z+w*s+.01,[.5,.5,.5],'white','nsew')}
    else{this.q([x-w/2,y,z+d],[x+w/2,y,z+d],[x+w/2,y+h,z+d],[x-w/2,y+h,z+d],'s_'+k,c);this.q([x+w/2,y,z-d],[x-w/2,y,z-d],[x-w/2,y+h,z-d],[x+w/2,y+h,z-d],'s_'+k,c);if(wire)for(const s of[-.4,.4])this.box(x+w*s-.01,y+h,z-.01,x+w*s+.01,y+h+wire,z+.01,[.5,.5,.5],'white','nsew')}}
  // the same on a wall; n = side it looks to
  plate(cell,x,y,z,w,h,n,c=[1.2,1.2,1.2]){const a=w/2,V={s:[[x-a,y,z],[x+a,y,z],[x+a,y+h,z],[x-a,y+h,z]],n:[[x+a,y,z],[x-a,y,z],[x-a,y+h,z],[x+a,y+h,z]],e:[[x,y,z+a],[x,y,z-a],[x,y+h,z-a],[x,y+h,z+a]],w:[[x,y,z-a],[x,y,z+a],[x,y+h,z+a],[x,y+h,z-a]]}[n];this.q(...V,cell,c)}
  mesh(mat){if(!this.n)return null;const g=new THREE.BufferGeometry,n=this.n;g.setAttribute('position',new THREE.BufferAttribute(this.P.slice(0,n*3),3));g.setAttribute('uv',new THREE.BufferAttribute(this.U.slice(0,n*2),2));g.setAttribute('color',new THREE.BufferAttribute(this.C.slice(0,n*4),4,true));g.setIndex(new THREE.BufferAttribute(n>65535?this.I.slice(0,n*1.5):new Uint16Array(this.I.subarray(0,n*1.5)),1));
    // the ball around it from the box of all points: three's own way took 20 ms for a floor
    {const P=this.P,a=[1e9,1e9,1e9],b=[-1e9,-1e9,-1e9];for(let i=0,e=n*3;i<e;i+=3)for(let j=0;j<3;j++){const v=P[i+j];if(v<a[j])a[j]=v;if(v>b[j])b[j]=v}g.boundingSphere=new THREE.Sphere(new THREE.Vector3((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])/2)}const m=new THREE.Mesh(g,mat);m.position.set(...O);m.updateMatrixWorld();m.matrixAutoUpdate=false;this.P=this.U=this.C=this.I=null;return m}
}
// The light of each floor, worked out for every corner of what stands on it: a soft general light, darker near the floor and high under the ceiling, and spots over what should catch the eye.
// [general colour], then spots [x, z, half width, half depth, colour added in the middle]
const WARM=[.50,.27,.04],GOLD=[.38,.22,.06],ROSE=[.40,.18,.17],COOL=[.02,.10,.22];
export const LIT=[[[.50,.475,.43],[423.6,882.6,2.6,5,WARM],[405.2,894.6,2.8,3.2,WARM],[422,898.6,2.4,1.6,GOLD],[413.8,894.4,2.2,3.6,GOLD],[397.6,875.6,2,5,COOL]],
 [[.49,.45,.40],[418.4,885.4,4.6,4,ROSE],[401.6,885.8,5,3.6,WARM],[408.5,895.4,4.4,3,GOLD],[421.8,901.6,4,2,WARM],[405.4,876,5,4.4,[.12,.08,.03]]],
 [[.50,.475,.45],[407.4,900.4,4,2.4,WARM],[418.4,875,5,3.6,GOLD],[398,885.6,2.6,5.6,GOLD],[418.4,885.4,4,2.6,[.20,.16,.04]],[412,897,2.4,2.4,GOLD]],
 [[.43,.46,.50],[398.4,875.5,3,5,COOL],[405.4,875.5,3.6,4,COOL],[423,884,3.4,3.6,[.30,.22,.05]],[412.4,886,6,4,WARM],[405.4,886,2.6,4.4,WARM]],
 [[.42,.35,.29],[420.8,892.4,4.4,2.8,WARM],[424.2,899.4,2.4,3.4,GOLD],[412,891.4,3.6,2.6,GOLD],[402.8,890.6,4.6,2,GOLD],[420.8,906.6,5,2,GOLD]]];
const OUT=[1,1,1];
export function light(i,y0,top){const[b,...Z]=LIT[i],H=top-y0;return(x,y,z)=>{const h=(y-y0)/H,v=h<.5?.70+.30*ss(0,.42,h):1-.26*ss(.72,1,h);let r=b[0],g=b[1],l=b[2];for(const q of Z){const a=(x-q[0])/q[2],c=(z-q[1])/q[3],d=1-a*a-c*c;if(d>0){const w=d*(2-d)*(h<.6?1:Math.max(0,1-(h-.6)*3));r+=q[4][0]*w;g+=q[4][1]*w;l+=q[4][2]*w}}OUT[0]=r*v;OUT[1]=g*v;OUT[2]=l*v;return OUT}}
const ss=(a,b,x)=>{x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x)};
// one level sheet with holes cut out: up = floor, else ceiling. px,pz = size of one picture
export function sheet(k,x0,x1,z0,z1,y,holes,cell,px,pz,up,col=[1,1,1],shade){const br=(a,b,p,h)=>{const L=[a,b];for(let v=a+p;v<b-.01;v+=p)L.push(v);for(const q of holes)for(const v of h?[q[2],q[3]]:[q[0],q[1]])if(v>a+.01&&v<b-.01)L.push(v);return[...new Set(L)].sort((m,n)=>m-n)},X=br(x0,x1,px,0),Z=br(z0,z1,pz,1);
  for(let i=0;i+1<X.length;i++)for(let j=0;j+1<Z.length;j++){const a=X[i],b=X[i+1],c=Z[j],d=Z[j+1],mx=(a+b)/2,mz=(c+d)/2;if(b-a<.004||d-c<.004||holes.some(h=>mx>h[0]&&mx<h[1]&&mz>h[2]&&mz<h[3]))continue;const u0=(a-x0)/px,w0=(c-z0)/pz,U=[u0-Math.floor(u0+1e-4),w0-Math.floor(w0+1e-4)],u=[U[0],U[1],Math.min(1,U[0]+(b-a)/px),Math.min(1,U[1]+(d-c)/pz)],s=(x,z)=>shade?shade(x,z):1;
    if(up)k.q([a,y,d],[b,y,d],[b,y,c],[a,y,c],cell,col,u,[s(a,d),s(b,d),s(b,c),s(a,c)]);else k.q([a,y,c],[b,y,c],[b,y,d],[a,y,d],cell,col,[u[0],u[3],u[2],u[1]],[s(a,c),s(b,c),s(b,d),s(a,d)])}}
// ---- soft dark under everything that stands on a floor: one mesh of flat rings that fade out
export class Shade{constructor(){this.P=[];this.A=[];this.I=[];this.n=0}
  add(x0,z0,x1,z1,y,r=.7,a=.55){this.ring(x0,z0,x1,z1,y,r,a);this.ring(x0,z0,x1,z1,y+.002,.24,.6)}
  ring(x0,z0,x1,z1,y,r,a){const X=[x0-r,x0,x1,x1+r],Z=[z0-r,z0,z1,z1+r],b=this.n;for(let j=0;j<4;j++)for(let i=0;i<4;i++){this.P.push(X[i]-O[0],y+.007,Z[j]-O[2]);this.A.push(0,0,0,i%3&&j%3?a:0)}for(let j=0;j<3;j++)for(let i=0;i<3;i++){const p=b+j*4+i;/* the fold of a corner runs away from the thing */if(i===j)this.I.push(p,p+4,p+5,p,p+5,p+1);else this.I.push(p,p+4,p+1,p+1,p+4,p+5)}this.n+=16}
  mesh(){const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(this.P),3));g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(this.A),4));g.setIndex(this.I);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,fog:false,toneMapped:false}));m.position.set(...O);m.updateMatrixWorld();m.matrixAutoUpdate=false;m.renderOrder=1;return m}}
// ---- the surface: picture x baked light, and a polished floor that mirrors the rows of lamps in the ceiling (worked out, not drawn twice)
export function surface(map,opt={}){const {run:RUN,...rest}=opt,m=new THREE.MeshBasicMaterial({map,vertexColors:true,fog:false,...rest});m.color.setRGB(4,4,4);m.onBeforeCompile=s=>{s.uniforms.uT=m.userData.t||={value:0};const run=RUN;
  s.vertexShader='varying vec3 vW;\n'+(run?'uniform float uT;attribute vec4 aS;attribute vec3 aR;\n':'')+s.vertexShader.replace('#include <begin_vertex>',run?`vec3 transformed=position;{float L=aR.y+1.4,q=mod(aS.w+uT*aR.z*.75,L)-.7,h=clamp(q/aR.y,0.,1.);transformed+=vec3(aS.x+aR.x*q,aS.y+h*aS.z,0.);}`:'#include <begin_vertex>').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 vW;\n'+s.fragmentShader.replace('#include <opaque_fragment>',opt.transparent?'#include <opaque_fragment>':`
if(vColor.a<.98){vec3 V=normalize(vW-cameraPosition);float up=max(abs(V.y),.03),f=(.05+.75*pow(1.-up,4.))*(1.-vColor.a),H=vW.y<6.||vW.y>25.?5.95:4.2,t=H/up;vec2 q=(vW.xz+V.xz*t-vec2(${(397.2).toFixed(1)},${(869.6).toFixed(1)}))/vec2(2.97,3.76),w=abs(fract(q)-.5)*vec2(2.97,3.76),b=vec2(.05+t*.018);
 vec2 e=smoothstep(vec2(.62,.32)+b,vec2(.62,.32)-b,w);float in1=step(0.,q.x)*step(q.x,10.)*step(0.,q.y)*step(q.y,10.);outgoingLight+=f*(vec3(.42,.42,.40)+in1*e.x*e.y*vec3(2.6,2.65,2.7)/(1.+t*.06));}
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'mall'+(RUN?'run':'')+(opt.transparent?'t':'');return m}
export const cell=S;
