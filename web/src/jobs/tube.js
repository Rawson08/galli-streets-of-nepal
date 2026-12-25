// Down the Tinau on the inner tube of a truck: the current carries, hands paddle, stones push back. No clock, nobody drowns, and "Get out" always works.
// The player stays on foot for the rest of the game (stick, camera, map); player.carry moves him and player.posing makes him sit.
import * as THREE from 'three';
import {COL,pick} from './lines.js';
const FROM=[-280,-338],TO=[-302,82],N=12,clamp=(v,a,b)=>v<a?a:v>b?b:v,sm=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)},wrap=a=>((a+Math.PI)%6.28319+6.28319)%6.28319-Math.PI;
const HIT=['Sorry, stone!','The stone was here first.','Boing.','The tube says ouch.','That stone never moves. Good stone.','Bumper boat, Butwal style.'],GOT=['A garland! Somebody up the river did a puja.','Marigold. Now you smell like Tihar.','Got it. The tube looks like a wedding car.','One more for the collection.'],
  // these need somebody on the bank who can say them
  BANK=['Somebody on the bank: Did you eat?','Somebody on the bank: Hey, that is a truck tube!','Somebody on the bank: Is the water cold? Yes. Very.','Somebody on the bank: Wait, I am filming!'],
  // these need nobody
  CALM=['No horns out here. Strange feeling.','Cold feet, warm sun. Not bad.','A dragonfly sits down on the tube. No ticket.','The Tinau comes from the hills. It is in no hurry either.','Somewhere a truck is missing a tube.','This is the only road in Butwal without a pothole.'],FAST=['Rapids! Feet up!','Hold on to nothing. There is nothing.','White water! Well, light grey.'],STUCK=['Stuck. Wiggle, wiggle…','The river gives you a push.'];
