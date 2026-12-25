// Mud: bare ground gets soft in the rain and dries slowly afterwards. Wheels spin and slide in it, a little. Never a trap: whoever keeps trying gets out as on dry ground.
const clamp=(x,a,b)=>x<a?a:x>b?b:x,HOW={cycle:.4,moto:.6,auto:.8,car:1,van:1,bus:.9,truck:.9,tractor:.35},OWN={scooter:.4,Scorpio:.45};
export class Mud{
  constructor(p){this.p=p;this.soft=0;this.k=0;this.gas=this.grip=1;this.wob=0;this.stuck=0;this.pt=0;this.told=false}
  // the ground, also while nobody drives: soaked after half a minute of rain, dry about two and a half minutes after it
  soak(dt){const w=this.p.G.weather?.rain||0;this.soft=clamp(this.soft+(w>.15?dt*w/18:-dt/150),0,1)}
  // once a step, before the vehicle moves
  step(dt,c,paved){const p=this.p,s=p.spec,V=Math.abs(p.v),wet=p.wet.h>.05,on=!paved&&!wet&&p.pos.y<p.lastG+.25;this.k+=((on?this.soft:0)-this.k)*Math.min(1,dt*(on?4:7));const k=this.k*(OWN[p.type]??HOW[s.kind]??1);if(k<.02){this.gas=this.grip=1;this.wob=0;this.stuck=0;this.spin=0;return}
    const push=Math.max(c.gas||0,p.v<.5?c.brake||0:0);
    // held on the gas and going nowhere: the wheels dig down to firm ground
    this.stuck=push>.3&&V<1?Math.min(2,this.stuck+dt):Math.max(0,this.stuck-dt*.5);const help=clamp((this.stuck-.6)/.8,0,1);
    const spin=this.spin=k*clamp((push-.25)/.5,0,1)*clamp(1-V/7,0,1)*(1-help);this.gas=1-.34*spin;this.grip=1-.34*k;
    this.wob=s.two&&V>1.5?Math.sin(p.rough*2.3)*.07*k*Math.min(1,V/5):0;
    if(!s.two&&spin>.1&&V>.8)p.r+=Math.sin(p.rough*1.7+1)*spin*.35*dt;   // the tail wanders under power
    if(V>1.5||spin>.15){const D=p.dmg?.s;if(D&&D.dirt<.98){D.dirt=Math.min(.98,D.dirt+dt*k*(p.G.jobs?.fit?.has('flaps')?.015:.03))}
      if((this.pt-=dt)<0){this.pt=.09;const n=spin>.3?2:V>4?1:0;if(n){const b=s.base*.5+.15,f=Math.sin(p.h),e=Math.cos(p.h);p.G.life?.puff?.(p.pos.x-f*b,p.pos.y+.12,p.pos.z-e*b,'mud',n)}}}
    if(!this.told&&k>.2&&V>2){this.told=true;p.G.emit('say','Mud! Bistarai, it is slippery here.',2.5)}}
}
