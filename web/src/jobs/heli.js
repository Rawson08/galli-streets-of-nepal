// Two jobs with the helicopter (src/heli.js): fetch somebody from an island in the Tinau, and show Butwal to two tourists.
import {pick,COL} from './lines.js';
import {PAD} from '../heli.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,m10=m=>m<1000?Math.max(5,Math.round(m/10)*10)+' m':(m/1000).toFixed(1)+' km',SKY='#5cc8ff';
class Flight{
  constructor(J,K,o){this.J=J;this.G=J.G;this.K=K;this.o=o;this.noTrail=true;this.soft=true;this.t=0;this.say=0;this.H=J.G.heli}
  // to the pad and in, unless he sits in it already
  async begin(){const H=this.H;this.stage='board';this.stopLabel='Stop';if(H.flying&&!H.fail){H.off();H.hp=1;this.G.player.dmg.s.hp=1;return this.go()}await H.fetch();if(this.J.active!==this)return;if(!H.flying){this.J.hud.say('The helicopter did not come. Try again.',3);return this.J.stop(false)}this.go()}
  star(n){const s=this.J.save.d.stars;if(n>(s[this.K.id]||0)){s[this.K.id]=n;return true}return false}
  mark(x,z,o){const g=this.J.go({x,z,h:0},{r:o.r||6,fixed:true,way:false,side:false,maxV:999,wait:1e9,beam:60,...o});if(o.y!==undefined)g.y=o.y;return g}
  home(){return this.mark(PAD.x,PAD.z,{icon:'🚁',label:'Helipad, Hospital yard',color:COL.drop,r:PAD.r})}
  far(g){const p=this.G.player.pos;return Math.hypot(p.x-g.x,p.z-g.z)}
  line(t,s=3.2){if(this.say>0)return false;this.say=s;this.J.hud.say(t,s);return true}
  // the machine is his no more: he jumped out, or it has to be mended
  gone(){const H=this.H;if(this.stage==='board')return false;if(H.fail>0&&H.down){this.J.finish(false,{title:'Down in one piece',lines:['The helicopter is resting. Everybody is fine.','Keep away from walls and wires.']});return true}if(!H.flying){this.J.finish(false,{title:'And who flies now?',lines:['The helicopter went home without its pilot.']});return true}return false}
  end(){this.H.off();this.H.rope.visible=false;this.a?.free();this.a=null}
}
Flight.prototype.heli=true;
// islands of sand and stones between the arms of the river, looked up in the real river bed
const SAND=[[-310,-150],[-339,-85],[-211,485],[-236,265],[-198,545]];
const LOST=[{who:'Bishal',ask:'Bishal: Dai! I only came for one fish! Now the river is on both sides!',up:'Bishal: I still have the fish! Look! Oh. I had the fish.',end:'Bishal: Dhanyabaad! Please do not tell my aama. She will know anyway.'},
  {who:'Nirmala didi',ask:'Nirmala didi: Bhai! My washing floated away and I went after it!',up:'Nirmala didi: Careful with the basket! These are my good curtains!',end:'Nirmala didi: The curtains are dry already. Best machine I ever sat in!'},
  {who:'Suman',ask:'Suman: I wanted one photo of the sunset. One! Now my feet are fish food.',up:'Suman: Wait, wait, one selfie. La, now you can pull.',end:'Suman: 214 new photos. All of them are your helicopter. Dhanyabaad!'}];
