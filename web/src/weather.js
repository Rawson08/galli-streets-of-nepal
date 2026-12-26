// All lengths in metres. Rain is a moving volume. Only the beads on the lens follow the screen.
import {pit} from './pit.js';
import {mall} from './mall_plan.js';
import {isBoard,tint} from './boards.js';
import * as T from 'three';
import {Showers,N as GRID} from './showers.js';
import {Curtain} from './curtain.js';
import {Mist} from './mist.js';
import {Covers} from './covers.js';
import {Roofs,ROOF} from './roofs.js';

const smooth=x=>x*x*(3-2*x);
const random=(a,b)=>a+Math.random()*(b-a);
const uniformsGLSL=`
uniform sampler2D squall, glints;
uniform vec4 wx; // water, rain, cloud cover, seconds
uniform vec3 overcast;
uniform vec2 gust;
uniform float bolt,roofB;
`;
// How wet the ground is there (a window of 16 x 16 squares of the wet map), and how much a cloud shades it. Per corner, so it needs no picture
const local=`
uniform vec4 wetG[64],wetO,cells[4];varying vec2 vWx;
float wetC(ivec2 c){c=min(c,ivec2(15));int i=c.y*16+c.x;return wetG[i>>2][i&3];}
vec2 wetAt(vec2 p){
  vec2 g=clamp((p-wetO.xy)*wetO.z,0.,15.),f=floor(g);ivec2 c=ivec2(f);f=g-f;
  float w=mix(mix(wetC(c),wetC(c+ivec2(1,0)),f.x),mix(wetC(c+ivec2(0,1)),wetC(c+ivec2(1,1)),f.x),f.y),s=0.;
  for(int i=0;i<4;i++){if(cells[i].w<=0.)continue;float d=length((p-cells[i].xy)/cells[i].z);s=max(s,cells[i].w*(1.-smoothstep(.6,1.9,d)));}
  return vec2(w,s);
}`;

// Look through two layers of wind-driven cloud. The low edge uses the exact town haze.
const clouds=`
if(wx.z>0.){
  vec2 p=n.xz/(max(n.y,0.)+.085);
  vec2 q=p*.009-wx.w*vec2(.00076,.00028);
  float mass=texture(squall,q).r*.49+texture(squall,q*2.8).g*.27;
  q+=mass*.006;
  mass+=texture(squall,q*6.).b*.15+texture(squall,q*15.+.0005*wx.w).r*.09;
  float rim=smoothstep(.31,.83,mass);
  vec3 grey=overcast*mix(vec3(.135,.165,.19),vec3(1.07,1.05,1.01),rim);
  grey+=bolt*vec3(.65,.79,1.)*(.18+rim*rim*2.);
  c=mix(c,mix(hz,grey,smoothstep(.035,.32,n.y)),smoothstep(.0,.88,wx.z));
}`;

// Inserted in the asphalt branch, before the world's normal, roughness and lighting code.
// td = signed distance from the shoulder. Water gathers in ruts and at low edges.
const road=`
if(vWx.x>0.){
  vec2 pt=vP.xz;
  vec4 r=texture(squall,pt*vec2(.003,.004));
  float basin=.57*r.r+.29*texture(squall,pt*.013).g+.14*texture(squall,pt*.041).r;
  basin+=.16*wet+.10*(nm.z-.7)-.17*fine+.11*smoothstep(-3.5,0.,td);
  float wt=smoothstep(.12,.70,vWx.x+(vn(pt*.045)*.6+vn(pt*.16)*.4-.5)*.8*(1.-abs(2.*vWx.x-1.)))*max(vWx.x,.72);
  // under a roof the road stays dry; rain comes in slantwise, a metre or two on the windy side. Heights of the roofs: alpha of the lamp picture
  float under=0.;
  for(int i=0;i<4;i++){vec2 q=.5+(pt+(texture(squall,pt*.11+float(i)*.3).gb-.5)*.9-vec2(.85,.5)*.7*float(i)-cameraPosition.xz)/64.;if(max(abs(q.x-.5),abs(q.y-.5))<.48)under+=step(vP.y+1.7,textureLod(glints,q,0.).a*64.+roofB);}
  float open=1.-under/4.;wt*=open;
  float pool=smoothstep(.70,1.02,basin+wt*.29)*(1.-smoothstep(.10,.28,length(wn.xz)));
  float film=wt*(.62+.14*r.b+.24*pool);
  base*=1.-film*.80;
  wet=mix(wet,1.,film);
  nm.z=mix(nm.z,.38,film);

  vec3 eye=cameraPosition-vP;
  float grazing=1.-clamp(eye.y/max(vd,.01),0.,1.);
  float shine=.055+.52*pow(grazing,5.)+pool*.30*grazing*grazing;   // from above a puddle is darker than the road; only at a flat angle it is a mirror
  vec2 grain=texture(squall,pt*.148).gb-.5;
  vec2 bend=(nm.xy-.5)*(1.37-.98*pool)+(r.gb-.5)*.13+grain*(.26-.16*pool);
  float wave=0.;
  if(vd<16.){
    vec2 cell=mat2(1.28,-1.11,1.11,1.28)*pt;
    vec4 seed=textureLod(squall,(floor(cell)+.5)/128.,0.);
    vec2 off=fract(cell)-.5-(seed.xy-.5)*.61;
    float age=fract(wx.w*(1.3+.7*seed.b)+seed.w);
    float d=length(off)-(.17+.16*seed.z)*age;
    float edge=1.-smoothstep(.42,.5,max(abs(fract(cell).x-.5),abs(fract(cell).y-.5)));
    wave=(1.-smoothstep(.0,.031,abs(d)))*edge*(1.-age)*smoothstep(.08,.75,seed.y)*wx.y*open*(1.-smoothstep(7.,16.,vd));
    bend+=off*wave*.76;
  }
  vec2 uv=.5+(pt-cameraPosition.xz+bend*(1.+.04*vd))/64.;
  vec3 streak=texture(glints,uv).rgb*(1.-smoothstep(.41,.5,max(abs(uv.x-.5),abs(uv.y-.5))));
  streak/=1.+1.3*dot(streak,vec3(.3333));   // phones: near lamps stay coloured instead of burning out
  // Project the cloud field back along the reflected eye ray.
  vec2 cloudUV=-eye.xz*.009/max(.1,eye.y+.085*vd)-wx.w*vec2(.00076,.00028);
  float cloud=texture(squall,cloudUV+bend*.004).r;
  vec3 sky=overcast*(.44+.34*r.b+.51*cloud)+vec3(.64,.8,1.)*bolt;
  sky=mix(sky,fogColor,.55*smoothstep(.70,.985,grazing));   // far down the street the wet tarmac shows the bright sky over the horizon
  sky*=.70;
  // mirror
  sky*=.40;   // phones have no mirror picture: a pale sky in the puddles looks like snow
  fx+=film*(sky*shine*(.5+.5*ao)+streak*(.36+.74*pool)*(.8+.76*grain.x)+wave*(.012+.096*pool)*vec3(.6,.8,1.));
}`;

