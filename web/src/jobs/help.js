// A car has stopped at the side of the road: push it until it starts, or pull it to where the driver wants to go.
import {pick,COL} from './lines.js';
const WHO=['Hari kaka','Sunita didi','Ramesh dai','Gita bhauju'],TYPES=['Maruti800','AutoRickshaw','WagonR'],m10=m=>Math.max(5,Math.round(m/10)*10)+' m';
// somebody will push it 14 m: go back along the road until that much is free in front of it. Less room: it starts sooner (e.room)
const roomy=(W,e)=>{const s=Math.sin(e.h),c=Math.cos(e.h);let best=[-1,0];for(let b=0;b<=24;b+=3){let r=-2;for(;r<20;r+=1.5){const x=e.x+s*(r-b),z=e.z+c*(r-b),y=W.height(x,z);if(y===null||W.collide({x,z},1.15,y+.5)||W.parked(x,z,1.9).length)break}if(r>best[0])best=[r,b];if(r>=20)break}e.x-=s*best[1];e.z-=c*best[1];e.room=best[0]};
// the stopped car of the street event, there before you come
export const stopped=(G,e)=>{const p=G.player,W=p.w,y=W.height(e.x,e.z);if(y===null)return null;roomy(W,e);const n=W.extra.length;p.park(e.type,{x:e.x,y:W.height(e.x,e.z)??y,z:e.z},e.h);const o=W.extra.at(-1);if(!o||W.extra.length===n&&n<40)return null;o.broken=1;o.need=Math.max(4,Math.min(14,e.room-3.5));return o};
export const takeAway=(G,o)=>{const W=G.player.w,i=W.extra.indexOf(o);if(i>=0){W.extra.splice(i,1);W.dirty=true}};
export const TYPE=()=>pick(TYPES);
export const Help=Job=>class extends Job{
  begin(){const J=this.J,G=this.G;this.tows=true;this.stopLabel='Stop helping';this.car=this.o.car;this.who=pick(WHO);this.left=420;this.start=0;if(!this.car)return this.done(false,{title:'The car is gone',lines:['Somebody else helped already.']});G.player.tow.moved=0;const t=this.place(160,420);if(!t)return this.done(false,{title:'No way through',lines:[]});this.to=t;this.r=t.r;J.hud.say(`${this.who}: It just stopped! Push me till it starts, or pull me to ${t.name}.`,5);this.aim()}
  aim(){const o=this.car;this.st='car';this.J.go({x:o.x,z:o.z},{way:false,ring:false,fixed:true,side:false,icon:'🔧',label:'The stopped car',color:COL.go,maxV:99,wait:1e9,on:()=>{}})}
  tick(dt){const J=this.J,G=this.G,o=this.car,T=G.player.tow,p=G.player.pos;if(!G.player.w.extra.includes(o))return this.done(false,{title:'The car is gone',lines:[]});if((this.left-=dt)<0)return this.done(false,{title:'It got late',lines:[`${this.who}: Never mind, my brother is coming.`]});
    const tied=T.o===o;if(tied&&this.st!=='go'){this.st='go';if(this.o.who){this.o.who.event=false;J.draw.leave(this.o.who);this.o.who=null}const r=J.way(this.r.end)||this.r;J.go(r,{side:false,icon:'🔧',label:this.to.name,color:COL.drop,r:9,maxV:3,wait:.4,on:()=>this.there()})}else if(!tied&&this.st==='go')this.aim();if(this.st==='car'&&J.goal){J.goal.x=o.x;J.goal.z=o.z}
    if(T.push&&T.last===o){const m=T.moved;const need=o.need||14;if(m>need*.45&&!this.cough){this.cough=1;J.hud.say(`${this.who}: Khut… khut… more! A little more!`,2.5);this.puff()}if(m>need){this.puff();G.emit('horn',null);return this.end_(60,'Dhanyabaad! She only needed a push.','It runs again!')}}
    const d=Math.hypot(o.x-p.x,o.z-p.z);J.hud.objective(this.st==='go'?{title:`Pull ${this.who} to ${this.to.name}`,sub:`${m10(J.togo)} · slowly in the bends`,time:Math.ceil(this.left)}:{title:'A stopped car',sub:d>25?m10(d):'Push from behind on foot, or stop a car just ahead of it and tie the rope',time:Math.ceil(this.left)})}
  puff(){const o=this.car,h=o.r+Math.PI/2,s=this.G.player.tow.spec(o).len/2;for(let i=0;i<2;i++)this.G.life?.puff?.(o.x-Math.sin(h)*s,o.y+.35,o.z-Math.cos(h)*s,'dust',6)}
  there(){if(this.G.player.tow.o!==this.car)return this.aim();this.G.player.tow.cut();this.end_(Math.round(110+this.r.metres*.2),'Right to the door! Chiya next time, on me.','Safe arrival')}
  end_(money,line,title){this.car.broken=0;this.G.emit('dropoff','person');const J=this.J;this.done(true,{title,money,again:()=>{const e=J.events.make('stuck');J.hud.say(e?'Another one has stopped, not far. See the map.':'All cars are running. For now.',3)},lines:[`${this.who}: ${line}`]})}
  end(){if(this.o.who){this.o.who.event=false;this.J.draw.leave(this.o.who);this.o.who=null}}
};