export class Rescue extends Flight{
  go(){this.c=pick(LOST);const l=SAND.filter(s=>s!==this.J.lastSand);[this.x,this.z]=this.J.lastSand=pick(l);this.stage='fly';this.w=0;this.t=0;this.mark(this.x,this.z,{icon:'🆘',label:this.c.who+' on the island',color:COL.job,r:5});this.J.hud.say('Radio: Galli Air, somebody is stuck on an island in the Tinau! The hospital is ready.',4.5)}
  tick(dt){const J=this.J,H=this.H,p=this.G.player;this.say-=dt;if(this.gone())return;if(this.stage==='board')return J.hud.objective({title:'To the helipad',sub:'One moment'});this.t+=dt;const g=J.goal,d=this.far(g);
    if(this.stage==='fly'||this.stage==='winch'){const y=g.y;if(!this.a&&y!=null){const a=this.a=J.draw.actor('wave');if(a)a.set(this.x,y,this.z,0)}if(this.a&&this.stage==='fly')this.a.set(this.x,y,this.z,Math.atan2(p.pos.x-this.x,p.pos.z-this.z));
      if(d<120&&!this.told){this.told=true;this.line(this.c.ask,4)}const up=y==null?99:p.pos.y-y,sp=Math.hypot(H.vx,H.vz),near=d<4.6;
      if(H.down&&d<17&&y!=null){/* landed beside him: he walks over */this.stage='walk';this.w=0;this.fx=this.x;this.fz=this.z;return}
      if(d<13&&up<32&&!H.down)this.peek(true);else if(d>22)this.peek(false);
      const ok=near&&up>3&&up<17&&sp<4;if(ok){this.stage='winch';const w0=this.w;this.w=Math.min(1,this.w+dt/6.5);if(w0<.35&&this.w>=.35){this.G.emit('pickup','person');this.a?.play('sit');this.line('He has the hook! Hold it steady.'.replace('He has',this.c.who+' has'),2.2)}if(this.w>=1)return this.aboard()}else{if(this.w<.35)this.w=Math.max(0,this.w-dt*.4);this.stage='fly'}
      J.hud.objective({title:d>45?`Fly to ${this.c.who}`:ok?'Winch: hold it steady':up>17&&near?'Lower: under 17 m':'Hover over the ring, or land beside it',sub:d>12?`${m10(d)} · ${Math.round(up)} m up`:`${Math.round(Math.max(0,up))} m up`,...(this.w>.01?{bar:this.w}:{})});return}
    if(this.stage==='walk'){this.w+=dt/2.6;const s=Math.sin(p.h),c=Math.cos(p.h),X=p.pos.x+c*1.6,Z=p.pos.z-s*1.6,k=Math.min(1,this.w),x=this.fx+(X-this.fx)*k,z=this.fz+(Z-this.fz)*k;this.a?.play('run');this.a?.set(x,this.G.world.height(x,z)??p.pos.y,z,Math.atan2(X-this.fx,Z-this.fz));J.hud.objective({title:'Stay on the ground',sub:`${this.c.who} is coming`});if(!H.down){this.stage='fly';this.x=x;this.z=z;J.goal.x=x;J.goal.z=z;return}if(k>=1)this.aboard();return}
    J.hud.objective({title:`Take ${this.c.who} to the Hospital`,sub:H.down&&d<PAD.r+2?'Landed':`${m10(d)} · land on the H`});if(H.down&&d<PAD.r+2)this.over()}
  // close above him the picture looks straight down by itself, once; whoever changes it back is left alone
  peek(on){const c=this.G.camera;if(on){if(this.old||this.peeked||c.view==='down'||c.view==='first')return;this.old=c.view;this.peeked=true;c.view='down';c.first=true}else if(this.old){if(c.view==='down'){c.view=this.old;c.first=true}this.old=null}}
  end(){this.peek(false);super.end()}
  aboard(){const H=this.H,a=this.a;this.a=null;this.stage0=this.stage;this.stage='back';H.rope.visible=false;if(a){H.seat(0,a)}this.G.emit('pickup','person');this.say=0;this.line(this.stage0==='walk'?`${this.c.who}: ${pick(['You landed on MY island! It is yours now.','I ran like the bus was leaving!','A door-to-door helicopter! Dhanyabaad!'])}`:this.c.up,4);this.peek(false);this.bumps=H.hits||0;this.home()}
  frame(){const H=this.H,r=H.rope,p=this.G.player,on=this.stage==='winch'||this.stage==='fly'&&this.w>0;r.visible=on;if(!on||!H.flying)return;const s=Math.sin(p.visH),c=Math.cos(p.visH),x=p.vis.x-c*1.02+s*.1,z=p.vis.z+s*1.02+c*.1,y=p.vis.y+2.17,g=(this.J.goal?.y??p.vis.y-8)+1.55,k=this.w,L=k<.35?(y-g)*Math.min(1,k/.3):(y-g)*(1-(k-.35)/.65)+.9*((k-.35)/.65),t=this.t*1.7,sw=Math.min(.25,L*.02);
    r.position.set(x,y,z);r.scale.y=Math.max(.1,L);r.rotation.set(Math.sin(t)*sw*.4,0,Math.cos(t*.8)*sw*.4);if(k>=.35&&this.a)this.a.set(x+Math.sin(r.rotation.z)*L,y-L-1.25,z-Math.sin(r.rotation.x)*L,this.t*.7)}
  bump(v){if(this.stage==='back'&&v>2)this.line(pick([`${this.c.who}: The river was calmer!`,`${this.c.who}: Was that a house? That was a house.`]),2.4)}
  over(){const H=this.H,t=this.t,b=H.hits||0,s=t<150&&!b?3:t<230?2:1,rec=this.star(s);this.G.emit('dropoff','person');this.J.finish(true,{title:s===3?'Flown like a hawk!':s===2?'Safe on the ground':'They arrived. Dry. Mostly.',stars:s,money:110+30*s,lines:[this.c.end,`${Math.floor(t/60)}:${String(Math.floor(t%60)).padStart(2,'0')} from call to Hospital${b?`, ${b} knock${b>1?'s':''}`:', not one knock'}`,...(s<3?['Three stars: under 2:30, no knocks']:rec?['Best yet!']:[])]})}
}
const SIGHTS=[{id:'tinau_bridge',n:'the Tinau bridge',s:['That river comes all the way from the hills!','A bus on the bridge! From here it is a toy!']},{id:'traffic_chowk',n:'Traffic Chowk',s:['Who has the right of way there? Everybody?','I count nine horns. No, ten.']},{id:'golpark',n:'Golpark',s:['So round! And nobody goes round it!','Somebody down there is selling momo. I can feel it.']},{id:'fulbari',n:'the park across the river',s:['So green! Can we have a picnic from up here?','I see a picnic. They see us. They hide the food.']},{id:'hatbazar',n:'Hatbazar',s:['Cauliflowers! From above they look like clouds!','So many umbrellas. Is it raining upwards?']},{id:'mahendra_chowk',n:'Mahendra Chowk',s:['Look, a cow is directing the traffic!','Everybody waves! Or they want their hats back.']}];
const TOUR=['Emma','Lukas','Yuki','Mateo','Chloe','Arjun'],SHAKY=['My stomach is still at the last corner.','Is this the smooth one? I paid for the smooth one.','I just met my breakfast again.'],EASY=['Smooth! Like a tea house chair.','I did not spill one drop of chiya.'],SLOW=['A little slower? My camera only sees soup.','That was a very quick chowk.'];
export class Tour extends Flight{
  go(){const J=this.J,H=this.H,l=SIGHTS.filter(s=>this.G.places.some(p=>p.id===s.id)).sort(()=>Math.random()-.5).slice(0,3);this.l=l;const n=TOUR.slice().sort(()=>Math.random()-.5);this.n=[n[0],n[1]];this.i=0;this.joy=100;this.look=0;this.t=0;this.stage='fly';for(let i=0;i<2;i++){const a=J.draw.actor('sit');if(a)H.seat(i,a)}this.G.emit('pickup','person');
    // a round that does not cross itself: the nearest one first
    let a=PAD;for(let i=0;i<l.length;i++){let b=i,d=1e9;for(let k=i;k<l.length;k++){const q=this.at(l[k]),e=Math.hypot(q.x-a.x,q.z-a.z);if(e<d){d=e;b=k}}[l[i],l[b]]=[l[b],l[i]];a=this.at(l[i])}J.hud.say(`${this.n[0]}: Three places, dai, and please fly like butter!`,4.5);this.next()}
  at(s){return this.G.places.find(p=>p.id===s.id)}
  next(){const s=this.l[this.i],q=this.at(s);this.look=0;this.s=s;this.fast=false;this.mark(q.x,q.z,{icon:'📷',label:s.n[0].toUpperCase()+s.n.slice(1),color:SKY,r:26,beam:120})}
  tick(dt){const J=this.J,H=this.H,p=this.G.player;this.say-=dt;if(this.gone())return;if(this.stage==='board')return J.hud.objective({title:'To the helipad',sub:'One moment'});this.t+=dt;const g=J.goal,d=this.far(g),v=Math.abs(p.v),r=H.down?0:H.rough;
    // how it feels on the back seat: leaning a lot, hard starts and stops, dropping
    if(r>.82){this.joy=Math.max(0,this.joy-dt*(r-.7)*13);this.calm=0;if(r>1.05)this.line(`${pick(this.n)}: ${pick(SHAKY)}`,4.5)}else{this.joy=Math.min(100,this.joy+dt*.55);if(!H.down&&(this.calm=(this.calm||0)+dt)>16){this.calm=0;this.line(`${pick(this.n)}: ${pick(EASY)}`,3)}}
    const mood=this.joy>80?'😀 butter':this.joy>55?'🙂 fine':this.joy>28?'😬 bumpy':'🤢 oh no';
    if(this.stage==='fly'){const h=p.pos.y-(g.y??H.g),on=d<75&&h>18&&h<230,ok=on&&v<27;if(on&&!ok&&!this.fast){this.fast=true;this.line(`${pick(this.n)}: ${pick(SLOW)}`,3)}if(ok){this.look+=dt/4.5;if(this.look>=1){J.hud.say(`${this.n[this.i%2]}: ${pick(this.s.s)}`,4);this.say=4;this.G.emit('dropoff','photo');this.G.sound?.shot?.('coin',.3,1.2);if(++this.i<3)return this.next();this.stage='back';return this.home()}}
      J.hud.objective({title:ok?`Hold it here: ${this.s.n}`:on?'Slower, under 100 km/h':`${this.i+1} of 3: fly over ${this.s.n}`,sub:`${d>75?m10(d)+' · ':h<18?'higher · ':''}${mood}`,bar:ok||this.look>0?this.look:this.joy/100});return}
    J.hud.objective({title:'Back to the helipad, softly',sub:`${m10(d)} · ${mood}`,bar:this.joy/100});if(H.down&&d<PAD.r+2){if(H.soft>2)this.joy=Math.max(0,this.joy-12);else if(H.soft<1.3)this.joy=Math.min(100,this.joy+5);this.over()}}
  bump(v){if(v>1.5&&this.stage!=='board'){this.joy=Math.max(0,this.joy-9-v*2);this.line(`${pick(this.n)}: ${pick(['Was that part of the tour?','I felt that in my camera.'])}`,2.6)}}
  over(){const j=Math.round(this.joy),s=j>=80?3:j>=50?2:1,rec=this.star(s);this.J.finish(true,{title:s===3?'Flew like butter!':s===2?'Lovely tour':'They will remember it',stars:s,money:70+Math.round(j*1.1),lines:[`${this.n[0]}: ${s===3?'Can we go again? Now?':s===2?'Very nice! Only my knees are shaking.':'The ground! I love the ground!'}`,`Smooth flying: ${j} of 100`,...(s<3?['Three stars: 80 or more. Long, gentle turns.']:rec?['Best yet!']:[])]})}
}
export const FLIGHTS=[
  {id:'rescue',title:'Rescue from the river',icon:'🚁',color:COL.job,sub:'Somebody is stuck on an island in the Tinau. Winch them up, or land beside them.',run:Rescue,heli:true,spot:[PAD.x-6.2,PAD.z-5],at:()=>[PAD.x,PAD.z,1],needs:J=>!!J.G.heli},
  {id:'tour',title:'Sightseeing',short:'Sightseeing flight',icon:'📷',color:SKY,sub:'Two tourists, three places from above. They like it smooth.',run:Tour,heli:true,spot:[PAD.x-6.2,PAD.z+5],at:()=>[PAD.x,PAD.z,1],needs:J=>!!J.G.heli}];
