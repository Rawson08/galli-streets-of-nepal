// A fixed world-to-texel mapping. Only the window of valid texels moves.
// RGBA8 = compression, rubber, carried soil, displaced water. MAX blending
// keeps a tyre rolling slowly from painting a darker line at each frame.
import * as T from 'three';

const header=`
uniform sampler2D tracks;
uniform vec4 trail; // centre xz, side in metres, texel in metres
float trailWeight(vec2 p){
  vec2 d=abs(p-trail.xy)/trail.z;
  return 1.-smoothstep(.38,.495,max(d.x,d.y));
}`;

const road=`
#ifndef BAKE
{
  float f=trailWeight(vP.xz);
  if(f>0.){
    vec4 a=textureLod(tracks,vP.xz/trail.z,0.)*f;
    float grit=clamp(1.+fine*1.65,.35,1.15);
    float clearWater=min(1.,a.a*1.29)*smoothstep(.0,.6,vWx.x)*(.6+.34*grit);
    fx*=1.-.91*clearWater;
    wet*=1.-.92*clearWater;
    nm.z=mix(nm.z,.8,clearWater);
    base*=1.+.18*clearWater;
    base=mix(base,mix(DUST,SOIL*.21,vWx.x),a.b*grit*.68);
    base*=1.-.78*a.g*grit;
  }
}
#endif`;

const soft=hq=>`
#ifndef BAKE
{
  float f=trailWeight(vP.xz);
  if(f>0.){
    vec2 uv=vP.xz/trail.z;
    float h=textureLod(tracks,uv,0.).r;
    float mud=vWx.x*(1.-bd*.65),grass=grow*(1.-bd);
    float depth=(.018+.013*mud+.005*bd)*(1.-.77*grass);
    ${hq?`vec3 eye=cameraPosition-vP;
    vec2 ray=eye.xz/max(eye.y,vd*.38)*depth*f/trail.z;
    uv-=ray*h;
    h=textureLod(tracks,uv,0.).r;`:''}
    vec2 d=vec2(trail.w/trail.z,0.);
    vec2 hi=vec2(textureLod(tracks,uv+d,0.).r,textureLod(tracks,uv+d.yx,0.).r);
    vec2 lo=vec2(textureLod(tracks,uv-d,0.).r,textureLod(tracks,uv-d.yx,0.).r);
    float lip=max(0.,max(max(hi.x,hi.y),max(lo.x,lo.y))-h);
    float press=h*f*clamp(.94+.65*fine,.65,1.05);
    base*=1.+.24*lip*f-(.48+.19*mud+.13*bd)*press;
    base=mix(base,SOIL*.53,press*grass*.53);
    base*=1.-mud*press*.18;
    // The rim slopes back down on its outside edge.
    nm.xy=mix(nm.xy,vec2(.5),press*.74)+(hi-lo)*(.34*depth/trail.w*f)*(1.-1.9*lip);
    wet=max(wet,press*mud*.44);
  }
}
#endif`;

// One subtractive pass for both the newly exposed strips and the fade.
// Map each pixel into the new window, then test against the previous one.
const decay=`
uniform vec4 shift;
uniform vec4 loss;
varying vec2 uv0;
void main(){
  vec2 old=fract(uv0-shift.xy)+shift.zw;
  gl_FragColor=any(notEqual(old,clamp(old,0.,1.)))?vec4(1.):loss;
}`;

const stampVertex=header+`
attribute vec4 path, tyre;
attribute vec2 load;
varying vec2 local,worldXZ;
varying vec4 tread;
varying vec2 film;
void main(){
  vec2 dir=normalize(path.zw);
  float len=length(path.zw);
  float y=position.y*(len*.5+.012);
  float x=position.x*(tyre.x+trail.w);
  vec2 offset=dir*y+vec2(dir.y,-dir.x)*x;
  worldXZ=path.xy+path.zw*.5+offset;
  local=vec2(x/tyre.x,y+len*.5);
  tread=tyre;film=load;
  gl_Position=vec4(worldXZ*(2./trail.z)-1.,0.,1.);
}`;

