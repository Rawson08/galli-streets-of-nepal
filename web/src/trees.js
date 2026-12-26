// Trees, bushes and tall grass. Close by they are models; far away each is one card that shows a picture taken from (nearly) the same side:
// 25 directions per kind, the three nearest are mixed, each shifted by its baked depth. The pictures hold colour without light, the way the surface faces, and depth,
// so sun, dusk, shade and storm light work on them as on everything else. Made by tools/bake_trees.mjs and tools/trees_pack.py; places from tools/trees_place.mjs.
import {lend} from './slim.js';
import * as THREE from 'three';
import {KINDS,SMALL,GRID,SPREAD,TALL,TRUNK} from './trees_kinds.js';
import {indoors} from './mall_plan.js';
import {gun} from './world.js';import {taken} from './landmarks_cut.js';
const D='data/',ALL=[...KINDS,...SMALL],ID=Object.fromEntries(ALL.map((k,i)=>[k,i])),TAU=6.283185;
const pic=async(u,srgb,ani)=>{const r=await fetch(D+u);if(!r.ok)throw Error(u);const b=await r.blob(),im=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'}),t=new THREE.Texture(im);t.flipY=false;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=ani;t.needsUpdate=true;return lend(t)};
// ---- light on leaves: soft round the crown, and shining through when the sun is behind. G = how much of this point is leaf
export const LEAFLIGHT=`#include <lights_physical_pars_fragment>
float gLeaf=1.;
void RE_Direct_Leaf(const in IncidentLight L,const in vec3 P,const in vec3 N,const in vec3 V,const in vec3 cN,const in PhysicalMaterial m,inout ReflectedLight r){ vec3 lc=L.color;lc.g=mix(lc.g,max(lc.g,lc.r*.86),gLeaf);   // a low orange sun keeps leaves green
 float nl=dot(N,L.direction),wrap=.38*gLeaf,front=max(0.,(nl+wrap)/(1.+wrap)),back=max(0.,dot(-V,L.direction));back*=back;
 vec3 through=m.diffuseColor*vec3(1.40,1.50,.50);
 r.directDiffuse+=lc*RECIPROCAL_PI*(m.diffuseColor*front*(1.-.12*gLeaf)+through*gLeaf*(.20*(1.-front)+(.30+.70*(1.-front))*(.45*back+1.1*back*back*back)));}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf`;
// every tree a little different, and dusty as in a plains town in the dry months
const TINT=`// d = dust of the road on the leaves, 0..1
vec3 treeTint(vec3 c,float h,float leaf,float d){float g=fract(h*7.31);vec3 t=mix(vec3(.86,.97,.86),vec3(1.20,1.06,.86),h)*(.84+.32*g);float l=dot(c,vec3(.3,.6,.1));return mix(c,mix(c*t,vec3(1.25,1.08,.76)*(l*(1.+.25*d)+.02*d),.17+.15*d),leaf);}
float treeDots(vec2 p){return fract(52.9829189*fract(dot(floor(p),vec2(.06711056,.00583715))));}`;
const WIND='uniform vec2 wind;uniform float t;vec2 gustAt(vec3 p,float a){float g=.55+.45*sin(t*.41+p.x*.021+p.z*.017);float s=sin(t*(1.1+.5*wind.y)+p.x*.13+p.z*.11+a*1.7)*.55+sin(t*2.3+p.x*.31-p.z*.27+a*3.1)*.25;return vec2(.9,.44)*wind.x*(.35*wind.y+s*g);}';
// where on the ball of directions the eye stands -> three pictures and their shares
const FRAME=`vec3 fDir(vec2 g){vec2 e=g/${(GRID-1).toFixed(1)}*2.-1.;vec3 d=vec3((e.x+e.y)*.5,0.,(e.x-e.y)*.5);d.y=max(0.,1.-abs(d.x)-abs(d.z));return normalize(d);}
void axes(vec3 d,out vec3 r,out vec3 u){float l=length(d.xz);r=l<1e-4?vec3(1.,0.,0.):vec3(d.z,0.,-d.x)/l;u=cross(d,r);}
void frames(vec3 v,out vec2 a,out vec2 b,out vec2 c,out vec3 w){vec3 o=v/(abs(v.x)+abs(v.y)+abs(v.z));vec2 g=(vec2(o.x+o.z,o.x-o.z)*.5+.5)*${(GRID-1).toFixed(1)};a=min(floor(g),${(GRID-2).toFixed(1)});vec2 f=g-a;c=a+1.;if(f.x>f.y){b=a+vec2(1.,0.);w=vec3(1.-f.x,f.x-f.y,f.y);}else{b=a+vec2(0.,1.);w=vec3(1.-f.y,f.y-f.x,f.x);}}
vec2 sheetAt(float k,vec2 g){float n=k*${(GRID*GRID).toFixed(1)}+g.y*${GRID.toFixed(1)}+g.x;return vec2(mod(n,16.),floor(n/16.+.001));}`;
// sorting all the trees takes a slow phone seconds: after some milliseconds of it the next picture gets its turn
let since=0;const tired=()=>performance.now()-since>(globalThis.__load&&!globalThis.__shown?45:7)/* nobody rides yet: bigger bites */,rest=()=>new Promise(r=>setTimeout(r)).then(()=>{since=performance.now()});
export class Trees{
  constructor(world,scene,q){this.world=world;this.scene=scene;this.q=q;this.names={KINDS,SMALL,SPREAD};this.ready=false;this.list=[];this.cells=new Map;this.own=new Map;this.bush=[];
    // strength of the wind: 0 still, .3 a usual afternoon, 1 storm. Others may set `wind`; the rain adds its own
    this.wind=.3;this.uw={value:new THREE.Vector2(.3,0)};
    this.R=q.far<200?26:q.low?34:q.far<700?52:74;this.rS=q.low?48:q.far<700?95:150;this.Rt=q.low?620:q.far<700?1100:1400;this.near={value:0};this.soft={value:new THREE.Vector3(0,this.Rt-160,this.Rt-115)};   // x: 0..1 how far the trees have faded in after loading. y,z: metres over which the cards of the town fade out before new ones are chosen (sift)
    this.eye=new THREE.Vector3(1e6,0,0);this.cam=null}
  // names of things that street life would plant; they are planted here instead (their places are baked)
  plant(n,x,y,z,a,o){if(n==='grass'&&this.q.grass)return true;if(!(n==='mango'||n==='neem'||n==='ashoka'||n==='banana'||n==='arecapalm'))return false;this.rec?.push([n,x,z,a,o?.s||1]);return true}
  fetch(){const q=this.q,s=q.low?'_s':'';return this.files??=Promise.all([pic(`w/far${s}.webp`,true,q.low?1:4),pic(`w/farn${s}.webp`,false,1),pic(`w/leaves${s}.webp`,true,q.low?2:8),gun(`w/near${s}.bin`),gun('w/places.bin')]).catch(e=>{this.files=null;/* so that the next try asks again */throw e})}
  async load(land,sky){const q=this.q,[col,nor,leaves,b,places]=await this.fetch().catch(e=>{this.files=null;throw e});this.files=null;
    this.col=col;this.nor=nor;this.leaves=leaves;const n=new DataView(b.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(b.subarray(4,4+n)));this.head=h;
    this.K=KINDS.map(k=>new THREE.Vector4(...h.far[k]));since=performance.now();await this.read(places);await rest();const out=await this.outside(land,sky);await rest();this.farMesh(out);await rest();await this.nearMeshes(b.subarray(4+n),h.m);
    {const S=this.sets.filter(Boolean);this.kinds3=[this.mesh,S[0],S[S.length-1]];await(this.world.prepare||this.world.warm)?.(this.kinds3)}   // one mesh for each of the three shaders
    this.scene.add(this.mesh,this.mesh2);for(const m of this.sets)if(m){m.visible=false;this.scene.add(m)}this.near.value=this.R;this.ready=true;this.born=0;this.dirty=true;this.world.townNew=true;for(const t of[...this.world.tiles.values()]){if(tired())await rest();if(this.world.tiles.get(t.key)===t)this.fill(t)}}
  async read(b){const n=b.length/11|0,i16=o=>{const a=new Int16Array(n);for(let i=0;i<n;i++)a[i]=b[o*n+i]|b[(o+1)*n+i]<<8;return a},X=i16(0),Z=i16(2),Y=i16(4),T=this.world.w.tile;for(let i=0;i<n;i++){if(!(i&127)&&tired())await rest();const p={x:X[i]/10,z:Z[i]/10,y:Y[i]/20,k:b[6*n+i],s:b[7*n+i]/100,a:b[8*n+i]/256*TAU,q:b[9*n+i]/100,i,old:b[10*n+i]&1,d:(b[10*n+i]>>1)/7};if(p.k!==ID.royal&&taken(p.x,p.z))continue;   /* the royal palms stand only where they were seen, some of them in the grounds of a landmark */this.list.push(p);const c=Math.floor(p.x/T)+'_'+Math.floor(p.z/T);(this.own.get(c)||this.own.set(c,[]).get(c)).push(p);this.cell(p)}}
  cell(p){const c=(Math.floor(p.x/32)+500)*1000+Math.floor(p.z/32)+500,l=this.cells.get(c);l?l.push(p):this.cells.set(c,[p])}
  // ---- the green land round the square: forest where the painted valley is dark green, single trees in fields and between the houses
  async outside(land,sky){const w=this.world,LH=w.w.land,c=document.createElement('canvas'),S=700;c.width=c.height=S;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(land,0,0,S,S);const px=x.getImageData(0,0,S,S).data,out=[],low=this.q.low;
    let seed=7;const R=()=>(seed=(seed*16807)%2147483647)/2147483647,N=w.a.skyline,A=new Int16Array(sky.buffer.slice(sky.byteOffset,sky.byteOffset+N*14)),house=new Set;for(let i=0;i<N;i++){if(!(i&127)&&tired())await rest();const X=A[i]/10,Z=A[2*N+i]/10,r=Math.max(A[3*N+i],A[4*N+i])/20+1.5;for(let a=Math.floor((X-r)/5);a<=Math.floor((X+r)/5);a++)for(let b=Math.floor((Z-r)/5);b<=Math.floor((Z+r)/5);b++)house.add(a*4096+b)}
    const free=(X,Z,r)=>{for(const a of[-r,0,r])for(const b of[-r,0,r])if(house.has(Math.floor((X+a)/5)*4096+Math.floor((Z+b)/5)))return false;return true},g=low?27:18;let n=0;
    const col=(X,Z)=>{const i=(((Z+LH)/(2*LH)*S)|0)*S*4+(((X+LH)/(2*LH)*S)|0)*4;return[px[i],px[i+1],px[i+2]]};
    for(let X=-LH*.985;X<LH*.985;X+=g)for(let Z=-LH*.985;Z<LH*.985;Z+=g){if(!(++n&63)&&tired())await rest();const x=X+(R()-.5)*g*.9,z=Z+(R()-.5)*g*.9,m=Math.max(Math.abs(x),Math.abs(z)),v=R(),v2=R(),v3=R();const ins=w.inset(x,z);if(ins>-6||m>LH*.985)continue;const[r,G,b]=col(x,z);if(G<r*1.03)
        {// brown: town. grey: river and road
          if(r-b>12&&v<(low?.10:.22)&&m<1500&&free(x,z,4)){const y=w.far(x,z);if(y!==null)out.push({x,z,y:y-.1,k:v2<.36?ID.mango:v2<.62?ID.neem:v2<.69?ID.peepal:v2<.92?ID.sissoo:ID.banana,s:.75+.45*v3,a:v*99,q:1})}continue}
      let dark=G<104&&G>r*1.13;if(!dark&&G>=r*1.03){const a=w.far(x-24,z),b=w.far(x+24,z),c=w.far(x,z-24),d=w.far(x,z+24);dark=a!==null&&b!==null&&c!==null&&d!==null&&Math.hypot(b-a,d-c)>11}   // a slope of more than 13 degrees is forest there, however bright the sun made it in the picture from above
      if(dark){if(v3<(m-LH*.86)/(LH*.12))continue;const y=w.far(x,z);if(y===null)continue;const far=m>1500;if(far&&!low&&v2<.25)continue;const s=(low?1.35:.95)*(.75+.5*v3);if(ins>-22){if(free(x,z,5))out.push({x,z,y:y-.4,k:v2<.6?ID.sal:v2<.85?ID.sissoo:ID.mango,s:.8+.4*v3,a:v*99,q:1})}else if(free(x,z,9))out.push({x,z,y:y-1.4*s,k:ID.clump,s,a:v*99,q:.85+.35*v2})}
      else if(v<(low?.13:.2)&&free(x,z,4)){const y=w.far(x,z);if(y!==null)out.push({x,z,y:y-.1,k:v2<.38?ID.mango:v2<.58?ID.neem:v2<.66?ID.peepal:v2<.86?ID.sissoo:v2<.91?ID.banana:ID.sal,s:.7+.5*v3,a:v*199,q:1})}}
    // the hills behind the picture from above: big pieces of forest on the steep points of the far ground's grid (48 m; phones every other one, bigger).
    // The same on the wooded slopes of the map itself, but only from where the single trees stop being drawn (in: see iQ.z=252)
    {const F=w.farGrid,P=F.P,n=F.nx;for(let j=1;j<F.nz-1;j++){if(tired())await rest();for(let i=1;i<n-1;i++){const k=(j*n+i)*3,X=P[k],Z=P[k+2];const inn=w.inset(X,Z)>0;if(!inn&&(Math.max(Math.abs(X),Math.abs(Z))<LH*.93||low&&i+j&1))continue;const gx=(P[k+4]-P[k-2])/(P[k+3]-P[k-3]),gz=(P[k+3*n+1]-P[k-3*n+1])/(P[k+3*n+2]-P[k-3*n+2]);if(Math.hypot(gx,gz)<.16)continue;if(inn){if(i<2||j<2||i>n-3||j>F.nz-3||Math.hypot(P[k+7]-P[k-5],P[k+6*n+1]-P[k-6*n+1])<30)continue;/* a hill, not the bank of the river */let m=0;for(const q of this.cells.get((Math.floor(X/32)+500)*1000+Math.floor(Z/32)+500)||[])if(q.k<KINDS.length&&!q.gone)m++;if(m<3)continue}const a=(R()-.5)*40,b=(R()-.5)*40,s=(inn?low?1.95:1.35:low?2.1:1.7)+.6*R();out.push({x:X+a,z:Z+b,y:P[k+1]+a*gx+b*gz-2.2*s,k:ID.clump,s,a:R()*99,q:.7+.3*R(),inn})}}}
    return out}
  farMesh(out){let most=0;{const T=this.world.w.tile,r=Math.ceil(this.Rt/T)+1,c=new Map;for(const[k,l]of this.own)c.set(k,l.filter(p=>p.k<KINDS.length).length);for(const k of c.keys()){const[a,b]=k.split('_').map(Number);let n=0;for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j++)n+=c.get((a+i)+'_'+(b+j))||0;most=Math.max(most,n)}}
    const N=most,P=new Float32Array(N*4),Q=new Uint8Array(N*4);
    const g=new THREE.InstancedBufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setAttribute('normal',new THREE.Float32BufferAttribute([0,1,0,0,1,0,0,1,0,0,1,0],3));g.setIndex([0,1,2,0,2,3]);g.setAttribute('iP',this.aP=new THREE.InstancedBufferAttribute(P,4));g.setAttribute('iQ',this.aQ=new THREE.InstancedBufferAttribute(Q,4));g.instanceCount=0;this.gF=g;this.aP.setUsage(THREE.DynamicDrawUsage);this.aQ.setUsage(THREE.DynamicDrawUsage);
    const tile=(this.q.low?128:192),U={K:{value:this.K},farC:{value:this.col},farN:{value:this.nor},wind:this.uw,t:this.world.t,nearR:this.near,soft:this.soft,sunW:{value:this.world.sunDir}};this.U=U;
    const HEAD=`attribute vec4 iP,iQ;uniform vec4 K[${KINDS.length}];uniform float nearR;uniform vec3 sunW,soft;${WIND}${FRAME}
      vec3 turn(vec3 p,vec2 a){return vec3(a.x*p.x+a.y*p.z,p.y,a.x*p.z-a.y*p.x);}`;
    // toEye: direction to the eye (or the sun) in the space where the tree fills a ball
    const m=new THREE.MeshStandardMaterial({roughness:1,side:THREE.DoubleSide,envMapIntensity:.9});m.customProgramCacheKey=()=>'treefar'+tile;m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);const low=this.q.low;
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
${HEAD}varying vec4 vUa;varying vec3 vUb;flat varying vec4 vTa,vKa;flat varying vec4 vTb;flat varying vec3 vWt;flat varying vec4 vI;flat varying float vC;`)
       .replace('#include <beginnormal_vertex>','vec3 objectNormal=sunW;')
       .replace('#include <begin_vertex>',`int k=int(iQ.y+.5);vec2 yaw=vec2(cos(iQ.x*.0245437),sin(iQ.x*.0245437)),back=vec2(yaw.x,-yaw.y);vec3 ext=K[k].yzy*vec3(iP.w,iP.w*iQ.w*.01,iP.w),ctr=iP.xyz+vec3(0.,K[k].x*iP.w*iQ.w*.01,0.);
        vec3 toE=cameraPosition-ctr;float dist=length(toE);vec3 v=turn(toE,back)/ext;v.y=max(v.y,.0);v=normalize(v+vec3(1e-5,0.,0.));vec3 rt,up;axes(v,rt,up);vec3 q=rt*position.x+up*position.y;vec3 transformed=ctr+turn(q*ext,yaw);
        float hh=max(0.,position.y*.5+.5);transformed.xz+=gustAt(iP.xyz,iP.x)*hh*hh*ext.y*.05;
        // a card seen from above would cut into the ground: slide its foot along the line of sight up to the ground. Only a little way when
        // the eye is low: from the street it would slide through the wall of the house before the tree
        float base=iP.y+.02-.25*ext.y*0.;if(transformed.y<base&&cameraPosition.y>base+.5){float e=(base-transformed.y)/(cameraPosition.y-transformed.y);float far=distance(transformed,cameraPosition);transformed=mix(transformed,cameraPosition,clamp(min(e,(1.+2.*ext.y*toE.y/dist)/far),0.,min(.9,3.*ext.x/dist)));/* not further than its own size: seen level from far, the foot would hang in the air before the eye */}
        vec2 fa,fb,fc;vec3 wt;frames(v,fa,fb,fc,wt);vec2 U0,U1,U2,k0,k1,k2;{vec3 d,r,u;
        #define ONE(f,U_,k_) d=fDir(f);axes(d,r,u);{float dv=max(.3,dot(v,d));vec3 e=q-v*(dot(q,d)/dv);U_=vec2(dot(e,r),dot(e,u));k_=vec2(dot(v,r),dot(v,u))/dv;}
        ONE(fa,U0,k0) ONE(fb,U1,k1) ONE(fc,U2,k2)}
        float kk=float(k);vC=max(step(${(KINDS.length-1.5).toFixed(1)},kk),iQ.z>250.?0.:iQ.z*.002);vTa=vec4(sheetAt(kk,fa),sheetAt(kk,fb));vTb=vec4(sheetAt(kk,fc),k2);vKa=vec4(k0,k1);vWt=wt;vI=vec4(yaw,fract(iP.x*.37+iP.z*.73),(nearR>0.?smoothstep(nearR-7.,nearR,distance(cameraPosition,iP.xyz+vec3(0.,4.,0.))):1.)*soft.x*(iQ.z>254.?1.:iQ.z>250.?smoothstep(soft.y,soft.z,dist):1.-smoothstep(soft.y,soft.z,dist)));`)
       .replace('#include <project_vertex>',`#include <project_vertex>
        if(vI.w<=0.)gl_Position=vec4(2.,2.,2.,1.);vUa=vec4(U0,U1)*gl_Position.w;vUb=vec3(U2*gl_Position.w,gl_Position.w);`)
       .replace('#include <shadowmap_vertex>','worldPosition.xyz+=sunW*max(ext.x,ext.z)*1.25;\n#include <shadowmap_vertex>');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform sampler2D farC,farN;varying vec4 vUa;varying vec3 vUb;flat varying vec4 vTa,vKa;flat varying vec4 vTb;flat varying vec3 vWt;flat varying vec4 vI;flat varying float vC;${TINT}
vec4 cS;vec3 nS;float lodT;
void look(vec2 u,vec2 tl,vec2 k,float w){if(w<${low?'.12':'.02'}||max(abs(u.x),abs(u.y))>1.)return;vec2 e=clamp(u*.5+.5,.01,.99);vec3 n=textureLod(farN,(tl+e)*.0625,min(max(lodT-1.,0.),3.)).rgb;e=clamp((u+(n.g*2.-1.)*k)*.5+.5,.006,.994);vec4 c=textureLod(farC,(tl+e)*.0625,lodT);
 vec3 o=vec3(n.r*2.-1.,0.,n.b*2.-1.);o.y=1.-abs(o.x)-abs(o.z);if(o.y<0.)o.xz=(1.-abs(o.zx))*vec2(o.x<0.?-1.:1.,o.z<0.?-1.:1.);w*=c.a;cS+=vec4(c.rgb*w,w);nS+=o*w;}`)
       .replace('#include <lights_physical_pars_fragment>',LEAFLIGHT)
       .replace('#include <map_fragment>',`if(1.-treeDots(gl_FragCoord.xy)>vI.w)discard;   /* the other dots than the model leaves out, so that the two together have no holes while one changes into the other */float iw=1./vUb.z;vec2 u0=vUa.xy*iw,u1=vUa.zw*iw,u2=vUb.xy*iw;{vec2 a=dFdx(u0),b=dFdy(u0);lodT=clamp(.5*log2(max(dot(a,a),dot(b,b))+1e-9)+${Math.log2(tile/2).toFixed(2)}-.35,0.,${low?'3.6':'4.2'});}
        cS=vec4(0.);nS=vec3(0.);look(u0,vTa.xy,vKa.xy,vWt.x);look(u1,vTa.zw,vKa.zw,vWt.y);look(u2,vTb.xy,vTb.zw,vWt.z);
        if(cS.a*(1.+.22*lodT)<.36)discard;vec3 base=cS.rgb/cS.a;gLeaf=smoothstep(.0,.16,(max(base.g,base.r*.9)-base.b)/max(base.g,.01)-.28);diffuseColor.rgb=treeTint(base,vI.z,gLeaf,vC>.75?0.:vC*2.);if(vC>.75){diffuseColor.rgb=mix(vec3(.085,.108,.038),diffuseColor.rgb,smoothstep(.98,1.10,base.g/max(base.r,.004)))*vec3(.60,.70,.72);gLeaf*=.45;}   // forest on the hills: dull and dark, less sun shines through than in a single tree`)
       .replace('#include <normal_fragment_begin>',`vec3 nW=normalize(nS+vec3(0.,1e-4,0.));nW=vec3(vI.x*nW.x+vI.y*nW.z,nW.y,vI.x*nW.z-vI.y*nW.x);vec3 normal=normalize(mat3(viewMatrix)*nW),nonPerturbedNormal=normal;`)
       .replace('#include <opaque_fragment>','diffuseColor.a=1.;\n#include <opaque_fragment>');this.world.weather?.shade(s,'iP.xz')};
    const o=this.mesh=new THREE.Mesh(g,m);o.frustumCulled=false;o.receiveShadow=true;o.castShadow=false;o.renderOrder=1;o.onBeforeRender=(r,s,c)=>{if(c.isPerspectiveCamera)this.cam=c};
    // their shade on the town: the picture of every tree as the sun sees it, drawn once with the town's shadow
    const gs=new THREE.InstancedBufferGeometry;for(const k of['position','normal'])gs.setAttribute(k,g.attributes[k]);gs.setIndex(g.index);gs.setAttribute('iP',this.aP);gs.setAttribute('iQ',this.aQ);this.gS=gs;
    const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.customProgramCacheKey=()=>'treeshade';d.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
