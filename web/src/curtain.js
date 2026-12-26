// A shower seen from outside: a wide dark cloud with a flat ragged base, and a thin veil of rain under it, for each cell of showers.js. One draw for all of them.
// The veil is cut into a few upright sheets that face the eye, so that houses stand between them. The last sheet is a bolt of lightning.
import * as T from 'three';
const BASE=330,TOP=210;   // height of the cloud's lower side over the town, and how thick the cloud is
const NOISE=`float nr(vec2 p){return texture2D(squall,p).r;}float ng(vec2 p){return texture2D(squall,p).g;}
// soft lumps, one dot of the picture each: p counts lumps
float lu(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture2D(squall,(i+f+.5)/128.).b;}
float heap(vec2 p){float v=lu(p)*.5;p=mat2(1.6,1.2,-1.2,1.6)*p+7.;v+=lu(p)*.26;p=mat2(1.7,1.3,-1.3,1.7)*p+3.;v+=lu(p)*.145;p=mat2(1.7,1.3,-1.3,1.7)*p+5.;return v+lu(p)*.095;}`;
export class Curtain{
  constructor(low,u,light){this.per=low?2:3;const n=this.n=4*(this.per+2)+1,g=new T.InstancedBufferGeometry;this.light=light;
    g.setAttribute('position',new T.Float32BufferAttribute([-1,0,0,1,0,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
    this.a=new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage);this.b=new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage);g.setAttribute('at',this.a);g.setAttribute('how',this.b);
    this.u={squall:u.squall,wx:u.wx,overcast:u.overcast,hz:light.u.hz,sd:light.u.sd,gy:{value:0},far:{value:3000},flash:{value:0},bolt:{value:new T.Vector3()},bow:{value:0}};
    const m=this.mesh=new T.Mesh(g,new T.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:T.DoubleSide,fog:false,
      // at: middle x z, radius of the rain, how much of it is there. how: rain (cloud: 1 = storm), seed, rainbow or not, kind: 0 veil 1 bolt 2 cloud from the side 3 cloud from below
      vertexShader:`attribute vec4 at,how;uniform float gy;varying vec3 w;varying vec2 q;varying vec4 k;varying float cl;
void main(){vec2 e=at.xy-cameraPosition.xz;e/=max(length(e),1.);float s=position.x,h=position.y;k=how;cl=at.w;
if(how.w>2.5){float R=at.z*2.7;h=h*2.-1.;q=vec2(s,h);w=vec3(at.x+s*R,gy+${BASE}.,at.y+h*R);}
else{if(how.w>1.5){q=vec2(s,h);s*=at.z*2.6;h=${BASE-12}.+h*${TOP+12}.;}
else if(how.w>.5){s*=230.;h*=${BASE+60}.;q=vec2(s,h);}
else{s*=1.5;h*=${BASE+20}.;q=vec2(s,h);s*=at.z;h-=12.;}
w=vec3(at.x-e.y*s,gy+h,at.y+e.x*s);}
gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
      fragmentShader:`uniform sampler2D squall;uniform vec4 wx;uniform vec3 overcast,hz,sd,bolt;uniform float far,flash,bow;varying vec3 w;varying vec2 q;varying vec4 k;varying float cl;
${NOISE}
// where the bolt runs at a height: straight pieces with sharp corners, as the picture is read between its dots
float run(float h,float s){return((nr(vec2(h*.00013+s,.31))-.5)*84.+(ng(vec2(h*.00042+s,.77))-.5)*30.+(nr(vec2(h*.0014+s,.13))-.5)*11.)*smoothstep(0.,40.,h);}
float line(float d,float r){d/=r;return exp(-d*d);}
void main(){vec3 e=w-cameraPosition;float D=length(e),a,t=wx.w;vec3 c;
if(k.w>.5&&k.w<1.5){float h=q.y,s=k.y,x0=run(h,s),lean=(run(h+3.,s)-x0)/3.,d=abs(q.x-x0)/sqrt(1.+lean*lean),px=max(length(vec2(dFdx(q.x),dFdy(q.x))),.001),r=max(.42,.62*px);
 float up=smoothstep(${BASE+35}.,${BASE-70}.,h),core=line(d,r)*(.65+.7*ng(vec2(h*.0009+s,.53))),b=0.;
 for(int i=0;i<4;i++){float f=float(i),h0=255.-f*58.+30.*sin(s*3.+f*2.),y=h0-h,L=125.-f*17.,o=mod(f+floor(s),2.)<.5?1.:-1.;if(y>0.&&y<L){float x=run(h0,s)+o*(y*(.42+.13*f)+(ng(vec2(h*.0011+f*.27+s,.41))-.5)*30.*min(1.,y/18.)+(nr(vec2(h*.0032+s,.67+f*.1))-.5)*9.);b+=line(abs(q.x-x)*.85,r*.95)*(1.-y/L)*.36;}}
 float halo=.16*exp(-d*.16)+.075*exp(-abs(q.x)*.020)+.10*exp(-abs(q.x)*.02-h*.035);halo*=smoothstep(230.,120.,abs(q.x));
 a=min(1.,(core+b+halo)*flash*up);c=mix(vec3(.62,.70,1.15),vec3(2.6,2.8,3.3),min(1.,core+b*.7));}
else{float g=exp(-dot(w.xz-bolt.xy,w.xz-bolt.xy)/72000.)*bolt.z,f;
if(k.w>2.5){ // the base from below: dark and flat, ragged at the rim
 vec2 p=w.xz*vec2(.0042,.0056)+k.y*9.+t*.008;float n=heap(p),n2=heap(p*2.3+40.),n3=n*.6+n2*.4,d=length(q)+(n-.5)*1.05+(n2-.5)*.35;
 a=smoothstep(1.0,.52,d)*cl*mix(.90,.98,k.x);c=overcast*(.10+.34*n3)*mix(1.30,.80,k.x)+hz*.12*smoothstep(.40,1.,d);
 c+=g*vec3(.50,.60,.86)*(.06+2.6*n3*n3*n3+.35*exp(-dot(w.xz-bolt.xy,w.xz-bolt.xy)/9000.));f=1.-exp(-D/far*.35);}
else if(k.w>1.5){ // the cloud from the side: flat below, heaped above
 float n=heap(vec2(q.x*3.6+k.y*17.+t*.008,q.y*1.4+k.y*5.)),n2=heap(vec2(q.x*9.+k.y*7.,q.y*3.2)),n3=n2,x=abs(q.x)+(n-.5)*.35;
 float top=(1.-x*x)*(.40+.90*n)+(n2-.5)*.40,low=q.y-.05-(n3-.5)*.05-(n2-.5)*.05;
 a=smoothstep(.0,.20,top-q.y)*smoothstep(-.03,.05,low)*smoothstep(1.,.72,x)*cl*.97;
 float u=clamp(q.y*1.05+(n2-.5)*.7+(n3-.5)*.35,0.,1.);c=mix(overcast*.24,overcast*.62+hz*.16,u*u)*mix(1.2,.72,k.x);
 c+=g*vec3(.50,.60,.86)*(.06+2.4*n*n*n2);f=1.-exp(-D/far*.35);}
else{ // the veil: fine strands that lean with the wind, thin near the ground
 float h=q.y,x=q.x+(${BASE}.-h)*.0007-.10,n=nr(vec2(x*.045+k.y,h*.00006+t*.0002)),n2=ng(vec2(x*.17+k.y,h*.00010+t*.0006)),n3=nr(vec2(x*.52+k.y,h*.00016+t*.0011));
 float z=x+(n-.5)*.30,ch=pow(max(0.,1.-z*z),1.2),s=.42+.42*n+.30*n2+.42*n3*n3;
 a=1.-exp(-ch*k.x*s*mix(.30,1.,smoothstep(0.,250.,h)));a*=smoothstep(${BASE+20}.,${BASE-15}.,h+(n2-.5)*14.);
 c=mix(overcast*.30,hz*.18,.42)*(1.15-.3*n3);c=mix(hz*.36,c,smoothstep(-10.,110.,h));c+=g*vec3(.10,.125,.19);f=1.-exp(-D/far*.45);
 if(bow>0.&&k.z>.5){float o=degrees(acos(clamp(dot(e/D,-sd),-1.,1.))),z=(o-40.3)/2.;if(z>-.2&&z<1.2){vec3 s=vec3(smoothstep(.35,.85,z)*smoothstep(1.2,.95,z),smoothstep(.1,.5,z)*smoothstep(.95,.55,z),smoothstep(-.2,.2,z)*smoothstep(.6,.25,z));c+=s*bow*a;}}}
 // the haze of the town lies before it as before everything else
 c=mix(c,hz,f);}
if(a<.004)discard;gl_FragColor=vec4(c,min(a,1.));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));m.frustumCulled=false;m.renderOrder=4;m.visible=false;m.name='far rain';this.order=[]}
  put(n,x,z,r,v,a,b,c,d){const A=this.a.array,B=this.b.array,j=n*4;A[j]=x;A[j+1]=z;A[j+2]=r;A[j+3]=v;B[j]=a;B[j+1]=b;B[j+2]=c;B[j+3]=d;return n+1}
  // W = the weather, p = the eye
  frame(W,p){const S=W.cells,P=W.part,L=this.light,u=this.u,N=this.per;let n=0;if(P>0){const o=this.order;o.length=0;for(const c of S.cells)if(c.c>.01){c.far=Math.hypot(c.x-p.x,c.z-p.z);let i=o.length;o.push(c);while(i&&o[i-1].far<c.far){o[i]=o[i-1];i--}o[i]=c}
      for(const c of o){const f=c.far/c.r,s=Math.max(0,Math.min(1,(f-.75)/.75)),v=P*s*s*(3-2*s);if(v<=.01)continue;const ex=(c.x-p.x)/(c.far||1),ez=(c.z-p.z)/(c.far||1),st=c.storm?1:0,k=v*c.e*c.k*(st?4.6:4.2)/N,cl=v*c.c;
        // the furthest sheet first, then the cloud, the nearer sheets, and the base last, which hangs over all of them
        for(let i=0;i<N;i++){const d=N===2?.35-.7*i:.55-.55*i;n=this.put(n,c.x+ex*c.r*d,c.z+ez*c.r*d,c.r*(1-.25*d*d),v,k,c.seed+i*.37,c.bow&&i===N-1?1:0,0);if(!i)n=this.put(n,c.x,c.z,c.r,cl,st,c.seed,0,2)}
        n=this.put(n,c.x,c.z,c.r,cl,st,c.seed,0,3)}}
    // the bolt itself is there for a blink
    if(W.stroke>.04&&W.distance<4000&&(P>0||W.hand.storm))n=this.put(n,W.at[0],W.at[1],0,0,0,W.boltSeed,0,1);
    const m=this.mesh;m.visible=n>0;if(!n)return;m.geometry.instanceCount=n;this.a.needsUpdate=this.b.needsUpdate=true;u.gy.value=W.level??=W.G.world.ground?.(0,0)??0;u.far.value=W.base.far;u.flash.value=Math.min(1,W.stroke);u.bolt.value.set(W.at[0],W.at[1],W.flash*(W.calm?.4:1));
    const y=L.dir.y;u.bow.value=L.night>.02||y>.62?0:.85*(1-W.cover)*(1-L.night)*Math.min(1,(.62-y)*4)}
}