const stampFragment=header+`
varying vec2 local,worldXZ;
varying vec4 tread;
varying vec2 film;
void main(){
  vec2 dist=abs(fract((worldXZ-trail.xy)/trail.z+.5)-.5);
  if(max(dist.x,dist.y)>.495)discard;
  float x=abs(local.x),y=local.y+tread.z,k=tread.y;
  float aa=trail.w*.52/tread.x;
  float band=1.-smoothstep(1.-aa,1.+aa,x);
  float pattern;
  if(k<.5){
    // Toe box, arch and heel.
    float heel=length(vec2(local.x*1.18,(y-.046)/.054));
    float toe=length(vec2(local.x+film.y*(y-.18)*1.5,(y-.19)/.102));
    band=1.-smoothstep(1.-aa,1.+aa,min(heel,toe));
    pattern=.83+.1*sin(y*127.);
  }else if(k<1.5){
    pattern=.78+.18*sin(y*69.);
  }else if(k<2.5){
    pattern=.76+.23*cos(y*46.-x*3.6);
  }else if(k<3.5){
    pattern=.74+.21*cos(y*55.+local.x*3.);
  }else{
    float rib=smoothstep(.04,.16,abs(x-(k<4.5?.48:.36)));
    float lug=smoothstep(.10,.31,abs(fract(y*(k<4.5?7.:5.)-.40*x)-.5));
    pattern=.22+.36*rib+.42*lug;
  }
  gl_FragColor=vec4(pattern,tread.w*(.58+.42*pattern),film.x*pattern,k<.5?0.:film.y)*band;
}`;

const profiles={cycle:[.034,1],moto:[.059,2],auto:[.072,3],car:[.101,4],van:[.115,4],bus:[.154,5],truck:[.16,5],tractor:[.14,5]};
// Street models don't expose pivots. Forward axle positions and half gauges
// measured from the matching driving models (+z forward, +x left).
const axles={
  bike:[.551,-.551,0],scooter:[.622,-.552,0],Pulsar135:[.689,-.632,0],TVS_Apache:[.7225,-.6475,0],
  FZ16:[.693,-.614,0],RX100:[.662,-.624,0],AutoRickshaw:[1.094,-.908,.615],TukTuk:[1.094,-.908,.615],
  Swift:[1.21,-1.21,.734],WagonR:[1.19,-1.19,.639],Maruti800:[1.03,-1.15,.609],
  Scorpio:[1.355,-1.355,.762],Innova:[1.483,-1.351,.737],HiAce:[1.488,-1.083,.715],
  ERick:[1.446,-1.204,.515],ERick2:[1.446,-1.204,.515],ERick3:[1.139,-1,.417],ELoadOpen:[1.446,-1.204,.515],ELoadBox:[1.446,-1.204,.515],ELoadCage:[1.446,-1.204,.515],ELoadTarp:[1.446,-1.204,.515],MidiBus:[1.93,-2.05,.966,.966],Tipper:[2.411,-1.589,.921,1.012,-2.949],Tractor:[1.105,-.935,.704,.68],Scooter2:[.63,-.63,0],
  IndianBus:[3.096,-2.317,1.06,.99],CoachA:[3.4,-2.8,1.06,1.06],Tata2515:[2.916,-1.059,1.17,1.13,-2.354],
  Compact:[1.044,-1.194,0.643],Hatch:[1.135,-1.211,0.718],Hatch80:[1.173,-1.301,0.664],Sedan:[1.29,-1.26,0.693],Wagon:[1.28,-1.244,0.683],OldTaxi:[1.29,-1.26,0.693],WagonTaxi:[1.28,-1.244,0.683],EHatch:[1.044,-1.194,0.643],ECar:[1.135,-1.211,0.718],VanHire:[1.467,-1.336,0.716],SchoolVan:[1.467,-1.336,0.716],Ambulance:[1.467,-1.336,0.716],PoliceVan:[1.467,-1.336,0.716],PickupD:[1.689,-1.455,0.737],Suv:[1.398,-1.267,0.737],Jeep:[1.216,-1.093,0.716],EMicro:[1.72,-1.50,.80],Hatch2:[1.14,-1.24,.658],BusLong:[3.4,-2.4,1.03,.99],TruckNose:[2.5,-1.7,.975,.95],HighAmbulance:[1.83,-1.28,.715],JeepPolice:[1.378,-1.303,.73],JeepLong:[1.378,-1.303,.73],Micro2:[1.488,-1.083,.715],PickupS:[1.83,-1.22,.708],SchoolBus:[2.42,-1.72,.96,.9],Coach:[3.22,-2.72,0.985,.95]
};
const limit=256;
const spray=[.38,.065,.31,.69,.27,[.54,.68,.81],.38,0,0];
const dust=[.95,.08,.65,.24,.39,[.69,.55,.39],.32,0,0];

