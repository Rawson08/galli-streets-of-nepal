// The gas shop (a cage with cylinders by the road, a delivery rickshaw next to it) and the delivery jobs: gas cylinders, water jars, vegetable crates.
// Every stop is done by hand: get off, carry one to the door, bring the empty one back. A hard bump throws one off: it rolls away and can be picked up again.
import * as THREE from 'three';
import {pick,COL} from './lines.js';
import {wide} from './nav.js';
import {LOADS,alone,bedOf,cargo,gas,geo} from '../loads.js';
import {B} from '../life_props.js';
import {SPECS} from '../specs.js';
const m10=m=>m<1000?Math.max(5,Math.round(m/10)*10)+' m':(m/1000).toFixed(1)+' km',{sin,cos,hypot}=Math;
export const SHOP={x:20,z:118,dir:1,ne:'हरियाली ग्यास डिपो',en:'HARIYALI GAS DEPOT'};
// what differs between the three rounds
export const GOODS={
  gas:{what:'cylinder',take:'Take a cylinder',back:'the empty one',type:'ELoadCage',fits:t=>t==='ELoadCage'||t==='ELoadOpen',from:'the gas shop',load:'Shop boy: {n} full ones, tied. Slowly in the bends, dai, this thing has three wheels!',
    who:[['the tea shop','The tea was already waiting for you.'],['Laxmi aunty','Just in time. The dal is half cooked!'],['the hotel kitchen','Bring two next week. The guests eat like buffaloes.'],['the momo corner','No gas, no momo. You saved the evening!'],['Hajurba upstairs','You carried it all the way? Drink some water, babu.'],['the student room','We had only biscuits since yesterday.'],['Bishnu dai','Ramro! Here is the empty one, it weighs nothing.']],
    lost:['Clang! One cylinder rolls away behind you.','Tang, tang, tang… that was a cylinder.'],clang:.9},
  jars:{what:'jar',take:'Take a water jar',back:'the empty jar',type:'ELoadOpen',fits:t=>t==='ELoadOpen',from:'the water shop',load:'Shop boy: {n} jars, twenty litres each. Do not drink them on the way.',
    who:[['the barber','Water! Now I can wash somebody.'],['the bank guard','Upstairs? No, no. Here is fine.'],['the tea shop','Good water, good tea.'],['Krishna sir','The whole office is thirsty.'],['the phone shop boys','Put it there. We are watching a match.'],['the hotel kitchen','And the empty one goes back, please.']],
    lost:['Blub! A water jar jumps off.','A jar rolls away. It is faster than you.'],clang:.35},
  veg:{what:'crate',take:'Take a crate',back:'the empty crate',type:'ELoadTarp',fits:t=>t==='ELoadTarp'||t==='ELoadOpen',from:'the vegetable store',load:'Seller: {n} crates, fresh from the field. The tomatoes feel every hole.',
    who:[['the hotel kitchen','Beautiful cauliflower. Who is your farmer?'],['the momo corner','Cabbage! At last.'],['Suntali didi','So fresh. The soil is still on it.'],['the tea shop','Potatoes for the samosa. Dhanyabaad!'],['Gopal uncle','I only ordered onions. Never mind, I like it.']],
    lost:['A crate jumps off. Tomatoes everywhere!','Thud. That was the cauliflower.'],clang:.25}};
