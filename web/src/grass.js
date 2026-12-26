// Dry grass and weeds on open ground round the camera. The graphics chip decides everything: each tuft stands on a fixed point of the world, asks the same maps and noise
// as the ground shader whether grass grows there, and takes the colour of the ground under it, so blades and ground run into each other. The processor only keeps a small height picture.
import {bare} from './yards.js';
import {onFloor} from './wear_plan.js';import {pit} from './pit.js';
import * as THREE from 'three';
import {LEAFLIGHT} from './trees.js';
// Where grass grows, for the ground (world.js) and for the blades alike: thick on open ground, thinner beside walls and tarmac, worn away in patches and along the ways people take.
// q = the map picture, wd / td = metres to the nearest wall / tarmac, mid and fine = noise about 0, mac = slow noise 0..1. And its colour: straw to dusty green
export const GROW=`// block paving laid along the foot of some walls: nothing grows out of it
float apronAt(vec2 p,float wd,float mid){return wd<1.5?smoothstep(1.35,1.15,wd+mid*.8)*step(.42,h1(floor(p/7.))):0.;}
float growAt(vec4 q,float wd,float td,float mid,float fine,float mac,float worn){
 // bare ground known from the satellite (up to .75) is no even sand: dry grass stays in patches and along the foot of walls; yards worn by people (above) are bare
 q.a*=mix(smoothstep(.60,.40,mac+mid*.6)*mix(.35,1.,smoothstep(.8,3.,wd)),1.,smoothstep(.76,.9,q.a));
 float o=.12*smoothstep(1.5,7.,min(wd,td)),g=smoothstep(-.17,.13,(mac-.44)*.62+mid*.55+fine*.35+o);g*=1.-.85*smoothstep(.035,.0,abs(worn-.5))*smoothstep(-.1,.1,mid+.06);
 g*=smoothstep(.4,2.2,wd+mid*3.)*smoothstep(.3,2.6,td+mid*4.)*(1.-q.a)*mix(.6,1.,smoothstep(2.,6.,wd));
 // the narrow way between house and road is trodden bare: only a little in the cracks along the wall
 float way=smoothstep(6.5,4.,wd+td);g*=1.-way;return max(g,.8*smoothstep(mix(.9,.5,way),mix(.35,.28,way),wd)*smoothstep(mix(-.03,.06,way),mix(.13,.2,way),fine+mid)*step(1.2,td)*(1.-q.a));}
vec3 grassAt(float mac,float n){return mix(vec3(.225,.185,.092),vec3(.108,.135,.043),smoothstep(.28,.66,mac*.6+n*.4));}`;
export class Grass{
  constructor(world,scene,q,trees){this.w=world;this.trees=trees;this.v=new THREE.Vector3;const low=q.low,N=this.N=low?64:128;this.near={value:new THREE.Vector3};
    // height above sea and "may grow" (not paved, not wet), one point per metre, wrapped round
    this.d=new Float32Array(N*N*2).fill(-999);this.tex=new THREE.DataTexture(this.d,N,N,THREE.RGFormat,THREE.FloatType);this.tex.needsUpdate=true;this.cx=this.cz=1e9;this.rows=0;this.keys='';
    // near: tufts of single blades. Beyond them: rows of wide teeth, one row standing for a whole patch, in the same colours, wind and light. No see-through parts in either
    this.layers=[this.layer(scene,q,low?68:q.far<700?112:168,low?.37:.32,low?6:q.far<700?9:12,false),this.layer(scene,q,low?26:q.far<700?44:60,low?2.3:2,low?6:9,true)];this.mesh=this.layers[0].o}
  layer(scene,q,n,S,B,wide){const low=q.low,N=this.N,world=this.w,trees=this.trees,at={value:new THREE.Vector2};
    const P=[],U=[],I=[];let s=5;const R=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<B;i++){const a=R()*6.283,r=Math.sqrt(R())*S*.62,x=wide?(i-(B-1)/2+(R()-.5)*.6)*S*1.15/B:Math.cos(a)*r,z=wide?(R()-.5)*.5:Math.sin(a)*r,b=R()*6.283,h=.55+.6*R(),l=.1+.5*R(),w=.55+.6*R(),k=P.length/3,seg=low||wide?1:2;for(let j=0;j<=seg;j++)for(const e of j===seg?[0]:[-1,1]){P.push(x,j/seg,z);U.push(b,e*w*(1-j/seg*.45),h,l)}if(seg===1)I.push(k,k+1,k+2);else I.push(k,k+1,k+2,k+2,k+1,k+3,k+2,k+3,k+4)}
    const g=new THREE.InstancedBufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('bl',new THREE.Float32BufferAttribute(U,4));g.setAttribute('normal',new THREE.Float32BufferAttribute(P.map((_,i)=>+(i%3===1)),3));g.setIndex(I);g.instanceCount=n*n;
    const m=new THREE.MeshStandardMaterial({roughness:1,side:THREE.DoubleSide,envMapIntensity:.9}),W=world.U;m.customProgramCacheKey=()=>'grass'+wide;m.onBeforeCompile=u=>{Object.assign(u.uniforms,{hT:{value:this.tex},at,nr:this.near,mp:W.mp,tn:W.tn,surf:world.surf,half_:W.half,wind:trees.uw,t:world.t});
      u.vertexShader=u.vertexShader.replace('#include <common>',`#include <common>
precision highp sampler2DArray;attribute vec4 bl;uniform highp sampler2D hT;uniform sampler2D mp,tn;uniform sampler2DArray surf;uniform vec2 at,wind;uniform vec3 nr;uniform vec4 ar;uniform float t;varying vec3 vG;
float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
${GROW}
vec2 hg(ivec2 c){return texelFetch(hT,((c%${N})+${N})%${N},0).rg;}`)
       .replace('#include <begin_vertex>',`ivec2 ic=ivec2(floor(at/${S.toFixed(3)}))+ivec2(gl_InstanceID%${n},gl_InstanceID/${n})-${n>>1};vec2 fc=vec2(ic);float r1=h1(fc*.731),r2=h1(fc*.317+9.),r3=h1(fc.yx*.519+4.);vec2 p=(fc+vec2(r1,r2))*${S.toFixed(3)};
        vec2 fl=floor(p),f=p-fl;ivec2 c=ivec2(fl);vec2 a=hg(c),b=hg(c+ivec2(1,0)),cc=hg(c+ivec2(0,1)),d=hg(c+1);vec2 H=mix(mix(a,b,f.x),mix(cc,d,f.x),f.y);
        vec2 muv=(p-ar.xy)*ar.zw;vec4 q=textureLod(mp,muv,0.);float wd=q.r*8.2,td=(textureLod(mp,muv+.6656*ar.zw,0.).g*255.-128.)/15.5;
        float big=textureLod(surf,vec3(p*.043,1.),3.).g*2.5,mid=big-1.,fine=textureLod(surf,vec3(p*.31,2.),2.).g*2.5-1.,mac=vn(p*.045)*.6+vn(p*.013+5.)*.4;
        float n1=vn(p*.31),grow=growAt(q,wd,td,mid,fine,mac,vn(p*.075+31.));
        grow*=(1.-.9*smoothstep(.25,.5,q.b))*(1.-apronAt(p,wd,mid));vec2 off=abs(p-at)*${(2/(n*S)).toFixed(4)};float edge=1.-smoothstep(.72,.98,max(off.x,off.y));${wide?'{vec2 o=abs(p-nr.xy)*nr.z;edge*=smoothstep(.62,.95,max(o.x,o.y));}':''}
        float yes=step(r3,grow*1.35+.03*step(1.5,td)*step(6.5,wd+td)*(1.-q.a)*step(q.a,.2))*step(.72,min(min(a.y,b.y),min(cc.y,d.y)))*step(-900.,min(min(a.x,b.x),min(cc.x,d.x)))*step(.25,wd);float tall=yes*edge*(.45+.75*grow)*mix(.55,1.35,vn(p*.6))*mix(.8,1.7,step(.93,r2));
        // clumps: blades near a middle stand closer, share height, tint and lean, and fan outwards
        ${wide?`vec2 bp=p,ew=normalize(cameraPosition.xz-p+1e-3),ch=vec2(vn(p*1.3),r1),cd=vec2(r1,r2)-.5;bp+=vec2(-ew.y,ew.x)*position.x+ew*position.z;float cl=.35;`:`vec2 bp=p+position.xz*(.6+.8*r2),ch=vec2(0.),cd=vec2(9.);{mat2 tw=mat2(.829,.559,-.559,.829);vec2 bq=tw*bp/.58,c0=floor(bq${low?'':'-.5'});for(int i=0;i<${low?1:4};i++){vec2 cg=c0+vec2(i&1,i>>1),hh=vec2(h1(cg*.61+2.),h1(cg.yx*.83+7.)),dd=bq-cg-.08-.84*hh;if(dot(dd,dd)<dot(cd,cd)){cd=dd;ch=hh;}}cd=(cd*tw)*.58;}
        float cl=clamp(length(cd)/.45,0.,1.);bp-=cd*.36;`}
        // the look: short beside roads, long on the river bank, dry in between
        float bank=smoothstep(.01,.12,q.b),look=mix(.62,1.,smoothstep(1.5,5.,td))*(1.+.9*bank);
        // flowers here and there: mustard on open ground and the bank, marigold by the walls. Such a blade stands on its point, its wide end is the head
        float pat=smoothstep(.76,.82,vn(p*.11+71.))*smoothstep(4.,8.,min(wd,td)),wal=1.-step(3.,wd),fw=${wide?'0.*':''}pat*step(.80,h1(vec2(bl.x*7.,r1)))*step(.02,tall)*step(.25,grow);
        float hgt=.21*tall*look*bl.z*mix(1.25,.62,cl)*mix(.7,1.4,ch.x)*mix(1.,mix(1.9,1.2,wal),fw),y=mix(position.y,position.y<.25?1.:position.y<.75?.86:0.,fw);
        float an=mix(atan(cd.y,cd.x+1e-4),ch.y*6.3,.45)+(bl.x-3.14)*.35,ca=cos(an),sa=sin(an);vec3 transformed=vec3(bp.x,H.x+.012,bp.y);
        // turned part of the way to the eye, and a little wider far off, so that thin blades do not flicker
        vec2 ey=cameraPosition.xz-bp;float ds=length(ey);ey/=max(ds,.01);vec2 si=normalize(mix(vec2(-sa,ca),vec2(-ey.y,ey.x)*sign(dot(vec2(-sa,ca),vec2(-ey.y,ey.x))+1e-4),.6));
        float curl=y*y*(.6+.4*y);transformed.xz+=si*bl.y*mix(1.,position.y<.25?${low?'1.1':'2.1'}:.45,fw)*${wide?(S*.62/B).toFixed(3):low?'.0105*(1.+ds*.13)':'.0072*(1.+ds*.085)'}*step(.001,tall)+vec2(ca,sa)*hgt*bl.w*1.25*curl;transformed.y+=hgt*y*(1.-.3*bl.w*y);
        // gusts cross the ground as waves
        {float gs=.5+.5*sin(dot(p,vec2(.21,.10))-t*(1.1+1.2*wind.y)+2.*vn(p*.07));gs*=gs;transformed.xz+=vec2(.9,.44)*wind.x*hgt*y*y*(.45*wind.y+1.1*gs+.25*sin(t*(3.+wind.y*3.)+r1*6.3+bl.x));}
        vec3 gr=max(pow(textureLod(tn,muv,0.).rgb,vec3(2.2)),vec3(.105,.090,.055)),dry=grassAt(mac,n1+(ch.x-.5)*.45+(r2-.5)*.15)*1.7;float far=${wide?'1.':'smoothstep(.25,.9,max(off.x,off.y))'};
        vG=mix(gr*.85,mix(dry,gr*1.1,.25+.6*far),smoothstep(0.,.7,y))*mix(.88,1.14,r3);vG=mix(vG,mix(vec3(.62,.47,.035),vec3(.62,.20,.015),wal),fw*smoothstep(.80,.90,y));${wide?'vG=mix(vG,vec3(.62,.47,.035),pat*.55*smoothstep(.4,.9,y)*(1.-wal));':''};if(tall<.02)transformed=vec3(0.,-1e4,0.);`)
       .replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(vec3(sin(bl.x*3.)*.35,1.,cos(bl.x*3.)*.35));');
      u.fragmentShader=u.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <color_fragment>','diffuseColor.rgb=vG;gLeaf=.7;').replace('#include <lights_physical_pars_fragment>',LEAFLIGHT).replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=1.35;').replace('#include <normal_fragment_begin>','vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')};
    const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.receiveShadow=true;o.name=wide?'grass far':'grass';o.onBeforeRender=(r,s,c)=>{if(c.isPerspectiveCamera)trees.cam=c};scene.add(o);return{o,at,r:n*S/2}}
  point(i,j){const w=this.w,N=this.N,k=((j%N+N)%N*N+(i%N+N)%N)*2,h=w.height(i,j),d=this.d;if(h===null){d[k]=-999;d[k+1]=0;return false}const key=i+','+j,f=w.laid?.get(key),f2=w.laid2?.get(key);d[k]=h;d[k+1]=f!==undefined&&f>h-.15&&f<h+.6||f2!==undefined&&f2>h-.15&&f2<h+.6||w.isPaved(i,j)||w.river.has(i,j)||w.bare?.(i,j)||bare(i,j)||pit.near(i,j)<1||onFloor(i,j)?0:1;return true}
  // a tile has come: ask again for the points that lie in it
  fresh(){this.again=true}
  update(alt){const c=this.trees.cam;if(!c)return;const on=alt<40;for(const l of this.layers)l.o.visible=on;if(!on)return;c.getWorldDirection(this.v);const v=this.v,l=Math.hypot(v.x,v.z)||1,X=c.position.x,Z=c.position.z,ux=v.x/l,uz=v.z/l,f=this.layers[0].r*.8;for(const L of this.layers)L.at.value.set(X+ux*L.r*.8,Z+uz*L.r*.8);this.near.value.set(this.layers[0].at.value.x,this.layers[0].at.value.y,1/this.layers[0].r);
    const N=this.N,h=N/2,a=Math.round(X+ux*N*.36),b=Math.round(Z+uz*N*.36),A=this.cx,B=this.cz;this.cx=a;this.cz=b;if(Math.abs(a-A)+Math.abs(b-B)>=N/2){this.d.fill(-999);this.again=true}
    // after a jump or a new tile everything is asked again, a few rows a frame
    else if(a!==A||b!==B){for(let i=a-h;i<a+h;i++)if(i<A-h||i>=A+h)for(let j=b-h;j<b+h;j++)this.point(i,j);for(let j=b-h;j<b+h;j++)if(j<B-h||j>=B+h)for(let i=a-h;i<a+h;i++)this.point(i,j)}
    else if(!this.again&&!this.rows)return;
    if(this.again){this.again=false;this.rows=N}
    for(let k=0;k<4&&this.rows;k++){const r=--this.rows;const j=b-h+(((r-(b-h))%N)+N)%N;for(let i=a-h;i<a+h;i++)this.point(i,j)}
    this.tex.needsUpdate=true}
}