export class Tracks{
  constructor(G){
    this.G=G;
    const {world,R,q}=G,n=q.low?512:1536,s=this.size=q.low?20:32;
    this.rt=new T.WebGLRenderTarget(n,n,{depthBuffer:false,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping});
    this.window=new T.Vector4(0,0,s,s/n);
    const u={trail:{value:this.window},tracks:{value:this.rt.texture}};
    Object.assign(world.U,u);
    world.tracks={header,road,soft:soft(!q.low)};
    if(world.grass)this.flatten(world.grass.mesh.material,u);
    this.scene=new T.Scene();
    this.camera=new T.Camera();
    this.shift=new T.Vector4();
    this.loss=new T.Vector4(1,1,1,1);
    const quad=new T.PlaneGeometry(2,2);
    const pass=(geometry,options)=>{
      const m=new T.Mesh(geometry,new T.ShaderMaterial({depthWrite:false,depthTest:false,
        blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,...options}));
      m.frustumCulled=false;this.scene.add(m);return m;
    };
    this.erase=pass(quad,{uniforms:{shift:{value:this.shift},loss:{value:this.loss}},
      blendEquation:T.ReverseSubtractEquation,fragmentShader:decay,
      vertexShader:'varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position,1.);}'});
    const g=new T.InstancedBufferGeometry();
    g.setIndex(quad.index);g.setAttribute('position',quad.attributes.position);
    const attr=(key,n)=>{
      const a=new T.InstancedBufferAttribute(new Float32Array(limit*n),n).setUsage(T.DynamicDrawUsage);
      g.setAttribute(key,a);return a;
    };
    this.path=attr('path',4);this.tyre=attr('tyre',4);this.film=attr('load',2);
    this.ink=pass(g,{uniforms:{trail:u.trail},blendEquation:T.MaxEquation,vertexShader:stampVertex,fragmentShader:stampFragment});
    this.ink.renderOrder=1;
    this.history=new WeakMap();this.point=new T.Vector3();
    this.id=this.elapsed=this.pending=this.n=0;
    // Replace Life's centre-of-vehicle dust with wheel-local emissions.
    if(G.life)G.life.dust=()=>{};
    // Both programs, buffers and the target are exercised behind the loading bar.
    this.path.setXYZW(0,-1,-1,.1,0);this.tyre.setXYZW(0,.1,1,0,0);
    this.n=1;this.draw(R);
  }

  flatten(material,u){
    const before=material.onBeforeCompile;
    material.onBeforeCompile=(s,r)=>{
      before(s,r);Object.assign(s.uniforms,u);
      // bp = where the blade stands, H.x = the ground there (grass.js)
      s.vertexShader=header+'\n'+s.vertexShader.replace('if(tall<.02)',`{float crush=trailWeight(bp)*smoothstep(.04,.76,textureLod(tracks,bp/trail.z,0.).r);
        transformed.z+=max(0.,transformed.y-H.x)*crush*.38;transformed.y=mix(transformed.y,H.x+.012,.94*crush);}if(tall<.02)`);
    };
  }

  draw(R){
    this.ink.visible=this.n>0;
    if(this.n){
      this.ink.geometry.instanceCount=this.n;
      this.path.needsUpdate=this.tyre.needsUpdate=this.film.needsUpdate=true;
    }else if(!this.erase.visible)return;
    const old=R.getRenderTarget(),auto=R.autoClear;
    R.autoClear=false;R.setRenderTarget(this.rt);
    try{R.render(this.scene,this.camera)}finally{R.setRenderTarget(old);R.autoClear=auto}
  }

  // Duplicate only quads that cross the texture seam (including a corner).
  segment(x,z,dx,dz,w,kind,phase,skid,soil,water){
    const s=this.size,r=w+this.window.w+.02;
    x-=Math.floor(x/s)*s;z-=Math.floor(z/s)*s;
    const a=Math.min(x,x+dx)<r?s:Math.max(x,x+dx)>s-r?-s:0;
    const b=Math.min(z,z+dz)<r?s:Math.max(z,z+dz)>s-r?-s:0;
    for(let i=0;i<=(a?1:0);i++)for(let j=0;j<=(b?1:0);j++){
      if(this.n>=limit)return;
      this.path.setXYZW(this.n,x+a*i,z+b*j,dx,dz);
      this.tyre.setXYZW(this.n,w,kind,phase,skid);
      this.film.setXY(this.n++,soil,water);
    }
  }

