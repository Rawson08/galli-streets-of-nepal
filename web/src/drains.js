// Open roadside drains, driven by a list of lines. All of them together are one draw: a flat strip whose pixels look down into a channel (walls, damp, a film of water with a dull shine),
// and rough concrete lips beside it. Nothing has to be cut out of the ground.
// One drain: {w width, d depth, p:[x,y,z, ..] middle line with the height of the lane, c:[[from,to],..] metres that are covered by slabs, lip: 0 = none}
// G.drains.add(list) takes more of them at any time. world.dip(x,z) = how far a foot or wheel sinks in there; world.height counts it in.
import * as THREE from 'three';
import N from './lanes_data.json';import {paths} from './junction.js';
const DIP=.17,EDGE=.13,C=4;
export class Drains{
  constructor(G){this.G=G;this.list=[];this.grid=new Map;this.box=[1e9,-1e9,1e9,-1e9];this.u={t:{value:0},wet:{value:0}};const W=G.world;W.dip=(x,z)=>this.dip(x,z);this.was=0;this.t=0;this.add(N.drains||[]);this.paths(paths(N.paths||[]))}
  // raised footpaths: {w width, p:[x,y,z ..] middle line with the height of the top}. world.rise(x,z) = height one stands on there, or nothing
  paths(L){const R=this.up=new Map,B=[1e9,-1e9,1e9,-1e9];for(const d of L){const r=d.w/2,p=d.p;for(let a=0;a+5<p.length;a+=3){const x=p[a],z=p[a+2],X=p[a+3],Z=p[a+5],l=Math.hypot(X-x,Z-z);if(l<.01)continue;const g={x,z,l,r,ux:(X-x)/l,uz:(Z-z)/l,y:p[a+1],dy:(p[a+4]-p[a+1])/l};
      for(let i=Math.floor((Math.min(x,X)-r)/C);i<=Math.floor((Math.max(x,X)+r)/C);i++)for(let j=Math.floor((Math.min(z,Z)-r)/C);j<=Math.floor((Math.max(z,Z)+r)/C);j++){const k=i*65536+j;(R.get(k)||R.set(k,[]).get(k)).push(g)}
      B[0]=Math.min(B[0],x-r,X-r);B[1]=Math.max(B[1],x+r,X+r);B[2]=Math.min(B[2],z-r,Z-r);B[3]=Math.max(B[3],z+r,Z+r)}}
    this.G.world.rise=(x,z)=>{if(x<B[0]||x>B[1]||z<B[2]||z>B[3])return-1e9;const q=R.get(Math.floor(x/C)*65536+Math.floor(z/C));if(!q)return-1e9;for(const g of q){const dx=x-g.x,dz=z-g.z,s=dx*g.ux+dz*g.uz;if(s<-.08||s>g.l+.08||Math.abs(dx*g.uz-dz*g.ux)>g.r)continue;return g.y+g.dy*s}return-1e9}}
  add(L){for(const d of L){const n=d.p.length/3;let s=0;for(let i=0;i+1<n;i++){const a=i*3,x=d.p[a],z=d.p[a+2],X=d.p[a+3],Z=d.p[a+5],l=Math.hypot(X-x,Z-z);if(l<.01)continue;const g={d,x,z,l,ux:(X-x)/l,uz:(Z-z)/l,s};s+=l;const r=d.w,B=this.box;
        for(let i=Math.floor((Math.min(x,X)-r)/C);i<=Math.floor((Math.max(x,X)+r)/C);i++)for(let j=Math.floor((Math.min(z,Z)-r)/C);j<=Math.floor((Math.max(z,Z)+r)/C);j++){const k=i*65536+j;(this.grid.get(k)||this.grid.set(k,[]).get(k)).push(g)}
        B[0]=Math.min(B[0],x-r,X-r);B[1]=Math.max(B[1],x+r,X+r);B[2]=Math.min(B[2],z-r,Z-r);B[3]=Math.max(B[3],z+r,Z+r)}this.list.push(d)}
    if(this.mesh)this.build()}
  dip(x,z){const B=this.box;if(x<B[0]||x>B[1]||z<B[2]||z>B[3])return 0;const L=this.grid.get(Math.floor(x/C)*65536+Math.floor(z/C));if(!L)return 0;for(const g of L){const dx=x-g.x,dz=z-g.z,s=dx*g.ux+dz*g.uz;if(s<-.05||s>g.l+.05)continue;const a=g.d.w/2-Math.abs(dx*g.uz-dz*g.ux);if(a<=0)continue;const q=g.s+s;let shut=false;for(const c of g.d.c)if(q>c[0]&&q<c[1]){shut=true;break}if(shut)return 0;return DIP*Math.min(1,a/EDGE)}return 0}
  async load(){if(!this.list.length)return;this.build()}
  build(){const P=[],Nn=[],A=[],T=[],I=[];for(const d of this.list){const n=d.p.length/3,p=d.p,h=d.w/2;let s=0;const row=[],at=i=>{const a=Math.max(0,i-1)*3,b=Math.min(n-1,i+1)*3,x=p[b]-p[a],z=p[b+2]-p[a+2],l=Math.hypot(x,z)||1;return[x/l,z/l]};
      // across: outer foot, outer top, the open strip, inner top, inner foot. kind: 0 = strip, 1 = concrete
      const S=d.lip===0?[[-h,0,0,0],[h,0,0,0]]:[[-h-.15,-.25,1,0],[-h-.15,.03,1,0],[-h-.15,.03,1,1],[-h,.02,1,1],[-h,0,0,0],[h,0,0,0],[h,.06,1,1],[h+.17,.08,1,1],[h+.17,.08,1,0],[h+.17,-.3,1,0]],PAIR=d.lip===0?[[0,1]]:[[0,1],[2,3],[4,5],[6,7],[8,9]];
      for(let i=0;i<n;i++){const[ux,uz]=at(i),a=i*3;if(i)s+=Math.hypot(p[a]-p[a-3],p[a+2]-p[a-1]);const b=P.length/3;row.push(b);for(const[q,y,k,up]of S){P.push(p[a]+uz*q,p[a+1]+y+(k&&up?.016*Math.sin(s*3.7+q*9)+.01*Math.sin(s*11.3):0),p[a+2]-ux*q);if(k&&!up)Nn.push(uz*Math.sign(q),0,-ux*Math.sign(q));else Nn.push(0,1,0);A.push(q,s,k,h*2);T.push(ux,uz,d.d)}
        if(i)for(const[u,v]of PAIR){const c=row[i-1];I.push(c+u,b+u,c+v,c+v,b+u,b+v)}}}
    const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(Nn,3));g.setAttribute('aD',new THREE.Float32BufferAttribute(A,4));g.setAttribute('aT',new THREE.Float32BufferAttribute(T,3));g.setIndex(I);
    // triangles must face the way their normals do
    const V=g.attributes.position,X=g.index;for(let i=0;i<X.count;i+=3){const a=X.getX(i),b=X.getX(i+1),c=X.getX(i+2),e=[V.getX(b)-V.getX(a),V.getY(b)-V.getY(a),V.getZ(b)-V.getZ(a)],f=[V.getX(c)-V.getX(a),V.getY(c)-V.getY(a),V.getZ(c)-V.getZ(a)],m=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]];if(m[0]*Nn[a*3]+m[1]*Nn[a*3+1]+m[2]*Nn[a*3+2]<0){X.setX(i+1,c);X.setX(i+2,b)}}
    if(this.mesh){this.G.scene.remove(this.mesh);this.mesh.geometry.dispose()}const m=this.mesh=new THREE.Mesh(g,this.mat||=this.stuff());m.receiveShadow=true;m.matrixAutoUpdate=false;this.G.scene.add(m)}
  stuff(){const m=new THREE.MeshStandardMaterial({roughness:1,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-4}),u=this.u;m.customProgramCacheKey=()=>'drain';m.onBeforeCompile=s=>{Object.assign(s.uniforms,{dT:u.t,dW:u.wet});
      s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aD;attribute vec3 aT;varying vec4 vD;varying vec3 vT,vP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvD=aD;vT=aT;vP=(modelMatrix*vec4(position,1.)).xyz;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform float dT,dW;varying vec4 vD;varying vec3 vT,vP;
float dh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float dn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(dh(i),dh(i+vec2(1,0)),f.x),mix(dh(i+vec2(0,1)),dh(i+vec2(1,1)),f.x),f.y);}
vec3 dNr;float dRg,dSh;`)
       .replace('#include <color_fragment>',`vec2 dt=normalize(vT.xy);vec3 dA=vec3(dt.y,0.,-dt.x),dL=vec3(dt.x,0.,dt.y);dNr=vec3(0.,1.,0.);dRg=.95;dSh=1.;float dS=vD.y,dn1=dn(vec2(dS*2.3,vD.x*9.)),dn2=dn(vec2(dS*11.,vD.x*23.+7.));
        vec3 dCon=vec3(.44,.41,.35)*(.72+.34*dn1+.16*dn2);
        if(vD.z>.5){dNr=vec3(0.);float g=smoothstep(.42,.75,dn(vec2(dS*.9,vD.x*3.+3.)));float ed=smoothstep(.10,.0,abs(vD.x)-vD.w*.5);dCon=mix(dCon*.88,vec3(.12,.14,.07),max(g*.7,ed*.55));diffuseColor.rgb=dCon;}
        else{vec3 V=normalize(vP-cameraPosition);float hw=vD.w*.5-.012-.03*dn(vec2(dS*5.,sign(vD.x)*9.)),a0=vD.x,va=dot(V,dA),vs=dot(V,dL),vy=min(V.y,-.02);
         bool bed=vT.z>.6;if(bed)hw=vD.w*.5-.10-.45*dn(vec2(dS*.8,sign(vD.x)*9.))-.12*dn(vec2(dS*3.1,sign(vD.x)*5.));if(abs(a0)>hw){diffuseColor.rgb=bed?vec3(.33,.28,.20)*(.75+.35*dn1+.2*dn2):dCon*.8;}
         else{float wl=vT.z*(bed?.9:.80+.10*dn(vec2(dS*.35,1.)))-dW*.12,tb=wl/-vy,tw=((va>0.?hw:-hw)-a0)/(abs(va)<1e-4?1e-4:va);
          if(tw<tb){float y=vy*tw,q=dS+vs*tw,k=-y/vT.z;float al=smoothstep(.35,.75,dn(vec2(q*3.1,y*7.)) *.7+k*.55),st=dn(vec2(q*9.,y*2.));diffuseColor.rgb=mix(vec3(.17,.158,.13)*(.7+.5*st),vec3(.035,.055,.018)*(.7+.7*st),al)*mix(.95,.25,k);dNr=-sign(va)*dA;dRg=mix(.95,.55,k);dSh=mix(.75,.22,k);if(bed){vec2 pp=vec2(q*4.,y*5.)+.6*vec2(dn(vec2(q*2.,y*3.)),dn(vec2(q*2.+9.,y*3.))),pi=floor(pp),pf=fract(pp)-.5-.24*(vec2(dh(pi+4.),dh(pi+8.))-.5);float pr=length(pf*vec2(1.,.75+.6*dh(pi+2.)))+.16*step(.6,dh(pi+6.));diffuseColor.rgb=mix(vec3(.17,.14,.09),vec3(.34,.32,.28)*(.6+.6*dh(pi)),smoothstep(.5,.36,pr))*mix(1.,.45,k);dSh=mix(.95,.5,k);dRg=.95;}}
          else{float q=dS+vs*tb,a=a0+va*tb,f=q-dT*.09;vec2 w=vec2(dn(vec2(f*7.,a*16.)),dn(vec2(f*7.+31.,a*16.)))-.5;float mud=smoothstep(.55,.78,dn(vec2(q*1.3,a*5.+2.)));vec3 c=mix(vec3(.026,.029,.018),vec3(.075,.064,.040),mud);
           vec2 lp=vec2(f*.55+floor(q*0.),a)*vec2(9.,9.),li=floor(lp),lf=fract(lp)-.5;float lh=dh(li+3.);vec2 r=vec2(lf.x*cos(lh*6.)-lf.y*sin(lh*6.),lf.x*sin(lh*6.)+lf.y*cos(lh*6.));float leaf=step(.86,lh)*step(length(r*vec2(1.,2.4)),.34);
           c=mix(c,mix(vec3(.30,.20,.07),vec3(.14,.17,.05),fract(lh*37.)),leaf);diffuseColor.rgb=c*(.75+.35*smoothstep(0.,.10,hw-abs(a)));dNr=normalize(vec3(0.,1.,0.)+(dA*w.x+dL*w.y)*.10*(1.-mud));dRg=mix(.30,.85,max(mud,leaf));dSh=.55;if(bed){vec3 pc=vec3(.20,.17,.12);float pe=0.;for(int j=0;j<2;j++){float sc=j==0?7.5:3.1;vec2 pp=vec2(q,a)*sc+vec2(j)*3.7,pi=floor(pp),o=vec2(dh(pi),dh(pi+9.))*.34+.33,pd=fract(pp)-o;float ph=dh(pi+21.),pr=length(pd*vec2(1.,.8+.6*ph)),on=step(j==0?.12:.55,ph)*smoothstep(.36,.29,pr);pc=mix(pc,mix(vec3(.30,.29,.27),vec3(.46,.42,.35),ph)*(.72+.45*(pd.y*1.6+.5)),on);pe=mix(pe,1.,on);if(on>.5)dNr=normalize(vec3(0.,.55,0.)+dL*pd.x*1.6+dA*pd.y*1.6);}float run=abs(a-.45*sin(q*.42)-.25*sin(q*1.1)),wt=smoothstep(.42,.24,run+.12*dn(vec2(q*4.,a*6.)));pc=mix(pc,pc*.30+vec3(.012,.018,.014),wt);if(wt>.5&&pe<.5)dNr=normalize(vec3(0.,1.,0.)+(dA*w.x+dL*w.y)*.14);diffuseColor.rgb=pc;dRg=mix(.95,.16,wt*(1.-.6*pe));dSh=.55+.42*smoothstep(0.,.5,hw-abs(a));}}}}`)
       .replace('#include <roughnessmap_fragment>','float roughnessFactor=dRg;')
       .replace('#include <normal_fragment_maps>','if(dot(dNr,dNr)>.1)normal=normalize((viewMatrix*vec4(dNr,0.)).xyz);')
       .replace('#include <aomap_fragment>','reflectedLight.directDiffuse*=dSh;reflectedLight.directSpecular*=dSh;reflectedLight.indirectDiffuse*=dSh;reflectedLight.indirectSpecular*=dSh;')};return m}
  // a foot or wheel that gets in: a soft knock, a small splash, a bicycle wobbles
  tick(dt){const p=this.G.player;this.t-=dt;if(!p||p.air||p.mode==='fall'||p.mode==='chute'){this.was=0;return}const b=p.spec?(p.spec.base||1.3)*.5:0,x=p.pos.x,z=p.pos.z,s=Math.sin(p.h),c=Math.cos(p.h),k=b?Math.max(this.dip(x+s*b,z+c*b),this.dip(x-s*b,z-c*b)):this.dip(x,z),v=Math.abs(p.v||0);
    const low=this.G.world.ground(x,z)+.5>p.pos.y;if(k>.09&&low&&v>.3&&this.t<=0){const first=this.was<=.09;this.t=b?first?.22:.5:.45;{this.G.emit('splash',{x,z,size:b?first?.35:.15:.12,loud:b?(.3+Math.min(.4,v*.05))*(first?1:.5):.35,kind:b?'wheel':'step',depth:.05});if(b&&first)this.G.camera?.jolt?.(Math.min(.3,.08+v*.02))}}
    if(k>.05&&low&&p.spec?.two&&v>1&&p.r!==undefined)p.r+=Math.sin(this.G.time*(p.spec.kind==='cycle'?17:23))*(p.spec.kind==='cycle'?2.4:.9)*Math.min(1,v/4)*dt*8;this.was=k}
  frame(dt){this.u.t.value=(this.u.t.value+dt)%900;this.u.wet.value=this.G.weather?.rain||0}
}