// Shared quad layout for the three visible batches and the projected lights.
function batch(count,attributes,uniforms,vertexShader,fragmentShader,opts={}){
  const g=new T.InstancedBufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));
  g.setIndex([0,1,2,0,2,3]);
  for(const [key,size] of Object.entries(attributes))
    g.setAttribute(key,new T.InstancedBufferAttribute(new Float32Array(count*size),size));
  g.instanceCount=count;
  const mesh=new T.Mesh(g,new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,
    transparent:true,depthWrite:false,...opts}));
  mesh.frustumCulled=false;
  return mesh;
}

function particles(count,u,vert,frag,opts){
  const mesh=batch(count,{seed:4},u,
    uniformsGLSL+ROOF+`attribute vec4 seed;varying vec2 v;varying float alpha;uniform float shelter,aspect,cabin;uniform vec3 motion;
    void main(){v=position.xy;`+vert+'}',
    `varying vec2 v;varying float alpha;uniform float bolt,dark;
    void main(){`+frag+`
    gl_FragColor=vec4(vec3(.53,.68,.83)*(.88-.56*dark+bolt),opacity*alpha);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }`,opts);
  const data=mesh.geometry.attributes.seed.array;
  for(let i=0;i<data.length;i++)data[i]=Math.random();
  return mesh;
}

function rainVolume(n,u){
  return particles(n,u,`
    float size=mix(13.,32.,step(.23,seed.w));
    vec3 box=vec3(size,size*.65,size);
    float speed=10.+seed.w*5.;
    vec3 offset=vec3(gust.x,-speed*wx.w,gust.y);
    vec3 local=mod(seed.xyz*box+offset-cameraPosition,box)-box*.5;
    vec3 p=mat3(viewMatrix)*local;
    vec3 velocity=mat3(viewMatrix)*(vec3(2.+wx.y*3.,-speed,1.65)-motion);
    vec2 perp=normalize(vec2(-velocity.y,velocity.x)+.00001);
    p-=velocity*v.y*(.0038+.008*seed.y);
    p.xy+=perp*v.x*(.003+.006*seed.x+.00048*abs(p.z));
    float dist=length(local);
    alpha=wx.y*(.18+.36*seed.z)*smoothstep(.9+cabin,2.45+cabin,dist)*(1.-smoothstep(.24,.5,dist/size));
    vec3 at=cameraPosition+local;if(at.y<roofY(at.xz)-.1)alpha=0.;
    gl_Position=projectionMatrix*vec4(p,1.);
  `,`float opacity=(1.-abs(v.x))*(1.-v.y*v.y);
    #ifndef TONE_MAPPING
      opacity*=.56;
    #endif
  `);
}

function lens(u){
  return particles(19,u,`
    float age=fract(wx.w*(.17+.15*seed.w)+seed.z);
    float glide=smoothstep(.34,.98,age);
    vec2 p=seed.xy*2.-1.;
    p.y+=.19-glide*(.24+.45*seed.x);
    p.x+=.004*sin(55.*p.y);
    alpha=wx.y*smoothstep(.4,1.,shelter)*smoothstep(.0,.13,age)*(1.-smoothstep(.63,1.,age))*.23;
    alpha*=smoothstep(.21,.77,length(p));
    p+=v*vec2(1./aspect,1.+glide*.65)*(.008+.019*seed.w);
    gl_Position=vec4(p,0.,1.);
  `,`
    float opacity=(1.-smoothstep(.70,1.,length(v)))*(.12+.65*smoothstep(.3,.75,-v.y))
      +.8*(1.-smoothstep(.05,.26,length(v-vec2(.21,.44))));
  `,{depthTest:false});
}