  state(v,type){
    let a=this.history.get(v);
    if(!a){
      a={id:-1,type:null,step:0,side:1,x:0,z:0,wheels:Array.from({length:6},()=>({x:0,z:0,phase:0,soil:0,puff:0}))};
      this.history.set(v,a);
    }
    a.fresh=a.id!==this.id-1||type!==a.type;a.type=type;a.id=this.id;
    return a;
  }

  feet(v,p,h,player){
    const a=this.state(v,null),dx=p.x-a.x,dz=p.z-a.z;
    a.x=p.x;a.z=p.z;
    const d=Math.sqrt(dx*dx+dz*dz);
    if(a.fresh||d>1.2){a.step=0;a.side=0;a.wheels[0].soil=a.wheels[1].soil=0;return}
    a.step+=d;
    const stride=Math.min(1.26,.43+Math.abs(v.v)*.14);
    if(a.step<stride*(player?.48:1))return;
    const sn=Math.sin(h),cs=Math.cos(h);
    let side=a.side===1?-1:1;
    let x=p.x+cs*.104*side,z=p.z-sn*.104*side;
    if(player){
      const j=v.rider.j;
      const left=j.footL.getWorldPosition(this.point).y;
      j.footR.getWorldPosition(this.point);
      side=left<this.point.y?1:-1;
      if(side===a.side&&a.step<stride*1.55)return;
      if(side===1)j.footL.getWorldPosition(this.point);
      x=this.point.x;z=this.point.z;
    }
    a.side=side;a.step=player?0:a.step-stride;
    const shoe=a.wheels[side>0?0:1];
    shoe.soil=this.G.world.isPaved(x,z)?Math.max(0,shoe.soil-.38):1;
    this.segment(x-sn*.06,z-cs*.06,sn*.29+cs*.028*side,cs*.29-sn*.028*side,.061,0,0,0,shoe.soil,side);
  }

  vehicle(v,p,h,player){
    const spec=v.spec,ax=axles[v.type];
    if(!ax||!spec)return;
    const a=this.state(v,spec),profile=profiles[spec.kind],sn=Math.sin(h),cs=Math.cos(h);
    const speed=Math.abs(v.v),ctl=this.G.ctl;
    const brake=player?(v.v>0?ctl.brake:ctl.gas):-(v.acc||0)/spec.brake;
    const slip=player?Math.max(0,(Math.abs(v.slip||0)-.55)*.42):0;
    const skid=Math.min(1,Math.max(0,(speed-1.6)*.34))*Math.min(1,Math.max(slip,(brake-.36)*1.4,0));
    const real=player&&v.veh?.ready,cycle=spec.kind==='cycle',auto=spec.kind==='auto';
    const n=real&&!cycle?v.veh.spin.length:spec.two?2:auto?3:ax[4]?6:4;
    for(let i=0;i<n;i++){
      const wheel=a.wheels[i],front=real&&!cycle?v.veh.spin[i].front:i<(spec.two||auto?1:2);
      let x,z,y=p.y;
      if(real){
        const q=cycle?(front?v.b.wf:v.b.wr):v.veh.spin[i].o;
        q.getWorldPosition(this.point);
        x=this.point.x;z=this.point.z;
        y=this.point.y-(cycle?.33:v.veh.spin[i].r);
        if(spec.two){
          const lean=Math.sin(v.lean)*(cycle?.33:v.veh.spin[i].r);
          x+=cs*lean;z-=sn*lean;
        }
      }else{
        const f=front?ax[0]:i>=4?ax[4]:ax[1],side=front&&auto?0:(i%2?1:-1)*(front?ax[3]??ax[2]:ax[2]);
        const scale=player?1:v.size||1;
        x=p.x+(f*sn+side*cs)*scale;z=p.z+(f*cs-side*sn)*scale;
      }
      if(Math.max(Math.abs(x-this.window.x),Math.abs(z-this.window.y))>this.size*.49){wheel.x=Infinity;continue}
      const dx=x-wheel.x,dz=z-wheel.z,d=Math.sqrt(dx*dx+dz*dz);
      if(a.fresh||d>4.5){
        wheel.x=x;wheel.z=z;wheel.phase=wheel.soil=wheel.puff=0;continue;
      }
      if(d<.014)continue;
      const paved=this.G.world.isPaved(x,z);
      wheel.soil=paved?Math.max(0,wheel.soil-d/(4.5+this.wet*2)):1;
      const rubber=player&&!front&&ctl.hand&&speed>1?1:skid;
      this.segment(wheel.x,wheel.z,dx,dz,profile[0],profile[1],wheel.phase,rubber,wheel.soil,this.wet);
      wheel.x=x;wheel.z=z;wheel.phase+=d;
      if(!front&&speed>2.5&&(wheel.puff-=d)<=0){
        const mist=this.wet>.25;
        wheel.puff=(player?1:4)*(mist?.21:.76);
        if(mist||!paved&&this.wet<.08)this.puff(x,y,z,dx/d,dz/d,mist);
      }
    }
  }

