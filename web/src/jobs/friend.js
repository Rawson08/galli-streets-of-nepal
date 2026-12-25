// A friend on the back seat: no place to go and no clock, unlike the passengers in kinds.js. He came for the ride: he leans, shouts at wheelies, and pays for courage.
// He is one of the walkers (actors.js), so he costs no draw of his own.
import * as THREE from 'three';
import {pick} from './lines.js';
import {FALL,BACK,REC} from '../poses.js';
import {rollC,upC} from '../moves/falls.js';
const M=new THREE.Matrix4,T=new THREE.Matrix4,E=new THREE.Euler,clamp=(v,a,b)=>v<a?a:v>b?b:v,ease=k=>k*k*(3-2*k),mix=(a,b,k)=>a+(b-a)*k,FULL=700,TYPE={Bicycle:'bike',Vino:'scooter'};
const NAME={m:['Bibek','Sujan','Prakash','Nabin'],f:['Asmita','Rojina','Sabina','Puja']};
const SAY={on:['Jau! No plan, just wind.','Show me what this thing can do!','Chalau! I told my mother we are at the library.'],
 wheel:['Aiyaaa! The front wheel is gone!','Oho ho ho! I see only sky!','Mummyyy! Do it again!'],nose:['My face! Your helmet! Same place!','Oho! Now I sit on your neck.'],jump:['We are flyyyying!','Is this a plane? Best plane!'],near:['I touched his mirror. With my knee.','Close! Closer than my cousins!'],
 fast:['Wooohooo!','My eyes are full of wind!','Faster than the Pokhara bus!'],slow:['Did we stop to vote on it?','A chicken is overtaking us, dai.','Chito, chito! My chiya gets cold.'],bump:['Ayo! My lunch moved.','That one was deep.'],
 fall:['I am fine! I am fine. Is my phone fine?','Ha! Let us tell nobody.','Aiya. The road is harder than it looks.'],again:['La, once more. Bistarai this time. A little.','I hold tighter now.'],two:['Twice is enough. I will walk, dai. Still friends!'],
 near2:['Anywhere here is good, dai. Stop when you like.'],bye:['Best ride in Butwal! Take this.','My legs are shaking. Thank you!','I will tell everybody. They will not believe it.'],calm:['Nice and quiet. My grandmother would love it.'],job:['You have work? Go, go. I get off here.'],car:['A car? Then I walk. No wind in a car.']};
