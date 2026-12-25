// All lengths in metres. Rain is a moving volume. Only the beads on the lens follow the screen.
import {pit} from './pit.js';
import {isBoard,tint} from './boards.js';
import * as T from 'three';

const smooth=x=>x*x*(3-2*x);
const random=(a,b)=>a+Math.random()*(b-a);
const uniformsGLSL=`
uniform sampler2D squall, glints;
uniform vec4 wx; // water, rain, cloud cover, seconds
uniform vec3 overcast;
uniform vec2 gust;
uniform float bolt;
`;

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
if(wx.x>0.){
  vec2 pt=vP.xz;
  vec4 r=texture(squall,pt*vec2(.003,.004));
  float basin=.57*r.r+.29*texture(squall,pt*.013).g+.14*texture(squall,pt*.041).r;
  basin+=.16*wet+.10*(nm.z-.7)-.17*fine+.11*smoothstep(-3.5,0.,td);
  float pool=smoothstep(.852,.98,basin+wx.x*.29)*(1.-smoothstep(.10,.28,length(wn.xz)));
  float film=wx.x*(.48+.20*r.b+.32*pool);
  base*=1.-film*.68;
  wet=mix(wet,1.,film);
  nm.z=mix(nm.z,.38,film);

  vec3 eye=cameraPosition-vP;
  float grazing=1.-clamp(eye.y/max(vd,.01),0.,1.);
  float shine=.075+.52*pow(grazing,4.)+pool*.195;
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
    wave=(1.-smoothstep(.0,.031,abs(d)))*edge*(1.-age)*smoothstep(.08,.75,seed.y)*wx.y*(1.-smoothstep(7.,16.,vd));
    bend+=off*wave*.76;
  }
  vec2 uv=.5+(pt-cameraPosition.xz+bend*(1.+.04*vd))/64.;
  vec3 streak=texture(glints,uv).rgb*(1.-smoothstep(.41,.5,max(abs(uv.x-.5),abs(uv.y-.5))));
  // Project the cloud field back along the reflected eye ray.
  vec2 cloudUV=-eye.xz*.009/max(.1,eye.y+.085*vd)-wx.w*vec2(.00076,.00028);
  float cloud=texture(squall,cloudUV+bend*.004).r;
  vec3 sky=overcast*(.44+.34*r.b+.51*cloud)+vec3(.64,.8,1.)*bolt;
  // mirror
  fx+=film*(sky*shine*(.5+.5*ao)+streak*(.22+.56*pool)*(.8+.76*grain.x)+wave*(.012+.096*pool)*vec3(.6,.8,1.));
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
    uniformsGLSL+`attribute vec4 seed;varying vec2 v;varying float alpha;uniform float shelter,aspect;uniform vec3 motion;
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
    alpha=wx.y*(.18+.36*seed.z)*smoothstep(.9,2.45,dist)*(1.-smoothstep(.24,.5,dist/size));
    alpha*=mix(shelter,1.,smoothstep(2.,10.,dist));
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
    alpha=wx.y*shelter*smoothstep(.0,.13,age)*(1.-smoothstep(.63,1.,age))*.23;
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
    alpha=wx.y*shelter*(1.-age)*(.27+.36*seed.z);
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
    varying vec2 v;varying vec3 light;
    void main(){
      vec2 delta=source.xz-cameraPosition.xz;
      float d=max(length(delta),.001);
      vec2 dir=delta/d;
      v=position.xy;
      bool board=source.w<0.;
      float h=abs(source.w);
      float t=altitude/(altitude+h);
      float span=min(d*.45,(.7+.38*d)*(.73+.27*t));
      float width=board?.72:mix(.48,1.04,step(2.,h));
      vec2 p=dir*(t*d+span*v.y)+vec2(dir.y,-dir.x)*width*v.x;
      light=tint*night;
      if(board){float q=-1.-tint.x;light=(tint.x<0.?pow(vec3(floor(q/65536.),mod(floor(q/256.),256.),mod(q,256.))/255.,vec3(2.2)):textureLod(signs,tint.xy,3.).rgb)*(.07+night*.21)*tint.z;}
      light*=1.-smoothstep(24.,68.,d);
      gl_Position=vec4(p/32.,0.,1.);
    }`,`
    varying vec2 v;varying vec3 light;
    void main(){
      float x=1.-abs(v.x);
      gl_FragColor=vec4(light*(.21*x*x+1.3*pow(x,5.))*(1.-v.y*v.y),1.);
    }`,{toneMapped:false,depthTest:false,blending:T.AdditiveBlending});
  for(const k of ['source','tint'])mesh.geometry.attributes[k].setUsage(T.DynamicDrawUsage);
  return mesh;
}