${HEAD}varying vec2 vS;flat varying vec2 vT;`).replace('#include <begin_vertex>',`int k=int(iQ.y+.5);vec2 yaw=vec2(cos(iQ.x*.0245437),sin(iQ.x*.0245437)),back=vec2(yaw.x,-yaw.y);vec3 ext=K[k].yzy*vec3(iP.w,iP.w*iQ.w*.01,iP.w),ctr=iP.xyz+vec3(0.,K[k].x*iP.w*iQ.w*.01,0.);vec3 v=turn(sunW,back)/ext;v.y=max(v.y,0.);v=normalize(v);vec2 a,b,c;vec3 w;frames(v,a,b,c,w);if(w.y>w.x&&w.y>w.z)a=b;else if(w.z>w.x)a=c;vec3 rt,up;axes(v,rt,up);vec3 transformed=ctr+turn((rt*position.x+up*position.y)*ext,yaw);vS=position.xy;vT=sheetAt(float(k),a);`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D farC;varying vec2 vS;flat varying vec2 vT;').replace('#include <map_fragment>','if(textureLod(farC,(vT+vS*.49+.5)*.0625,2.).a<.35)discard;')};
    // those outside the map never change
    {const n=out.length,A=new Float32Array(n*4),B=new Uint8Array(n*4),h=new THREE.InstancedBufferGeometry;out.forEach((p,i)=>{this.put(A,B,i,p);B[i*4+2]=p.inn?252:255});for(const k of['position','normal'])h.setAttribute(k,g.attributes[k]);h.setIndex(g.index);h.setAttribute('iP',new THREE.InstancedBufferAttribute(A,4));h.setAttribute('iQ',new THREE.InstancedBufferAttribute(B,4));h.instanceCount=n;const o2=this.mesh2=new THREE.Mesh(h,m);o2.frustumCulled=false;o2.receiveShadow=true;o2.renderOrder=1;this.out=null}
    const c=this.shade=new THREE.Mesh(gs,new THREE.MeshBasicMaterial);c.customDepthMaterial=d;c.castShadow=true;c.frustumCulled=false;this.world.casters.add(c);this.sift(this.world.at?.[0]||0,this.world.at?.[1]||0)}
  // the cards: the trees of the town round this place. Chosen again after 120 m
  sift(x,z){this.sf=[x,z];const T=this.world.w.tile,R=this.Rt,P=this.aP.array,Q=this.aQ.array;for(const p of this.inF||[])p.f=undefined;const L=this.inF=[];let i=0;for(let a=Math.floor((x-R)/T);a<=Math.floor((x+R)/T);a++)for(let b=Math.floor((z-R)/T);b<=Math.floor((z+R)/T);b++){if(this.world.tileDist(a,b,x,z)>R)continue;for(const p of this.own.get(a+'_'+b)||[])if(p.k<KINDS.length){p.f=i;L.push(p);this.put(P,Q,i++,p)}}
    this.gS.instanceCount=i;this.gF.instanceCount=i;for(const[A,n]of[[this.aP,4],[this.aQ,4]]){A.clearUpdateRanges();A.addUpdateRange(0,i*n);A.needsUpdate=true}}
  put(P,Q,i,p){P[i*4]=p.x;P[i*4+1]=p.y;P[i*4+2]=p.z;P[i*4+3]=p.gone||p.down?0:p.s;const a=((p.a/TAU%1)+1)%1;Q[i*4]=a*256;Q[i*4+1]=p.k;Q[i*4+2]=(p.d||0)*249;Q[i*4+3]=Math.min(255,p.q*100)}
  // ---- models close by
  async nearMeshes(b,H){const low=this.q.low,mat=(small)=>{const m=new THREE.MeshStandardMaterial({map:this.leaves,alphaTest:.42,side:THREE.DoubleSide,roughness:1,envMapIntensity:.9}),rs={value:this.rS};m.customProgramCacheKey=()=>'treenear'+small;m.onBeforeCompile=s=>{Object.assign(s.uniforms,{wind:this.uw,t:this.world.t,nearR:small?rs:this.near,soft:this.soft,who:this.who??={value:new THREE.Vector4},sunW:{value:this.world.sunDir}});
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
attribute vec4 aT,aH;attribute float aW;flat varying vec3 vI;varying vec4 vT4;uniform float nearR;uniform vec3 soft;${WIND}`).replace('#include <begin_vertex>',`#include <begin_vertex>
        vec3 at=instanceMatrix[3].xyz;vI=vec3(aH.x,soft.x*(1.-smoothstep(nearR-7.,nearR,distance(cameraPosition,at+vec3(0.,${small?'0.':'4.'},0.)))),aH.y);vT4=vec4(aT.rgb*2.,aT.a);{float sc=length(instanceMatrix[0].xyz);vec2 g=gustAt(at,at.x)*aW*aW;float fl=wind.x*aW*.09*sin(t*(3.1+2.*wind.x)+dot(position,vec3(2.1,1.3,1.7)));vec3 w=vec3(g.x+fl,-abs(fl)*.4,g.y+fl*.6);transformed+=transpose(mat3(instanceMatrix))*w/(sc*sc)*.62;}`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
flat varying vec3 vI;varying vec4 vT4;uniform vec4 who;${TINT}
// leaves between the camera and the player thin out: how much stays at p (seen from the camera)
float clearView(vec3 p){vec3 w=(viewMatrix*vec4(who.xyz,1.)).xyz;float t=dot(p,w)/dot(w,w);return t>1.?1.:mix(.10,1.,smoothstep(.55,1.5,length(p-w*clamp(t,0.,1.))));}`).replace('#include <lights_physical_pars_fragment>',LEAFLIGHT).replace('#include <map_fragment>',`if(min(min(vI.y,smoothstep(.25,.8,length(vViewPosition))),who.w>0.?clearView(-vViewPosition):1.)<=treeDots(gl_FragCoord.xy))discard;vec4 tx=texture2D(map,vMapUv);{vec2 a=dFdx(vMapUv)*${low?'1024.':'2048.'},b=dFdy(vMapUv)*${low?'1024.':'2048.'};tx.a*=1.+.28*max(0.,.5*log2(max(dot(a,a),dot(b,b))+1e-9));}
        gLeaf=1.-step(.875,vMapUv.x)*step(.5,vMapUv.y)*step(vMapUv.y,.75);diffuseColor.a=tx.a;diffuseColor.rgb=treeTint(tx.rgb*vT4.rgb*vT4.a,vI.x,gLeaf,vI.z);`)
       .replace('#include <normal_fragment_begin>','vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')};return m},M=[mat(0),mat(1)];
    const one=(k,i)=>{const h=H[k];if(!h)return null;const[o,v,n]=h,g=new THREE.BufferGeometry,i16=(o,k,T)=>{const a=new T(v*k),s=new Int16Array(b.slice(o,o+v*k*2).buffer);for(let i=0;i<v;i++)for(let c=0;c<k;c++)a[i*k+c]=s[c*v+i];return a},i8=(o,k,T)=>{const a=new T(v*k),s=new T(b.slice(o,o+v*k).buffer);for(let i=0;i<v;i++)for(let c=0;c<k;c++)a[i*k+c]=s[c*v+i];return a};
      const P=i16(o,3,Float32Array);for(let i=0;i<P.length;i++)P[i]*=.002;g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(i8(o+v*6,3,Int8Array),3,true));g.setAttribute('aW',new THREE.BufferAttribute(i8(o+v*9,1,Uint8Array),1,true));g.setAttribute('uv',new THREE.BufferAttribute(new Uint16Array(i16(o+v*10,2,Int16Array).buffer),2,true));g.setAttribute('aT',new THREE.BufferAttribute(i8(o+v*14,4,Uint8Array),4,true));g.setIndex(new THREE.BufferAttribute(new Uint16Array(b.slice(o+v*18,o+v*18+n*2).buffer),1));
      const small=i>=KINDS.length,m=new THREE.InstancedMesh(g,M[+small],small?(low?160:500):(low?48:160));g.setAttribute('aH',m.aH=new THREE.InstancedBufferAttribute(new Uint8Array(m.instanceMatrix.count*4),4,true));m.at=[];m.count=0;m.frustumCulled=false;m.castShadow=!!this.q.shadow&&!(low&&small);m.receiveShadow=true;m.name='tree '+k;return m},S=[];for(let i=0;i<ALL.length;i++){if(tired())await rest();S.push(one(ALL[i],i))}this.sets=S}
  // ---- a detailed tile has come: put feet on its ground, drop what stands on a road or in a house (the tiles may be newer than the places), stop the player at trunks, and take over its bushes
  // how strong is this plant? height and trunk radius in metres. Things in tile.obj that are trees carry their plant as o.tree; bushes: this.own.get(tile.key)
  body(p){const k=ALL[p.k];return{kind:k,h:TALL[k]*p.s*p.q,r:(TRUNK[k]||.02)*p.s}}
  fill(t){const w=this.world,L=this.own.get(t.key),obj=this.kindOf??=w.obj.findIndex(o=>o.name==='grown');if(t.trees===this.ready)return;t.trees=this.ready;if(!this.ready)return;let ch=false;
    // a tree of the map that is not planted (it stood in a house) leaves no invisible trunk behind
    {const lf=this.leafy??=new Set(w.obj.map((o,i)=>o.name==='tree_a'||o.name==='tree_b'?i:-1)),O=(L||[]).filter(p=>p.old);t.obj=t.obj.filter(o=>!lf.has(o.k)||(o.tree=O.find(p=>Math.abs(p.x-o.x)<.25&&Math.abs(p.z-o.z)<.25)))}
    for(const p of L||[]){if(p.gone)continue;const y=w.height(p.x,p.z);if(y===null)continue;const bad=p.k<KINDS.length&&w.isPaved(p.x,p.z)||w.river.has(p.x,p.z)||w.inside(p.x,y+.6,p.z)||indoors(p.x,p.z)||this.cut?.some(c=>Math.hypot(c[0]-p.x,c[1]-p.z)<c[2]);if(bad){p.gone=true;ch=true}else if(Math.abs(y-p.y)>.06){p.y=y-.04;ch=true}if(ch&&p.f!==undefined)this.put(this.aP.array,this.aQ.array,p.f,p);
      if(!p.gone&&!p.old&&p.k<8&&obj>=0)t.obj.push({id:'g'+p.i,k:obj,x:p.x,y:p.y,z:p.z,r:0,s:p.k===ID.peepal?2*p.s:p.s*.8,c:1,n:0,grown:1,tree:p})}
    if(ch){this.aP.needsUpdate=true;this.world.townNew=true}this.dirty=true}
  // does this bush of the map stand in the way of people walking into a shop or a door? (planted ones: tools/trees_above.js)
  front(t,o){const w=this.world,I=t.inst,g=t.g.position;if(!I)return false;const W=this.wide??=w.w.kinds.map(k=>({door_steel:1,door_wood:1,shutter30:3,shutter27:2.7,shopglass:3,gate:3})[k]||0);for(let i=0;i<I.n;i++){const q=W[I.kind[i]];if(!q)continue;const X=g.x+I.pos[i*3]/200,Z=g.z+I.pos[i*3+2]/200;if(Math.abs(X-o.x)>5||Math.abs(Z-o.z)>5)continue;const a=I.yaw[i]/65536*TAU,c=Math.cos(a),s=Math.sin(a),m=q*I.scale[i]/200,u=(o.x-X)*c+(o.z-Z)*s,v=(o.x-X)*s-(o.z-Z)*c-m;if(u>-.8&&u<3.2&&Math.abs(v)<m+.7&&Math.abs(t.yb+I.pos[i*3+1]/200-o.y)<2)return true}return false}
  // nothing grows within r metres of these [x,z,r]: for things built by hand
  clear(list){(this.cut??=[]).push(...list);for(const p of this.list)if(!p.gone&&list.some(c=>Math.hypot(c[0]-p.x,c[1]-p.z)<c[2])){p.gone=true;if(p.f!==undefined&&this.aP)this.put(this.aP.array,this.aQ.array,p.f,p)}if(this.aP){this.aP.needsUpdate=true;this.world.townNew=true}this.dirty=true}
  // once per picture. Models are chosen again after a few metres
  update(dt){{const h=this.world.hero?.(),w=this.who?.value;if(w)h?w.set(h.x,h.y+1.05,h.z,1):w.w=0}if(this.ready){   // cards and models come together or not at all: one without the other would make trees jump up close by. Then they fade in, however slow the pictures come
      const n=performance.now(),s=this.soft.value;if(!this.world.playing?.())s.x=1;else for(const o of this.kinds3)if(!this.world.shown(o))s.x=0;if(s.x<1){s.x=Math.min(1,s.x+Math.min(.12,(n-(this.born||n))/2500+.002));}this.born=n}
    const w=this.world,rain=w.weather?.rain||0,k=Math.max(this.wind,.3+.85*rain,.3+.7*(w.weather?.gale||0)),u=this.uw.value;u.x+=(k-u.x)*Math.min(1,(dt||.016)*.6);u.y=Math.max(0,Math.min(1,(u.x-.3)*1.5));if(!this.ready||!this.cam)return;const c=this.cam.position,e=this.eye;if(!this.dirty&&Math.abs(c.x-e.x)<2&&Math.abs(c.z-e.z)<2&&Math.abs(c.y-e.y)<4)return;e.copy(c);this.dirty=false;if(Math.abs(c.x-this.sf[0])+Math.abs(c.z-this.sf[1])>120)this.sift(c.x,c.z);this.place()}
  // where one plant stands and how it leans (fell.js: tl)
  mat(p,M){const t=p.tl,k=t?(1+.16*t.f)*(t.g??1):1,c=Math.cos(p.a)*p.s*k,s=Math.sin(p.a)*p.s*k;M.set(c,0,s,0,0,p.s*p.q*(t?(1-.6*t.f)*(t.g??1):1),0,0,-s,0,c,0,0,0,0,1);if(t)M.premultiply((this.M2??=new THREE.Matrix4).makeRotationAxis((this.V2??=new THREE.Vector3).set(t.dz,0,-t.dx).normalize(),t.a));const e=M.elements;e[12]=p.x+(t?t.ox:0);e[13]=p.y+(t?t.oy:0);e[14]=p.z+(t?t.oz:0);return M}
  // it moved: only its own line in the list is written again
  pose(p){const m=this.sets?.[p.k],i=p.mi;if(!m||i===undefined||i>=m.count||m.at[i]!==p)return;this.mat(p,this.M??=new THREE.Matrix4).toArray(m.instanceMatrix.array,16*i);m.instanceMatrix.addUpdateRange(16*i,16);m.instanceMatrix.needsUpdate=true}
  // its picture for far away goes when it falls and comes back with it
  card(p){if(p.f===undefined)return;this.put(this.aP.array,this.aQ.array,p.f,p);this.aP.addUpdateRange(p.f*4,4);this.aP.needsUpdate=true;this.world.townNew=true}
  place(){const e=this.eye,M=this.M??=new THREE.Matrix4,S=this.sets,g=w=>this.world.ground(e.x,e.z)??0,R=this.R+3,rs=this.rS+3,r=Math.max(R,rs);for(const m of S)if(m)m.n=0;if(e.y-g()<r+20){const add=(p)=>{const m=S[p.k];if(!m||p.gone)return;const small=p.k>=KINDS.length,d=Math.hypot(p.x-e.x,p.y+(small?0:4)-e.y,p.z-e.z);if(d>(small?rs:R)||m.n>=m.instanceMatrix.count)return;m.at[p.mi=m.n]=p;const h=p.x*.37+p.z*.73,i=m.n*4;m.aH.array[i]=(h-Math.floor(h))*255;m.aH.array[i+1]=(p.d||0)*255;this.mat(p,M).toArray(m.instanceMatrix.array,16*m.n++)};
      const a0=Math.floor((e.x-r)/32),a1=Math.floor((e.x+r)/32),b0=Math.floor((e.z-r)/32),b1=Math.floor((e.z+r)/32);for(let a=a0;a<=a1;a++)for(let b=b0;b<=b1;b++){const l=this.cells.get((a+500)*1000+b+500);if(l)for(const p of l)add(p)}
      // the bushes of the tiles: clipped hedges between the lanes, here and there a bougainvillea
      const kb=this.kb??=this.world.obj.findIndex(o=>o.name==='bush');for(const t of this.world.tiles.values()){if(this.world.tileDist(t.tx,t.tz,e.x,e.z)>rs)continue;for(const o of t.obj)if(o.k===kb&&!this.world.taken.has(o.id)&&!(o.front??=this.front(t,o))){if(o.pl){add(o.pl);continue}const q=o.pl={k:0,x:0,y:0,z:0,s:1,a:0,q:1,d:.35},h=Math.abs(Math.sin(o.x*12.9898+o.z*78.233)*43758.5453)%1,h2=h*17%1;q.k=h<.16?ID.shrub:ID.hedge;q.x=o.x;q.y=o.y-.03;q.z=o.z;q.a=h*TAU*3;q.s=(h<.16?.62:.95)*(.8+.4*h2)*Math.min(1.2,o.s||1);q.q=.85+.35*h2;add(q)}}}
    for(const m of S)if(m){m.count=m.n;m.visible=m.n>0;if(m.n){m.instanceMatrix.clearUpdateRanges();m.instanceMatrix.addUpdateRange(0,m.n*16);m.instanceMatrix.needsUpdate=true;m.aH.clearUpdateRanges();m.aH.addUpdateRange(0,m.n*4);m.aH.needsUpdate=true}}}
}
