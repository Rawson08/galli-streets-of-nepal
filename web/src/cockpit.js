// The driver's place: what you see from the seat. Hands on the bars, clocks that work, a phone with the real map, mirrors, cloth and garlands.
// Everything is loaded the first time it is needed (data/k). It is drawn in front of the world whatever the distance, so nothing pokes through walls
// or is cut off by the camera. The sun comes in through the real openings: a ray per pixel against a simple box with windows.
import {NIGHT} from './cells.js';
import {SPECS} from './specs.js';
import {bits,lend} from './slim.js';
import * as THREE from 'three';
const V=(...a)=>new THREE.Vector3(...a),M4=()=>new THREE.Matrix4,clamp=(x,a,b)=>x<a?a:x>b?b:x,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));
// eye [ahead, up, right] and pitch (down +) for wide and tall screens; at = where the kit sits in this vehicle; sh = shoulders [ahead, up, half width];
// cut = [front, back, low, and if wanted top, half width]: the outside model is hidden between front and back (metres ahead), above low;
// box = [windscreen x at its foot, lean, foot, top, half width, roof, side sill, side top, back, fringe]; mir = where the mirrors look from
const AUTO={kit:'auto',eye:[-.02,1.475,0],tall:[-.16,1.50,0],pit:.17,pitT:.17,fov:4,sh:[-.10,1.31,.185],gain:1,buzz:1,box:[.975,.30,1.05,1.575,.56,1.68,.98,1.55,-.5,1],mir:[-.2,1.45]};
const MOTO={kit:'moto',eye:[-.34,1.50,0],tall:[-.42,1.52,0],pit:.27,pitT:.24,fov:8,sh:[-.34,1.30,.185],elb:.9,gain:1,buzz:1.2,glove:1,mir:[-.3,1.45],cut:[3,-.45,.70]};
const CAR={kit:'car',eye:[-.23,1.155,.35],tall:[-.36,1.17,.32],pit:.07,pitT:.10,fov:7,sh:[-.23,.93,.20],elb:.35,gain:3.2,buzz:.25,box:[1.05,.98,.96,1.36,.70,1.38,.93,1.33,-.3,0],mir:[-.6,1.25],cut:[.98,-1.2,-9]};
const BIG={eye:[4.22,2.0,.58],tall:[4.10,2.02,.52],pit:.19,pitT:.17,fov:10,sh:[4.24,1.70,.20],gain:2.6,buzz:.9,box:[5.36,.10,1.52,2.47,1.12,2.65,1.52,2.45,3.7,1],mir:[4.2,2.2],cut:[5.42,3.3,-9]};
// open vehicles: only what is close is ours, cut = a box round the bars or the wheel. Their roof, windscreen and bonnet stay
const ERICK={kit:'erick',at:[0,0],eye:[.33,1.755,0],tall:[.20,1.775,0],pit:.24,pitT:.22,fov:6,sh:[.25,1.61,.185],gain:1,buzz:.3,tint:0xf0efe8,box:[1.3,.1,.5,1.88,.6,1.88,.5,1.88,-1.6,0],mir:[-.2,1.75],cut:[1.12,.5,1.0,1.7,.5]};
export const SEATS={
  ERick:ERICK,ERick2:ERICK,ELoadOpen:ERICK,ELoadBox:ERICK,ELoadCage:ERICK,ELoadTarp:ERICK,ERick3:{...ERICK,at:[-.09,-.21],cut:[.93,.5,.93,1.16,.36]},
  Tractor:{kit:'tractor',at:[0,0],eye:[-.72,1.90,0],tall:[-.84,1.93,0],pit:.27,pitT:.24,fov:8,sh:[-.82,1.73,.19],elb:.6,gain:2.6,buzz:1.4,tint:0xb3261e,box:[.0,.1,1.0,2.2,.62,2.22,1.0,2.2,-1.6,0],mir:[-1.3,2.0],cut:[.0,-.6,.95,1.6,.42]},
  Pulsar135:{...MOTO,at:[.05,-.03],tint:0x20242c},TVS_Apache:{...MOTO,at:[0,0],tint:0xb4201f},FZ16:{...MOTO,at:[-.02,-.04],tint:0x1c3f8f},RX100:{...MOTO,at:[.02,-.02],tint:0x8c1420},
  scooter:{...MOTO,kit:'scooter',at:[-.02,.0],eye:[-.24,1.42,0],tall:[-.30,1.44,0],sh:[-.28,1.22,.185],tint:0xffffff,glove:0,cut:[3,-.45,.30]},
  Scooter2:{...MOTO,kit:'scooter',at:[.0,.03],eye:[-.24,1.42,0],tall:[-.30,1.44,0],sh:[-.28,1.22,.185],tint:0x2f7f86,glove:0,cut:[3,-.42,.32]},
  bike:{...MOTO,kit:'bike',at:[0,0],eye:[-.34,1.46,0],tall:[-.42,1.48,0],pit:.30,sh:[-.34,1.27,.185],glove:0,buzz:.4,tint:0x1d5a8c,cut:[3,-.6,.62]},
  Swift:{...CAR,at:[0,.05],tint:0xa81a1e},Maruti800:{...CAR,at:[-.05,-.03],size:.94,tint:0x26282a},WagonR:{...CAR,at:[.05,.17],tint:0x2478a9},Scorpio:{...CAR,at:[.25,.28],size:1.08,tint:0xf0efea},Innova:{...CAR,at:[.472,.255],size:1.05,cut:[4,-.7,-9]},HiAce:{...CAR,at:[1.28,0.48],cut:[2.22,-1,-9]},
  IndianBus:{...BIG,kit:'bus',at:[0,0],tint:0x2456a8},CoachA:{...BIG,kit:'bus',at:[.42,.10],tint:0x0b6d78},MidiBus:{...BIG,kit:'bus',at:[-1.98,-.14],tint:0x0b6d78,cut:[3.6,1.3,-9]},Tata2515:{...BIG,kit:'truck',at:[-1.15,.05],tint:0x24469c,cut:[4.45,1.2,-9]},Tipper:{...BIG,kit:'truck',at:[-1.72,.31],tint:0xc8541a,cut:[3.72,-1.7,-9]},
  TukTuk:{...AUTO,at:[0,0],tint:0x2c6a58,cut:[1.05,-.28,-9]},AutoRickshaw:{...AUTO,at:[0,0],tint:0xe2b41c,cut:[1.05,-.28,-9]},
  Compact:{...CAR,at:[0.071, 0.034]},Hatch:{...CAR,at:[0.055, 0.083]},Hatch80:{...CAR,at:[-0.095, -0.016]},Sedan:{...CAR,at:[0.019, 0.039]},Wagon:{...CAR,at:[0.011, 0.055]},OldTaxi:{...CAR,at:[0.019, 0.039]},WagonTaxi:{...CAR,at:[0.011, 0.055]},EHatch:{...CAR,at:[0.071, 0.034]},ECar:{...CAR,at:[0.055, 0.083]},VanHire:{...CAR,at:[0.467, 0.297],cut:[4,-.7,-9]},SchoolVan:{...CAR,at:[0.467, 0.297],cut:[4,-.7,-9]},Ambulance:{...CAR,at:[0.467, 0.297],cut:[4,-.7,-9]},PoliceVan:{...CAR,at:[0.467, 0.297],cut:[4,-.7,-9]},PickupD:{...CAR,at:[0.311, 0.355],cut:[1.42,-1,-9]},Suv:{...CAR,at:[0.023, 0.342]},Jeep:{...CAR,at:[-0.473, 0.362]},EMicro:{...CAR,at:[1.06,.40],cut:[4,-.2,-9]},Hatch2:{...CAR,at:[-.39,.10],cut:[.7,-1,-9]},BusLong:{...BIG,kit:'bus',at:[.10,.08],cut:[5.50,3.4,-9]},TruckNose:{...BIG,kit:'truck',at:[-3.00,.42],cut:[2.30,1.22,-9]},HighAmbulance:{...CAR,at:[1.62,0.48],cut:[2.56,-1,-9]},JeepPolice:{...CAR,at:[-0.22,0.27],cut:[0.78,-1,-9]},JeepLong:{...CAR,at:[-0.22,0.27],cut:[0.78,-1,-9]},Micro2:{...CAR,at:[1.28,0.48],cut:[2.22,-1,-9]},PickupS:{...CAR,at:[0.66,0.27],cut:[1.66,-1,-9]},SchoolBus:{...BIG,kit:'bus',at:[-1.40,.17],cut:[3.98,1.9,-9]},Coach:{...BIG,kit:'bus',at:[.55,.27],cut:[5.97,3.85,-9]}};