export class Weather {
  constructor(G,lamps){
    this.G=G;this.lamps=lamps;
    this.mode='clear';this.rain=this.wet=this.storm=this.cover=0;
    this.age=8;this.next=random(150,360);this.auto=false;
    this.clock=0;this.power=0;this.strike=Infinity;this.flashAge=10;this.delay=Infinity;
    this.previous=new T.Vector3();this.velocity=new T.Vector3();
    this.fogColor=new T.Color();this.shelter=1;this.probe=0;this.open=1;this.hits=this.cursor=0;
    const w=G.world,L=G.light;
    w.weather=this;
    this.road=G.q.low?road:road.replace('// mirror',mirrorSample);
    this.uniformsGLSL=uniformsGLSL+(G.q.low?'':'uniform sampler2D streetView;uniform mat4 streetProjection;');
    const u=this.u={
      wx:{value:new T.Vector4(0,0,0,0)},overcast:{value:new T.Color()},
      gust:{value:new T.Vector2()},bolt:{value:0},squall:{value:null},glints:{value:null},
      signs:w.signMap,night:w.U.night,altitude:{value:1},dark:{value:0},
      shelter:{value:1},aspect:{value:1},motion:{value:new T.Vector3()}
    };
    if(!G.q.low)this.mirror=new StreetView(G,u);
    Object.assign(w.U,u);
    const sky=L.sky.material;
    Object.assign(sky.uniforms,u);
    sky.fragmentShader=uniformsGLSL+sky.fragmentShader.replace('gl_FragColor=vec4(c,1.);',clouds+'gl_FragColor=vec4(c,1.);');
    this.daylight();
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
    const {light:l,scene}=this.G,b=this.base,u=this.u,c=this.cover,f=u.bolt.value;
    const tint=u.overcast.value;
    l.sun.intensity=b.sun*(1-smooth(Math.min(1,c*1.21)));
    l.sun.shadow.intensity=l.town.shadow.intensity=1-.90*c;
    l.u.sc.value.copy(b.sc).multiplyScalar(1-smooth(Math.min(1,c*1.55)));
    l.glow.copy(b.glow).multiplyScalar(1-c);
    l.haze.copy(b.haze).lerp(tint,c).addScalar(f*.32);
    // Direct-to-canvas Three sends fog as sRGB, but the shared haze shader
    // blends before tone mapping. Ease this correction out with the storm.
    if(this.G.tier!=='high'&&c>0)
      scene.fog.color=this.fogColor.copy(l.haze).convertSRGBToLinear().lerp(l.haze,1-c);
    else scene.fog.color=l.haze;
    scene.fog.far=b.far+(255-b.far)*c;
    scene.environmentIntensity=(l.env1??b.env)*(1-.56*c);
    l.hemi.intensity=(l.hi1??b.hemi)*(1+c*(.35+.63*u.dark.value))+f*7;
    l.hemi.color.copy(b.sky).lerp(tint,c*(.69-.39*u.dark.value));
    l.hemi.groundColor.copy(b.ground).lerp(tint,c*.38);
  }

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
    const map=this.map=reflections(q.low?200:512,u);
    const group=this.group=new T.Group();
    this.streaks=rainVolume(q.low?8450:14200,u);
    this.spray=spray(q.low?96:240,u);
    this.lens=lens(u);
    this.streaks.renderOrder=8;this.spray.renderOrder=8;this.lens.renderOrder=9;
    group.add(this.streaks,this.spray,this.lens);
    group.visible=false;
    await world.warm(this.mirror?[group,map,this.mirror.scene]:[group,map]);
    R.initTexture(t);
    this.project(); // warm the offscreen target and its linear output variant too
    scene.add(group);
    this.ready=true;
  }

  project(){
    const {cam,R,world:w}=this.G,p=cam.position,l=this.lamps,u=this.u;
    const g=this.map.geometry,a=g.attributes.source,b=g.attributes.tint;
    u.altitude.value=Math.max(.5,p.y-(w.height(p.x,p.z,p.y)??p.y-2));
    let n=0;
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
    g.instanceCount=n;
    a.needsUpdate=b.needsUpdate=true;
    const old=R.getRenderTarget();
    R.setRenderTarget(this.rt);
    try{
      R.render(this.map,cam);
      this.mirror?.render(this.G,u);
    }finally{R.setRenderTarget(old)}
  }

  set(mode){
    if(mode!=='rain'&&mode!=='storm'&&mode!=='clear')throw new RangeError('Unknown weather '+mode);
    this.auto=false;
    if(mode===this.mode)return;
    this.mode=mode;this.age=0;
    this.fromRain=this.rain;this.fromWet=this.wet;this.fromStorm=this.storm;
    this.next=random(150,360);
    this.strike=mode==='storm'?random(8.6,12):Infinity;
    this.G.emit('weather',mode);
  }

  tick(dt){
    const G=this.G;
    if(G.started){
      if(this.auto&&(G.settings?.weather===false||(this.next-=dt)<=0))this.set('clear');
      else if(!this.auto&&this.mode==='clear'&&G.settings?.weather!==false&&(this.next-=dt)<=0){
        this.set('rain');this.auto=true;this.next=random(26,52);
      }
    }
    this.clock+=dt;
    if(this.age<8){
      this.age=this.age+dt>8-1e-9?8:this.age+dt;
      const t=smooth(this.age/8),storm=this.mode==='storm',rain=this.mode==='rain';
      this.storm=this.fromStorm*(1-t)+(storm?t:0);
      this.rain=this.fromRain*(1-t)+(storm?1:rain?.56:0)*t;
      this.wet=this.fromWet*(1-t)+(storm?1:rain?.81:0)*t;
      this.cover=this.wet;
    }
    if((this.strike-=dt)<=0){
      this.strike=random(12,29);
      this.flashAge=0;
      this.distance=random(310,1560);this.delay=this.distance/343;
      this.power=1.15-this.distance*.00045;
      G.emit('lightning',this.distance);
    }
    if((this.delay-=dt)<=0){
      this.delay=Infinity;
      G.emit('thunder',this.distance);
    }
    this.flashAge+=dt;
  }

  frame(dt){
    if(!this.ready||(!this.wet&&!this.group.visible))return;
    const {cam,world:w,player, camera}=this.G,p=cam.position,u=this.u;
    const age=this.flashAge;
    u.bolt.value=age<1.6?this.storm*this.power*(Math.exp(-age*15)+(age>.16?.74*Math.exp(-8*(age-.16)):0)):0;
    u.wx.value.set(this.wet,this.rain,this.cover,this.clock);
    this.light();
    this.group.visible=this.wet>0;
    if(!this.wet)return;

    if((this.probe-=dt)<=0){
      this.probe=.16;
      const at=camera.focus;
      this.open=((w.height(p.x,p.z)??-Infinity)>p.y+.55||(w.height(at.x,at.z)??-Infinity)>at.y+1.6||w.inside(p.x,p.y,p.z) || pit.in(p.x,p.y,p.z)) ? .08 : 1;
    }
    this.shelter+=(this.open-this.shelter)*Math.min(1,dt*9);
    this.velocity.subVectors(p,this.previous);
    if(dt>0&&this.velocity.lengthSq()<2500*dt*dt)this.velocity.multiplyScalar(1/dt).clampLength(0,17);
    else this.velocity.setScalar(0);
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
