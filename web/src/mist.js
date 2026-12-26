// Mist over the river at dawn: a few soft layers that lie on the water and drift with it, gone by about eight. One draw, and none for the rest of the day.
import * as T from 'three';
const sm=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
export class Mist{
  constructor(G,u){this.G=G;const low=G.q.low,n=this.n=low?26:60,g=new T.InstancedBufferGeometry;this.R=low?420:700;this.step=low?56:44;this.on=0;this.t=0;
    g.setAttribute('position',new T.Float32BufferAttribute([-1,0,0,1,0,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
    // at: place x y z, half width. how: height, seed, strength, 1 = lies flat on the water
    this.a=new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage);this.b=new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage);g.setAttribute('at',this.a);g.setAttribute('how',this.b);g.instanceCount=0;
    const L=G.light.u;this.u={squall:u.squall,hz:L.hz,sd:L.sd,sc:L.sc,on:{value:0},t:{value:0}};
    const m=this.mesh=new T.Mesh(g,new T.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:T.DoubleSide,fog:false,vertexShader:`attribute vec4 at,how;uniform float t;varying vec2 q,p;varying vec3 w,k;
void main(){q=position.xy;k=how.yzw;vec3 c=at.xyz;c.x+=sin(t*.05+how.y*9.)*5.;vec2 e=c.xz-cameraPosition.xz;e/=max(length(e),1.);
if(how.w>.5){float h=position.y*2.-1.;q=vec2(position.x,h);w=c+vec3(position.x*at.w,how.x,h*at.w);p=w.xz*.0022;}
else{w=c+vec3(-e.y*position.x*at.w,position.y*how.x-.4,e.x*position.x*at.w);p=vec2(position.x*at.w*.0021+how.y,position.y*how.x*.0040);}
gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,fragmentShader:`uniform sampler2D squall;uniform vec3 hz,sd,sc;uniform float on,t;varying vec2 q,p;varying vec3 w,k;
void main(){float n=texture2D(squall,p+vec2(t*.00035,t*.0001)).r,n2=texture2D(squall,p*2.7-vec2(t*.0004,0.)+k.x).g,m=.25+1.1*n*n+.55*n2*n2,a;vec3 e=w-cameraPosition;float D=length(e);
if(k.z>.5){a=smoothstep(1.,.25,length(q))*m*smoothstep(.0,.20,abs(e.y)/D+.05);}
else{float x=1.-q.x*q.x;a=x*x*smoothstep(0.,.10,q.y)*smoothstep(1.,.12,q.y+(n2-.5)*.35)*m;}
a*=k.y*on*smoothstep(6.,45.,D);if(a<.004)discard;float s=max(dot(e/D,sd),0.);
gl_FragColor=vec4(hz*1.06+sc*(.012+.05*s*s+.10*pow(s,9.)),min(a,.8));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));m.frustumCulled=false;m.renderOrder=3;m.visible=false;m.name='river mist'}
  // how much there is at this hour; rain and wind take it away
  much(){const h=this.G.light.time,W=this.G.weather;return sm(3.6,5.4,h)*(1-sm(6.7,8,h))*(1-Math.min(1,(W.rain+W.gale)*1.5))}
  frame(dt,p){const on=this.much();this.mesh.visible=on>.01&&this.mesh.geometry.instanceCount>0;if(on<=.01){this.at=null;return}
    this.t+=dt;this.u.t.value=this.t;this.u.on.value=on;
    if(!this.at||Math.abs(this.at[0]-p.x)+Math.abs(this.at[1]-p.z)>90||this.G.world.river.pieces.size!==this.at[2])this.lay(p)}
  // lays the layers along the water round this place
  lay(p){const r=this.G.world.river,A=this.a.array,B=this.b.array,S=this.step,R=this.R,L=[];this.at=[p.x,p.z,r.pieces.size];
    const rnd=(i,k)=>{const v=Math.sin(i*12.9898+k*78.233)*43758.5453;return v-Math.floor(v)};
    for(let j=Math.floor((p.z-R)/S);j<=(p.z+R)/S;j++){const z=j*S;let s=0,n=0,x0=1e9,x1=-1e9;for(let x=-508;x<-50;x+=9)if(r.depth(x,z)>.05){s+=x;n++;if(x<x0)x0=x;if(x>x1)x1=x}if(!n)continue;
      const w=Math.min(x1-x0,220),mid=s/n,y=r.surf(mid,z);if(!(y>-50))continue;const d=Math.hypot(mid-p.x,z-p.z);if(d>R)continue;L.push({d,z,x:mid,y,w,j})}
    L.sort((a,b)=>b.d-a.d);let n=0;const max=this.n>>1;for(const o of L.slice(-max)){const v=1-sm(R*.7,R,o.d);let i=n++*4;
      // one lies flat, one stands behind it like a low bank of fog
      A[i]=o.x;A[i+1]=o.y;A[i+2]=o.z;A[i+3]=Math.max(38,o.w*.62);B[i]=.7+1.3*rnd(o.j,1);B[i+1]=rnd(o.j,2)*7;B[i+2]=.62*v;B[i+3]=1;
      i=n++*4;A[i]=o.x+(rnd(o.j,3)-.5)*o.w*.5;A[i+1]=o.y;A[i+2]=o.z+(rnd(o.j,4)-.5)*S;A[i+3]=42+34*rnd(o.j,5);B[i]=9+9*rnd(o.j,6);B[i+1]=rnd(o.j,7)*7;B[i+2]=.85*v;B[i+3]=0}
    this.mesh.geometry.instanceCount=n;this.a.needsUpdate=this.b.needsUpdate=true;this.mesh.visible=n>0}
}