function spray(n,u){
  const m=particles(n,u,`
    float age=clamp((wx.w-hit.w)*5.7,0.,1.);
    float radius=(.045+.085*seed.x)*(.22+age);
    vec4 p=viewMatrix*vec4(hit.xyz,1.);
    float height=.012+(.048+.048*seed.y)*4.*age*(1.-age);
    p.xy+=vec2(radius*(v.x+.35*age),height*(v.y+1.)*.50);
    v.x*=sign(seed.z-.5);
    v.y+=(.12+.31*seed.w)*v.x;
    v.x+=.34*v.y*(seed.y-.5);
    alpha=wx.y*step(roofY(hit.xz),hit.y+1.3)*(1.-age)*(.27+.36*seed.z);
    gl_Position=projectionMatrix*p;
  `,`
    float opacity=1.-smoothstep(.04,.19,length(v-vec2(.18,.66)));
    opacity+=.77*(1.-smoothstep(.03,.22,length(v-vec2(-.61,.04))));
    opacity+=.50*(1.-smoothstep(.04,.28,length((v-vec2(.64,-.36))*vec2(1.,.7))));
  `);
  m.material.vertexShader='attribute vec4 hit;'+m.material.vertexShader;
  m.geometry.setAttribute('hit',new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage));
  return m;
}

// Draw into a small 64 m square light map. The road shader clips the result to tarmac,
// distorts it with the road normal, and breaks it up with the ripple field.
function reflections(n,u){
  const mesh=batch(n,{source:4,tint:3},u,`
    attribute vec4 source;attribute vec3 tint;
    uniform sampler2D signs;uniform float altitude,night;
    varying vec2 v,w;varying vec3 light;varying float lid;
    void main(){
      // the first card covers the whole picture and brings the heights of the roofs into its alpha: the road has no place for one more picture
      lid=step(90.,source.w);w=cameraPosition.xz+position.xy*32.;
      if(lid>.5){v=vec2(0.);light=vec3(0.);gl_Position=vec4(position.xy,0.,1.);return;}
      vec2 delta=source.xz-cameraPosition.xz;
      float d=max(length(delta),.001);
      vec2 dir=delta/d;
      v=position.xy;
      bool board=source.w<0.;
      float h=abs(source.w);
      float t=altitude/(altitude+h);
      float span=min(d*.5,(1.1+.55*d)*(.73+.27*t));
      float width=board?.72:mix(.48,1.04,step(2.,h));
      vec2 p=dir*(t*d+span*v.y)+vec2(dir.y,-dir.x)*width*v.x;
      light=tint*night;
      if(board){float q=-1.-tint.x;light=(tint.x<0.?pow(vec3(floor(q/65536.),mod(floor(q/256.),256.),mod(q,256.))/255.,vec3(2.2)):textureLod(signs,tint.xy,3.).rgb)*(.07+night*.21)*tint.z;}
      light*=1.-smoothstep(40.,120.,d);
      gl_Position=vec4(p/32.,0.,1.);
    }`,`
    varying vec2 v,w;varying vec3 light;varying float lid;uniform float roofB;${ROOF}
    void main(){
      if(lid>.5){gl_FragColor=vec4(0.,0.,0.,clamp((roofY(w)-roofB)/64.,0.,1.));return;}
      float x=1.-abs(v.x);
      gl_FragColor=vec4(light*(.42*x*x+2.3*pow(x,5.))*(1.-v.y*v.y),0.);
    }`,{toneMapped:false,depthTest:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneFactor});
  for(const k of ['source','tint'])mesh.geometry.attributes[k].setUsage(T.DynamicDrawUsage);
  return mesh;
}

export class Weather {
  constructor(G,lamps){
    this.G=G;this.lamps=lamps;this.overhead=[];
    this.mode='clear';this.rain=this.wet=this.storm=this.cover=0;
    this.age=8;this.next=Infinity;
    // auto: the weather changes by itself, from place to place. Else somebody chose it, and it is the same everywhere
    this.auto=true;this.part=1;this.hand={rain:0,wet:0,storm:0};this.here={rain:0,wet:0,storm:0,cover:0,gale:0};this.cells=new Showers(G.world.bounds);
    this.murk=this.gale=this.fresh=this.near=0;this.at=[0,0];this.calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
    this.clock=0;this.power=0;this.strike=Infinity;this.stroke=this.flash=0;this.flashAge=10;this.delay=Infinity;
    this.previous=new T.Vector3();this.velocity=new T.Vector3();
    this.shelter=1;this.probe=0;this.open=1;this.hits=this.cursor=0;
    const w=G.world,L=G.light;
    w.weather=this;
    this.road=G.q.low?road:road.replace('// mirror',mirrorSample).replace(/  sky\*=\.40;.*\n/,'').replace(/  streak\/=.*\n/,'');
    this.uniformsGLSL=uniformsGLSL+(G.q.low?'':'uniform sampler2D streetView;uniform mat4 streetProjection;');
    const u=this.u={
      wx:{value:new T.Vector4(0,0,0,0)},overcast:{value:new T.Color()},
      gust:{value:new T.Vector2()},bolt:{value:0},squall:{value:null},glints:{value:null},roofB:{value:0},cabin:{value:0},
      signs:w.signMap,night:w.U.night,altitude:{value:1},dark:{value:0},
      shelter:{value:1},aspect:{value:1},motion:{value:new T.Vector3()}
    };
    u.wetG={value:new Float32Array(256)};u.wetO={value:new T.Vector4(0,0,1/this.cells.sx,0)};u.cells={value:[0,1,2,3].map(()=>new T.Vector4(0,0,1,0))};
    this.vert=local;
    if(!G.q.low)this.mirror=new StreetView(G,u);
    Object.assign(w.U,u);
    const sky=L.sky.material;
    Object.assign(sky.uniforms,u);
    sky.fragmentShader=uniformsGLSL+sky.fragmentShader.replace('gl_FragColor=vec4(c,1.);',clouds+'gl_FragColor=vec4(c,1.);');
    this.daylight();
    {const P=new URLSearchParams(location.search),m=P.get('weather')||(P.has('storm')?'storm':P.has('rain')?'rain':'');if(m)this.choose(m);else if(this.G.settings)this.choose(this.G.settings.weather);
      this.asked=!!m;G.on('settings',(k,v)=>{if(!k&&!this.asked)this.choose(v?.weather);else if(k==='weather'){this.asked=false;this.choose(v)}})}
  }