let tube,gar;
export class Tube{
  constructor(J,K,o){this.J=J;this.G=J.G;this.K=K;this.o=o;this.noTrail=true;this.soft=true;this.stopLabel='Get out'}
  // the two pieces of river that the ride goes through
  get wet(){const R=this.G.river;return[-1,0].every(i=>{const p=R.pieces.get(i);return p&&!p.job})}
  begin(){this.stage='wait';this.t=this.n=this.hits=0;this.told=new Set;this.say=2;if(this.wet)return this.ready();this.late=0;this.J.jump(-300,-345,.5)}
  ready(){const J=this.J,G=this.G,R=G.river,p=G.player;    if(!tube){tube=make();gar=garlands()}if(!this.line())return J.stop(false);this.stage='go';
    const a=this.L[0],s=this.bank(a.x,a.z),h=Math.atan2(a.x-s.x,a.z-s.z);let bx=s.x-Math.sin(h)*4,bz=s.z-Math.cos(h)*4;if(R.depth(bx,bz)>-.05&&R.has(bx,bz)){bx=s.x;bz=s.z}this.s=s;
    const there=()=>{if(J.active!==this)return;this.stage='walk';this.lay(s.x,s.z,h);J.hud.say('Sit on the tube. The river does the rest.',4);J.go({x:s.x,z:s.z,h},{r:1.6,fixed:true,way:false,side:false,maxV:99,wait:.05,icon:'🛟',label:'The tube',color:COL.go,on:()=>this.sit()})};
    if(p.spec&&!p.exit?.())p.setMode('walk');if(Math.hypot(p.pos.x-s.x,p.pos.z-s.z)<45&&p.mode==='walk')there();else J.jump(bx,bz,h).then(there)}
  // ---- the way down: along the deepest water, round the big stones. Points every 4 m
  line(){const R=this.G.river;if(R.way4){this.L=R.way4;return true}const S=2,X0=-420,Z0=FROM[1]-8,W=100,H=Math.ceil((TO[1]+8-Z0)/S),C=new Float32Array(W*H).fill(1e9),D=new Float64Array(W*H).fill(1e9),B=new Int32Array(W*H).fill(-1);
    for(let j=0;j<H;j++)for(let i=0;i<W;i++){const d=R.depth(X0+i*S,Z0+j*S);if(d>.16)C[j*W+i]=1+.35/(d-.08)}
    for(const b of R.big){const i=Math.round((b.x-X0)/S),j=Math.round((b.z-Z0)/S);for(let y=-1;y<2;y++)for(let x=-1;x<2;x++)if(i+x>=0&&i+x<W&&j+y>=0&&j+y<H)C[(j+y)*W+i+x]+=x||y?3:12}
    const near=([x,z])=>{let b=-1,e=1e9;for(let j=0;j<H;j++)for(let i=0;i<W;i++){const q=Math.hypot(X0+i*S-x,Z0+j*S-z);if(C[j*W+i]<1e8&&q<e){e=q;b=j*W+i}}return b},s=near(FROM),t=near(TO),q=[[0,s]];D[s]=0;
    const push=e=>{let i=q.length;q.push(e);while(i){const u=i-1>>1;if(q[u][0]<=e[0])break;q[i]=q[u];i=u}q[i]=e},pop=()=>{const r=q[0],e=q.pop();if(q.length){let i=0;for(;;){let c=i*2+1;if(c>=q.length)break;if(c+1<q.length&&q[c+1][0]<q[c][0])c++;if(q[c][0]>=e[0])break;q[i]=q[c];i=c}q[i]=e}return r};
    while(q.length){const[d,k]=pop();if(k===t)break;if(d>D[k])continue;const i=k%W,j=k/W|0;for(let y=-1;y<2;y++)for(let x=-1;x<2;x++){const a=i+x,b=j+y,n=b*W+a;if(!x&&!y||a<0||b<0||a>=W||b>=H||C[n]>1e8)continue;const e=d+C[n]*(x&&y?1.414:1);if(e<D[n]){D[n]=e;B[n]=k;push([e,n])}}}
    if(D[t]>1e8)return false;let P=[];for(let k=t;k>=0;k=B[k])P.unshift([X0+k%W*S,Z0+(k/W|0)*S]);for(let k=0;k<4;k++)P=P.map((p,i)=>i&&i<P.length-1?[(P[i-1][0]+p[0]*2+P[i+1][0])/4,(P[i-1][1]+p[1]*2+P[i+1][1])/4]:p);
    const L=[{x:P[0][0],z:P[0][1],d:0}];let last=P[0],d=0;for(const p of P){const e=Math.hypot(p[0]-last[0],p[1]-last[1]);if(e<4)continue;d+=e;L.push({x:p[0],z:p[1],d});last=p}this.L=R.way4=L;return L.length>20}
  // the nearest dry place
  bank(x,z){const R=this.G.river;for(let r=1;r<30;r+=.7)for(let k=0;k<20;k++){const a=k*.314,X=x+Math.sin(a)*r,Z=z+Math.cos(a)*r;if(R.depth(X,Z)<-.08&&(R.depth(X,Z)>-.8||r>12&&R.has(X,Z))&&!R.big.some(b=>(b.x-X)**2+(b.z-Z)**2<4))return{x:X,z:Z}}return{x,z}}
  lay(x,z,h){const G=this.G;tube.position.set(x,(G.river.has(x,z)?G.river.bed(x,z):G.world.height(x,z)??0)+.17,z);tube.rotation.set(0,h,0);G.scene.add(tube)}
  sit(){const J=this.J,G=this.G,p=G.player,L=this.L,R=G.river;J.go(null);p.v=p.vx=p.vz=p.vy=0;this.stage='hop';this.x=this.x0=p.pos.x;this.z=this.z0=p.pos.z;this.y0=p.pos.y;this.vx=this.vz=0;this.hop=this.hv=0;this.spin=0;this.i=0;this.ht=0;this.still=0;this.best=0;this.kicks=0;this.pt=0;this.rough=0;this.lean=0;p.susp.add(tube);tube.position.set(0,.05,0);tube.rotation.set(0,0,0);p.rider.blend(.4);
    this.mine=(dt,c)=>this.step(dt,c);this.pose=(q,dt)=>this.body(q,dt);p.carry=this.mine;p.posing=this.pose;p.eye=[-.1,.86,0];const e=L[L.length-1];J.go({x:e.x,z:e.z},{ring:false,fixed:true,way:false,side:false,maxV:99,r:4,icon:'🏁',label:'Sandy bank',wait:99});J.setPath({pts:L.map(p=>[p.x,p.z])});
    // garlands beside the middle of the current, left and right
    this.g=[];for(let k=0;k<N;k++){const i=Math.round(7+k*(L.length-13)/(N-1)),a=L[i],b=L[i+1],l=Math.hypot(b.x-a.x,b.z-a.z);let x=a.x,z=a.z;for(const o of k&1?[2.6,1.8,1]:[-2.6,-1.8,-1]){const X=a.x-(b.z-a.z)/l*o,Z=a.z+(b.x-a.x)/l*o;if(R.depth(X,Z)>.22&&!R.big.some(q=>(q.x-X)**2+(q.z-Z)**2<3.2)){x=X;z=Z;break}}this.g.push({x,z,h:Math.atan2(b.x-a.x,b.z-a.z),on:true})}G.scene.add(gar);
    J.hud.say(G.touch?'Push the stick to paddle. Jump makes a bounce.':'W A S D to paddle, Space for a bounce.',5);G.ui?.label?.('bJump','Bounce');this.say=7}
  // ---- 60 times a second, in place of walking
  step(dt,c){const J=this.J,G=this.G,p=G.player,R=G.river,L=this.L,W=p.near.world;if(!W.tileAt(this.x,this.z)){p.pos.set(this.x,p.pos.y,this.z);return}this.t+=dt;J.stuck=0;
    if(this.stage==='hop'){const t=Math.min(1,(this.ht+=dt)/1.1),k=t*t*(3-2*t);this.x=this.x0+(L[0].x-this.x0)*k;this.z=this.z0+(L[0].z-this.z0)*k;p.pos.set(this.x,this.y0+(R.surf(L[0].x,L[0].z)-this.y0)*k+Math.sin(t*Math.PI)*.45,this.z);p.h+=wrap(Math.atan2(L[2].x-L[0].x,L[2].z-L[0].z)-p.h)*Math.min(1,dt*4);p.lastG=p.pos.y;if(t>=1){this.stage='ride';this.vx=(L[1].x-L[0].x)*.3;this.vz=(L[1].z-L[0].z)*.3;R.splash(this.x,this.z,.9);this.hv=-1}return}
    // where along the river
    let i=this.i,b=1e9;for(let k=Math.max(0,this.i-3);k<Math.min(L.length,this.i+9);k++){const d=(L[k].x-this.x)**2+(L[k].z-this.z)**2;if(d<b){b=d;i=k}}this.i=i;const off=Math.sqrt(b),q=L[Math.min(L.length-1,i+(off>6?1:2))],tx=q.x-this.x,tz=q.z-this.z,tl=Math.hypot(tx,tz)||1;
    const f=R.flow(this.x,this.z,F),st=1.5*(1+.3*(R.storm||0)),wx=f.x*st,wz=f.z*st,fast=Math.hypot(wx,wz),dep=R.depth(this.x,this.z);this.rough+=(sm(1.5,2.3,fast)*sm(.6,.3,dep)-this.rough)*Math.min(1,dt*2);
    const k=1-Math.exp(-1.1*dt);this.vx+=(wx-this.vx)*k;this.vz+=(wz-this.vz)*k;const pull=.4+.55*sm(2.5,10,off)+2.3*sm(2.4,.7,fast);this.vx+=tx/tl*pull*dt;this.vz+=tz/tl*pull*dt;
    // hands
    const m=Math.min(1,Math.hypot(c.x,c.y));if(m>.06){const a=c.cam+Math.atan2(-c.x,c.y);this.vx+=Math.sin(a)*1.9*m*dt;this.vz+=Math.cos(a)*1.9*m*dt;p.h+=wrap(a-p.h)*(1-Math.exp(-2.2*dt));this.spin*=Math.exp(-2*dt);const o=this.pt;this.pt+=dt*(3.2+3*m);if(Math.floor(o/6.283)!==Math.floor(this.pt/6.283)){const s=Math.sin(p.h),z=Math.cos(p.h);R.splash(this.x+z*.7,this.z-s*.7,.12,this.vx,this.vz,.6);R.splash(this.x-z*.7,this.z+s*.7,.12,this.vx,this.vz,0)}}
    // drifting: a slow turn, as the water turns
    const fx=R.flow(this.x+.8,this.z,F2).z,gz=R.flow(this.x,this.z+.8,F2).x;this.spin+=(clamp(((gz-f.x)-(fx-f.z))*-.5,-.7,.7)+.16*Math.sin(this.t*.31)-this.spin)*Math.min(1,dt*.7);p.h=wrap(p.h+this.spin*dt*(m>.06?.25:1));p.oldH=p.h-wrap(p.h-p.oldH);
    if(c.jump&&!this.was&&this.hop<.03&&dep>.05){this.hv=2.3;this.vx+=Math.sin(p.h)*.7;this.vz+=Math.cos(p.h)*.7;R.splash(this.x,this.z,.35)}this.was=c.jump;
    // thin water rubs, and the ground leads back to the deep
    if(dep<.2){const s=sm(.2,.02,dep),bx=R.bed(this.x+.8,this.z)-R.bed(this.x-.8,this.z),bz=R.bed(this.x,this.z+.8)-R.bed(this.x,this.z-.8),e=Math.exp(-1.6*s*dt);this.vx=this.vx*e-clamp(bx*9,-2.4,2.4)*s*dt;this.vz=this.vz*e-clamp(bz*9,-2.4,2.4)*s*dt}
    const ox=this.x,oz=this.z,P={x:ox+this.vx*dt,z:oz+this.vz*dt};if(R.depth(P.x,P.z)<.03&&R.depth(P.x,P.z)<dep){if(R.depth(P.x,oz)>=.03){P.z=oz;this.vz*=-.3}else if(R.depth(ox,P.z)>=.03){P.x=ox;this.vx*=-.3}else{P.x=ox;P.z=oz;this.vx*=-.3;this.vz*=-.3}}
    const n=W.collide(P,.62,R.surf(P.x,P.z)+.05);if(n){const u=this.vx*n.x+this.vz*n.z;if(u<0){this.vx-=1.5*u*n.x;this.vz-=1.5*u*n.z;if(u<-.5)this.bang(-u,n,P)}}this.x=P.x;this.z=P.z;
    // never stuck: a push, and after three of them back into the current
    if(m>.3&&L[i].d<this.best-1)this.still=0;if(L[i].d>this.best+1){this.best=L[i].d;this.still=this.kicks=0}else if((this.still+=dt)>(m>.3?9:5)){this.still=2;this.kicks++;if(this.kicks>2){this.kicks=0;const e=L[Math.min(L.length-1,i+1)];this.x=e.x;this.z=e.z;this.vx=this.vz=0;this.best=L[i].d-1;R.splash(e.x,e.z,.4)}else{this.vx+=tx/tl*1.6;this.vz+=tz/tl*1.6;this.hv=1.2;if(this.say<0)this.tell(this.one(STUCK),4)}}
    // up and down
    const wave=.022*Math.sin(this.t*2.1)+this.rough*.07*Math.sin(this.t*7.3)*Math.sin(this.t*3.1+1);this.hv-=(this.hop>0?9.8:0)*dt;this.hop+=this.hv*dt;if(this.hop<=0){if(this.hv<-1.2)R.splash(this.x,this.z,.4);this.hop=0;this.hv=0}p.pos.set(this.x,Math.max(R.surf(this.x,this.z),R.bed(this.x,this.z)+.05)+wave+this.hop,this.z);p.lastG=p.pos.y;p.v=p.vx=p.vz=p.vy=0;p.air=false;p.roof=false;p.alt=0;
    if(this.rough>.3&&(this.fr=(this.fr||0)-dt)<0){this.fr=.35+Math.random()*.5;R.splash(this.x+(Math.random()-.5),this.z+(Math.random()-.5),.16+.2*this.rough,this.vx,this.vz)}
    // the view turns slowly down the river by itself
    const C=G.camera,A=L[Math.min(L.length-1,i+5)];if(C.view!=='first'&&!G.ctl.dragging&&C.idle>1.5)C.camH+=wrap(Math.atan2(A.x-this.x,A.z-this.z)-C.camH-C.yaw)*Math.min(1,dt*(m>.06?.35:.8));
    for(const g of this.g)if(g.on&&(g.x-this.x)**2+(g.z-this.z)**2<2.9){g.on=false;this.n++;G.emit('pickup','flower');R.splash(g.x,g.z,.15);if(this.say<2||this.n===N)this.tell(this.n===N?'All twelve! The river is clean and you are a temple.':this.one(GOT),3)}
    if((this.say-=dt)<0)this.tell(this.rough>.5&&this.one(FAST)?this.one(FAST):Math.abs(this.z+248)<9?'Under the bridge. Everybody shouts here. Go on, shout.':Math.hypot(this.x+285,this.z+222)<34&&!this.w?(this.w=1,'Didi with the washing: Take this shirt along too!'):this.folk&&this.one(BANK)||this.one(CALM),11+Math.random()*9);
    if(i>=L.length-2||Math.hypot(L[L.length-1].x-this.x,L[L.length-1].z-this.z)<4)this.over()}
  // one of these that was not said on this ride, or nothing
  one(a){const l=a.filter(t=>!this.told.has(t));return l.length?pick(l):null}
  // somebody on the bank, near enough to call
  get folk(){const y=this.G.player.pos.y;return(this.G.crowd?.list||[]).some(o=>o.y!==undefined&&Math.abs(o.y-y)<6&&Math.hypot(o.x-this.x,o.z-this.z)<38)}
  tell(t,gap){if(!t||this.told.has(t))return this.say=Math.max(this.say,4);this.told.add(t);this.say=gap;this.J.hud.say(t,3)}
  bang(v,n,P){const G=this.G;if(this.t-(this.bt||-9)<.5)return;this.bt=this.t;this.hits++;this.spin+=(Math.random()<.5?-1:1)*Math.min(2.4,.8+v);this.hv=Math.max(this.hv,Math.min(1.8,v));G.camera?.jolt?.(Math.min(.4,.12+v*.12));G.sound?.shot?.('hit2',Math.min(.3,.08+v*.08),.55);G.river.splash(P.x-n.x*.6,P.z-n.z*.6,Math.min(.6,.15+v*.18));if(this.say<9)this.tell(this.one(HIT),5)}
  // sitting low, feet over the front, hands in the water or on the rubber
  body(p,dt){const R=p.rider,H=R.hand,E=R.foot,S=p.susp,V=this.stage==='ride',c=this.G.ctl,m=V?Math.min(1,Math.hypot(c.x,c.y)):0,t=this.t;this.lean+=((m>.06?1:0)-this.lean)*Math.min(1,dt*5);const l=this.lean;p.tilt.rotation.set(0,0,0);S.rotation.set(-.05+.05*Math.sin(t*1.7)+this.rough*.16*Math.sin(t*6.1)-this.hv*.05,0,.05*Math.sin(t*1.3+1)+this.rough*.14*Math.sin(t*5.3));
    R.hip.set(0,.17,-.2);R.lean=[-.3+.12*l,-.1+.1*l,-.06+.08*l,.02+.05*l,.12,.14];R.knee.set(.3,1,.25);R.toe=-.5;R.look=l?0:Math.sin(t*.4)*.5;R.grip=.25;const w=.03*Math.sin(t*2);E.L.set(.17,.3+w,.6);E.R.set(-.17,.3-w,.6);R.elbow.set(1,-.25,-.5);R.wrist.set(.1,-.5,.8);
    const o=this.pt,y=.27+(.16+.17*Math.sin(o)-.27)*l,z=-.02+(.02+.26*Math.cos(o))*l,x=.5+.14*l;H.L.set(x,y,z);H.R.set(-x,y,z);R.pose(dt);return true}
  // ---- once per job tick: what the player reads, and leaving in other ways
  tick(){const J=this.J,G=this.G,p=G.player;if(this.stage==='wait'){if(J.hold>90)return;if(this.wet)return this.ready();if((this.late+=1/60)>12){J.hud.say('The river is still waking up. Try again in a moment.',3);J.stop(false)}return}if(this.stage==='walk')return J.hud.objective({title:'Tinau tube ride',sub:'Walk to the tube on the bank'});if(this.stage!=='ride'&&this.stage!=='hop')return;
    if(p.mode!=='walk'||Math.hypot(p.pos.x-this.x,p.pos.z-this.z)>12)return J.stop(false);const left=Math.max(0,this.L[this.L.length-1].d-this.L[this.i].d);J.hud.objective({title:'Float down the Tinau',sub:`${Math.round(left/10)*10} m to go · ${this.n} of ${N} garlands`})}
  frame(){const g=this.g,R=this.G.river;if(!g)return;for(let i=0;i<N;i++){const o=g[i];const d=Math.hypot(o.x-this.x,o.z-this.z),s=1+.45*sm(18,60,d);M.makeRotationY((o.h||0)+.12*Math.sin(this.t*.9+i));M.scale(V3.set(s,s,s));M.setPosition(o.x,R.surf(o.x,o.z)+.55*s+.04*Math.sin(this.t*2+i),o.z);if(!o.on)M.scale(ZERO);gar.setMatrixAt(i,M)}gar.instanceMatrix.needsUpdate=true}
  rings(L){if(this.stage!=='ride')return;const R=this.G.river,e=this.L[this.L.length-1];let n=0;for(const g of this.g){if(!g.on||n>2||g.x===undefined)continue;const d=Math.hypot(g.x-this.x,g.z-this.z);if(d>60||R.data&&this.ahead(g)<-3)continue;n++}L.push({x:e.x,y:R.surf(e.x,e.z)+.06,z:e.z,r:4,color:COL.go,beam:30,pulse:true})}
  ahead(g){const a=this.L[this.i],b=this.L[Math.min(this.L.length-1,this.i+3)];return((g.x-this.x)*(b.x-a.x)+(g.z-this.z)*(b.z-a.z))/(Math.hypot(b.x-a.x,b.z-a.z)||1)}
  over(){const J=this.J,n=this.n,s=n>9?3:n>5?2:1,sv=J.save.d;if(s>(sv.stars[this.K.id]||0))sv.stars[this.K.id]=s;this.ashore=true;J.finish(true,{title:s===3?'King of the Tinau':s===2?'Smooth sailing':'Wet and happy',stars:s,medal:['bronze','silver','gold'][s-1],money:40+n*8,xp:25+n*2,lines:[`${n} of ${N} garlands`,this.hits?`${this.hits} stone${this.hits>1?'s':''} met personally`:'You did not touch one stone',s<3?'Three stars: ten garlands':'The tube goes back to the truck. Maybe.']})}
  // out: stand up on the nearest bank when it is close, or else where you are, on your feet or swimming
  end(){const G=this.G,p=G.player,on=p.carry===this.mine&&this.mine;if(gar)G.scene.remove(gar);if(!on){if(tube&&tube.parent===p.susp)p.susp.remove(tube);else if(tube)G.scene.remove(tube);return}
    p.carry=null;if(p.posing===this.pose)p.posing=null;p.eye=null;p.susp.remove(tube);p.susp.rotation.set(0,0,0);p.rider.blend(.45);if(p.mode!=='walk'||Math.hypot(p.pos.x-this.x,p.pos.z-this.z)>12)return G.scene.remove(tube);
    G.ui?.label?.('bJump','Jump');const b=this.bank(this.x,this.z),d=Math.hypot(b.x-this.x,b.z-this.z);this.lay(b.x,b.z,p.h);if(d>0&&d<(this.ashore?30:5)){const h=Math.atan2(b.x-this.x,b.z-this.z);p.place(b.x+Math.sin(h)*1.1,b.z+Math.cos(h)*1.1,p.h);if(G.camera)G.camera.first=false}else{const R=G.river;p.pos.y=R.bed(this.x,this.z);p.lastG=p.pos.y;p.vx=this.vx;p.vz=this.vz;if(R.depth(this.x,this.z)>1.2){p.pos.y=R.surf(this.x,this.z)-1.35;p.lastG=p.pos.y;R.swimmer.start(0)}}}
}
const F={x:0,z:0},F2={x:0,z:0},M=new THREE.Matrix4,ZERO=new THREE.Vector3(0,0,0),V3=new THREE.Vector3;
// black rubber, a red patch, a rope round it
function make(){const g=new THREE.TorusGeometry(.5,.17,10,28).rotateX(Math.PI/2),P=g.attributes.position,C=new Float32Array(P.count*3),c=new THREE.Color;for(let i=0;i<P.count;i++){const a=Math.atan2(P.getZ(i),P.getX(i)),u=(a/6.28319+1)%1,rope=Math.abs((u*6)%1-.5)<.075;c.set(rope?'#c9a24a':u>.52&&u<.6?'#9c2f22':'#1d1e20');c.toArray(C,i*3)}g.setAttribute('color',new THREE.BufferAttribute(C,3));const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.42}));m.castShadow=m.receiveShadow=true;return m}
// a hoop of marigolds standing in the water, big enough to float through: orange and yellow heads by turns
function garlands(){const n=26,T=[],C=[],c=new THREE.Color;for(let k=0;k<n;k++){const a=k/n*6.28319,b=new THREE.IcosahedronGeometry(.15,0).rotateZ(k*1.7).rotateY(k).translate(Math.cos(a)*.95,Math.sin(a)*.95,0),P=b.attributes.position;c.set(k%4<2?'#ff8a00':'#ffc21a');for(let i=0;i<P.count;i++){T.push(P.getX(i),P.getY(i),P.getZ(i));C.push(c.r,c.g,c.b)}}
  const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(T,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.computeVertexNormals();const t=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9});t.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vColor.rgb*.55;')};const m=new THREE.InstancedMesh(g,t,N);m.frustumCulled=false;return m}
