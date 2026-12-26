// Things to do on foot without a job: chiya, momo, a bench, a bell, pigeons, namaste. And places that count as found when you get there.
import * as THREE from 'three';
import {season} from '../hours.js';
// what the seller has besides apples and bananas: winter, spring, monsoon, autumn
const FRUIT=[['जाडोको सुन्तला! A winter orange, sun included.'],['Litchi season. Your fingers are sticky and you are happy.','Sweet mango. The seller was not lying this time.'],['The last mangoes of the year. Hurry, says the seller. Every day.','A crisp pear, washed by the rain.'],['अम्बा, नुन र खुर्सानी! Guava with salt and chilli.']];
const pick=a=>a[Math.random()*a.length|0],wrap=a=>((a+Math.PI)%6.28319+6.28319)%6.28319-Math.PI,V=new THREE.Vector3;
// cost in rupees, pose, seconds, effect, what is said after
const EAT={
  tea:{cost:20,pose:'drink',fx:'calm',say:['Strong chiya, two sugars, zero regrets.','Tongue burned. Worth it.','The didi remembers how you like it. You have been here once.']},
  momo:{cost:60,pose:'eat',fx:'strong',say:['Ten momo, gone in one minute. Nobody saw.','The achar is winning.','You promised yourself only half a plate. Ha.']},
  panipuri:{cost:30,pose:'eat',fx:'strong',say:['One bite. No talking. Those are the rules.','Too spicy? You cried a little. It is fine.']},
  chatpate:{cost:30,pose:'eat',fx:'strong',say:['Chatpate in a paper cone. Lemon, chilli, no mercy.','Your nose is running and you want another one.']},
  juice:{cost:40,pose:'drink',fx:'strong',say:['Cold sugarcane. The Tarai heat gives up.','With lemon. Always with lemon.']},
  sweets:{cost:30,pose:'eat',fx:'strong',say:['Hot jeri. Your fingers are sticky until Friday.','One for now, one for the road. Both gone.']},
  fruitcart:{cost:30,pose:'eat',fx:'strong',get say(){return[...FRUIT[season()],'A banana and free advice about life.']}},
  vegcart:{cost:25,pose:'greet',fx:null,say:['Saag for dinner. Somebody at home will be proud.','You got one free chilli. You are a regular now.']},
  flowers:{cost:20,pose:'greet',fx:'lucky',say:['A marigold garland. Now you smell like Tihar.','Orange suits you, says the seller.']},
  newsstand:{cost:10,pose:'read',fx:null,say:['Headline: GOAT STILL MISSING. You know nothing about this.','Headline: BUTWAL HOT. Also yesterday.','The crossword is half done already. In pen.','Page two: “Road will be ready soon.” The same page as last year.']},
  shrine:{cost:0,pose:'bell',fx:'lucky',say:['Tinnng! That one went all the way to the hills.','You wish for green lights. Butwal has none. So it worked.','A quiet moment. Even the horns waited.']}};
// from the carts of the morning and the evening (food.js)
Object.assign(EAT,{
  corn:{cost:30,pose:'eat',fx:'strong',say:['पोलेको मकै, झरीमा! Rain on the umbrella, corn in the hand.','Salt, chili, lemon. Your teeth will remember it.','आगो पनि, मकै पनि! Warm hands are included.']},
  coffee:{cost:30,pose:'drink',fx:'calm',say:['पहिले कफी, अनि कुरा। First coffee, then talk.','More milk than coffee, more sugar than milk. Perfect.','आँखा खुल्यो! Your eyes are open now. Both of them.']},
  lassi:{cost:60,pose:'drink',fx:'calm',say:['बाक्लो लस्सी! So thick the straw gave up.','You have a white moustache now. Nobody will tell you.','मटकाको लस्सी, घरको याद। Clay cup, cold curd, no worries.']},
  lollipop:{cost:80,pose:'eat',fx:'strong',say:['चिकेन ललिपप! The only lollipop that needs a napkin.','पिरो भयो? फेरि एउटा! Too hot? One more, then.','Two for you. The dog under the cart is still hoping.']},
  sausage:{cost:50,pose:'eat',fx:'strong',say:['तातो ससेज! You burned your tongue and said "mitho".','One stick, two sauces, three drops on the shirt.','फु फु गर, अनि खाऊ। Blow first, then bite. Too late.']},
  springroll:{cost:50,pose:'eat',fx:'strong',say:['कुरुम कुरुम! The whole street heard that bite.','It is rolled, it is fried, it is gone.','भित्र के छ? बन्दा र विश्वास। Inside: cabbage and trust.']}});
