// Riders who really race you: solid bikes with people on them, drawn with the traffic. They follow the course of the race,
// go round people and vehicles, brake for corners, wait a little when far ahead and ride a bit harder when behind.
import {Vehicle} from './traffic.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,wrap=a=>a-6.283185*Math.round(a/6.283185),pick=a=>a[Math.random()*a.length|0],LANES=[0,.8,-.8,1.6,-1.6,2.5,-2.5];
const HI=['Ready? Bistari na!','Loser buys the chiya!','See you at the flag!'],WON=['Chito, chito! Next time you get me.','I win! The chiya is on you.','Good ride, saathi!'],LOST=['Oho, you are fast! Chiya is on me.','Well done, saathi! Again tomorrow?','My chain slipped. I swear.'],PASS=['Hey! Wait for me!','Arey, so fast!'];
export class Rivals{
  constructor(G){this.G=G;this.list=[];this.a=[0,0];this.b=[0,0];this.c=[0,0];this.t=0}
  // who: [name, look, colour, how fast (1 = the finish time in secs)]
  start(race,pts,type,secs,who){this.stop();this.race=race;const n=pts.length,cum=this.cum=[0];this.pts=pts;for(let i=1;i<n;i++)cum.push(cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));this.L=cum[n-1];this.me=0;this.mi=1;this.going=false;this.done=0;this.secs=secs;
    who.forEach(([name,look,col,k],i)=>{const v=new Vehicle(type);v.rival=name;v.who=look;v.riders=1;v.pr=col[0];v.pg=col[1];v.pb=col[2];v.d=2.6+i*2.2;v.i=1;v.o=v.want=i%2?-1.1:1.1;v.pace0=this.L/(secs*k);v.top=v.pace0;v.end=0;v.say=2+i*3;v.think=i*5;v.lim=99;v.lead=9-i*7;v.acc=0;v.was=0;v.y=v.yf=v.yr=null;this.list.push(v);this.pose(v,1)})}
  stop(){this.list.length=0;this.race=null}
  // point of the course d metres from the start
  at(d,v,o){const P=this.pts,c=this.cum,n=c.length-1;let i=v?v.i:1;while(i<n&&c[i]<d)i++;while(i>1&&c[i-1]>d)i--;if(v)v.i=i;const a=P[i-1],b=P[i],t=(d-c[i-1])/(c[i]-c[i-1]||1);o[0]=a[0]+(b[0]-a[0])*Math.max(0,t);o[1]=a[1]+(b[1]-a[1])*Math.max(0,t);return o}
  // where it stands on the road: corners are cut a little round
  pose(v,dt){const A=this.at(v.d-1.6,v,this.a),B=this.at(v.d+1.6,v,this.b),C=this.at(v.d,v,this.c),h=Math.atan2(B[0]-A[0],B[1]-A[1]),s=Math.sin(h),c=Math.cos(h);v.ph=h;const x=(A[0]+B[0])/4+C[0]/2+c*v.o,z=(A[1]+B[1])/4+C[1]/2-s*v.o,dx=x-v.x,dz=z-v.z,m=Math.hypot(dx,dz),to=v.v>.8&&m>.004&&m<3?Math.atan2(dx,dz):h,dh=wrap(to-v.h)*Math.min(1,dt*9);v.h=wrap(v.h+dh);v.yaw=v.yaw?v.yaw+(dh/dt-v.yaw)*Math.min(1,dt*6):0;v.x=x;v.z=z;v.fx=Math.sin(v.h);v.fz=Math.cos(v.h)}
  // the player's place along the course
  mine(){const p=this.G.player.pos,P=this.pts,c=this.cum;let best=1e9,n=this.mi;for(let i=Math.max(1,this.mi-3),e=Math.min(P.length-1,this.mi+8);i<=e;i++){const a=P[i-1],b=P[i],dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz||1,t=clamp(((p.x-a[0])*dx+(p.z-a[1])*dz)/l,0,1),d=(p.x-a[0]-dx*t)**2+(p.z-a[1]-dz*t)**2;if(d<best){best=d;n=i;this.me=c[i-1]+Math.sqrt(l)*t}}this.mi=n}
  tick(dt){const L=this.list;if(!L.length)return;const G=this.G,R=this.race,on=G.jobs?.active===R,p=G.player;this.t+=dt;
    if(on&&R.state!=='go'&&!this.going)return;if(!this.going&&on){this.going=true;for(const v of L)v.v=.5}if(this.t>.1){this.t=0;this.mine()}
    for(let k=L.length;k--;){const v=L[k];if(!on&&Math.hypot(v.x-p.pos.x,v.z-p.pos.z)>70){L.splice(k,1);continue}
      if(!this.going)continue;const left=this.L-v.d;if((v.think-=1)<0){v.think=6;this.plan(v,left)}
      let top=v.end?0:v.top;if(left<8)top=Math.min(top,1+left*.9);top=Math.min(top,v.lim);const acc=clamp((top-v.v)*2.2,-5.5,v.type==='bike'?1.5:2.8);v.v=Math.max(0,v.v+acc*dt);v.acc=acc;v.braking=acc<-1.2;v.spin+=v.v*dt;{const s=Math.sin(v.ph),c=Math.cos(v.ph),dx=p.pos.x-v.x,dz=p.pos.z-v.z,a=dx*s+dz*c,l=dx*c-dz*s,w=.42+(p.spec?.wid||.7)/2;if(Math.abs(a)<1.9&&Math.abs(l)<w){if(a>.9)v.v=Math.min(v.v,Math.max(0,p.v-.6));else v.o-=Math.sign(l||1)*Math.min(w-Math.abs(l),2.4*dt)}}v.d=Math.min(this.L,v.d+v.v*dt);v.o+=clamp(v.want-v.o,-1,1)*Math.min(1,v.v/2)*(1.2+v.v*.13)*dt;
      if(v.v>0)this.pose(v,dt);if(left<.6&&!v.end){v.end=++this.done;v.v=0;v.say=.8;v.line=on?WON:LOST}
      if(v.say>0&&(v.say-=dt)<=0)this.talk(v,v.line||HI)}}
  // ten times a second: how fast, and on which side
  plan(v,left){const G=this.G,p=G.player,gap=v.d-this.me,early=v.d<this.L*.62;v.top=v.pace0*(early?1+clamp((v.lead-gap)*.02,-.22,.15):.95-Math.min(.17,Math.max(0,gap-9)*.007));   // leads at first, then gets tired
    if(v.was>1&&gap<-1&&!v.end&&v.say<=0&&Math.random()<.6){v.say=.3;v.line=PASS}v.was=gap;
    // corners in the next metres
    let lim=99;const A=this.a,B=this.b;this.at(v.d,v,A);let h0=v.ph;for(let k=1;k<=3;k++){this.at(v.d+k*4,v,B);const h=Math.atan2(B[0]-A[0],B[1]-A[1]),t=Math.abs(wrap(h-h0));if(t>.12&&v.d+k*4<this.L)lim=Math.min(lim,Math.sqrt((v.type==='bike'?3:4.2)*4/t)+(k-1)*1.4);h0=h;A[0]=B[0];A[1]=B[1]}v.lim=Math.max(2.2,lim);
    const s=Math.sin(v.ph),c=Math.cos(v.ph),W=G.crowd.w;let best=0,bc=1e9,slow=99;
    for(const o of LANES){let cost=Math.abs(o)*.6+Math.abs(o-v.want)*.5,sl=99;const q=this.c;for(const f of[1.5,4,7]){this.at(v.d+f,v,q);const n=this.tmp??={x:0,z:0};n.x=q[0]+c*o;n.z=q[1]-s*o;if(W.collide(n,.42,v.y+.5)){cost+=o?20:12;break}}
      const see=(x,z,vs,hl,hw,w)=>{const dx=x-v.x,dz=z-v.z,a=dx*s+dz*c,close=v.v-vs;if(a<-1.2-hl-Math.max(0,-close)*.8||a>hl+2.5+Math.max(0,close)*1.7||Math.abs(dx*c-dz*s-(o-v.o))>hw+.5)return;if(close<=0&&a>hl+1.5||w===5&&a<0)return;cost+=w*(1.6-Math.min(1,a/14));if(a>hl)sl=Math.min(sl,Math.max(.6,vs)+Math.max(0,a-hl-1.3)*.7)};
      for(const t of G.traffic?.list||[])if(Math.abs(t.x-v.x)+Math.abs(t.z-v.z)<34)see(t.x,t.z,t.v*Math.cos(t.h-v.ph),t.hl,t.hw,9);for(const t of this.list)if(t!==v)see(t.x,t.z,t.v,.9,.35,5);for(const t of G.crowd.list)if(Math.abs(t.x-v.x)+Math.abs(t.z-v.z)<16)see(t.x,t.z,0,.3,.3,6);see(p.pos.x,p.pos.z,p.v*Math.cos(p.h-v.ph),(p.spec?.len||1.8)/2,(p.spec?.wid||.7)/2,8);
      if(cost<bc){bc=cost;best=o;slow=sl}}v.want=best;if(slow<v.lim)v.lim=slow}
  talk(v,L){v.say=0;if(v.y!==null)this.G.crowd.say({get x(){return v.x},get y(){return v.y},get z(){return v.z},scale:1},pick(L))}
  // [place of the player, text about the nearest rider]
  standing(){let n=1,b=null,m=1e9;for(const v of this.list){const g=v.end?1e3:v.d-this.me;if(g>0)n++;const a=Math.abs(v.d-this.me);if(a<m){m=a;b=v}}if(!b)return null;const g=Math.round(b.d-this.me);return[n,b.end?`${b.rival} is at the flag`:Math.abs(g)<2?`Side by side with ${b.rival}`:`${b.rival} ${Math.abs(g)} m ${g>0?'ahead':'behind'}`]}
  // the player crossed the line: his place, and what they say
  result(){const L=this.list,ahead=L.filter(v=>v.end),n=ahead.length+1;for(const v of L)if(!v.end){v.line=LOST;v.say=2.2}if(!L.length)return null;return{n,text:n===1?`You beat ${L.map(v=>v.rival).join(' and ')}`:`${ahead.map(v=>v.rival).join(' and ')} got there first. You came ${n===2?'second':'third'}.`}}
  marks(mk){for(const v of this.list)mk.push({x:v.x,z:v.z,icon:'flag',color:'#ff7ad9',label:v.rival,id:'rv'+v.id,small:true})}
  // called by the traffic while it draws
  draw(D,dt){this.show(D,dt);this.G.kidbikes?.draw(D,dt)}
  show(D,dt){const w=this.G.world,c=this.G.cam.position;for(const v of this.list){const b=v.spec.base/2,yf=w.height(v.x+v.fx*b,v.z+v.fz*b,v.yf===null?undefined:v.yf+.5),yr=w.height(v.x-v.fx*b,v.z-v.fz*b,v.yr===null?undefined:v.yr+.5);if(yf!==null)v.yf=v.yf===null||Math.abs(yf-v.yf)>.8?yf:v.yf+(yf-v.yf)*Math.min(1,14*dt);if(yr!==null)v.yr=v.yr===null||Math.abs(yr-v.yr)>.8?yr:v.yr+(yr-v.yr)*Math.min(1,14*dt);v.seen=v.yf!==null&&v.yr!==null;if(!v.seen)continue;v.y=(v.yf+v.yr)/2;v.pitch=Math.atan2(v.yf-v.yr,b*2);v.roll+=(clamp(-Math.atan(v.v*(v.yaw||0)/9.8),-.5,.5)-v.roll)*Math.min(1,7*dt);D.put(v,Math.hypot(v.x-c.x,v.z-c.z))}}
}