const HEAD=`attribute vec4 _c,_m;varying vec4 vC,vM;varying vec3 vO,vP,vNo;varying vec2 vK;uniform mat4 kInv;uniform vec3 sway;
#ifdef ARM
attribute vec4 _x;uniform mat4 bH,bF,bU;uniform float tB;uniform vec4 slv;varying float vG;
// a bare arm in place of the sleeve: how thick it is x metres from the wrist towards the shoulder. A short sleeve begins above the elbow
float kn(float x,float a,float b,float p,float q){return mix(p,q,smoothstep(a,b,x));}
float limb(float x){float r=x<.17?kn(x,.03,.17,.0236,.0390):x<.27?kn(x,.17,.27,.0390,.0365):kn(x,.27,.50,.0365,.0480);return r+.013*smoothstep(.384,.388,x);}
#endif
`,FRAG=`varying vec4 vC,vM;varying vec3 vO,vP,vNo;varying vec2 vK;uniform sampler2D kit,wearT,scr,mir;uniform vec3 sunL,tint,sunC;uniform vec4 bA,bB;uniform vec2 bD;uniform float nightK,mirOn,glove,roll;uniform vec4 leg;
#ifdef ARM
uniform vec4 slv;uniform vec3 skn;
#endif

#ifdef ARM
varying float vG;
#endif
// how much sun gets through the openings to this point
float win(float a,float lo,float hi,float w){return smoothstep(lo-w,lo+w,a)*(1.-smoothstep(hi-w,hi+w,a));}
vec3 behind(vec2 u){u.x=fract(u.x*2.);float y=u.y-.52;vec3 sky=sunC*.10+vec3(.42,.50,.58)*(1.-.93*nightK);if(y>0.){float x=(u.x-.5)/(.10+abs(u.x-.5)),k=floor(x*9.),hh=.10+.30*abs(u.x-.5)+.09*fract(sin(k*12.99)*43758.5);return y<hh?mix(mix(vec3(.26,.20,.16),vec3(.36,.33,.29),fract(k*.37))*(1.-.9*nightK),sky,.25):mix(sky,sky*.8,y);}
 float z=.10/max(-y,.004),x=(u.x-.5)*z*2.2;vec3 c=vec3(.135,.13,.125)+.02*sin(z*9.+roll*3.);c=mix(c,vec3(.27,.24,.20),smoothstep(.62,.68,abs(x)));c=mix(c,vec3(.62),step(abs(x),.018)*step(.5,fract(z*.8-roll*.16)));return mix(c,vec3(.33,.32,.30),smoothstep(3.,14.,z))*(1.-.88*nightK);}
float sunIn(vec3 p){if(bB.y<=0.)return 1.;vec3 L=sunL;float t=1e3,k=1.,de=L.x+bA.y*L.y,tf=(bA.x-p.x-bA.y*(p.y-bA.z))/de;
 if(tf<=0.&&de<0.)return 1.;if(de>1e-4&&tf>0.){t=tf;vec3 h=p+L*t;float w=.003+.016*t;k=win(h.y,bA.z,bA.w-bD.y*(.035+.022*abs(sin(h.z*38.))),w)*(1.-smoothstep(bB.x-.05-w,bB.x-.05+w,abs(h.z)));}
 float ts=(bB.x*sign(L.z)-p.z)/L.z;if(abs(L.z)>1e-4&&ts>0.&&ts<t){t=ts;vec3 h=p+L*t;float w=.003+.016*t;k=win(h.y,bB.z,bB.w-bD.y*(.03+.02*abs(sin(h.x*40.))),w)*win(h.x,bD.x,bA.x-bA.y*(h.y-bA.z)-.13,w);}
 float tr=(bB.y-p.y)/L.y;if(L.y>1e-4&&tr>0.&&tr<t)k=0.;return k;}
vec3 kitE;float kitS,kitAO,kitR,kitM;
`;
const patch=m=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.userData.u);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+HEAD)
   .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
