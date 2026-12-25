// Small pleasures of driving: slow motion on big jumps and in big crashes, money for a kilometre without a knock, riding in the wind shadow of a bus, handbrake turns, the phone buzzing.
import {buzz} from './input.js';
const wrap=a=>a-Math.round(a/6.28318531)*6.28318531;
export class Extras{
  constructor(p){this.p=p;const G=this.G=p.G;this.slow=1;this.sT=0;this.wait=0;this.tow=0;this.towM=0;this.h0=0;this.hT=0;this.sum=0;this.gap=0;this.n=0;
    G.on('crash',o=>{if(o.player){this.slow=1;this.sT=0;if(o.hard>=2.6)this.clean=0;if(o.hard>11&&this.wait<0&&G.settings?.slowmo!==false){this.sT=.55;this.wait=8;this.hit=true}buzz(G,o.force>.5?[70,30,90]:Math.round(15+o.force*70))}});G.on('stall',()=>buzz(G,[30,40,30]));G.on('spill',()=>{this.clean=0;if(!this.hit){this.sT=0;this.slow=1}});G.on('enter',()=>this.clean=0)}
  // how fast time runs in the picture (main.js multiplies with it). dt = real seconds
  time(dt){const p=this.p,G=this.G,s=p.spec;this.wait-=dt;const up=s?p.pos.y-p.lastG:0;
    if(this.sT>0){this.sT-=dt;if(this.sT<=0||!this.hit&&(!s||up<.35)){this.sT=0;this.hit=false}}
    else if(s&&this.wait<0&&G.settings?.slowmo!==false&&up>1.35&&p.vy>.2&&p.v>9){this.sT=1.15;this.wait=8}
    this.slow+=((this.sT>0?.38:1)-this.slow)*Math.min(1,dt*(this.sT>0?12:7));if(this.slow>.985)this.slow=1;return this.slow}
  // the wind shadow: called from drive(), returns how much easier it goes (0..1)
  draft(dt){const p=this.p,V=p.v;this.clean=(this.clean||0)+(V>3?V*dt:0);if(this.clean>1000){this.clean=0;this.G.jobs?.fun?.add?.('Careful driver: 1 km',15)}
    if((this.n=(this.n+1)%6)===0){let k=0;if(V>9)for(const v of this.G.traffic?.list||[]){if(v.kind!==2&&v.type!=='HiAce'||v.v<6)continue;const f=Math.sin(p.h),e=Math.cos(p.h),dx=v.x-p.pos.x,dz=v.z-p.pos.z,a=dx*f+dz*e-v.hl,b=Math.abs(dx*e-dz*f);if(a>0&&a<16&&b<1.7&&v.fx*f+v.fz*e>.9)k=Math.max(k,1-a/18)}this.gap=k}
    this.tow+=(this.gap-this.tow)*Math.min(1,2*dt);if(this.tow>.35){this.towM+=V*dt;if(this.towM>45){this.towM=-60;this.G.jobs?.fun?.add?.('In the bus wind',5)}}else if(this.towM>0)this.towM=0;return this.tow<.02?0:this.tow}
  // half a turn on the handbrake
  spin(dt,c){const p=this.p,s=p.spec;if(s.two||p.spinT>0){this.hT=0;return}if(c.hand&&Math.abs(p.r)>.7){if(this.hT<=0){this.h0=p.h;this.sum=0;this.last=p.h;this.v0=p.v}this.hT=.35;this.sum+=wrap(p.h-this.last);this.last=p.h}else if(this.hT>0&&(this.hT-=dt)<=0){const a=Math.abs(this.sum);if(a>2.3&&this.v0>5)this.G.jobs?.fun?.add?.(a>5.6?'Full circle!':'Handbrake turn',a>5.6?16:9);this.hT=0}}
}
