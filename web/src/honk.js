// What a horn does to the street: people look round, those in the way step aside, somebody waves, a dog jumps, another driver answers.
const rnd=(a,b)=>a+Math.random()*(b-a);
export class Honk{
  constructor(G){this.G=G;this.t=0;this.q=[];this.next=0;this.waved=0;this.back=0;this.hops=[];G.on('horn',v=>{if(!v||v===G.player)this.hear();else this.hand(v)})}
  hear(){const G=this.G,p=G.player,s=p.spec,t=this.t;if(!s||t<this.next||G.camera?.mode==='free')return;this.next=t+.45;const big=G.jobs?.fit?.has('horn')||s.len>6,cyc=s.kind==='cycle',far=cyc?8:big?24:15,fx=Math.sin(p.h),fz=Math.cos(p.h),x=p.pos.x,z=p.pos.z,C=G.crowd;let n=0;
    for(const w of C?.list||[]){const dx=w.x-x,dz=w.z-z,d=Math.hypot(dx,dz);if(d>far||Math.abs((w.y??0)-p.pos.y)>3||w.by===p)continue;const a=dx*fx+dz*fz,l=dx*fz-dz*fx;
      // right in front of him: out of the way
      if(a>.3&&a<(cyc?6:9)+Math.abs(p.v)&&Math.abs(l)<s.wid/2+.55&&w.state!=='flee'&&w.act!=='direct'){C.flee(w,fx,fz,l,true);continue}
      if(a<-3&&d>6||n>7)continue;n++;const late=.08+d*.018+Math.random()*.25;this.q.push([t+late,w,d])}
    // a dog that lay asleep
    for(const a of G.life?.animals?.live||[]){const d=Math.hypot(a.x-x,a.z-z);if(d<(cyc?4:9)&&a.kind==='dog'&&!(a.alarm>0)){this.hops.push([a,0,a.y]);if(d<5)G.life.animals.flee(a,fx,fz,a.x-x,a.z-z);else{a.st='idle';a.t=rnd(3,7);a.alarm=2;if(Math.random()<.5)G.emit('bark',a.x,a.z)}}}
    // somebody answers now and then
    if(!cyc&&t>this.back&&Math.random()<.3){const L=(G.traffic?.list||[]).filter(v=>{const d=Math.hypot(v.x-x,v.z-z);return d>4&&d<32&&v.type!=='bike'&&!v.gone});const v=L[Math.random()*L.length|0];if(v){this.back=t+rnd(7,16);this.q.push([t+rnd(.45,1.1),null,0,v])}}}
  turn(w,d){const G=this.G,P=G.player.pos;if(w.look===undefined&&!w.state||w.gone)return;const wave=d<13&&this.t>this.waved&&Math.random()<.22&&Math.abs(G.player.v)<9&&!/squat|sit|direct/.test(w.act||'')&&w.stool===undefined;
    if(w.state==='walk'){if(!(w.look>0))w.look=rnd(.5,1.1);return}
    if((w.state==='still'||w.state==='pause'||w.state==='stare')&&w.stool===undefined&&w.act!=='direct'&&!/quat$|Step$/.test(w.act||'')){if(wave)this.waved=this.t+rnd(9,20);w.was=w.state==='stare'?'still':w.state;w.wasAct=w.act;if(w.state==='stare')return;w.state='greet';w.t=wave?2.1:rnd(.9,1.7);w.a.play(wave?'wave':'look')}}
  // drivers of the traffic press theirs: people.js shows the hand for this long
  hand(v){if(v?.spec)v.hornT=this.G.hands.t+.75}
  tick(dt){const t=this.t+=dt;for(let i=this.q.length;i--;){const q=this.q[i];if(t<q[0])continue;this.q.splice(i,1);if(q[3]){if(!q[3].gone)this.G.emit('horn',q[3])}else this.turn(q[1],q[2])}
    for(let i=this.hops.length;i--;){const h=this.hops[i],a=h[0];h[1]+=dt;const k=h[1]/.34;if(k>=1){a.y=h[2];this.hops.splice(i,1)}else a.y=h[2]+.24*4*k*(1-k)}}
}
