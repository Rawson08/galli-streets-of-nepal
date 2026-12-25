// A vehicle in the river: slippery stones, the current, an engine that drinks water, brakes that stay wet. Nobody gets stuck: holding Go always pushes on.
// river.js slows everything down by itself; here is only what happens to the vehicle.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
// how deep the engine breathes (m), how much the current moves it, how fast it can be pushed (m/s)
const LIM={cycle:[9,.85,1.5],moto:[.44,.5,1.25],auto:[.42,.4,1.1],car:[.55,.3,1.05],van:[.62,.22,1],bus:[1,.03,1.3],truck:[1.15,.02,1.4],tractor:[1.05,.04,1.2]},OWN={scooter:.36,Scorpio:.74,Maruti800:.46};
export class Wet{
  constructor(p){this.p=p;this.f={x:0,z:0};this.clear()}
  clear(){this.h=this.water=this.brakes=this.crank=this.t=this.said=0;this.stalled=false;this.was=false;this.gas=1;this.grip=1;this.brake=1;this.dx=this.dz=this.wob=0;this.fell=false}
  // once per step, before the vehicle moves. c = controls
  step(dt,c){const p=this.p,G=p.G,R=G.river,s=p.spec,P=p.pos;this.t+=dt;if(this.brakes>0)this.brakes=Math.max(0,this.brakes-dt/6);this.brake=1-.55*this.brakes;
    let h=0;if(R?.data){const f=Math.sin(p.h),e=Math.cos(p.h),b=s.base*.45;const d=Math.max(R.depth(P.x+f*b,P.z+e*b),R.depth(P.x-f*b,P.z-e*b)*.9,R.depth(P.x,P.z));if(d>.03&&P.y<R.surf(P.x,P.z)+.15)h=d}
    const h0=this.h;this.h=h;if(!h&&!this.water&&!this.stalled){this.gas=this.grip=1;this.dx=this.dz=this.wob=0;this.was=c.gas>.3;return}
    const L=LIM[s.kind],lim=OWN[p.type]??L[0],V=Math.abs(p.v),two=s.two,go=c.gas>.3,back=c.brake>.3&&p.v<.6;
    // stones and current
    this.grip=1-.5*sm(.04,.35,h)*(s.len>6?.3:1);if(h>.22)this.brakes=1;
    if(h>.12){R.flow(P.x,P.z,this.f);const k=L[1]*sm(.15,.9,h);this.dx=this.f.x*k;this.dz=this.f.z*k}else this.dx=this.dz=0;
    this.wob=two&&V>.6?(Math.sin(p.rough*3.1)+Math.sin(p.rough*7.3+1)*.7)*.17*sm(.05,.3,h)*Math.min(1,V/3):0;
    // rode in much too fast: the front wheel stops, he does not
    if(two&&h>.34&&h0<.34&&p.v>7.5){p.throwOff('over');return true}
    // the engine
    if(s.kind!=='cycle'){this.water=clamp(this.water+(h>lim?1.1+(h-lim)*5:-.45)*dt,0,1.3);
      if(this.water>=1&&!this.stalled){this.stalled=true;this.crank=0;G.emit('stall',{x:P.x,y:P.y,z:P.z});if(this.said<=0){this.said=1;G.emit('say',G.touch?'Water in the engine! Hold Go to push. Tap Go to start it again.':'Water in the engine! Hold W to push. Tap W to start it again.',4)}}
      if(this.stalled){// every tap of the starter helps; it only catches where the engine is out of the water
        if(go&&!this.was){this.crank+=1;G.emit('crank',{x:P.x,y:P.y,z:P.z,ok:h<lim+.03})}if(go&&h<lim)this.crank+=dt*1.2;if(h<lim+.03&&this.crank>=2){this.stalled=false;this.water=.45;G.emit('restart',{x:P.x,y:P.y,z:P.z})}}
      const cough=this.water>.35&&!this.stalled?(Math.sin(this.t*31)+Math.sin(this.t*17.3)>.6-this.water?.1:1):1;this.gas=this.stalled?0:cough;this.cough=cough<1;
      if((h>.2&&V>.3||this.stalled)&&(this.pt=(this.pt||0)-dt)<0){this.pt=this.stalled?.5:.28;const o=s.kind==='car'||s.kind==='van'?s.len*.36:two?.1:s.len*.3;G.life?.puff?.(P.x+Math.sin(p.h)*o,P.y+(two?.55:.9),P.z+Math.cos(p.h)*o,'steam',1)}}
    // pushing: feet on the ground, or all hands at the back
    if(this.stalled||s.kind==='cycle'&&h>.5||h>lim){const w=(go?1:back?-1:0)*L[2];if(w&&Math.abs(p.v)<L[2]*1.3)p.v+=(w*1.5-p.v)*Math.min(1,6*dt);this.pushing=!!w}else this.pushing=false;
    this.was=go}
}