  // Capture each freshly computed time of day before weather touches it. Never feed
  // last frame's attenuated values back into this frame or trigger a town shadow bake.
  daylight(){
    const {light:l,scene}=this.G;
    this.base={sun:l.sun.intensity,hemi:l.hemi.intensity,sky:l.hemi.color.clone(),
      ground:l.hemi.groundColor.clone(),sc:l.u.sc.value.clone(),glow:l.glow.clone(),
      haze:l.haze.clone(),far:scene.fog.far,env:scene.environmentIntensity};
    const d=this.u.dark.value=Math.sqrt(l.u.nt.value);
    this.u.overcast.value.setRGB(.225,.305,.39).multiplyScalar(.125+.875*(1-d)**2);
  }

  light(){
    const {light:l,scene}=this.G,b=this.base,u=this.u,c=this.cover,m=this.murk,f=u.bolt.value;
    const tint=u.overcast.value;
    l.sun.intensity=b.sun*(1-smooth(Math.min(1,c*1.21)));
    l.sun.shadow.intensity=l.town.shadow.intensity=1-.90*c;
    l.u.sc.value.copy(b.sc).multiplyScalar(1-smooth(Math.min(1,c*1.55)));
    l.glow.copy(b.glow).multiplyScalar(1-c);
    l.haze.copy(b.haze).lerp(tint,m);l.haze.r+=f*.07;l.haze.g+=f*.085;l.haze.b+=f*.12;
    l.tint();
    scene.fog.far=b.far*(1+.35*this.fresh)+(255-b.far)*m;
    scene.environmentIntensity=(l.env1??b.env)*(1-.56*c);
    l.hemi.intensity=(l.hi1??b.hemi)*(1+c*(.35+.63*u.dark.value))+f*1.9;
    l.hemi.color.copy(b.sky).lerp(tint,c*(.69-.39*u.dark.value));
    if(f>.01){const k=Math.min(1,f*2);l.hemi.color.r+=(.66-l.hemi.color.r)*k;l.hemi.color.g+=(.78-l.hemi.color.g)*k;l.hemi.color.b+=(1-l.hemi.color.b)*k}   // lightning is cold light
    l.hemi.groundColor.copy(b.ground).lerp(tint,c*.38);
  }