EAT.teashop=EAT.tea;EAT.momoshop=EAT.momo;EAT.fruitshop={...EAT.fruitcart,cost:15,say:['A banana. The best snack that comes with its own wrapper.','Sweet and small, the local kind. You could eat six.']};
// where money changes hands: the seller answers (town_sound.js), G.emit('buy',{what,rs,x,z,o})
const BUY=new Set(['tea','teashop','momo','momoshop','sweets','fruitcart','fruitshop','panipuri','juice','coffee','corn','lassi','lollipop','sausage','springroll']);
const FX={calm:'Calm hands: passengers forgive more for 4 minutes.',strong:'Strong legs: faster cycling for 4 minutes.',lucky:'Lucky: 20% more pay for 4 minutes.'};
const SIT=['Nothing to do. Perfect.','You count nine scooters and one cow.','Bistarai. The town is not going anywhere.','A breeze from the Tinau. Free of charge.'],WAIT=['The bus comes in five minutes. It always comes in five minutes.','Two buses passed. Both were “full, but there is room”.'],
 HELLO=['Namaste, namaste!','Namaste! Sanchai?','Namaste bhai! Khana khayo?','Oho, namaste!','Namaste! Hot today, hai?','Namaste. Drive slowly!'],BIRDS=['They like you. They like anyone with corn.','One of them brought its whole family.','A pigeon looks at you with respect.'];
