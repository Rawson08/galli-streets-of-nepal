// The first minute: somebody waves, you bring momo to the chowk along a line of coins, and win a gold helmet. After that: always one next thing to do.
import {COL,pick} from './lines.js';
// how much a way turns altogether, in radians, looked at every ten metres
const bends=(P,h)=>{let sum=0,x=P[0][0],z=P[0][1];for(const[X,Z]of P){if(Math.hypot(X-x,Z-z)<10)continue;const n=Math.atan2(X-x,Z-z);sum+=Math.abs(Math.atan2(Math.sin(n-h),Math.cos(n-h)));h=n;x=X;z=Z}return sum};
export class First{
  constructor(J,K,o){this.J=J;this.G=J.G;this.K=K;this.o=o;this.stopLabel='Skip job'}
  begin(){const J=this.J,G=this.G,p=G.player;J.ride(['cycle','moto'],'scooter');const q=J.nav.near(p.pos.x,p.pos.z,0),dir=Math.cos(p.h-q.h)<0?-1:1;let s=q.s+dir*42;s=Math.max(5,Math.min(q.e.len-5,s));let r=J.way({x:0,z:0,...J.nav.P(q.e,s,dir),e:q.e,s,dir});if(!r||r.metres<18||r.metres>95)r=this.ahead(36,70);if(!r)return J.stop(false);
    this.stage=0;this.t=0;this.call=.4;J.go(r,{person:true,r:9,icon:'🙋',label:'Waving at you',color:COL.job,maxV:99,wait:0,on:()=>this.load()});J.fun.lay(r.pts,12,r.metres-5,5,.5)}
  // the way of a beginner never starts behind his back
  // straight on along the same road if there is one: no turn back, no other side of the highway
  ahead(d0,d1){const J=this.J,p=this.G.player,a={x:p.pos.x,z:p.pos.z,h:p.h},s=Math.sin(p.h),c=Math.cos(p.h);let best=null,low=1.4;
    for(let k=0;k<8;k++){const d=d0+(d1-d0)*((k*3+4)%8+.5)/8,q=J.nav.near(a.x+s*d,a.z+c*d,0);if(!q||q.d>30||Math.abs(Math.cos(q.h-p.h))<.9)continue;const dir=Math.cos(q.h-p.h)<0?-1:1,r=J.way({...J.nav.P(q.e,q.s,dir),e:q.e,s:q.s,dir});if(!r||r.metres<d0*.6||r.metres>d1*1.3)continue;const w=bends(r.pts,p.h);if(w<low){low=w;best=r}if(w<.3)break}
    const front=e=>(e.x-a.x)*s+(e.z-a.z)*c>d0*.55;for(let k=0;k<5&&!best;k++){const r=J.nav.away(a,d0,d1,0,front);if(r&&(k>3||bends(r.pts,p.h)<2))best=r}return best||J.nav.away(a,d0,d1,0)}
  load(){const J=this.J,G=this.G,g=J.goal;this.stage=1;J.draw.carry('pot');G.emit('pickup','momo');this.bub(g,'Hot momo for my brother! Chito, chito!');this.brother(130,210)}
  // the brother stands straight on. Whoever loses the way finds him further along his own: nobody has to turn round in the first job
  brother(d0,d1){const J=this.J,r=this.ahead(d0,d1);if(!r)return this.win();this.least=r.metres;J.fun.coins=[];J.go(r,{person:true,r:11,icon:'🥟',label:'The hungry brother',color:COL.drop,maxV:99,wait:0,on:()=>this.win()});J.fun.lay(r.pts,10,r.metres-8,Math.max(6,r.metres/34),1.1)}
  bub(g,text){const w=g?.who,q=w&&w!==true?w:g;if(q)this.G.emit('greet',{x:q.x,y:(this.G.world.height(q.x,q.z)??this.G.player.pos.y)+1.95,z:q.z,text,who:q});else this.J.hud.say(text,3)}
  win(){const J=this.J;this.bub(J.goal,'Mitho! You are my best friend now!');this.G.emit('dropoff','momo');J.draw.carry(null);J.fun.coins=[];J.save.d.first=1;J.save.d.momo+=10;J.gear.give('helmet','gold');J.finish(true,{title:'First job done!',stars:3,money:150,xp:60,lines:['Your present: a gold helmet. You are wearing it.'],again:()=>J.caller.now()})}
  tick(dt){const J=this.J,G=this.G;this.t+=dt;const g=J.goal;if(J.stuck>1.6){J.stuck=0;J.toRoad()}   // a beginner against a wall is put back by himself
    if(this.stage&&J.path){const d=J.togo;if(d<this.least)this.least=d;else if(d>this.least+30&&!J.air()&&G.player.spec&&Math.abs(G.player.v)>1)return this.brother(70,130)}
    if(g?.who&&g.who!==true&&g.who.a&&!this.waved?.has(g)){(this.waved??=new Set).add(g);g.who.a.play('wave')}if(!this.stage&&(this.call-=dt)<0&&g){this.call=6;this.bub(g,pick(['Dai! Dai! Yeta!','Oi, dai! Over here!']))}
const P=G.player,go=P.spec?.two||P.type==='bike'?'ride':'drive',how=P.type==='Heli'?'Land beside the ring.':P.mode==='walk'?(G.touch?'Walk there, or get on something.':'Walk there with W, or press E beside a vehicle.'):P.mode==='fall'||P.mode==='chute'?'Come down first.':G.touch?`Hold ${G.player.type==="bike"?"Pedal":"Go"}. Steer with your ${G.settings?.lefty?'right':'left'} thumb.`:`Hold W to ${go}. A and D to steer.`;const idle=this.idle=Math.abs(P.v)<.4?(this.idle||0)+dt:0,on=P.type==='Heli'||P.mode!=='walk'&&!P.spec||idle>5&&!(G.ui?.steps&&G.ui.step===0);J.hud.objective(this.stage?{title:'Momo to the hungry brother',sub:on?how:`${Math.max(5,Math.round(J.togo/10)*10)} m · follow the coins`}:{title:'Someone is waving at you',sub:on?how:P.spec?.kind&&go==='drive'?'Drive over to her':'Ride over to her'})}
  quit(){this.J.save.d.first=1;this.J.save.put();this.J.fun.coins=[];return false}
}
// ride to the nearest wooden ramp and jump it
export class Stunt{
  constructor(J,K){this.J=J;this.G=J.G;this.K=K;this.stopLabel='No thanks'}
  begin(){const J=this.J,p=this.G.player.pos;J.ride(['cycle','moto'],'scooter');let b=null;for(const r of[...J.fun.ramps].sort((a,b)=>Math.hypot(a.x-p.x,a.z-p.z)-Math.hypot(b.x-p.x,b.z-p.z)).slice(0,4)){const q=J.way({...J.nav.P(r.e,r.s-r.dir*9,r.dir),e:r.e,s:r.s-r.dir*9,dir:r.dir});if(q&&(!b||q.metres<b.q.metres))b={r,q}}if(!b)return J.stop(false);this.r=b.r;J.go(b.q,{r:-1,ring:false,fixed:false,way:true,side:false,icon:'🚩',label:'The ramp with the flags',color:COL.race,maxV:99,wait:99});this.t=0}
  rings(L){const r=this.r;if(r&&r.y!==null)L.push({x:r.x-r.fx*6,y:r.y,z:r.z-r.fz*6,r:1.6,color:COL.race,beam:26,pulse:true})}
  trick(n){const m=/ump: (\d+)/.exec(n)?.[1];if(m)this.J.finish(true,{title:'Airborne!',stars:m>=10?3:m>=7?2:1,money:40+m*3,lines:[`You flew ${m} m`,m>=10?'The birds are impressed.':'Faster next time: three stars from 10 m']})}
  tick(){const J=this.J,r=this.r,p=this.G.player.pos;if(r)J.hud.objective({title:'Jump the wooden ramp',sub:`${Math.round(Math.hypot(r.x-p.x,r.z-p.z))} m · go fast, straight up the middle`})}
}
// [job, what the phone says]
const CALL=[['momo','Sita didi: Hot momo, no rider. Help?'],['stunt','Someone built a wooden ramp. Someone should jump it.'],['ride','Three people need a ride. Two wheels are enough.'],['r_river','A cyclist says you are slow.'],['s_chowk','A plane is leaving. Want to jump out?'],['kites','Paper kites are stuck all over town.'],['r_galli','The gallis are empty. Race time.'],['photo','A postcard came. Where is this place?'],['s_roof','That roof looks soft. Land on it?'],['safari','The tuk-tuk driver is sick. Can you drive?'],['bus','The microbus needs a driver. Now.'],['s_bridge','Can you land on a bridge?'],['momo2','A wedding is hungry.'],['r_bridge','To the bridge and back. Under a minute?'],['r_ring2','One lap of the town. Dare you?'],['busback','The last bus home has no driver.'],['bigbus','They gave you the big bus. Brave people.'],['momo3','Seven plates. A legend could do it.'],['r_ring','The long race is on.'],['r_amar','Amarpath, full speed?']];
export class Caller{
  constructor(J){this.J=J;this.wait=20;this.open=0;this.last=''}
  now(){this.wait=0;this.J.events.clear()}
  clear(){if(this.open){this.open=0;this.J.hud.action('next',null)}this.wait=Math.max(this.wait,26)}
  after(){this.wait=6}   // a job has just ended
  pick(){const J=this.J,d=J.save.d,l=CALL.filter(([id])=>{const o=J.offers.find(o=>o.id===id);return(id==='stunt'?J.fun.ramps.length:o&&!o.locked)&&id!==this.last});return l.find(([id])=>!d.n[id])||pick(l)}
  tick(dt){const J=this.J;if(this.open){if((this.open-=dt)<=0||J.nearG||J.air())this.clear();return}if(J.G.ui?.steps){this.wait=Math.max(this.wait,12);return}if(J.events.ev||J.nearG||J.panel.open||J.air()||J.street.busy||J.G.camera.mode==='free'||(this.wait-=dt)>0||J.G.ui?.screen?.part('tips')===false)return;const c=this.pick();if(!c)return;const[id,text]=c,K=J.offers.find(o=>o.id===id)||{title:'The ramp',start:()=>J.start(id)};this.last=id;this.open=16;this.G=J.G;J.G.sound?.shot?.('buzz',.5);J.hud.say(text,5);J.hud.action('next','Go: '+(K.title||'').replace(/^Skydive: /,'Jump, '),()=>{this.open=0;J.hud.action('next',null);K.start()})}
}