export class Friend{
  constructor(J){this.J=J;const G=this.G=J.G;this.a=null;this.bye=null;
    G.on('spill',o=>this.fall(o?.kind));G.on('enter',()=>{if(this.a)G.player.spec?.two?this.back():this.leave('car')});G.on('exit',()=>this.a&&!G.player.wreck&&this.leave('bye'));G.on('trick',n=>{if(this.st!=='ride')return;if(/heelie|toppie/.test(n))this.brave+=2;else if(/ump/.test(n)){this.brave+=2;this.say('jump')}else if(/Close/.test(n)){this.brave++;this.say('near')}else if(!/Careful/.test(n))this.brave+=.5});G.on('bump',v=>{if(this.st==='ride'&&v>3.5)this.say('bump')})}
  say(k,force){if(!force&&this.quiet>0)return;this.quiet=3.4;this.J.hud.say(`${this.name}: ${pick(SAY[k])}`,2.8)}
  // the recorded fall and getting up of the player (moves/clips.js), once they are loaded: over the bars onto the back, or off backwards; then up from there. The rows of the walkers' picture are worked out again, a few in each step
  *learn(){const A=this.G.actors,K=this.G.moves.clips,q=new Float32Array(60),cut=back=>back?.75/BACK:.9/FALL;REC.at=(p,u,back)=>{const c=cut(back),k=(u-c)/(1-c);if(u<c)return rollC(K,p,u/c,true,back);upC(K,p,k);const w=k/.13;if(w<1){rollC(K,q,1,true,back);for(let i=0;i<60;i++)p[i]=mix(q[i],p[i],ease(w))}};
    for(const n of['fallen','fallenB'])for(let s=0;s<2;s++){const c=A.clips[s][n];for(let i=0;i<=c.n;i++){A.bake(s,c.s+i);if(i%3===2)yield}}A.bt.needsUpdate=true}
  // no children on this seat
  grown(a){if(a.p.sk<2)return;const l=a.A.people.filter(c=>c.sk<2);if(!l.length)return;a.p=pick(l);a.person=a.p.i;const n=a.name;a.name='';a.play(n)}
  // e = the event he waved from (events.js); false when he cannot sit here
  board(e){const J=this.J,w=e?.who,p=this.G.player;if(this.a||J.active||!p.spec?.two)return false;let a=null;if(w?.a){a=w.a;const i=J.draw.people.indexOf(w);if(i>=0)J.draw.people.splice(i,1)}else{if(w&&w!==true)J.draw.leave(w);a=J.draw.actor('idle')}if(!a)return false;this.grown(a);
    this.a=a;this.name=pick(NAME[a.p.sex==='f'?'f':'m']);this.st='ride';this.m=0;this.brave=0;this.falls=0;this.quiet=0;this.slow=0;this.wh=0;this.told=false;this.lx=this.lz=0;this.v=p.v;this.G.emit('pickup','person');this.say('on',true);this.button();return true}
  tick(dt){if(!this.a)return;if(!this.knows&&this.G.moves?.clips?.has('getup')&&this.st==='ride'){this.les??=this.learn();if(this.les.next().done)this.knows=true}const p=this.G.player,v=Math.abs(p.v),s=p.spec;this.quiet-=dt;if(this.st!=='ride'){this.t+=dt;if(this.falls>1&&this.t>2.6)return this.leave('two');if(this.t>this.T&&!this.sor){this.sor=true;this.say('fall',true)}if(this.t>60||Math.hypot(this.x-p.pos.x,this.z-p.pos.z)>45)this.leave('');return}
    if(!s?.two)return this.leave('');this.m+=v*dt;const w=p.wheel||0;if(w>.2||w<-.2){if((this.wh+=dt)>.35&&this.wh<9){this.wh=10;this.say(w>0?'wheel':'nose')}}else this.wh=0;
    if(v>15.5)this.say('fast');if(v<4&&this.m>40){if((this.slow+=dt)>6){this.slow=-6;this.say('slow')}}else this.slow=Math.min(0,this.slow+dt);
    if(this.m>FULL){if(!this.told){this.told=true;this.quiet=0;this.say('near2')}else if(v<1.5&&this.quiet<0)this.leave('bye')}}
  fall(kind){const p=this.G.player;if(!this.a||this.st!=='ride')return;this.clip=kind==='back'?'fallenB':'fallen';this.T=kind==='back'?BACK:FALL;this.st='down';this.t=0;this.sor=false;this.falls++;const W=this.G.world,f=Math.sin(p.h),c=Math.cos(p.h),y=p.pos.y;this.h=p.h;this.x=this.x0=p.pos.x-f*.6;this.z=this.z0=p.pos.z-c*.6;this.y=this.y0=y;this.J.hud.action('friend',null);
    // to the side of the bike, wherever there is room
    for(const[k,l]of[[1.2,1],[-1.2,1],[1.1,-.7],[-1.1,-.7],[0,-1.7]]){const q={x:p.pos.x+c*k+f*l,z:p.pos.z-f*k+c*l},g=W.height(q.x,q.z,y+.5);if(g===null||Math.abs(g-y)>.5||W.collide({...q},.3,g+.5)||W.inside(q.x,g+.6,q.z)||W.cliff(q.x,q.z,y))continue;this.x=q.x;this.z=q.z;this.y=g;break}}
  // the board comes back when he sits again
  back(){if(this.st!=='down')return;if(this.falls>1)return this.leave('two');this.st='ride';this.quiet=0;this.wh=0;this.say('again');this.button()}
  button(){this.J.hud.action('friend','Let your friend off',()=>this.leave('bye'))}
  // off: he pays if there was a ride, waves, and stays behind
  leave(why){const J=this.J,a=this.a,p=this.G.player;if(!a)return;const W=this.G.world;J.hud.action('friend',null);if(this.st==='ride'){const c=Math.cos(p.h),s=Math.sin(p.h);this.h=p.h;this.x=p.pos.x;this.z=p.pos.z;for(const k of[.95,-.95]){const q={x:p.pos.x+c*k,z:p.pos.z-s*k};if(!W.collide({...q},.3,p.pos.y+.5)&&!W.inside(q.x,p.pos.y+.6,q.z)){this.x=q.x;this.z=q.z;break}}this.y=W.height(this.x,this.z,p.pos.y+.5)??p.pos.y}
    this.a=null;if(this.bye)this.bye.a.free();a.set(this.x,this.y,this.z,Math.atan2(p.pos.x-this.x,p.pos.z-this.z));a.visible=true;a.play('wave');this.bye={a,x:this.x,z:this.z,t:0};
    const rs=this.m<120?0:Math.min(150,Math.round(15+Math.min(this.m,1200)*.03+Math.min(12,this.brave)*7)+(J.fit.has('garland')?10:0)),k=why==='bye'&&this.m>=120&&this.brave<1?'calm':why;if(rs){J.save.d.fares++;J.pay(rs);this.G.emit('dropoff','person')}if(k&&(k!=='bye'||rs))J.hud.say(`${this.name}: ${pick(SAY[k])}${rs?`  Rs ${rs}`:''}`,4)}
  // after draw.js. During a crash replay he goes with the tape (replay.js)
  frame(dt){const b=this.bye,p=this.G.player,X=this.G.replay;if(b&&(b.t+=dt)>3){if(b.t<3.2)b.a.play('idle');if(b.t>25||Math.hypot(b.x-p.pos.x,b.z-p.pos.z)>40){b.a.free();this.bye=null}}
    const a=this.a;if(!a)return;const ride=X?.on&&this.falls?!X.x?.p:this.st==='ride';if(ride){a.visible=!!p.tilt;const ty=p.spec?p.type||p.mode:p.wreck?.type;a.play((TYPE[ty]||ty)+'_back');
      // he leans into the bend, is pushed back by the engine and forward by the brakes; all about the seat
      const acc=dt>0?(p.v-this.v)/dt:0;this.v=p.v;const k=Math.min(1,5*dt);this.lz+=(clamp((p.lean||0)*.22,-.16,.16)-this.lz)*k;this.lx+=(clamp(-acc*.018,-.12,.2)-this.lx)*k;M.makeRotationFromEuler(E.set(this.lx,0,this.lz));M.elements[13]=.8*(1-Math.cos(this.lx)*Math.cos(this.lz));M.elements[14]=-.8*Math.sin(this.lx);M.elements[12]=.8*Math.sin(this.lz);p.tilt.updateWorldMatrix(true,false);a.matrix(T.multiplyMatrices(p.tilt.matrixWorld,M));return}
    // off the bike: the same roll and getting up as the player's, along the way he fell, then he turns to him
    const t=X?.on?Math.max(0,X.time-X.k.at):this.t||0,k=1-Math.pow(1-clamp(t/.95,0,1),2),x=mix(this.x0,this.x,k),z=mix(this.z0,this.z,k),y=mix(this.y0,this.y,k),to=ease(clamp((t-this.T)/.6,0,1));a.visible=true;if(t<this.T){a.play(this.clip,0);a.t=t/this.T*(a.c.n-1);a.row=a.c.s+a.t}else a.play('idle');
    let h=Math.atan2(p.pos.x-x,p.pos.z-z)-this.h;h-=Math.round(h/6.28318531)*6.28318531;a.set(x,y,z,this.h+h*to)}
}