#ifdef ARM
float wH=1.-_x.x-_x.y;mat4 bM=bH*wH+bF*_x.x+bU*_x.y;objectNormal=mat3(bM)*objectNormal;vG=_x.w;
bool bare=slv.w>1.5&&int(_m.w*15.+.5)==5&&_m.x>.8;vec2 ro=bare?normalize(position.yz):vec2(1.,0.);if(bare)objectNormal=mat3(bM)*normalize(vec3(position.x<.37?-(limb(position.x+.006)-limb(position.x-.006))/.012:0.,ro));
#endif`)
   .replace('#include <begin_vertex>',`#include <begin_vertex>
vC=_c;vM=_m;vK=uv;vO=position;vNo=normal;
#ifdef ARM
vec3 pt=position;if(tB>0.&&wH>.9)pt+=vec3(-.031,.013,.002)*tB*step(pt.z,.003)*smoothstep(.032,-.012,pt.y)*smoothstep(-.004,-.016,pt.x);   // the left thumb reaches for the button
if(slv.w>1.5&&_x.x+_x.y>.5){/* wrist and arm run into each other: no shadow edge between them */vC.a=max(vC.a,.95*smoothstep(-.005,.035,position.x));if(!bare&&int(_m.w*15.+.5)==4&&position.x>.044)pt.yz*=.82;}
if(bare){float a=limb(position.x);pt.yz=ro*vec2(a*mix(1.24,1.06,smoothstep(.04,.2,position.x)),a);}
transformed=(bM*vec4(pt,1.)).xyz;
#else
if(abs(_m.w*15.-3.)<.4)transformed+=sway*_m.z*(.8+.4*sin(position.x*9.+position.z*13.));
#endif`)
   .replace('#include <project_vertex>',`#include <project_vertex>
vP=(kInv*modelMatrix*vec4(transformed,1.)).xyz;
{float n=.018,f=5.,z=-(f+n)/(f-n)*mvPosition.z-2.*f*n/(f-n);gl_Position.z=z*.3-.7*gl_Position.w;}`);
  const light=THREE.ShaderChunk.lights_fragment_begin.replace(/float se=smoothstep\([^;]*;/,'float se=1.;').replace('directLight.color*=sh;','directLight.color*=sh*kitS;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+FRAG)
   .replace('#include <color_fragment>',`{vec4 tx=texture2D(kit,vK);
#ifndef GLASS
int kd=int(vM.w*15.+.5);if(kd==2||kd==9)tx=vec4(1.);if(tx.a<.42)discard;tx.rgb/=max(tx.a,.42);
vec3 an=abs(vNo);vec2 du=(an.x>an.y&&an.x>an.z?vO.zy:an.y>an.z?vO.xz:vO.xy)*4.;vec3 d=texture2D(wearT,du).rgb;vec3 c=vC.rgb*vC.rgb*tx.rgb;float r=vM.x,mt=vM.y,w=vM.z;kitE=vec3(0.);kitAO=vC.a;kitS=sunIn(vP);
if(kd==1)c*=tint;
#ifdef ARM
/* bare up to the sleeve of a T-shirt: the skin of the hand, not cloth */if(slv.w>1.5&&kd==5&&vM.x>.8&&vO.x<.385){kd=4;c=skn;r=.52;w=0.;}
#endif
if(kd==0||kd==1){float ch=smoothstep(1.02-w*.78,1.07-w*.78,d.r+w*.12)*step(.02,w);vec3 bare=mt>.5?vec3(.17,.12,.085):kd==1?mix(vec3(.30,.29,.28),vec3(.16,.085,.05),smoothstep(.35,.7,d.b)):c*1.7+.05;c=mix(c,bare,ch*(mt>.5?.55:.9));mt=mix(mt,kd==1?.6:mt,ch);r=mix(r,kd==1?.42:.6,ch);
 float ds=smoothstep(.35,.95,d.b)*max(vNo.y*.75+.25,.12)*(w>.01?1.:.3);c=mix(c,vec3(.33,.27,.20),ds*(.06+.2*min(1.,dot(c,vec3(1.5)))));r=mix(r,.9,ds*.5);r=clamp(r+(d.g-.5)*.22,.05,1.);}
else if(kd==3||kd==5){
#ifdef ARM
/* sleeves as the clothes he has on: slv.w 0 = today's look, .3 = his own jacket on other skin, 1 = long sleeves, 2 = short ones. The threads on the wrist (rougher than .5, smoother than .8) stay */if(slv.w>.5&&kd==5&&vM.x>.8)c=slv.rgb;
#else
/* his knees are the only cloth of roughness .93 */if(leg.w>.5&&kd==5&&abs(vM.x-.93)<.008)c=leg.rgb;
#endif
c*=.72+.56*d.g;if(kd==5)c=mix(c,c*1.2+vec3(.008,.007,.006),smoothstep(.1,1.4,d.b));}
else if(kd==6||kd==7){c*=.8+.4*d.g;float ds=smoothstep(.15,1.35,d.b)*max(vNo.y*.7+.3,.15);c=mix(c,vec3(.30,.25,.19),ds*.07);r=clamp(r+(d.g-.5)*.3,.1,1.);if(kd==7)c=mix(c,c*1.5+.012,smoothstep(.75,.95,d.r)*w);}
#ifdef ARM
else if(kd==4){if(slv.w>.2&&vM.x>.5&&vM.x<.54&&vC.r>.7)c*=skn/vec3(.54,.25,.095);c*=.90+.2*d.g;c=mix(c,c*vec3(1.05,.80,.70),smoothstep(.3,.9,d.b)*.25);float g=glove*smoothstep(.35,.5,vG);c=mix(c,vec3(.022,.021,.021)*(.6+.8*d.g)+w*g*vec3(.05,.03,.01),g);r=mix(r,.62,g);}
#endif
if(kd==2){kitE=texture2D(scr,vK).rgb;c=vec3(.004);r=.85;kitS=0.;}
if(kd==8)kitE=c*(.25+nightK*1.2);
if(kd==9){vec3 g=mirOn>.5?texture2D(mir,vK).rgb:behind(vK);if(mirOn>1.5)g*=g;kitE=g*.86*(1.-.35*smoothstep(.55,1.,d.b));c=vec3(.01);r=.22;}
if(kd==3)kitE+=c*sunC*(.055*max(dot(normalize(vNo),-sunL)*.5+.5,0.)+.02);
kitE+=c*vec3(1.,.66,.36)*nightK*.10*kitAO;
diffuseColor.rgb=c;kitR=max(r,.05);kitM=mt;
#else
vec3 d=texture2D(wearT,vP.zy*2.2).rgb;float e=smoothstep(.10,.0,min(min(vK.x,1.-vK.x),min(vK.y,1.-vK.y))),sm=smoothstep(.45,1.,d.b)*.55+d.r*d.r*.12+e*.55;vec2 a=vP.zy-vec2(.02,1.55);float ar=length(a),wipe=smoothstep(.40,.42,ar)+smoothstep(.10,.08,ar);sm*=mix(.35,1.,clamp(wipe,0.,1.));kitE=vec3(0.);kitAO=1.;kitS=1.;diffuseColor=vec4(vec3(.42,.36,.28),clamp(sm*.16,0.,.3));kitR=.5;kitM=0.;
#endif
}`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=kitR;').replace('#include <metalnessmap_fragment>','float metalnessFactor=kitM;')
   .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=kitE;')
   .replace('#include <lights_fragment_begin>',light)
   .replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=kitAO;reflectedLight.indirectSpecular*=kitAO*kitAO;reflectedLight.directDiffuse*=mix(1.,kitAO,.4);reflectedLight.directSpecular*=kitAO;')};
  m.customProgramCacheKey=()=>'kit'+Object.keys(m.defines||{}).join();return m};
const TURN=M4().set(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1);   // the arms were built with other axes than the file's
export class Cockpit{
  constructor(G){this.G=G;this.kits=new Map;this.on=false;this.cur=null;this.root=G.player.cars.wrap();this.root.visible=false;this.swing=V();this.swingV=V();this.t=0;this.head=V();this.headV=V();this.f=0;this.rpm=0;this.clips=new Map;this.planes=[0,1,2,3,4,5].map(()=>new THREE.Plane);
    this.live=!G.q.low;   // live mirrors on computers; phones get a drawn street that rolls away
    const u=this.u={kit:{value:null},wearT:{value:null},scr:{value:null},mir:{value:null},kInv:{value:M4()},sway:{value:V()},sunL:{value:V()},sunC:{value:new THREE.Color},tint:{value:new THREE.Color},bA:{value:new THREE.Vector4},bB:{value:new THREE.Vector4},bD:{value:new THREE.Vector2},nightK:{value:0},mirOn:{value:this.live?1:0},glove:{value:0},roll:{value:0},slv:{value:new THREE.Vector4},leg:{value:new THREE.Vector4},skn:{value:new THREE.Vector3}};G.on('dressed',()=>{const o=G.player.body.now,s=o&&/tshirt|halfshirt|kurti|sari|blouse/.test(o.who);u.slv.value.set(...o?o.top:[0,0,0],o?o.who==='track'?.3:s?2:1:0);u.leg.value.set(...o?o.low:[0,0,0],o?1:0);if(o)u.skn.value.set(...o.skin.map(v=>Math.pow(v,2.2)))});
    const mk=(defs,x={},o={})=>{const m=new THREE.MeshStandardMaterial({roughness:1,metalness:1,side:THREE.DoubleSide,envMapIntensity:.9,...o});m.defines={...m.defines,...defs};m.userData.u={...u,...x};return patch(m)};
    this.mat=mk({});this.glass=mk({GLASS:1},{},{transparent:true,depthWrite:false,forceSinglePass:!!G.q.low});this.armM={};this.bones={};for(const s of'LR'){const b=this.bones[s]={bH:{value:M4()},bF:{value:M4()},bU:{value:M4()},tB:{value:0}};this.armM[s]=mk({ARM:1},b)}
    const c=this.cv=document.createElement('canvas');c.width=c.height=512;this.g=c.getContext('2d');const t=this.scr=new THREE.CanvasTexture(c);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;t.anisotropy=4;u.scr.value=t;this.dt=0;
    if(this.live){const w=G.q.low?256:512;this.rt=new THREE.WebGLRenderTarget(w,w/2,{type:THREE.HalfFloatType});this.mc=new THREE.PerspectiveCamera(30,2,.3,7000);u.mir.value=this.rt.texture}
    for(const n of['view','enter','mode'])G.on(n,()=>{this.want();this.early(n==='enter'?60:400)});G.on('begin',()=>this.early(300))}
  // fetch and prepare the driver's place of this vehicle while the player still looks from outside, so that changing the view takes no waiting
  early(ms){clearTimeout(this.soon);this.soon=setTimeout(()=>{const s=this.seat;if(!s||!this.G.started)return;if(this.kits.has(s.kit))return this.ahead();this.kits.set(s.kit,null);this.load(s.kit).then(()=>this.ahead())},ms)}
  // The outside model needs other shaders where it is cut away, and the graphics chip builds everything at its first use. So each piece is drawn once, too small to be seen,
  // one in every picture, while the player still looks from outside.
  async ahead(){const G=this.G,p=G.player,s=this.seat,k=s&&this.kits.get(s.kit),v=p.veh;if(!k||this.on||!G.ready||this.did===v&&v.kitDid===s.kit)return;for(let i=0;i<150&&!v.ready&&p.veh===v;i++)await new Promise(r=>setTimeout(r,100));if(p.veh!==v||!v.ready||this.on)return;this.did=v;v.kitDid=s.kit;G.R.localClippingEnabled=true;
    const L=[],seen=new Set,add=(g,m,o)=>{const id=g.uuid+m.uuid+(o.receiveShadow?1:0);if(seen.has(id))return;seen.add(id);let q;if(o.isInstancedMesh){/* number plates, names on a bus: their shader needs the places of the pieces */q=new THREE.InstancedMesh(g,m,0);q.instanceMatrix=o.instanceMatrix;q.instanceColor=o.instanceColor;q.count=o.count}else q=new THREE.Mesh(g,m);q.receiveShadow=o.receiveShadow;q.frustumCulled=false;q.visible=false;q.renderOrder=o.renderOrder;L.push(q)};
    for(const g of[v.body,v.wheels])g.traverse(o=>{if(!o.isMesh||Array.isArray(o.material))return;const m=this.cutOf(o.userData.full||o.material);if(!seen.has(m)){seen.add(m);add(o.geometry,m,o)}});if(!k.drawn){k.drawn=true;k.scene.traverse(o=>o.isMesh&&add(o.geometry,o.material,o));for(const q of'LR')add(this.arms[q].geometry,this.arms[q].material,this.arms[q])}
    try{await G.world.prepare(L)}catch(e){console.warn('cockpit ahead',e)}if(this.on||p.veh!==v){v.kitDid=null;return}this.dots?.removeFromParent();const t=this.dots=new THREE.Group;t.scale.setScalar(1e-6);t.add(...L);p.susp.add(t);this.todo=L}
  // All driver's places share three shaders. They are the long part on a phone, so they are built while the title is showing: no download, only a triangle each
  // (and the colour sheet with the arms: needed right after the start in any case, and later it would wait behind the whole town)
  shaders(){const early=()=>this.base().catch(()=>{});this.G.button?early():this.G.on('button',early);const g=new THREE.BufferGeometry,n=k=>new THREE.BufferAttribute(new Float32Array(3*k),k);for(const[k,c]of[['position',3],['normal',3],['uv',2],['_c',4],['_m',4],['_x',4]])g.setAttribute(k,n(c));const L=[this.mat,this.glass,this.armM.L,this.armM.R].map(m=>{const o=new THREE.Mesh(g,m);o.receiveShadow=true;return o});return this.G.world.prepare(L).catch(e=>console.warn('cockpit shaders',e))}
  // on foot within 6 m of a vehicle: fetch the driver's place of the nearest one, if he stays near it for a moment
  scout(now){if(now<(this.scoutT||0))return;this.scoutT=now+600;const p=this.G.player;if(!this.G.started||p.mode!=='walk'||this.G.camera?.mode==='free')return;const t=p.nearby(6)?.type,s=t&&SEATS[t];if(!s)return this.eyed=null;if(this.eyed!==s.kit)return this.eyed=s.kit;if(this.kits.has(s.kit))return;this.kits.set(s.kit,null);this.load(s.kit)}
  // phones keep the last three places
  thin(n){if(!this.G.q.low)return;const L=[...this.kits].filter(([,k])=>k&&k!==this.cur&&k.name!==n).map(q=>q[0]);while(L.length>2){const q=L.shift(),k=this.kits.get(q);this.kits.delete(q);k.scene.traverse(o=>o.isMesh&&o.geometry.dispose())}}
  // a copy of a material that is cut by the three planes
  cutOf(m){let c=this.clips.get(m);if(!c){c=m.clone();c.onBeforeCompile=m.onBeforeCompile;c.customProgramCacheKey=m.customProgramCacheKey;c.clippingPlanes=this.planes;c.clipIntersection=true;c.clipShadows=false;this.clips.set(m,c)}return c}
  // before every picture: the next piece takes its turn, then the mirrors
  before(R){if(this.G.q.low)NIGHT.least=this.G.light.night>.5?3000:0;const t=this.todo;if(t){const q=this.shown;if(q)q.visible=false;this.shown=t.pop();if(this.shown)this.shown.visible=true;else{this.todo=null;this.dots.removeFromParent();this.dots=null}}this.scout(performance.now());this.mirrors(R)}
  get seat(){return SEATS[this.G.player.type]}
  // is the kit for this vehicle here? fetch it if not
  want(){const s=this.seat;if(!s||this.G.camera?.view!=='first')return null;const k=this.kits.get(s.kit);if(k!==undefined)return k;this.kits.set(s.kit,null);this.load(s.kit);return null}
  // decoded beside the game and given to the graphics chip here: an ordinary picture would do both at the first draw and hold everything up
  async tex(n,srgb,rep){const u='data/k/'+n,b=await fetch(u,{priority:'high'}).then(r=>{if(!r.ok)throw Error(r.status+' '+n);return r.blob()}),t=lend(new THREE.Texture(await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'}).catch(()=>bits(u))));t.flipY=false;if(srgb)t.colorSpace=THREE.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=this.G.q.low?4:8;t.needsUpdate=true;await new Promise(r=>setTimeout(r));this.G.R.initTexture(t);return t}
  // the browser fetches these before the pieces of the town that are still on their way
  async glb(n){const r=await fetch('data/k/'+n+'.glb',{priority:'high'});if(!r.ok)throw Error(r.status+' '+n);return this.G.world.gl.parseAsync(await r.arrayBuffer(),'data/k/')}
  base(){return this.based??=(async()=>{const w=this.G.world,[k,d,a]=await Promise.all([this.tex('kit.webp',true),this.tex('wear.webp',false,true),this.glb('arms')]);this.u.kit.value=k;this.u.wearT.value=d;this.wrist=V(-.034,.05,-.095);this.arms={};for(const s of'LR'){const m=a.scene.getObjectByName('arm'+s);m.material=this.armM[s];m.frustumCulled=false;m.renderOrder=-3;m.receiveShadow=true;this.arms[s]=m}})().catch(e=>{this.based=null;throw e})}
  async load(n){for(let t=0;t<4;t++)try{const[,g]=await Promise.all([this.base(),this.glb(n)]),k={scene:g.scene,needles:[],dangles:[],mirrors:[]};g.scene.traverse(o=>{if(/^needle/.test(o.name))k.needles.push(o);if(/^dangle/.test(o.name))k.dangles.push(o);o.userData.q=o.quaternion.clone();
        if(!o.isMesh)return;o.frustumCulled=false;const gl=o.name==='glass';o.material=gl?this.glass:this.mat;o.renderOrder=gl?20:-3;o.receiveShadow=true;
        if(/^mir/.test(o.name)){k.mirrors.push(o);const a=o.geometry.attributes.uv,s=o.userData.side||0,b=new Float32Array(a.count*2);for(let i=0;i<a.count;i++){const x=a.getX(i);b[i*2]=s>0?1-.5*x:s<0?.5-.5*x:1-x;b[i*2+1]=1-a.getY(i)}o.geometry.setAttribute('uv',new THREE.BufferAttribute(b,2))}});
      const N=q=>g.scene.getObjectByName(q);k.steer=N('steer');k.gL=N('gripL');k.gR=N('gripR');for(const g of[k.gL,k.gR])if(g)g.userData.p=g.position.clone();this.G.hands?.fit(n,k,this.mat);if(this.G.q.low)this.loose(k);const h=new THREE.Group;h.add(g.scene.clone(),this.arms.L.clone(),this.arms.R.clone());await this.G.world.warm(h);this.kits.delete(n);this.kits.set(n,k);this.thin(n);return}catch(e){console.warn('cockpit',n,e);await new Promise(r=>setTimeout(r,1500*(t+1)))}this.kits.delete(n)}
  // phones: mirrors and needles of one holder are one mesh, so one draw. The single ones stay as unseen markers; the few corners of the needles are placed anew in every picture
  loose(k){k.scene.updateMatrixWorld(true);const J=new Map,I=new THREE.Matrix4;for(const o of[...k.mirrors,...k.needles]){let r=o.parent;while(r&&r!==k.steer&&r!==k.scene)r=r.parent;(J.get(r||k.scene)||J.set(r||k.scene,[]).get(r||k.scene)).push(o)}k.loose=[];
    for(const[r,L]of J){if(L.length<2)continue;const n=L.reduce((s,o)=>s+o.geometry.attributes.position.count,0),X=[],g=new THREE.BufferGeometry,F=(a,b)=>new THREE.BufferAttribute(a,b),P=F(new Float32Array(n*3),3),N=F(new Float32Array(n*3),3),U=F(new Float32Array(n*2),2),C=F(new Uint8Array(n*4),4,true),M=F(new Uint8Array(n*4),4,true);C.normalized=M.normalized=true;I.copy(r.matrixWorld).invert();let i=0;
      const l={P,N,L:[]};for(const o of L){const A=o.geometry.attributes,c=A.position.count,x=o.geometry.index;for(let q=0;q<x.count;q++)X.push(x.getX(q)+i);for(let q=0;q<c;q++){U.setXY(i+q,A.uv.getX(q),A.uv.getY(q));for(let e=0;e<4;e++){C.array[(i+q)*4+e]=A._c.array[q*A._c.itemSize+e];M.array[(i+q)*4+e]=A._m.array[q*A._m.itemSize+e]}}
        const e={o,i,S:I.clone().multiply(o.parent.matrixWorld)};this.lay(l,e);if(k.needles.includes(o))l.L.push(e);o.visible=false;i+=c}
      g.setAttribute('position',P);g.setAttribute('normal',N);g.setAttribute('uv',U);g.setAttribute('_c',C);g.setAttribute('_m',M);g.setIndex(X);if(l.L.length)P.usage=N.usage=THREE.DynamicDrawUsage;const m=new THREE.Mesh(g,this.mat);m.name='loose';m.frustumCulled=false;m.renderOrder=-3;m.receiveShadow=true;r.add(m);k.loose.push(l)}}
  lay(l,e){const o=e.o,A=o.geometry.attributes,m=this.m0??=new THREE.Matrix4,v=this.v0??=new THREE.Vector3;o.updateMatrix();m.multiplyMatrices(e.S,o.matrix);for(let q=0;q<A.position.count;q++){v.fromBufferAttribute(A.position,q).applyMatrix4(m).toArray(l.P.array,(e.i+q)*3);v.fromBufferAttribute(A.normal,q).transformDirection(m).toArray(l.N.array,(e.i+q)*3)}l.P.needsUpdate=l.N.needsUpdate=true}
  // phones, from the seat: own number plate, a car's wheels and a bike's rear wheel are never in the picture; under a car their shadow is lost in its own
  unseen(on){const v=this.veh,s=SPECS[v?.type];if(!v||!s||!this.G.q.low)return;const pl=v.body.children.find(o=>o.name==='plates');if(pl)pl.visible=!on;if(s.two)v.wheels.traverse(o=>{if(o.isMesh)o.only=on?'shadow':undefined});else if(/^(car|bus|van|truck)$/.test(s.kind))v.wheels.visible=!on}
  // ---- in and out of the driver's view
  show(k,s){const p=this.G.player;if(this.cur!==k){this.root.clear();this.root.add(k.scene,this.arms.L,this.arms.R);this.cur=k}if(this.root.parent!==p.susp)p.susp.add(this.root);const[ax,ay]=s.at||[0,0];this.off=[ax,ay,s.size||1];this.root.scale.setScalar(s.size||1);this.root.visible=true;this.set=s;this.on=true;
    const u=this.u,b=s.box;{const V=this.G.player.veh,k=V?.look?.paint;/* -1 = never painted: as the kit has it */k&&k[0]>=0?u.tint.value.setRGB(...k):u.tint.value.set(s.tint??0xffffff)}u.glove.value=s.glove?1:0;if(b){u.bA.value.set(b[0],b[1],b[2],b[3]);u.bB.value.set(b[4],b[5],b[6],b[7]);u.bD.value.set(b[8],b[9]||0)}else u.bB.value.set(0,0,0,0);
    this.G.R.localClippingEnabled=true;this.clip(true);this.dt=0;this.settled=false}
  hide(){this.told=false;this.wt=0;if(!this.on&&!this.bare)return;this.on=this.settled=this.bare=false;this.root.visible=false;this.clip(false);const p=this.G.player;p.rider.o.visible=!p.spec?.seat?.hide;if(p.outfit)p.outfit.first=false}
  // the outside model is left away where the detailed one takes its place, but still throws its shadow
  clip(on){if(on)this.veh=this.G.player.veh;const w=this.veh;if(!w)return;this.unseen(on);for(const g of[w.body,w.wheels])g.traverse(o=>{if(!o.isMesh)return;if(on){const m=o.userData.full||o.material;const c=this.cutOf(m);o.userData.full=m;o.material=c}else if(o.userData.full){o.material=o.userData.full;o.userData.full=null}});this.parts=on?w.ready:null}
  // called by the camera; false = no kit here, use the plain view
  view(C,dt,wide){const G=this.G,p=G.player,s=this.seat,k=s&&p.riding?this.want():null,L=!k&&s&&p.riding&&this.kits.get(s.kit)===null;if(!k&&!L){this.hide();return false}
    // still on its way: already look from the same eyes, at the inside of the outside model, and say so if it takes longer
    if(L){if(this.on)this.hide();this.bare=true;this.off=[...(s.at||[0,0]),s.size||1];this.wt=(this.wt||0)+dt;if(this.wt>.8&&!this.told){this.told=true;G.emit('say','Getting the seat ready, ek chin...',2)}}
    else if(!this.on||this.cur!==k||this.set!==s||this.veh!==p.veh||this.parts!==p.veh.ready){this.clip(false);this.show(k,s);this.bare=false}
    p.rider.o.visible=false;if(p.outfit)p.outfit.first=true;const cam=G.cam,S=p.susp,tall=innerWidth<innerHeight,e=tall&&s.tall||s.eye,v=Math.abs(p.v);this.t+=dt;
    // the head lags a little behind the vehicle, cloth and ornaments more
    const A=clamp(p.accel||0,-9,9),lt=clamp(p.v*p.r,-9,9),h=Math.min(dt,.033),bump=clamp(p.lastG-(this.lg??p.lastG),-.05,.05);this.lg=p.lastG;
    this.spring(this.head,this.headV,-A*.0035,bump*-.25,lt*.0035,130,17,h);this.spring(this.swing,this.swingV,-A*.045,0,-lt*.05,34,2.3,h);
    const J=C.shake,t=this.t,vb=(s.buzz||0)*(.00045+.0005*Math.min(1,v/8));const[ax,ay,K]=this.off;this.root.position.set((Math.sin(t*173+2)+Math.sin(t*97))*vb*.6,ay+(Math.sin(t*149)+Math.sin(t*211+1))*vb,ax);
    S.updateWorldMatrix(true,false);const P=cam.position.set(-(e[2]*K+this.head.z),e[1]*K+ay+this.head.y+(v>1?Math.sin(t*2.1)*.0012:0)+Math.sin(t*61)*J*J*.05,e[0]*K+ax+this.head.x);S.localToWorld(P);
    const lk=p.spec.two?0:G.hands?.sk||0,bg=p.spec.len>6?1.7:1;/* a short look down at the gear lever */
    const yaw=C.yaw+clamp(p.steer*.16,-.12,.12)+lk*.05*bg,pit=clamp(C.pit-.03+(tall&&s.pitT!=null?s.pitT:s.pit)+lk*.075*bg,-.9,1.12),q=Math.cos(pit);C.at.set(Math.sin(yaw)*q,-Math.sin(pit),Math.cos(yaw)*q).transformDirection(S.matrixWorld);cam.up.set(0,1,0).transformDirection(S.matrixWorld);
    if(p.spec.two)cam.up.lerp(C.tgt.set(0,1,0),.45).normalize();   // a rider's head stays more upright than the bike
    C.at.add(P);cam.lookAt(C.at);C.lens(wide*.7+(s.fov||0),dt);C.first=false;C.d=0;if(!G.ctl.dragging&&C.idle>2.5&&v>1)C.pit=damp(C.pit,.03,1.2,dt);
    if(k)this.pose(k,s,dt);return true}
  spring(q,w,x,y,z,K,D,dt){w.x+=((x-q.x)*K-w.x*D)*dt;w.y+=((y-q.y)*K-w.y*D)*dt;w.z+=((z-q.z)*K-w.z*D)*dt;q.addScaledVector(w,dt)}
  // everything that moves inside
  pose(k,s,dt){const G=this.G,p=G.player,u=this.u,L=G.light,R=this.root;
    if(k.steer){const a=k.steer.userData.axis,st=p.steer*(s.gain||1);if(a==='z')k.steer.quaternion.copy(k.steer.userData.q).multiply(this.q1.setFromAxisAngle(this.Y,st));
      if(a==='z'){const e=clamp(st,-.5,.5)-st;for(const g of[k.gL,k.gR]){g.position.copy(g.userData.p).applyAxisAngle(this.Y,e);g.quaternion.setFromAxisAngle(this.Y,e).multiply(g.userData.q)}}   // the rim slides through the hands
      else if(a)k.steer.quaternion.setFromAxisAngle(this.v1.fromArray(a).normalize(),st)}
    const v=Math.abs(p.v)*3.6,gear=p.spec.top*3.6/4,g=clamp(v%gear/gear,0,1);this.kmh=damp(this.kmh||0,v,7,dt);this.rpm=damp(this.rpm,G.sound?.rev??(v<2?.11+.25*(G.ctl.gas||0):.28+.42*g),G.sound?14:6,dt);
    for(const n of k.needles){const e=n.userData,x=e.what==='speed'?this.kmh/e.max:e.what==='rpm'?this.rpm:e.what==='air'?.72:.62-(p.dist%9000)/22000;n.quaternion.copy(e.q).multiply(this.q1.setFromAxisAngle(this.Y,-(e.a0+(e.a1-e.a0)*clamp(x+Math.sin(this.t*47)*.0015,0,1.03))*Math.PI/180))}
    if(k.loose)for(const l of k.loose)for(const e of l.L)this.lay(l,e);
    for(let i=0;i<k.dangles.length;i++)k.dangles[i].rotation.set(-this.swing.z*2.2+Math.sin(this.t*2.3+i)*.02,0,this.swing.x*2.2+Math.sin(this.t*1.9+i*2)*.02);R.updateWorldMatrix(true,true);
    u.kInv.value.copy(R.matrixWorld).invert();u.sway.value.set(this.swing.x*.09,0,this.swing.z*.09);u.sunL.value.copy(L.dir).transformDirection(u.kInv.value);u.sunC.value.copy(L.sun.color).multiplyScalar(L.sun.intensity);u.nightK.value=L.night;u.roll.value=p.dist%200;
    // the arms: hand on the bar, elbow bent by simple geometry
    this.arms.L.visible=this.arms.R.visible=!!k.gL;const h=G.hands;h?.inside(k,s);this.bones.L.tB.value=h?.thumb||0;if(k.gL){this.arm('L',k.gL,s);this.arm('R',k.gR,s)}
    // cut the outside away
    const c=s.cut,P=this.planes,M=p.susp.matrixWorld,n=this.v1.set(0,0,1).transformDirection(M),y=this.v3.set(0,1,0).transformDirection(M),o=this.v2.setFromMatrixPosition(M),d=n.dot(o);P[0].normal.copy(n);P[0].constant=-(d+c[0]);P[1].normal.copy(n).negate();P[1].constant=d+c[1];P[2].normal.copy(y).negate();P[2].constant=y.dot(o)+c[2];const x=this.v4.set(1,0,0).transformDirection(M),e=x.dot(o),w=c[4]??99;P[3].normal.copy(y);P[3].constant=-(y.dot(o)+(c[3]??99));P[4].normal.copy(x);P[4].constant=-(e+w);P[5].normal.copy(x).negate();P[5].constant=e-w;
    if((this.dt-=dt)<0){this.dt=G.q.low?.3:.08;this.screen()}this.settled=true}
  arm(q,grip,s){const B=this.bones[q],m=q==='L'?1:-1,{v1:W,v2:E,v3:X,v4:Y,v5:Z,v6:S}=this,H=B.bH.value,l1=.27,l2=.29,R=this.m1.copy(this.root.matrixWorld).invert().multiply(grip.matrixWorld).multiply(TURN),o=this.G.hands?.[q],free=o?.w||0;
    // the hand is somewhere else, or on its way there (hands.js)
    if(o?.tw)R.multiply(this.m2.makeRotationX(-o.tw));if(free>.002){R.decompose(this.v7,this.q1,this.v8);o.m.decompose(E,this.q2,this.v8);this.v7.lerp(E,free);this.v7.y+=.05*Math.sin(free*Math.PI)*(o.lift||0);R.compose(this.v7,this.q1.slerp(this.q2,free),this.v8.set(1,1,1))}S.set(s.sh[0],s.sh[1],s.eye[2]-m*s.sh[2]);let phi=0;   // the body is under the eyes, not in the middle of the car
    for(let i=0;i<3;i++){H.copy(R).multiply(this.m2.makeRotationX(phi));W.set(-m*this.wrist.x,this.wrist.y,this.wrist.z).applyMatrix4(H);X.copy(S).sub(W);const d=Math.min(l1+l2-.004,X.length());X.normalize();const ca=clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1);
      const up=q==='R'?this.G.hands?.sw.win||0:0;Y.set(-.25,-1+.7*up,-m*((s.elb??.55)+.9*up));Y.addScaledVector(X,-Y.dot(X)).normalize();E.copy(W).addScaledVector(X,ca*l1).addScaledVector(Y,Math.sqrt(1-ca*ca)*l1);
      // the hand turns round the bar until it runs on from the forearm
      if(i<2){X.copy(E).sub(W).normalize();Z.set(0,0,-1).transformDirection(H);Y.set(0,1,0).transformDirection(H);phi=clamp(phi+.8*Math.atan2(X.dot(Y),X.dot(Z)),-.75,.75)*(1-.6*free)}}
    Y.set(0,1,0).transformDirection(H);this.bone(B.bF.value,W,E,0);const far=E.distanceTo(S)/l2;this.bone(B.bU.value,E,S,.265*far);if(far>1){Z.set(far,1,1);B.bU.value.scale(Z)}}
  // frame with x from a to b and y as before; off = where the bone starts in the model
  bone(O,a,b,off){const{v3:X,v4:Y,v5:Z}=this;X.copy(b).sub(a).normalize();Y.addScaledVector(X,-Y.dot(X)).normalize();Z.crossVectors(X,Y);O.makeBasis(X,Y,Z);O.setPosition(a.x-X.x*off,a.y-X.y*off,a.z-X.z*off)}
  // ---- the phone and the fare meter, drawn like any other picture
  screen(){const G=this.G,g=this.g,p=G.player,M=G.ui?.map,W=256,H=512,x=p.vis.x,z=p.vis.z,s=1.7,rot=p.visH+Math.PI;g.save();g.beginPath();g.rect(0,0,W,H);g.clip();g.fillStyle='#dfe8d4';g.fillRect(0,0,W,H);
    if(M?.base){g.translate(W/2,H*.64);g.rotate(rot);g.scale(s,s);g.translate(-x,-z);const D=210,b=M.bs;M.around(x,z);g.drawImage(M.base,(x-D-M.bx)*b,(z-D-M.bz)*b,2*D*b,2*D*b,x-D,z-D,2*D,2*D);M.line(g,M.way(),s*.8);for(const m of M.markers()){g.fillStyle=m.color||'#d11f2d';g.beginPath();g.arc(m.x,m.z,6,0,7);g.fill()}g.setTransform(1,0,0,1,0,0);M.arrow(g,W/2,H*.64,0,1.25)}
    g.setTransform(1,0,0,1,0,0);g.fillStyle='#101b2c';g.fillRect(0,0,W,30);g.fillStyle='#fff';g.font='600 17px system-ui';g.textBaseline='middle';g.textAlign='left';const h=G.light.time;g.fillText(((Math.floor(h)+11)%12+1)+':'+String(Math.floor(h%1*60)).padStart(2,'0'),12,16);g.textAlign='right';g.fillText('4G  78%',W-10,16);
    const t=M?.target?.();g.fillStyle=t?'#1747c9':'#17813f';g.fillRect(8,38,W-16,64);g.fillStyle='#fff';g.textAlign='left';if(t){const r=M.pin&&M.left!=null?M.left:Math.hypot(t.x-x,t.z-z);g.font='700 30px system-ui';g.fillText(r>950?(r/1000).toFixed(1)+' km':Math.round(r/10)*10+' m',18,59);g.font='500 16px system-ui';g.fillText((t.name||'Destination').slice(0,24),18,86)}else{g.font='700 26px "Nirmala UI",system-ui';g.fillText('बुटवल',18,60);g.font='500 15px system-ui';g.fillText('Pick a place on the map',18,87)}
    g.fillStyle='#fff';g.fillRect(0,H-44,W,44);g.fillStyle='#1a1536';g.font='700 21px system-ui';g.fillText(Math.round(Math.abs(p.v)*3.6)+' km/h',14,H-21);g.restore();
    // red numbers of the fare meter
    const f=G.jobs?.fare??Math.round(30+Math.max(0,p.dist-(this.d0??=p.dist))*.035);g.fillStyle='#180305';g.fillRect(260,0,252,96);g.fillStyle='#ff2a1c';g.font='700 62px Consolas,Menlo,monospace';g.textAlign='right';g.textBaseline='middle';g.fillText(f+'.0',496,48);g.font='600 16px system-ui';g.textAlign='left';g.fillText('Rs',270,26);this.scr.needsUpdate=true}
  // the road behind, a few times a second, before the main picture
  mirrors(R){if(!this.on||!this.live||!this.cur?.mirrors.length)return;const now=performance.now(),gap=Math.min(200,now-(this.mt||now));this.mt=now;this.ms=(this.ms||16)*.95+gap*.05;if(now<(this.next||0))return;
    // not while the player looks away from all of them
    const G=this.G,E=G.cam;let see=false;for(const o of this.cur.mirrors){const v=this.v1.setFromMatrixPosition(o.matrixWorld).applyMatrix4(E.matrixWorldInverse);if(v.z<0){v.applyMatrix4(E.projectionMatrix);if(Math.abs(v.x)<1.3&&Math.abs(v.y)<1.3){see=true;break}}}if(!see)return;
    this.next=now+(this.ms>24?160:62);const p=G.player,m=this.mc,s=this.set,S=p.susp;const[ax,ay,K]=this.off;m.position.set(0,(s.mir?.[1]||1.3)*K+ay,(s.mir?.[0]??-.5)*K+ax);S.localToWorld(m.position);this.v1.set(0,-.03,-1).transformDirection(S.matrixWorld).add(m.position);m.up.set(0,1,0).transformDirection(S.matrixWorld);m.lookAt(this.v1);m.updateMatrixWorld();
    const w=R.shadowMap,vis=p.root.visible,a=w.autoUpdate,b=w.needsUpdate,t=R.getRenderTarget();/* blades of grass and small bushes are too small to see there */const kids=G.scene.children;if(this.kn!==kids.length){this.kn=kids.length;this.tiny=kids.filter(o=>/^(grass|tree (shrub|hedge|kans|boug|weed|creeper))/.test(o.name))}const tv=this.tiny.map(o=>{const v=o.visible;o.visible=false;return v});p.root.visible=false;w.autoUpdate=w.needsUpdate=false;/* the same shaders as the main picture, whether that goes through the picture effects or straight to the canvas: otherwise every material changes its shader twice for each mirror picture */const cv=!G.ready?.target?.();if(cv!==this.cv0){this.cv0=cv;this.rt.isXRRenderTarget=cv;this.rt.texture.colorSpace=cv?THREE.SRGBColorSpace:THREE.NoColorSpace;this.rt.dispose();this.u.mirOn.value=cv?2:1}
    const sc=G.scene,mw=sc.matrixWorldAutoUpdate;R.setRenderTarget(this.rt);sc.matrixWorldAutoUpdate=false;/* where things are is worked out again in the main picture */R.render(sc,m);sc.matrixWorldAutoUpdate=mw;this.tiny.forEach((o,i)=>o.visible=tv[i]);R.setRenderTarget(t);w.autoUpdate=a;w.needsUpdate=b;p.root.visible=vis}
}
Object.assign(Cockpit.prototype,{v1:V(),v2:V(),v3:V(),v4:V(),v5:V(),v6:V(),v7:V(),v8:V(),q2:new THREE.Quaternion,m1:M4(),m2:M4(),q1:new THREE.Quaternion,Y:V(0,1,0)});