export class Street{
  constructor(J){this.J=J;this.G=J.G;this.t=0;this.fx={};this.busy=null;this.near=null;this.used=new Map;this.hi=new WeakMap;
    this.cup=new THREE.Mesh(new THREE.CylinderGeometry(.034,.027,.085,10),new THREE.MeshStandardMaterial({color:0xb5682a,roughness:.25}));this.bite=new THREE.Mesh(new THREE.SphereGeometry(.032,8,6).scale(1,.75,1),new THREE.MeshStandardMaterial({color:0xf1e3c4,roughness:.7}));this.paper=new THREE.Mesh(new THREE.PlaneGeometry(.52,.36),new THREE.MeshStandardMaterial({color:0xe9e6da,roughness:.95,side:THREE.DoubleSide}));for(const m of[this.cup,this.bite,this.paper]){m.visible=false;J.draw.group.add(m)}
    this.places=null}
  has(k){return(this.fx[k]||0)>this.J.t}
  // ---- places
  list(){const l=this.G.landmarks?.list;return l?.length?l:Array.isArray(this.G.places)?this.G.places:[]}
  count(){const l=this.list(),f=this.J.save.d.found;return[l.filter(p=>f.includes(p.id)).length,l.length]}
  seek(){const J=this.J,G=this.G,p=G.player.pos,f=J.save.d.found;if(J.air()||J.hold>0||!J.save.d.first&&(J.active?.K.id==='first'||J.began))return;for(const q of this.list()){if(f.includes(q.id)||Math.hypot(q.x-p.x,q.z-p.z)>(q.r||60))continue;f.push(q.id);const[n,total]=this.count(),all=n===total,m=all?500:25;J.save.d.xp+=all?120:15;J.pay(m);J.save.put();J.refresh();G.emit('found',{id:q.id,name:q.name,ne:q.ne,line:q.line,n,total});if(all)J.hud.say(`Every place found! You know Butwal now. Rs ${m}`,6);else if(!this.told){this.told=1;J.hud.say(`A new place! Rs ${m} for each one you find.`,4)}return}}
  // ---- small things
  tick(dt){const J=this.J,G=this.G,p=G.player;if((this.sT=(this.sT||0)-dt)<0){this.sT=.4;this.seek()}
    const b=this.busy;if(b){b.t+=dt;const c=G.ctl,go=Math.hypot(c.x,c.y)>.35||c.jump;if(go&&b.t>.6||p.mode!=='walk'||b.t>b.T||J.active&&!b.ok)this.end();else{p.v=p.vx=p.vz=0;if(b.h!==undefined)p.h+=wrap(b.h-p.h)*Math.min(1,8*dt);if(!b.said&&b.t>Math.min(b.T*.6,1.8)){b.said=true;b.done?.()}}return}
    if((this.oT=(this.oT||0)-dt)>0)return;this.oT=.2;this.offer(p.mode==='walk'&&!(G.ui?.steps&&!G.ui.quietTip)/* the first-minutes guide uses the same boards */&&!p.air&&Math.abs(p.v)<2.2&&!J.active&&J.hold<=0?this.find():null)}
  find(){const G=this.G,p=G.player.pos,s=Math.sin(G.player.h),c=Math.cos(G.player.h);let best=null,bd=1e9;const see=(o,x,z,R,w)=>{const dx=x-p.x,dz=z-p.z,d=Math.hypot(dx,dz);if(d>R)return;const q=d-(dx*s+dz*c)/(d+.1)*.5+w;if(q<bd){bd=q;best=o}};
    for(const o of G.life?.list||[]){if(Math.abs(o.x-p.x)>3||Math.abs(o.z-p.z)>3||Math.abs((o.y??p.y)-p.y)>2)continue;const seat=o.kind==='busstop'||o.kind==='citybench';if(seat||EAT[o.kind])see(o,o.x,o.z,2.1,0)}
    for(const o of G.crowd?.list||[]){if(o.y===undefined||Math.abs(o.x-p.x)>3||Math.abs(o.z-p.z)>3||o.state==='flee'||Math.abs(o.y-p.y)>2||(this.hi.get(o)||0)>this.J.t)continue;see(o,o.x,o.z,2.3,.6)}
    for(const o of G.life?.birds?.spots||[])if(o.on&&!o.up)see(o,o.x,o.z,8.5,4);return best}
  what(o){if(o.birds!==undefined||o.kind===undefined&&o.on!==undefined&&o.q!==undefined&&!o.a)return'birds';if(o.a)return'hi';return o.kind==='citybench'||o.kind==='busstop'?'sit':'eat'}
  offer(o){if(o===this.near)return;this.near=o;const J=this.J;if(!o)return J.hud.action('talk',null);const w=this.what(o);if(w==='birds')return J.hud.action('talk','Feed the pigeons',()=>this.feed(o));if(w==='hi')return J.hud.action('talk','Say namaste',()=>this.hello(o));if(w==='sit')return J.hud.action('talk',o.label||'Sit down',()=>this.sit(o));const e=EAT[o.kind],free=!e.cost||J.money<e.cost;J.hud.action('talk',(o.label||'Try it')+(e.cost?free?' (on the house)':`, Rs ${e.cost}`:''),()=>this.eat(o))}
  start(b){this.end();this.J.hud.action('talk',null);this.near=null;const p=this.G.player;p.v=p.vx=p.vz=0;p.rider?.blend?.(.3);this.busy={t:0,...b};if(p.rider)p.posing=(q,dt)=>this.pose(q,dt)}
  end(){const p=this.G.player;if(!this.busy)return;this.busy=null;p.posing=null;p.rider?.blend?.(.3);this.cup.visible=this.bite.visible=this.paper.visible=false;this.oT=.5}
  face(x,z){const p=this.G.player.pos;return Math.atan2(x-p.x,z-p.z)}
  eat(o){const J=this.J,e=EAT[o.kind],G=this.G;let f=G.player.h,d=2.2;for(const s of G.life?.stalls||[]){const q=Math.hypot(s.x-o.x,s.z-o.z);if(q<d){d=q;f=this.face(s.x,s.z)}}const rs=e.cost&&J.money>=e.cost?e.cost:0;if(rs)J.pay(-rs);if(o.shop)f=this.face(o.shop[0],o.shop[2]);if(o.at)f=this.face(o.at[0],o.at[1]);if(BUY.has(o.kind))G.emit('buy',{what:o.kind,rs,x:o.x,z:o.z,o});const key=o.kind==='shrine'?o.x+','+o.z:0;
    this.start({pose:e.pose,T:{drink:5.5,eat:3.6,read:5,bell:3,greet:1.8}[e.pose],h:f,done:()=>{const n=this.used.get(o)||0;this.used.set(o,n+1);J.hud.say(pick(e.say)+(e.fx?' '+FX[e.fx]:''),5);if(e.fx)this.boost(e.fx);if(!n){J.save.d.xp+=4;J.save.put();J.refresh()}if(key&&!n&&Math.random()<.5){const c=pick([5,10,20]);setTimeout(()=>{J.pay(c);J.hud.say(`A coin on the step. Rs ${c}. Finders keepers.`,3)},2600)}}});
    if(o.kind==='shrine'){this.busy.ring=.7;G.emit('ring',{x:o.x,z:o.z})}else G.emit(e.pose==='drink'?'sip':'eat',{x:o.x,z:o.z,kind:o.kind})}
  boost(k){this.fx[k]=this.J.t+240;if(k==='strong')this.J.legs(true)}
  sit(o){const bus=o.kind==='busstop';let h=o.h;if(h===undefined){const s=(this.G.life?.stalls||[]).find(s=>Math.hypot(s.x-o.x,s.z-o.z)<1);h=s?s.h:this.away(o)}const p=this.G.player;this.start({pose:'sit',T:600,h,back:bus?.95:.62,done:()=>{this.J.hud.say(pick(bus?WAIT:SIT),4);if(!this.used.get(o)){this.used.set(o,1);this.J.save.d.xp+=3;this.J.save.put()}this.boost('calm')}});p.place?.(o.x,o.z,h)}
  // which way a bench looks when nobody said: towards the road
  away(o){const n=this.G.graph.nearest(o.x,o.z);return n?Math.atan2(n.x-o.x,n.z-o.z):this.G.player.h}
  hello(o){const J=this.J;this.hi.set(o,J.t+45);this.start({pose:'greet',T:1.7,h:this.face(o.x,o.z),done:()=>{const t=pick(HELLO);if(o.state==='walk')o.look=2.5;const n=J.save.d.hi=(J.save.d.hi||0)+1;this.G.emit('greet',{x:o.x,y:o.y+1.95*(o.scale||1),z:o.z,text:t,who:o});J.save.d.xp+=1;if(n%10)J.save.put();else{J.pay(20);J.hud.say(`${n} people greeted. Somebody pays you a chiya: Rs 20`,3.5)}}})}
  feed(o){const J=this.J,p=this.G.player.pos,h=this.face(o.x,o.z);this.start({pose:'throw',T:2.6,h,done:()=>{const d=Math.hypot(o.x-p.x,o.z-p.z)||1,tx=o.x+(p.x-o.x)/d*2.2,tz=o.z+(p.z-o.z)/d*2.2;this.G.life.puff?.(tx,this.G.world.height(tx,tz)??p.y,tz,'dust',1);for(const b of this.G.life.birds.b)if(b.spot===o&&b.st==='peck'){b.h=Math.atan2(tx-b.x,tz-b.z)+(Math.random()-.5)*.5;b.go=.8;b.t=2.5}J.hud.say(pick(BIRDS),3.5);if(!this.used.get(o)){this.used.set(o,1);J.save.d.xp+=4;J.save.put()}}})}
  // ---- what the body does: called by the player while something is going on
  pose(p,dt){const b=this.busy;if(!b||b.pose==='sit'&&p.G.moves?.clips?.has('sitIn'))return false;const R=p.rider,H=R.hand,F=R.foot,t=b.t,q=Math.min(1,t/.35),set=(o,x,y,z)=>{o.L.set(x,y,z);o.R.set(-x,y,z)},T=p.tilt;T.rotation.set(0,0,0);T.position.set(0,0,0);R.hip.set(0,.95,0);R.lean=[0,.02,.02,.02,.03,0];R.knee.set(.1,.1,1);R.elbow.set(.5,-1,-.3);R.wrist.set(-.05,-.5,.6);R.grip=.45;R.toe=0;R.look=0;set(F,.11,.1,.02);H.L.set(.24,.88,.05);H.R.set(-.24,.88,.05);const br=Math.sin(t*1.8)*.006;R.hip.y+=br;
    if(b.pose==='drink'||b.pose==='eat'){const s=b.pose==='eat'?1.1:1.7,k=Math.max(0,Math.sin(t/s*3.1416*1.15))**1.5,m=b.pose==='eat'?this.bite:this.cup;H.R.set(-.14+.08*k,1.1+.36*k,.3-.09*k);H.L.set(.13,1.06,.27);R.elbow.set(.8,-.8,-.2);R.wrist.set(.35,.25,.5);R.lean[5]=b.pose==='drink'?-.16*k:.08*k;m.visible=true;V.copy(H.R).add(P.set(.03,.045,.085));T.updateWorldMatrix(true,false);m.position.copy(V.applyMatrix4(T.matrixWorld))}
    else if(b.pose==='greet'){const k=Math.min(1,t/.35)*Math.min(1,Math.max(0,b.T-t)/.3);set(H,.045+.2*(1-k),.9+.32*k,.06+.18*k);R.elbow.set(1,-.4,-.1);R.wrist.set(-.12,1,.15);R.grip=.05;R.lean=[.05*k,.08*k,.06*k,.04*k,.08*k,.14*k]}
    else if(b.pose==='bell'){const k=Math.min(1,t/.5),w=Math.sin(t*7)*.09*(t<1.6?1:0);if(t<1.7)H.R.set(-.2,.9+1.02*k,.1+.25*k+w);else{const g=Math.min(1,(t-1.7)/.35);set(H,.045,1.22,.24);R.wrist.set(-.12,1,.15);R.grip=.05*g;R.lean[5]=.18*g;R.elbow.set(1,-.4,-.1)}if(b.ring!==undefined&&t>b.ring){b.ring=t<1.3?t+.45:1e9;this.G.sound?.spatial?.('temple',p.pos.x+Math.sin(p.h),p.pos.z+Math.cos(p.h),.8,8,90)}}
    else if(b.pose==='read'){set(H,.2,1.18,.34);R.elbow.set(.9,-.8,0);R.wrist.set(-.1,.4,.6);R.lean[5]=.12;this.paper.visible=true;T.updateWorldMatrix(true,false);T.matrixWorld.decompose(this.paper.position,this.paper.quaternion,V);this.paper.position.copy(P.set(0,1.27,.42).applyMatrix4(T.matrixWorld));this.paper.rotateX(-.35)}
    else if(b.pose==='throw'){const k=(t%1.1)/1.1,a=Math.sin(Math.min(1,k*1.6)*3.1416);H.L.set(.13,1.02,.22);H.R.set(-.2,1+.12*a,.16+.42*a);R.lean[1]=.1*a;R.grip=1-a}
    else if(b.pose==='sit'){const k=q*q*(3-2*q),B=b.back;R.hip.set(0,.95-.42*k+br,-B*k);R.lean=[-.05*k,.0,.03,.05,.05,.02];set(F,.13,.1,.02-(B-.5)*k*.75);R.knee.set(.18,.5,1);H.L.set(.17,.68,.3-B);H.R.set(-.17,.68,.3-B);R.elbow.set(.7,-.7,-.3);R.wrist.set(-.1,-.3,1);R.look=Math.sin(t*.45)*.5*Math.min(1,t/3)}
    R.pose(dt);return true}
}
const P=new THREE.Vector3;