  // the shade of a cloud on what stands far away. at = where, in the vertex shader
  shade(s,at){s.uniforms.cells=this.u.cells;s.uniforms.wx=this.u.wx;
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec4 cells[4],wx;varying float vCs;').replace('#include <project_vertex>',`#include <project_vertex>
{float m=0.;for(int i=0;i<4;i++)if(cells[i].w>0.)m=max(m,cells[i].w*(1.-smoothstep(.6,1.9,length((${at}-cells[i].xy)/cells[i].z))));vCs=.62*max(0.,m-wx.z);}`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vCs;').replace('#include <opaque_fragment>','outgoingLight*=1.-vCs;\n#include <opaque_fragment>')}

  wind(m){
    if(m.userData.sway)return;
    m.userData.sway=true;
    const before=m.onBeforeCompile,key=m.customProgramCacheKey();
    m.customProgramCacheKey=()=>key+'-sway';
    m.onBeforeCompile=(s,r)=>{
      before.call(m,s,r);s.uniforms.wx=this.u.wx;
      s.vertexShader='uniform vec4 wx;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
        float a=wx.w*2.7+instanceMatrix[3].x*.21+position.y*.34;
        transformed.xz+=vec2(1.,.33)*wx.y*max(0.,position.y)*(.021+.019*sin(a)+.007*sin(2.1*a));`);
    };
  }

  // One sample per sign triangle, stored with its tile and released on eviction.
  signs(tile,m){
    const p=m.pos,uv=m.uv,ix=m.ix,co=m.col,buf=tile.reflectors=new Float32Array(ix.length/3*6);
    for(let i=0,j=0;i<ix.length;i+=3){
      const a=ix[i],b=ix[i+1],c=ix[i+2];
      buf[j++]=tile.g.position.x+(p[3*a]+p[3*b]+p[3*c])/600;
      buf[j++]=tile.g.position.z+(p[3*a+2]+p[3*b+2]+p[3*c+2])/600;
      // a board of boards.js has no picture to look up: its middle colour goes along as one number below zero
      buf[j++]=isBoard(co[4*a+3])?-1-tint(co[4*a+1],co[4*a+2]):(uv[2*a]+uv[2*b]+uv[2*c])/196605;
      buf[j++]=(uv[2*a+1]+uv[2*b+1]+uv[2*c+1])/196605;
      buf[j++]=m.nor[4*a]/127;buf[j++]=m.nor[4*a+2]/127;
    }
  }

  async load(){
    const {q,scene,world,R}=this.G,u=this.u;
    const data=new Uint8Array(128*128*4);
    for(let i=0;i<data.length;i++)data[i]=Math.random()*256;
    const t=u.squall.value=new T.DataTexture(data,128,128);
    t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;
    const side=q.low?256:768;
    this.rt=new T.WebGLRenderTarget(side,side,{depthBuffer:false});
    u.glints.value=this.rt.texture;
    this.roofs=new Roofs(this.G,u);
    const map=this.map=reflections(q.low?200:512,u);
    const group=this.group=new T.Group();
    this.streaks=rainVolume(q.low?8450:14200,u);
    this.spray=spray(q.low?96:240,u);
    this.lens=lens(u);
    this.streaks.renderOrder=8;this.spray.renderOrder=8;this.lens.renderOrder=9;
    group.add(this.streaks,this.spray,this.lens);
    group.visible=false;
    this.far=new Curtain(q.low,u,this.G.light);
    this.mist=new Mist(this.G,u);this.covers=new Covers(this.G);const more=[this.far.mesh,this.mist.mesh,this.covers.mesh];
    await world.warm(this.mirror?[group,map,...more,this.mirror.scene]:[group,map,...more]);
    R.initTexture(t);this.roofs.warm();
    this.project(); // warm the offscreen target and its linear output variant too
    scene.add(group,...more);
    this.ready=true;
  }

  project(){
    this.u.roofB.value=Math.floor(this.G.cam.position.y)-30;
    const {cam,R,world:w}=this.G,p=cam.position,l=this.lamps,u=this.u;
    const g=this.map.geometry,a=g.attributes.source,b=g.attributes.tint;
    u.altitude.value=Math.max(.5,p.y-(w.height(p.x,p.z,p.y)??p.y-2));
    a.setXYZW(0,0,0,0,99);let n=1;
    if(l.glow.visible){
      const pos=l.ga.array,col=l.gc.array;
      for(let i=0;i<l.gi;i++){
        const h=i<l.list.length?6.2:.85;
        a.setXYZW(n,pos[4*i],pos[4*i+1],pos[4*i+2],h);
        b.setXYZ(n++,col[3*i],col[3*i+1],col[3*i+2]);
      }
    }
    for(const tile of w.tiles.values()){
      const s=tile.reflectors;
      if(!s||Math.abs(tile.g.position.x-p.x)>108||Math.abs(tile.g.position.z-p.z)>108)continue;
      for(let j=0;j<s.length&&n<a.count;j+=6){
        const dx=p.x-s[j],dz=p.z-s[j+1],d=dx*dx+dz*dz;
        const dot=dx*s[j+4]+dz*s[j+5];
        if(d>1800||dot<=0)continue;
        a.setXYZW(n,s[j],0,s[j+1],-3.3);
        b.setXYZ(n++,s[j+2],s[j+3],Math.min(1,dot/Math.sqrt(d)*1.6));
      }
    }
    g.instanceCount=Math.min(n,a.count);
    a.needsUpdate=b.needsUpdate=true;
    const old=R.getRenderTarget(),alpha=R.getClearAlpha();
    R.setRenderTarget(this.rt);R.setClearAlpha(0);
    try{
      R.render(this.map,cam);
      this.mirror?.render(this.G,u);
    }finally{R.setRenderTarget(old);R.setClearAlpha(alpha)}
  }

  // by hand (menu, jobs, tests): the same everywhere, until somebody lets it go again
  set(mode){
    if(mode!=='rain'&&mode!=='storm'&&mode!=='clear')throw new RangeError('Unknown weather '+mode);
    // clear, asked for by a job, ends by itself after a while; the choice in Settings stays
    this.next=mode==='clear'&&this.G.settings?.weather===true?random(150,360):Infinity;
    if(!this.auto&&mode===this.mode)return;
    const was=this.mode;
    this.auto=false;this.mode=mode;this.age=0;this.fromPart=this.part;
    const h=this.hand;this.fromRain=h.rain;this.fromWet=h.wet;this.fromStorm=h.storm;
    this.strike=mode==='storm'?random(8.6,12):Infinity;
    if(was!==mode)this.G.emit('weather',mode);
  }
  // back to weather that changes by itself
  free(){
    if(this.auto)return;
    this.auto=true;this.next=Infinity;this.age=0;this.fromPart=this.part;this.strike=Infinity;
    const h=this.hand;this.fromRain=h.rain;this.fromWet=h.wet;this.fromStorm=h.storm;
  }
  // the setting: true or 'auto', false or 'clear', 'rain', 'storm'
  choose(v){if(v===false)v='clear';if(v==='clear'||v==='rain'||v==='storm'){this.set(v);this.next=Infinity}else this.free()}
  // A roof that is neither part of a town tile nor a landmark (a petrol station, say) must be named here, or it rains through it:
  //   G.weather.roof(mesh)     once, when the mesh stands in the scene;     G.weather.unroof(mesh)     before its geometry is disposed
  // mesh: a plain Mesh (no InstancedMesh) with its matrixWorld up to date. Its top side is what counts; a big one costs one draw each time the picture is taken.
  roof(m){if(!this.overhead.includes(m))this.overhead.push(m)}
  unroof(m){const i=this.overhead.indexOf(m);if(i>=0)this.overhead.splice(i,1)}
  // how hard it rains at a place, 0..1
  rainAt(x,z){const r=this.hand.rain;return this.part>0?Math.max(r,this.part*this.cells.rain(x,z)):r}

  tick(dt){
    const G=this.G,h=this.hand,e=this.here,p=G.camera?.focus||G.player?.pos,S=this.cells;
    if(this.auto&&G.settings?.weather===false)this.choose(false);
    if(G.started&&!this.auto&&(this.next-=dt)<=0)this.free();
    this.clock+=dt;
    const fading=this.age<8;
    if(fading){
      this.age=this.age+dt>8-1e-9?8:this.age+dt;
      const t=smooth(this.age/8),storm=!this.auto&&this.mode==='storm',rain=!this.auto&&this.mode==='rain';
      h.storm=this.fromStorm*(1-t)+(storm?t:0);
      h.rain=this.fromRain*(1-t)+(storm?1:rain?.56:0)*t;
      h.wet=this.fromWet*(1-t)+(storm?1:rain?.81:0)*t;
      this.part=this.fromPart*(1-t)+(this.auto?t:0);
    }
    // the cells go on while the title is showing or somebody holds the weather, but nobody is rained on then
    let busy=fading||this.busy;
    if(this.part>0&&p&&G.started){
      S.step(dt,p.x,p.z,G.light.time);
      if(S.cells.length||S.damp||busy){
        // after a jump to another place the sky changes in a second or two, not at once
        const k=1-Math.exp(-dt*1.6),x=p.x,z=p.z,P=this.part;
        for(const[n,v]of[['rain',S.rain(x,z)],['cover',S.cover(x,z)],['storm',S.storm(x,z)],['gale',S.gale(x,z)],['wet',S.wet(x,z)]]){e[n]+=(v*P-e[n])*k;if(v===0&&e[n]<.002)e[n]=0}
        busy=true;
      }
    }else if(!this.part&&this.busy)for(const n in e)e[n]=0;
    if(busy){
      this.storm=Math.max(h.storm,e.storm);this.rain=Math.max(h.rain,e.rain);this.wet=Math.max(h.wet,e.wet);
      this.cover=Math.max(h.wet,e.cover);this.murk=Math.max(h.wet,Math.min(1,e.rain*.95));this.gale=e.gale;
      if(this.auto){const m=this.rain>(this.mode==='clear'?.12:.05)?this.storm>(this.mode==='storm'?.3:.45)?'storm':'rain':'clear';
        if(m!==this.mode&&!fading){if(this.mode==='storm')this.wasStorm=true;this.mode=m;G.emit('weather',m);if(m==='clear'&&this.wasStorm){this.wasStorm=false;this.fresh=1}}}
      this.busy=!!(S.cells.length&&this.part||S.damp&&this.part||this.rain||this.wet||this.cover||this.gale||fading);
    }
    if(this.fresh)this.fresh=Math.max(0,this.fresh-dt/240);
    this.sparks(dt,p);
    if((this.delay-=dt)<=0){
      this.delay=Infinity;
      G.emit('thunder',this.distance);
    }
    this.flashAge+=dt;
    if(this.cut&&(this.cut.t-=dt)<0){this.cut=null;this.lamps.last[0]=1e9}
    if(this.gale>.25&&this.rain<.35)this.blow(dt,p);
  }

  // lightning at a real place; never close to somebody, never two within some seconds
  sparks(dt,p){
    let c=null;if(this.part>.5&&!this.hand.storm){for(const q of this.cells.cells)if(q.storm&&q.e>.35&&(!c||q.e>c.e))c=q;if(!c)this.strike=Infinity;else if(this.strike===Infinity)this.strike=random(2,7)}
    if((this.strike-=dt)>0)return;
    this.flashAge=0;let x=0,z=0;const y=p||this.G.cam.position;
    if(c){this.strike=random(7,20);for(let i=0;i<9;i++){const a=random(0,6.283),d=Math.sqrt(Math.random())*c.r*.85;x=c.x+Math.cos(a)*d;z=c.z+Math.sin(a)*d;if((x-y.x)**2+(z-y.z)**2>32400)break}
      const dx=x-y.x,dz=z-y.z,d=Math.hypot(dx,dz)||1;if(d<180){x=y.x+dx/d*180;z=y.z+dz/d*180}this.distance=Math.max(180,d);
      this.power=1.1/(1+(this.distance/900)**2)}
    else{this.strike=random(12,29);this.distance=random(310,1560);const a=random(0,6.283);x=y.x+Math.cos(a)*this.distance;z=y.z+Math.sin(a)*this.distance;this.power=1.15-this.distance*.00045}
    this.at[0]=x;this.at[1]=z;this.delay=this.distance/343;this.boltSeed=Math.random()*100;
    // sometimes the current fails in the part of town it hit: the street lamps there go out for a while
    if(c&&!this.cut&&this.distance<800&&this.G.light.night>.3&&Math.random()<.3){this.cut={x,z,r:random(180,300),t:random(25,70)};this.lamps.last[0]=1e9}
    this.G.emit('lightning',this.distance);
  }

  // the wind before a storm takes dust and leaves along
  blow(dt,p){
    if((this.blowT=(this.blowT||0)-dt)>0||!p)return;this.blowT=(this.G.q.low?.16:.08)/this.gale;
    const a=random(0,6.283),r=random(3,20),x=p.x+Math.cos(a)*r,z=p.z+Math.sin(a)*r,y=this.G.world.height(x,z);
    if(y!==null&&y!==undefined&&Math.abs(y-p.y)<4)this.G.life?.puff?.(x,y+random(.1,1.6),z,Math.random()<.45?'leaf':'dust',1);
  }

  // the window of the wet map round the player, for the ground shader
  ground(){
    const S=this.cells,g=this.u.wetG.value,P=this.part,f=this.G.camera.focus,b=S.b,M=S.map;
    const i0=Math.max(0,Math.min(GRID-16,Math.round((f.x-b.x0)/S.sx)-8)),j0=Math.max(0,Math.min(GRID-16,Math.round((f.z-b.z0)/S.sz)-8));
    this.u.wetO.value.set(b.x0+(i0+.5)*S.sx,b.z0+(j0+.5)*S.sz,1/S.sx,0);
    // what somebody chose lies over it everywhere
    const all=Math.max(this.hand.wet,this.wet>this.here.wet?this.wet:0);let top=0;
    for(let j=0;j<16;j++)for(let i=0;i<16;i++){const w=Math.max(all,P?P*M[(j0+j)*GRID+i0+i]:0);g[j*16+i]=w;if(w>top)top=w}
    this.near=top;
    const C=this.u.cells.value;for(let i=0;i<4;i++){const c=S.cells[i];if(c&&P)C[i].set(c.x,c.z,c.r,P*c.c*(c.storm?1:.8));else C[i].w=0}
  }

  frame(dt){
    if(this.ready){this.mist.frame(dt,this.G.cam.position);this.covers.frame(dt,this.G.cam.position)}
    if(!this.ready||!this.busy&&!this.wet&&!this.shown&&!this.fresh)return;
    this.shown=this.busy||this.wet>0||this.fresh>0;
    const {cam,world:w,player, camera}=this.G,p=cam.position,u=this.u;
    const age=this.flashAge;
    // two flashes and no more; one soft one for those who asked for less motion
    const pulse=this.flash=age<1.6?this.calm?.5*Math.exp(-age*4):Math.exp(-age*15)+(age>.2?.74*Math.exp(-8*(age-.2)):0):0;
    // the bolt itself flickers: three strokes down the same way, the town is lit by the first and the last
    this.stroke=age<.7?this.calm?Math.exp(-age*6):Math.exp(-age*26)+(age>.09?.7*Math.exp(-26*(age-.09)):0)+(age>.2?.9*Math.exp(-9*(age-.2)):0):0;
    u.bolt.value=pulse*this.power*(this.hand.storm||(this.part?this.calm?.35:1:0))||0;
    u.wx.value.set(this.wet,this.rain,this.cover,this.clock);
    this.light();
    this.ground();
    this.far.frame(this,cam.position);
    this.group.visible=this.rain>.002&&!mall.in(p.x,p.y,p.z);
    if(!this.rain&&!this.near)return;

    if((this.probe-=dt)<=0){
      this.probe=.16;
      const at=camera.focus;
      const top=(q,k)=>(this.roofs.at(q.x,q.z)??-Infinity)>q.y+k;
      this.open=(top(p,.4)||top(at,1.2)||(w.height(p.x,p.z)??-Infinity)>p.y+.55||(w.height(at.x,at.z)??-Infinity)>at.y+1.6||w.inside(p.x,p.y,p.z) || pit.in(p.x,p.y,p.z) || mall.in(p.x,p.y,p.z)) ? pit.deep(p.x,p.y,p.z)>.5||mall.in(p.x,p.y,p.z) ? .08 : .3 : 1;
      const s=camera.view==='first'&&camera.mode!=='free'&&player.spec;u.cabin.value=s&&!s.two?1:0;if(u.cabin.value)this.open=Math.min(this.open,.3);   // own eyes in a car, bus or rickshaw: its roof is above
    }
    this.shelter+=(this.open-this.shelter)*Math.min(1,dt*9);
    this.velocity.subVectors(p,this.previous);
    if(dt>0&&this.velocity.lengthSq()<2500*dt*dt)this.velocity.multiplyScalar(1/dt).clampLength(0,17);
    else this.velocity.setScalar(0);
    this.roofs.frame(dt,p);
    u.motion.value.lerp(this.velocity,Math.min(1,dt*15));
    this.previous.copy(p);
    u.shelter.value=this.shelter;u.aspect.value=cam.aspect;
    u.gust.value.x+=dt*(2+3*this.rain+.9*Math.sin(this.clock*1.7));
    u.gust.value.y+=dt*1.65;
    this.project();

    // Recycle only expired splashes. Capture the ground height once at impact.
    const attr=this.spray.geometry.attributes.hit,center=camera.mode==='free'?p:player.pos;
    this.hits+=dt*attr.count*3*this.rain;
    while(this.hits>=1){
      this.hits--;
      const x=center.x+random(-7,7),z=center.z+random(-7,7),y=w.height(x,z);
      if(y===null||y>p.y+.4)continue;
      attr.setXYZW(this.cursor,x,y+.018,z,this.clock-Math.random()*dt);
      this.cursor=(this.cursor+1)%attr.count;
      attr.needsUpdate=true;
    }
  }
}