  puff(x,y,z,s,c,mist){
    const life=this.G.life;
    if(!life?.ready)return;
    life.puff(x-s*.12,y+.09,z-c*.12,mist?'skid':'dust',1);
    // Life's billboard pool already has a soft mask and wind. Give only
    // this droplet a short flight backwards, away from the contact patch.
    const pool=life.puffs;
    if(pool?.p){
      const p=pool.p[pool.i];
      p.k=mist?spray:dust;p.c=p.k[5];p.L=p.k[0]*(.8+Math.random()*.4);
      if(mist){
        p.vx-=s*1.6;p.vz-=c*1.6;p.vy=.5+Math.random()*1.25;
        const weather=this.G.weather,hits=weather.spray?.geometry.attributes.hit;
        if(hits&&weather.rain>.1){
          hits.setXYZW(weather.cursor,x-s*.35,y+.08+Math.random()*.18,z-c*.35,weather.clock-.04);
          weather.cursor=(weather.cursor+1)%hits.count;hits.needsUpdate=true;
        }
      }
    }
  }

  tick(){}
  frame(dt){
    const G=this.G,v=G.player,p=v.vis,s=this.size,w=this.window;
    // At phone frame rates above 30 Hz, join short movements into a single
    // stroke. Always record hard braking, fast turns and take-off immediately.
    this.pending+=dt;
    if(G.q.low&&this.pending<.032&&this.prevMode===v.type&&!v.air&&!v.roof&&
       !G.ctl.hand&&!G.ctl.brake&&Math.abs(v.slip||0)<.55&&Math.abs(this.prevH-v.visH)<.04&&
       (p.x-this.prevX)**2+(p.z-this.prevZ)**2<.24*.24)return;
    dt=this.pending;this.pending=0;this.prevMode=v.type;this.prevH=v.visH;this.prevX=p.x;this.prevZ=p.z;
    this.id++;this.n=0;
    this.wet=Math.max(G.weather.wet,G.weather.rain);
    this.elapsed+=dt;
    const ticks=Math.floor(this.elapsed*10);
    this.elapsed-=ticks*.1;
    const x=Math.round(p.x*2)*.5,z=Math.round(p.z*2)*.5;
    this.erase.visible=!!ticks||x!==w.x||z!==w.y;
    if(this.erase.visible){
      this.shift.set(x/s-.5,z/s-.5,(x-w.x)/s,(z-w.y)/s);
      this.loss.set(2+this.wet,1+this.wet,3+this.wet*3,12+this.wet*6).multiplyScalar(ticks/255);
      w.x=x;w.y=z;
    }
    if(!v.air&&!v.roof){
      if(v.mode==='walk'&&v.tumble<=0&&v.stun<=0)this.feet(v,p,v.visH,true);
      else if(v.spec&&p.y-v.lastG<.31)this.vehicle(v,p,v.visH,true);
    }
    const cars=G.traffic?.list,people=G.crowd?.list;
    for(let i=0;i<cars?.length;i++){
      const q=cars[i];
      if(Math.abs(q.x-x)<s*.5&&Math.abs(q.z-z)<s*.5)this.vehicle(q,q,q.h,false);
    }
    for(let i=0;i<people?.length;i++){
      const q=people[i];
      if(q.v>.1&&!q.stand&&!q.lift&&Math.abs(q.x-x)<s*.47&&Math.abs(q.z-z)<s*.47)this.feet(q,q,q.h,false);
    }
    this.draw(G.R);
  }
}