const LIST=Object.keys(GOODS);
// where the driver can reach the load from, seen from the middle of the vehicle
const tail=o=>({x:o.x-sin(o.h)*.9,z:o.z-cos(o.h)*.9});
export class GasShop{
  constructor(J){this.J=J;this.G=J.G;this.t=0;this.ok=null}
  // the cage, the cylinders in it and in front of it: one shape, one draw call; x along the road, z towards it
  build(){const L=this.G.life;if(this.o||!L?.mats?.[0]?.map)return!!this.o;const b=new B,S={col:0x5b6a63,rough:.6},C=[[0xb8241c],[0x1d4f9e]].map(([col])=>({col,rough:.42}));
    for(const x of[-1.2,0,1.2])for(const z of[-.42,.42])b.tube([x,0,z],[x,1.35,z],.022,S,4);for(const z of[-.42,.42])for(const y of[.12,.5,.9,1.33])b.tube([-1.2,y,z],[1.2,y,z],.014,S,3);for(const x of[-1.2,1.2])for(const y of[.12,.5,.9,1.33])b.tube([x,y,-.42],[x,y,.42],.014,S,3);
    for(let i=1;i<16;i++)if(i!==8)b.tube([-1.2+i*.15,.12,.42],[-1.2+i*.15,1.33,.42],.006,S,3);b.box(-1.27,1.35,-.5,2.54,.03,1.02,{col:0x8f9594,rough:.7,cell:'white'},null,'fkrltb');
    for(let i=0;i<12;i++)gas(b,-.98+(i%6)*.39,-.2+(i/6|0)*.38,C[i*7%5<3?0:1]);for(const[x,z,c]of[[-1.05,.78,0],[-.68,.84,0],[-.86,1.12,1],[.95,.86,1]])gas(b,x,z,C[c]);
    // the scale for weighing, a stool, two posts for the board
    b.box(.18,.0,.66,.42,.09,.42,{col:0x3d7a4d,rough:.6});b.tube([.39,.09,.70],[.39,.8,.70],.018,S,4);b.box(.27,.76,.67,.24,.2,.06,{col:0xe6e2d4,rough:.5});for(const x of[-1.2,1.2])b.tube([x,1.35,-.42],[x,2.62,-.42],.022,S,4);
    const o=this.o=new THREE.Group,m=new THREE.Mesh(geo([b.bake()]),L.mats[0]);m.castShadow=!this.G.q.low;m.receiveShadow=true;o.add(m);
    const c=document.createElement('canvas');c.width=512;c.height=112;const g=c.getContext('2d');g.fillStyle='#0f5a43';g.fillRect(0,0,512,112);g.strokeStyle='#f3d36a';g.lineWidth=4;g.strokeRect(6,6,500,100);g.textAlign='center';g.fillStyle='#fff6da';g.font='700 50px "Nirmala UI","Noto Sans Devanagari","Kohinoor Devanagari",sans-serif';g.fillText(SHOP.ne,256,62,470);g.fillStyle='#f3d36a';g.font='700 22px "Segoe UI",Roboto,sans-serif';g.fillText(SHOP.en,256,95,470);g.fillStyle='rgba(60,45,30,.10)';for(let i=0;i<40;i++)g.fillRect(i*37%512,i*53%112,3,14+i%9*4);
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;const s=new THREE.Mesh(new THREE.BoxGeometry(2.62,.58,.04),new THREE.MeshStandardMaterial({map:t,roughness:.6}));s.position.set(0,2.33,-.39);s.castShadow=!this.G.q.low;s.receiveShadow=true;o.add(s);this.sign=s;o.visible=false;this.J.draw.group.add(o);return true}
  // a free strip beside the road near the wanted place, once the street there is loaded
  settle(){const J=this.J,n=J.nav,W=this.G.world,q0=n.near(SHOP.x,SHOP.z,1);if(!q0)return false;const free=(x,z,r)=>{const y=W.height(x,z);if(y===null)return null;const q={x,z};W.collide(q,r,y+.6);return hypot(q.x-x,q.z-z)<.05&&!W.inside(x,y+1,z)&&!W.cliff(x,z,y)?y:null};
    for(let k=0;k<40;k++){const s=q0.s+(k&1?-1:1)*((k+1)>>1)*2.5;if(s<8||s>q0.e.len-8)continue;for(const d of[SHOP.dir,-SHOP.dir])for(const out of[7,6.5,6,5.5,5,4.6,4.2,3.8,3.4,2.9,2.4]){/* out = from the painted edge of the road to the middle of the rack: as close to the shops as it fits */
      const S=d>0?s:q0.e.len-s,w=wide(q0.e)/2,p=n.P(q0.e,S,d,w+out);if(W.height(p.x,p.z)===null)return false;let ok=1;const f=[sin(p.h),cos(p.h)],off=(x,z,m)=>{const r=n.near(x,z,0);return!r||r.d>wide(r.e)/2+m},at=(a,b)=>[p.x+f[0]*a+f[1]*b*side,p.z+f[1]*a-f[0]*b*side],e=n.P(q0.e,S,d,w),side=Math.sign((e.x-p.x)*f[1]-(e.z-p.z)*f[0])||1;
      for(const a of[-1.3,-.4,.5,1.3])for(const b of[-.45,.2,.9]){const[x,z]=at(a,b);if(free(x,z,.3)===null||!off(x,z,.3)){ok=0;break}}if(!ok)continue;
      const c=n.P(q0.e,S+4.2,d,w+1.4),g=n.P(q0.e,S,d);for(const a of[-1.5,0,1.5]){const x=c.x+sin(c.h)*a,z=c.z+cos(c.h)*a;if(free(x,z,.5)===null||!off(x,z,.6)){ok=0;break}}if(!ok)continue;
      this.at={x:p.x,z:p.z,h:p.h,y:W.height(p.x,p.z),cart:{x:c.x,z:c.z,h:c.h},ring:{x:g.x,z:g.z,h:g.h}};return true}}
    this.bad=true;return true}
  tick(dt){if((this.t-=dt)>0)return;this.t=.7;const P=this.G.player.pos,d=hypot(P.x-SHOP.x,P.z-SHOP.z),near=d<(this.G.q.low?110:170);if(!near||this.bad){if(this.o)this.o.visible=false;return}if(!this.at&&!this.settle()||this.bad)return;if(!this.build())return;const a=this.at,o=this.o,W=this.G.world;
    if(!o.visible){a.y=W.height(a.x,a.z)??a.y;o.position.set(a.x,a.y,a.z);o.rotation.y=a.h-Math.PI/2;o.visible=true;if(!this.box){this.box={x:a.x,y:a.y,z:a.z,c:cos(o.rotation.y),n:sin(o.rotation.y),hx:1.25,hz:.5};W.movers.add(this.box)}}
    // the shop's own rickshaw, unless the player has it on the road
    const mine=this.J.active?.K?.goods;if(!mine&&!W.extra.includes(this.cart)&&d>14&&this.G.player.type!=='ELoadCage'&&!W.extra.some(e=>hypot(e.x-a.cart.x,e.z-a.cart.z)<3.5)){this.G.player.park('ELoadCage',{x:a.cart.x,y:W.height(a.cart.x,a.cart.z)??a.y,z:a.cart.z},a.cart.h);const e=W.extra.at(-1);if(e?.type==='ELoadCage'){e.no=7;e.load=[0,12];this.cart=e}}}
}
export const Deliver=Job=>class extends Job{
  begin(){const J=this.J,g=this.g=GOODS[this.K.goods];this.k=LOADS.indexOf(this.K.goods);this.n=this.K.n||3+(Math.random()*3|0);this.stopLabel='Stop deliveries';this.full=0;this.empty=0;this.gone=0;this.i=0;this.lost=[];this.who=[];this.say=0;this.hand=null;this.st='shop';this.late=0;const s=J.gasShop?.at?.ring||SHOP,r=J.way(s);
    J.go(r||s,{icon:this.K.icon,label:this.K.goods==='gas'?'Hariyali Gas':g.from,color:COL.job,side:false,maxV:3,on:()=>this.load()})}
  get cart(){const P=this.G.player;if(P.spec?.load&&P.veh)return{x:P.pos.x,z:P.pos.z,h:P.h,me:true};const o=this.o1;return o&&this.G.world.extra.includes(o)?{x:o.x,z:o.z,h:o.r+Math.PI/2,o}:null}
  put(){const c=this.full+this.empty,P=this.G.player;P.load=[this.k,c];if(this.o1)this.o1.load=[this.k,c]}
  clang(v=1,o=this.G.player.pos){const G=this.G,g=this.K.goods;if(g==='veg')G.sound?.hit?.('wood',o,Math.min(1,.3*v),this.g.clang);else G.emit(g==='gas'?'cylinder':'jar',{x:o.x,z:o.z,force:Math.min(1,Math.max(.2,.65*v))})}   /* acts_sound.js plays them */
  load(){const J=this.J,P=this.G.player,S=J.gasShop;if(!(P.spec?.load&&this.g.fits(P.type))){const own=S?.cart&&this.G.world.extra.includes(S.cart)&&this.g.fits(S.cart.type)&&hypot(S.cart.x-P.pos.x,S.cart.z-P.pos.z)<14?S.cart:null;if(P.spec&&P.exit)P.exit();if(own&&P.enter(own));else if(!J.ride(['auto'],this.g.type,true))return this.done(false,{title:'No rickshaw today',lines:['Try again a little further along the road.']})}
    this.st='load';this.lt=.5;P.load=[this.k,0];J.go(null);J.hud.say(this.g.load.replace('{n}',this.n),4.5);this.G.emit('pickup','load')}
  next(){const J=this.J,b=90+20*this.i;if(this.i>=this.n||!this.full&&!this.hand&&!this.lost.length)return this.over();const /* the way of the rickshaw, not of him who stands beside it */r=J.nav.away(this.cart||this.pos(),b,b+130,1);if(!r)return this.over();this.r=r;const c=pick(this.g.who.filter(w=>!this.who.includes(w)))||pick(this.g.who);this.who.push(c);this.c=c;this.st='go';this.door=null;this.secs=J.nav.secs(r,'auto')*1.9+14;this.left=this.secs;
    this.drive()}
  drive(){const J=this.J,r=this.r;this.st='go';J.go(J.nav.route(this.cart||this.pos(),r.end,1)||r,{person:true,icon:this.K.icon,label:'For '+this.c[0],color:COL.drop,maxV:2.5,wait:.35,on:g=>this.there(g)})}
  // stopped at the place: where is the door? a few steps from the road, as far as the way is free
  there(g){const J=this.J,W=this.G.world;if(!this.door){const w=g.who&&g.who!==true?g.who:null,x=w?.x??g.sx??g.x,z=w?.z??g.sz??g.z;this.door={x,z,y:W.height(x,z)??g.y,p:w}}this.st='off';J.go(this.door,{way:false,fixed:true,side:false,r:1.7,beam:7,icon:'🚪',label:'The door of '+this.c[0],color:COL.drop,maxV:99,wait:.05,on:()=>this.hand==='full'&&this.give()});if(this.G.player.spec)J.hud.say(`${this.c[0][0].toUpperCase()+this.c[0].slice(1)}: Over here! Get off and bring it to me.`,3)}
  give(){const J=this.J;this.hand='empty';this.i++;this.i0=true;const t=Math.max(0,this.left),p=this.earn(28+this.r.metres*.14+(t>0?14:0));if(!t)this.late++;this.G.emit('dropoff','load');this.clang(.6);J.hud.say(`${this.c[1]}  + Rs ${p}`,3.6);this.st='back';this.aimCart(this.g.back)}
  aimCart(){const c=this.cart;if(!c)return;const t=tail(c);this.J.go({x:t.x,z:t.z},{way:false,fixed:true,side:false,r:1.9,ring:true,beam:5,icon:'🛺',label:'Your rickshaw',color:COL.go,maxV:99,wait:0,on:()=>this.hand&&this.store()})}
  store(){const J=this.J,h=this.hand;this.hand=null;J.draw.carry(null);if(h==='empty')this.empty++;else this.full++;this.put();this.clang();if(this.i0){this.i0=false;if(this.door?.p)J.draw.leave(this.door.p);this.next()}else if(this.st==='pick'){if(this.r&&this.door)this.there({...this.door,who:this.door.p});else this.drive()}}
  take(){if(this.hand||!this.full)return;this.hand='full';this.full--;this.put();this.J.draw.carry(this.K.goods);this.clang(.5);if(this.st==='off')this.G.emit('pickup','load')}
  // one flies off the bed
  drop(){const J=this.J,P=this.G.player;if(!this.full)return;this.full--;this.put();const f=sin(P.h),e=cos(P.h),s=Math.random()<.5?1:-1,W=this.G.world,x=P.pos.x-f*2.1+e*s*.3,z=P.pos.z-e*2.1-f*s*.3,m=J.draw.loose(this.K.goods);if(!m){this.gone++;return}
    this.lost.push({x,z,y:P.pos.y+.8,vx:f*P.v*.45+e*s*1.6,vz:e*P.v*.45-f*s*1.6,vy:1.4,a:0,h:P.h+Math.PI/2*s,m,t:0});this.clang(1.4);J.hud.say(pick(this.g.lost)+' Stop and pick it up.',3.4)}
  bump(v){if(!(this.st==='go'||this.st==='off')||!this.G.player.spec?.load||this.t0<1.2)return;if(v>5){this.t0=0;this.drop()}else if(v>2.4&&this.say<=0){this.say=5;this.clang(.8);this.J.hud.say(pick(['Clonk. Bistarai!','The rope holds. Just.','Something moved back there.']),2)}}
  roll(dt){const W=this.G.world;for(const c of this.lost){c.t+=dt;c.vy-=9.8*dt;c.y+=c.vy*dt;const g=W.height(c.x,c.z,c.y+.5)??c.y;if(c.y<g){c.y=g;if(c.vy<-1.2){this.clang(Math.min(1,-c.vy*.2),c);c.vy*=-.35}else c.vy=0}const v=hypot(c.vx,c.vz);if(v>.02){const q={x:c.x+c.vx*dt,z:c.z+c.vz*dt};if(W.collide(q,.2,c.y+.3)){c.vx*=-.3;c.vz*=-.3;this.clang(.4,c)}c.x=q.x;c.z=q.z;const k=Math.max(0,1-dt*(c.vy?0:1.1/Math.max(v,.4)));c.vx*=k;c.vz*=k;c.a+=v*dt/.155}
      const m=c.m;m.visible=true;const u=Math.min(1,c.t*3);m.position.set(c.x,c.y+.155*u,c.z);m.rotation.set(0,Math.atan2(c.vx||sin(c.h),c.vz||cos(c.h)),0);if(v>.05)c.h=m.rotation.y;else m.rotation.y=c.h;m.rotateZ(Math.PI/2*u);m.rotateY(-c.a);m.translateY(-.3*u)}}
  tick(dt){const J=this.J,P=this.G.player,W=this.G.world,g=this.g,foot=P.mode==='walk';this.say-=dt;this.t0=(this.t0??9)+dt;
    if(this.st==='shop')return J.hud.objective({title:`Drive to ${this.K.goods==='gas'?'Hariyali Gas':g.from}`,sub:m10(J.togo)});
    if(!foot&&P.spec?.load)this.o1=null;else if(!this.o1&&foot){const o=W.extra.at(-1);if(o&&SPECS[o.type]?.load&&hypot(o.x-P.pos.x,o.z-P.pos.z)<8){this.o1=o;o.load=[this.k,this.full+this.empty]}}
    if(this.st==='load'){P.load=[this.k,this.full];P.v*=1-Math.min(1,dt*6);if((this.lt-=dt)<0){this.lt=.55;this.full++;this.put();this.clang(.7);if(this.full>=this.n){this.next();J.hud.say(`Tied. First stop: ${this.c[0]}.`,3)}}return J.hud.objective({title:'Loading',sub:`${this.full} of ${this.n}`,bar:this.full/this.n})}
    this.roll(dt);if(this.left>-200)this.left-=dt;
    const c=this.cart;if(!c){if((this.away=(this.away||0)+dt)>4)return this.done(this.i>0,{title:'The rickshaw is gone',lines:['Somebody else needed it, it seems.']});return}this.away=0;P.load=[this.k,this.full+this.empty];
    // a full one that lies on the road
    const near=foot&&!this.hand?this.lost.find(q=>hypot(q.x-P.pos.x,q.z-P.pos.z)<1.7&&hypot(q.vx,q.vz)<.6):null,t=tail(c),at=foot&&hypot(t.x-P.pos.x,t.z-P.pos.z)<2.4;
    if(near)J.hud.action('next','Pick it up',()=>{const i=this.lost.indexOf(near);if(i<0||this.hand)return;J.draw.noLoose(near.m);this.lost.splice(i,1);this.hand='full';this.was=this.st;this.st='pick';J.draw.carry(this.K.goods);this.aimCart()});
    else if(foot&&!this.hand&&at&&this.full&&this.st==='off')J.hud.action('next',g.take,()=>this.take());else J.hud.action('next',null);
    // something is in the way: whoever waits there comes to meet him
    if(this.st==='off'&&this.hand==='full'&&foot){const d=hypot(P.pos.x-this.door.x,P.pos.z-this.door.z);this.meet=d<9?(this.meet||0)+dt*(d<4?2:1):0;if(this.meet>9){this.meet=0;return this.give()}}else this.meet=0;
    // walked on with nothing in the hands, or drove away from the door again
    if(this.st==='off'&&!foot&&this.door&&hypot(P.pos.x-this.door.x,P.pos.z-this.door.z)>22)this.drive();
    if(this.st==='off'&&!this.full&&!this.hand&&!this.lost.length)return this.over();
    const G=J.goal;if(G&&(this.st==='back'||this.st==='pick')){G.x=t.x;G.z=t.z;if(!foot&&this.hand){/* got in with it: it lies on the bed now */this.store();return}}
    const T={go:`${g.what[0].toUpperCase()+g.what.slice(1)} for ${this.c[0]}`,off:this.hand?'Carry it to the door':foot?at?g.take:'Go to the back of the rickshaw':'Get off, then carry it to the door',back:`Bring back ${g.back}`,pick:'Put it back on the rickshaw'}[this.st];
    J.hud.objective({title:T,sub:`${this.st==='go'?m10(J.togo)+' · ':''}stop ${Math.min(this.n,this.i+(this.st==='back'?0:1))} of ${this.n}${this.lost.length?' · '+this.lost.length+' on the road':''}`,...(this.st==='go'||this.st==='off'?{time:Math.max(0,Math.ceil(this.left))}:{})})}
  rings(L,mk){for(const c of this.lost)L.push({x:c.x,y:c.y,z:c.z,r:.7,color:COL.go,beam:3}),mk.push({x:c.x,z:c.z,icon:this.K.icon,color:COL.go,label:'It rolled away'})}
  over(){const n=this.n,lost=n-this.i,s=lost?lost>1?1:2:this.late?2:3,rec=this.star(this.K.id,s);this.done(true,{title:s===3?'All at the door!':'Round finished',stars:s,medal:['bronze','silver','gold'][s-1],lines:[`${this.i} of ${n} delivered by hand`,lost?`${lost} left on the road`:'Nothing lost',...(this.late?[`${this.late} time${this.late>1?'s':''} late`]:[]),...(s<3?['Three stars: all of them, and in time']:rec?['Best yet!']:[])]})}
  quit(){if(!this.i)return false;this.done(true,{title:'Stopped early',lines:[`${this.i} of ${this.n} delivered`],xp:10});return true}
  end(){const J=this.J,P=this.G.player;P.load=null;if(this.o1)this.o1.load=null;for(const c of this.lost)J.draw.noLoose(c.m);this.lost=[];if(this.door?.p)J.draw.leave(this.door.p);J.draw.carry(null)}
};
// three wheels and a high load: too fast round a bend and it goes over. Works for every e-rickshaw, with or without a job
export class Lean{
  constructor(J){this.J=J;this.t=0;this.say=0}
  tick(dt){const J=this.J,P=J.G.player,s=P.spec,r=P.crash?.roll;this.say-=dt;if(!s?.tippy||!r||r.a||P.air){this.t=0;return}const lat=J.feel.lat,L=s.load?P.load?.[1]===0?5.6:4.9:5.5,o=Math.abs(lat)-L;this.t=Math.max(0,this.t+(o>0?1+o*.6:-2.5)*dt);if(this.t>.22&&this.say<0){this.say=6;J.hud.say('One wheel is in the air. Slower round the bend!',2)}if(this.t>.62){this.t=0;r.trip(-Math.sign(lat)*20);J.active?.over_?.()}}
}