// Desktop only. Draw nearby facades upside down into a shallow, low resolution view.
// Reuse the streamed geometry and atlases, skipping ground, vehicles and shadow passes.
const mirrorSample=`
  vec4 clip=streetProjection*viewMatrix*vec4(vP,1.);
  vec2 coord=.5+.5*clip.xy/clip.w;
  vec2 shift=bend*(.14+2./(vd+3.))*vec2(.24,1.);
  float blur=.005+.024*(1.-pool);
  vec3 reflection=texture(streetView,coord+shift).rgb*.5
    +.25*(texture(streetView,coord+shift+vec2(.0,blur)).rgb+texture(streetView,coord+shift-vec2(.0,blur)).rgb);
  reflection*=.76+.46*cloud;
  sky=mix(sky,reflection,1.-smoothstep(23.,48.,vd));
`;

class StreetView {
  constructor(G,u){
    this.scene=new T.Scene();
    this.rt=new T.WebGLRenderTarget(576,320);
    u.streetView={value:this.rt.texture};u.streetProjection={value:G.cam.projectionMatrix};
    u.surface={value:0};
    this.scene.background=u.overcast.value;
    const material=(type,atlas,cr)=>new T.ShaderMaterial({
      side:T.BackSide,uniforms:{...u,...(type===2&&{bdT:G.world.bd.bdT}),atlas:atlas||{value:null},...(cr&&{cr})},toneMapped:false,
      vertexShader:`
        uniform float surface;
        varying vec2 st; varying vec3 paint; varying float depth;
        ${type===0?'attribute vec4 aCol;attribute float aH;':type===1?`attribute vec4 aCol,aK;uniform vec4 cr[${cr.value.length}];varying float lit;`:'attribute vec4 color;uniform highp sampler2D bdT;'}
        void main(){
          vec4 p=modelMatrix*vec4(position${type===2?'+normal*8.':''},1.);
          p.y=surface*2.-p.y;
          gl_Position=projectionMatrix*viewMatrix*p;
          depth=gl_Position.w;
          st=uv;
          ${type===0?'paint=aCol.rgb;if(aH< -95.)gl_Position=vec4(2.,2.,2.,1.);':type===1?'int k=int(aK.x+.5)&31;st=cr[k].xy+vec2(uv.x,1.-uv.y)*cr[k].zw;paint=aCol.rgb;lit=(k<5||k==10)?step(.42,fract(aK.y/255.*5.3)):0.;':'paint=vec3(-1.);if(color.a>.23&&color.a<.985){int k=int(color.g*255.+.5),l=int(color.b*255.+.5);k=2048+(int(texelFetch(bdT,ivec2(k,6),0).z)*8+((l>>3)&7))*4;paint=texelFetch(bdT,ivec2(k&255,8),0).rgb/255.;}'}
        }`,
      fragmentShader:`
        varying vec2 st; varying vec3 paint; varying float depth;
        uniform sampler2D atlas;${type===1?'varying float lit;':''}uniform vec3 overcast;uniform float night,bolt;
        void main(){
          vec3 c=paint*paint*(overcast*.61+bolt);
          ${type===1?`
            vec4 tex=texture(atlas,st);
            c=mix(vec3(.02),c*tex.rgb,tex.a)+night*lit*(1.-tex.a)*vec3(.50,.30,.13);`:
            type===2?'c=(paint.x<0.?texture(atlas,st).rgb:pow(paint,vec3(2.2)))*(.50+night);':''}
          gl_FragColor=vec4(mix(c,overcast,smoothstep(22.,90.,depth)),1.);
        }`
    });
    const w=G.world;
    this.mats=[material(0),material(1,{value:w.house.fac},w.house.cr),material(2,w.signMap)];
    this.blank=new T.BufferGeometry();
    this.pool=[];
    for(let i=0;i<27;i++){
      const m=new T.Mesh(this.blank,this.mats[i%3]);
      m.matrixAutoUpdate=false;m.frustumCulled=false;
      this.scene.add(m);this.pool.push(m);
    }
  }

  render(G,u){
    const {cam,world:w,R}=G,p=cam.position;
    u.surface.value=p.y-u.altitude.value;
    let n=0;
    for(const tile of w.tiles.values()){
      if(Math.abs(tile.g.position.x-p.x)>139||Math.abs(tile.g.position.z-p.z)>139)continue;
      for(const o of tile.g.children){
        const kind=o===tile.far[0]?0:o.material===w.house.open?1:o.material===w.sign?2:-1;
        if(kind===-1)continue;
        const m=this.pool[n++];
        m.visible=true;m.geometry=o.geometry;m.material=this.mats[kind];
        m.matrix.copy(tile.g.matrix);m.matrixWorldNeedsUpdate=true;
      }
    }
    for(let i=n;i<this.pool.length;i++)this.pool[i].visible=false;
    R.setRenderTarget(this.rt);
    R.render(this.scene,cam);
    for(let i=0;i<n;i++)this.pool[i].geometry=this.blank;
  }
}
