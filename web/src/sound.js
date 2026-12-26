// All sound. Engines, tyres, wind, rain and other people's vehicles are made on the spot (engine_core.js, reached through voice.js; speed and gears come from drivetrain.js).
// Places, footsteps, horns, starters, jingles and the radio are the files in data/snd (tools/bake_sound.py).
// Other parts only emit events. For the settings screen: volume(0..1), mute(true|false), radio() = next station, radio(false) = off.
import MAP from './snd_map.js';
import {Town,TEMPLES} from './town_sound.js';
import {Radio} from './radio.js';
import {Acts} from './acts_sound.js';
import {SPECS} from './specs.js';
import {Voice} from './voice.js';
import {HornSound} from './hornsound.js';
import {Drivetrain,engineOf,rpmAt} from './drivetrain.js';
import {ENGINES,AIR} from './engine_core.js';
import {WATER} from './water_core.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,k)=>a+(b-a)*k,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],NONE={};
const START={moto:'kick',car:'start',van:'diesel',auto:'autost',bus:'diesel',truck:'diesel',tractor:'diesel'},JING={win:9,fail:9,drop:6,check:5,pickup:5,money:4,coin:3};
// how loud each kind is beside the others (idle to full), and how loud in the street
const LOUD={moto:.62,car:.66,van:.62,auto:.58,bus:.62,truck:.62,tractor:.6},STREET={moto:.54,car:.38,van:.47,auto:.57,bus:.78,truck:.84,tractor:.8};
// the middle of the Tinau, from north to south (x every 50 m of z from -500)
/* the middle of the river, every 50 m from z -1280 */const TINAU=[-117,-114,-105,-114,-105,-118,-123,-135,-139,-141,-140,-140,-149,-163,-172,-192,-217,-233,-256,-282,-300,-315,-324,-346,-369,-350,-326,-302,-294,-274,-265,-248,-241,-230,-235,-232,-227,-214,-208,-211,-248,-282,-281,-309,-336,-390,-388,-388];
const BUSY={traffic_chowk:1,bp_chowk:.8,mahendra_chowk:1,hospital_line:.6,amarpath:.6,ram_mandir:.35},SHOPS={traffic_chowk:.7,bp_chowk:1,amarpath:1,ram_mandir:.7,hospital_line:.8,mahendra_chowk:.7};
const NV=4,CAP=14,nA=AIR.length,ai=Object.fromEntries(AIR.map((k,i)=>[k,i])),wi=Object.fromEntries(WATER.map((k,i)=>[k,i]));
// change a knob smoothly, and only if it really moves (this runs 20 times a second)
const set=(p,v,t,now)=>{const o=p._v;if(o!==undefined&&Math.abs(o-v)<=.004*Math.abs(o)+1e-5)return;p._v=v;p.setTargetAtTime(v,now,t)};
export class Sound{
  constructor(G){this.G=G;this.ac=null;this.off=false;this.vol=1;this.buf={};this.lag={};this.n=0;this.acc=0;this.slow=0;this.dt=new Drivetrain(G);this.town=new Town(this);this.rad=new Radio(this);this.horns=new HornSound(this);this.ai=ai;this.a=new Array(nA).fill(0);this.m=new Array(8).fill(0);this.bangs=[];this.wa=new Array(WATER.length).fill(0);this.drops=[];this.fl={x:0,z:0};this.strokeT=0;this.wall=[14,14];this.under=0;this.hv=0;this.shake=0;this.brk=0;this.sq=0;this.high=0;this.spot=6;this.honk=8;this.last=-9;this.step=0;this.jing=null;this.st=0;this.manual=false;this.playing=null;this.kind=null;this.wasV=0;this.airT=0;this.pp={g:0,p:0};this.tune=0;this.seed=new WeakMap;this.near=new Array(NV).fill(null);this.nd=new Float32Array(NV);this.V=[];this.ids=0;this.hornT=-9;
    const j=k=>()=>this.jingle(k),E={whistle:o=>this.whistle(o),bark:(x,z)=>this.spatial(pick(['dog1','dog2']),x,z,.6,12,70,rnd(.85,1.15)),flutter:(x,z)=>{const o=this.at(x,z,7,45);if(o.g>.03)this.bang('wings',o.g*1.3)},thunder:d=>this.thunder?.(d),bump:s=>{if(!this.bp)queueMicrotask(()=>{const v=this.bp;this.bp=0;if(v)this.bump(v)});this.bp=Math.max(this.bp||0,s??3)},crash:o=>this.crash(o),scrape:o=>this.hit('scrape',o,o.force,1,o.speed),glass:o=>this.hit('glass',o,o.force,.6),part:o=>this.part(o),spill:o=>{this.hit(o.type==='bike'?'tool':'plastic',o,.5,.7);this.shot('thud',.5,rnd(.85,1.05),0,this.sfx,rnd(.12,.3))},
      stall:o=>{this.bang('clunk',.5);this.drops.push([.35,.4,0,.7])},crank:o=>this.starter(o),restart:()=>this.starter({ok:true}),fixed:()=>this.jingle('pickup'),stroke:o=>{this.armed=true;if(!this.live)return;const a=this.at(o?.x??0,o?.z??0,9,40),und=!!this.G.river?.under;this.arm=!this.arm;if(a.g>.03)this.drops.push(und?[.3,-2,0,.5]:[.3,-1,clamp(a.p*.6+(this.arm?.2:-.2),-1,1),.55])},horn:v=>this.horn(v),land:i=>this.land(i),checkpoint:j('check'),pickup:j('pickup'),dropoff:j('drop'),jobstart:j('pickup'),jobend:ok=>this.jingle(ok?'win':'fail'),money:(t,d)=>this.jingle(d<0?'coin':'money'),mode:m=>this.mode(m)};for(const k in E)G.on(k,E[k]);
    this.acts=new Acts(this);
    // a phone may stop the sound for a call, another tab or a locked screen: start it again when the player is back
    const wake=()=>this.wake();document.addEventListener('visibilitychange',()=>{if(document.hidden)this.ac?.state==='running'&&this.ac.suspend().catch(()=>{});else wake()});for(const e of['pageshow','focus'])addEventListener(e,wake);for(const e of['pointerup','touchend','click','keydown'])addEventListener(e,()=>this.wake(true),{capture:true,passive:true});
    addEventListener('click',e=>{if(e.target.closest?.('button,[role=button],select,.btn'))this.tap()},true);G.on('tap',()=>this.tap())}
  get live(){const a=this.ac;return !!a&&(this.fake||a.state==='running')&&!this.off}
  // for player.js (its push dips when the gear goes up) and the dials: gear 0.., rpm, rev 0..1
  get gear(){return this.dt.gear}get rpm(){return this.dt.rpm}get rev(){const E=this.dt.E;return E?this.dt.rpm/E.red:0}
  // ---- loading: after the game can already be played
  async load(){const get=async(n,t=0)=>{try{const r=await fetch(`data/snd/${n}.mp3`);if(!r.ok)throw Error(r.status);await this.decode(n,await r.arrayBuffer())}catch(e){if(t<2){await new Promise(r=>setTimeout(r,1500*(t+1)));return get(n,t+1)}console.warn('sound',n,e)}};this.get=get;await get('fx');await get('amb');await get('acts')}
  async decode(n,ab){const C=window.OfflineAudioContext||window.webkitOfflineAudioContext,b=await new Promise((ok,no)=>{const p=new C(1,1,44100).decodeAudioData(ab,ok,no);p?.then?.(ok,no)});
    // browsers cut or keep the first few hundredths of an mp3 differently: the click at 0.1 s tells by how much
    const d=b.getChannelData(0),m=b.sampleRate*.19|0;let k=0;for(let i=1;i<m;i++)if(Math.abs(d[i])>Math.abs(d[k]))k=i;this.lag[n]=Math.abs(d[k])>.3?k/b.sampleRate-.1:0;this.buf[n]=b;if(this.ac)this.wire(n)}
  // ---- the desk: everything runs through a limiter. Must be called from a tap or key press
  start(test){if(this.ac&&!test)return;try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}   /* iPhone: a game with its own sound, heard with the ringer switch off as well */
    const got=globalThis.__ac;globalThis.__ac=null;const ac=this.ac=test||got||new(window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});this.fake=!!test;this.V=[];this.amb=null;this.town.reset();this.rad.reset();this.uk=null;this.R=null;this.noise=null;this.n=0;
    const g=(v,to)=>{const n=ac.createGain();n.gain.value=v;if(to)n.connect(to);return n},f=(t,hz,q,to)=>{const n=ac.createBiquadFilter();n.type=t;n.frequency.value=hz;n.Q.value=q;if(to)n.connect(to);return n};this.g_=g;this.f_=f;
    this.out=g(this.off?0:this.vol**1.5,ac.destination);const clip=ac.createWaveShaper(),c=new Float32Array(1025);for(let i=0;i<1025;i++){const x=(i-512)/512*1.5,a=Math.abs(x);c[i]=Math.sign(x)*(a<.6?a:.6+.36*Math.tanh((a-.6)/.36))}clip.curve=c;clip.connect(this.out);const pre=g(1/1.5,clip),lim=ac.createDynamicsCompressor();lim.threshold.value=-13;lim.knee.value=8;lim.ratio.value=14;lim.attack.value=.003;lim.release.value=.18;lim.connect(pre);
    this.sum=g(.62,lim);this.sfx=g(1,this.sum);this.ui=g(.55,this.sum);this.bed=f('lowpass',16000,.3,g(1,this.sum));this.mus=g(0,this.sum);this.small=f('highpass',170,.6,this.mus);
    // the engine room: the player's engine has its own way out, so that a closed cabin can dull it
    const own=this.own=g(1),box=this.cab=f('lowpass',18000,.5,this.eng=g(1,this.sum)),hum=this.hum=ac.createBiquadFilter();hum.type='peaking';hum.frequency.value=145;hum.Q.value=.9;hum.gain.value=0;own.connect(hum);hum.connect(box);this.rest=f('lowpass',18000,.3,this.lid=f('lowpass',20000,.4,this.sum));
    this.voice_?.close();this.vc=this.voice_=new Voice(ac,own,this.rest,NV);this.ready=this.vc.open(this.force).then(()=>this.want=null);this.key_=null;
    // houses on both sides and bridges answer: two short echoes that feed each other
    const e=this.echo={in:g(0),d:[],g:[],pre:f('highpass',180,.5)},P=[this.pan(-.7,this.sum),this.pan(.7,this.sum)];this.eng.connect(e.pre);this.sfx.connect(e.pre);e.pre.connect(e.in);for(let i=0;i<2;i++){const d=ac.createDelay(.25),l=f('lowpass',2600,.4),q=g(1,P[i]);d.delayTime.value=.05+.02*i;d.connect(l);l.connect(q);e.in.connect(d);e.d.push(d);e.l_=l;e.g.push(g(.25));l.connect(e.g[i])}e.g[0].connect(e.d[1]);e.g[1].connect(e.d[0]);
    // noise for thunder
    const n=ac.sampleRate*2.7|0,b=ac.createBuffer(1,n,ac.sampleRate),d=b.getChannelData(0);let p=0,q=0,r=0;for(let i=0;i<n;i++){const w=Math.random()*2-1;p=.997*p+w*.03;q=.96*q+w*.09;r=.75*r+w*.2;d[i]=(p*2.2+q+r*.5)*.55}const F=n/12|0;for(let i=0;i<F;i++)d[i]=d[i]*Math.sqrt(i/F)+d[n-F+i]*Math.sqrt(1-i/F);
    const src=(at,to)=>{const s=ac.createBufferSource();s.buffer=b;s.loop=true;s.loopEnd=(n-F)/ac.sampleRate;s.connect(to);s.start(0,at);return s};this.noise=b;
    // a low, rolling thunder tail
    this.thunder=d=>{
      if(!this.live)return;
      const t=ac.currentTime,v=Math.max(.16,1.55-d*.0006),r=g(0,this.sfx),lp=f('lowpass',135,.72,r);
      const rumble=src(Math.random(),lp);
      lp.frequency.setValueAtTime(Math.max(110,530-d*.21),t);lp.frequency.exponentialRampToValueAtTime(76,t+1.55);
      r.gain.linearRampToValueAtTime(v,t+.055);r.gain.linearRampToValueAtTime(.36*v,t+.33);
      r.gain.linearRampToValueAtTime(.76*v,t+.69);r.gain.exponentialRampToValueAtTime(.001,t+4.6);
      rumble.onended=()=>{rumble.disconnect();lp.disconnect();r.disconnect()};rumble.stop(t+4.7);
    };
    if(!test)ac.onstatechange=()=>{if(this.ac===ac&&ac.state!=='running'&&ac.state!=='closed'&&!this.off&&!document.hidden)setTimeout(()=>this.ac===ac&&this.wake(),250)};
    for(const k in this.buf)this.wire(k);if(!test&&ac.state!=='running')ac.resume().catch(()=>{})}
  pan(p,to){const a=this.ac;if(a.createStereoPanner){const n=a.createStereoPanner();n.pan.value=p;n.connect(to);return n}const n=a.createGain();n.connect(to);n.pan={setTargetAtTime(){},value:0};return n}
  wire(n){if(n==='amb'&&!this.amb){this.amb={};for(const k in MAP.amb){if(k==='river')continue;const g=this.g_(0,this.bed);for(const s of[-1,1]){const p=this.pan(.75*s,g);this.loop('amb',k,p,s<0?1:.983,s<0?0:.47)}this.amb[k]=g}}
    if(n[0]==='r')this.tunein()}
  // calls, tab changes, screen lock. tapped = we are inside a touch, when iPhones allow sound to start
  wake(tapped){const a=this.ac;if(!a||this.off||this.fake||document.hidden)return;if(a.state!=='running'){a.resume().catch(()=>{});if(tapped)this.lost(a);return}
    if(!tapped)return;const now=performance.now(),t=a.currentTime;   /* "running" but the clock stands still: a known iPhone fault after a call */
    if(this.chk&&now-this.chk[0]>400&&t===this.chk[1]){this.chk=null;a.suspend().then(()=>a.resume()).catch(()=>{});this.lost(a);return}if(!this.chk||now-this.chk[0]>400)this.chk=[now,t]}
  // the player touched the screen three times within some seconds and it is still silent: this context will not come back (seen on iPhones after a call or when headphones were pulled). Build a new one
  lost(a){const now=performance.now(),t=a.currentTime,L=this.dead_;if(!L||L.a!==a||t>L.t+.05||now-L.at>15000){this.dead_={a,t,at:now,n:1};return}if(++L.n<3||now-L.at<900)return;this.dead_=null;this.rebuild()}
  rebuild(){const old=this.ac;this.ac=null;this.chk=null;try{this.start()}catch(e){console.warn('sound',e)}if(old){old.onstatechange=null;old.close?.().catch(()=>{})}}
  volume(v){this.vol=clamp(+v||0,0,1);if(this.ac&&!this.off)this.out.gain.setTargetAtTime(this.vol**1.5,this.ac.currentTime,.04)}
  setVolume(v){this.volume(v);if(this.off!==!(v>0))this.mute(!(v>0))}
  mute(off){this.off=!!off;const a=this.ac;if(!a||this.fake)return;if(off){this.out.gain.setTargetAtTime(0,a.currentTime,.02);setTimeout(()=>this.off&&a.suspend().catch(()=>{}),120)}else{a.resume().catch(()=>{});this.out.gain.setTargetAtTime(this.vol**1.5,a.currentTime,.03)}}
  // ---- playing things
  loop(file,k,to,rate=1,at=Math.random()){const[s,l]=MAP[file][k],o=s+this.lag[file],n=this.ac.createBufferSource();n.buffer=this.buf[file];n.loop=true;n.loopStart=o;n.loopEnd=o+l;n.playbackRate.value=rate;n.connect(to);n.start(0,o+l*at);return n}
  knob(p,v,s,t){set(p,v,s,t)}
  shot(k,g=1,rate=1,pan=0,to=this.sfx,at=0,lp=0,F='fx'){if(!this.live||!this.buf[F]||g<.004||this.n>=(to===this.bed||at&&g<.15?CAP-5:CAP))return null;   /* the last places are kept for what the player does himself */
    const a=this.ac,[s,l]=MAP[F][k],n=a.createBufferSource(),G=a.createGain();G.gain.value=g;n.buffer=this.buf[F];n.playbackRate.value=rate;let o=G,p=null,f=null;if(lp){f=this.f_('lowpass',lp,.3,G);o=f}n.connect(o);if(pan){p=this.pan(pan,to);G.connect(p)}else G.connect(to);this.n++;n.onended=()=>{this.n--;n.disconnect();G.disconnect();f?.disconnect();p?.disconnect()};n.start(a.currentTime+at,Math.max(0,s+this.lag[F]),l+(F==='fx'?.03:0));return n}
  // where the ears are, and how loud and from which side something at x,z is
  ears(){const c=this.G.camera;return c?.focus||this.G.player.pos}
  at(x,z,ref,far=90){const e=this.ears(),h=this.G.camera?.heading||0,dx=x-e.x,dz=z-e.z,up=this.alt||0,d=Math.sqrt(dx*dx+dz*dz+up*up),o=this.pp;o.d=d;o.g=ref/(ref+d)*clamp((far-d)/(far*.35),0,1);o.p=d>.1?clamp((dz*Math.sin(h)-dx*Math.cos(h))/d*Math.min(1,d/5)*.85,-.85,.85):0;return o}
  spatial(k,x,z,g,ref,far,rate=1){const o=this.at(x,z,ref,far);return this.shot(k,g*o.g*1.6,rate,o.p,this.sfx,Math.min(.25,o.d/343),clamp(15000*Math.exp(-o.d/38),900,15000))}
  tap(){const t=performance.now();if(t-(this.tapT||0)<90)return;this.tapT=t;this.shot('tap',1.1,rnd(.96,1.05),0,this.ui)}
  // several things can happen at once (last stop + money + job done): only the most important one is heard
  jingle(k){if(!this.jing||JING[k]>JING[this.jing])this.jing=k;this.jingT??=.07}
  bump(s=3){const p=this.G.player,car=p.spec&&!p.spec.two,g=clamp(.15+s*.07,.2,1);this.shot('hit1',g*.8,rnd(.85,1.1)*(car?.8:1.05));if(s>4&&p.mode!=='walk')this.shot('hit2',g*(car?.8:.55),rnd(.9,1.1)*(car?.85:1.25))}
  land(i){const s=i?.speed??5;this.shot('thud',clamp(.25+s*.06,.3,.95),rnd(.92,1.05));if(!i?.roof&&!(this.G.river?.depth?.(i?.x??0,i?.z??0)>.05))this.shot('sd'+(Math.random()*5|0),.5)}
  bang(k,g){if(this.bangs.length<6)this.bangs.push([k,g])}
  // ---- hits, scrapes and things that fall off (crash_core.js makes them, each one new). bump comes just before crash for the same hit: only one of them is played
  hit(k,o,f=.4,g=1,v=0,w=false){if(!this.live||!o||(this.hits||=[]).length>5)return 0;const p=this.G.player.pos,own=(o.x-p.x)**2+(o.z-p.z)**2<25,a=this.at(o.x,o.z,own?14:9,90);if(a.g<.03)return 0;g*=own?1:Math.min(1,a.g*1.4);this.hits.push([k,clamp(+f||0,.05,1)*(w?-1:1),own?a.p*.5:a.p,g*(this.inside===1&&k!=='glass'?.8:1),v]);return g}
  crash(o){if(o.player)this.bp=0;const f=o.force||0,g=this.hit(o.material,o,f,.66+.38*f);if(!g)return;const c=o.by&&SPECS[o.by]||o.type&&SPECS[o.type];if(o.material==='wall'&&c&&c.kind!=='cycle')this.hit(c.two?'plastic':'metal',o,f*.8,.35+.5*f);if(f>.35)this.shot('hit1',.5*f*g,rnd(.75,1),0,this.sfx,0,o.player?0:4000)}
  part(o){const k=o.kind;if(k==='flat'){this.shot('hiss',.35,rnd(1.25,1.5));this.bang('hit',.3);return}this.hit({wood:'wood',pot:'pot',thing:'plastic',loose:'metal',mirror:'plastic',bumper:'plastic',tool:'tool'}[k]||'plastic',o,(o.force||.4)*(k==='loose'?.45:.8),k==='tool'?.35:.6);if(k==='mirror')this.hit('glass',o,.25,.5)}
  starter(o){const t=this.ac?.currentTime||0,s=this.G.player.spec;if(!s||t<(this.crT||0))return;this.crT=t+.35;const n=START[s.kind];if(n)this.shot(n,.42,rnd(.82,.95)*(o?.ok?1:.88))}
  // ---- water (made of bubbles, see water_core.js). river.js calls this for every splash: size .1 a step, 1 a wheel at speed, 3 a fall from the sky
  water(x,z,k){const R=this.G.river,p=this.G.player;if(!this.live||this.drops.length>5)return;const d=Math.max(.04,R?.depth?.(x,z)??.1),near=(x-p.pos.x)**2+(z-p.pos.z)**2<9;if(near&&p.spec&&k<1.35&&this.wa[wi.bow]>.05)return;   /* its own wheels are one long rush, not a row of splashes */
    const o=this.at(x,z,near?9:3+k*5,45+k*40);if(o.g<.03)return;this.drops.push([k,Math.min(d,1.5),o.p*(near?.4:1),near?.95:o.g*1.25])}
  // legs, wheels, the current round about, and swimming (river.js may set swim 0..1 and under true/false)
  river(dt,t){const R=this.G.river,p=this.G.player,W=this.wa,h=R?.wading||0,v=Math.hypot(p.vx||0,p.vz||0),V=Math.abs(p.v||0),ride=!!p.spec,swim=R?.swim>.3||p.mode==='swim',und=!!R?.under;
    W[wi.wade]=!ride&&!swim&&h>.12?clamp(v/1.6,0,1)*clamp((h-.1)/.45,0,1)*.8:0;W[wi.slow]=clamp((h-.25)/.6,0,1);W[wi.bow]=ride&&h>.03?clamp(V/6.5,0,1)*clamp(.35+h*1.6,0,1)*(p.spec.two?.7:1):0;W[wi.bowV]=V;
    if(swim){this.strokeT-=dt;if(this.strokeT<0){this.arm=!this.arm;if(v>.25||V>.25){this.strokeT=rnd(.72,.98);if(!this.armed)this.drops.push(und?[.3,-2,0,.5]:[.3,-1,this.arm?.35:-.35,.9])}else{this.strokeT=rnd(1.3,2.2);if(!und)this.drops.push([.08,.5,rnd(-.4,.4),.6])}}}else this.strokeT=.1;
    if(und!==this.und_){this.und_=und;if(und){this.drops.push([.7,1.2,0,.8],[.3,-2,0,.8])}else this.drops.push([.9,.3,0,.9])}
    const k=und?420:this.hall?20000*(1-this.hall)**3+320:20000;if(k!==this.uk){this.uk=k;set(this.lid.frequency,k,und?.05:.12,t)}}
  // where is the river broken, where still? looks round the ears a few times a second: a stream that is fast and shallow talks, a deep one hums
  shore(){const R=this.G.river,W=this.wa,e=this.ears(),up=clamp(1-(this.alt||0)/60,0,1);let l=0,r=0,n=0,hum=0,far=0;if(R?.data&&R.depth&&e.x<-60){const f=this.fl,H=this.G.camera?.heading||0,sh=Math.sin(H),ch=Math.cos(H),q=this.turn=(this.turn||0)+.37;
      for(let i=0;i<21;i++){const D=i<5?4:i<12?11:24,a=q+i*2.4,dx=Math.sin(a)*D,dz=Math.cos(a)*D,d=R.depth(e.x+dx,e.z+dz);if(d<=.02)continue;R.flow(e.x+dx,e.z+dz,f);const s=Math.hypot(f.x,f.z),b=clamp((s-.45)/1.1,0,1)*clamp(1.25-d,.12,1)*(d<.05?.4:1),g=b*(i<5?.12:i<12?.075:.035);if(b>0){const p=clamp((dz*sh-dx*ch)/D,-1,1);l+=g*(1-p);r+=g*(1+p);n=Math.max(n,b*(i<5?1:i<12?.6:.25))}hum+=clamp(d-.55,0,1)*clamp(1-s,.1,1)*(i<5?.2:i<12?.07:.02);far+=.05}
      const k=this.nn=(this.nn||0)+(n-(this.nn||0))*.35;W[wi.rapL]+=(clamp(l,0,1)*up-W[wi.rapL])*.35;W[wi.rapR]+=(clamp(r,0,1)*up-W[wi.rapR])*.35;W[wi.near]=k*up;W[wi.hum]=clamp(hum,0,.9)*up;W[wi.rain]=clamp(far*1.6,0,1)*(this.G.weather?.rain||0)*up}else{W[wi.rapL]*=.6;W[wi.rapR]*=.6;if(W[wi.rapL]<.005)W[wi.rapL]=0;if(W[wi.rapR]<.005)W[wi.rapR]=0;W[wi.near]=W[wi.hum]=W[wi.rain]=0}
    // sitting inside, the river is outside
    if(this.inside===1)for(const k of['rapL','rapR'])W[wi[k]]*=.6;W[wi.far]=clamp((this.rv||0)*1.1,0,1)*up*(this.dull||1)}
  // a policeman's pea whistle: a hard tone that trembles
  whistle(o){if(!this.live)return;const p=this.at(o.x,o.z,10,80);if(p.g<.03)return;const a=this.ac,t0=a.currentTime+.02,n=Math.random()<.5?1:2,G=this.g_(0,this.pan(p.p,this.sfx)),f=rnd(2500,2850);let t=t0;for(let i=0;i<n;i++){const d=n===2?i?rnd(.35,.6):.16:rnd(.4,.8),s=a.createOscillator(),q=a.createOscillator(),m=this.g_(130),v=this.g_(0,G),w=this.g_(.35);s.frequency.setValueAtTime(f*.86,t);s.frequency.exponentialRampToValueAtTime(f,t+.05);s.frequency.setValueAtTime(f,t+d-.06);s.frequency.exponentialRampToValueAtTime(f*.9,t+d);q.frequency.value=rnd(26,38);q.connect(m);m.connect(s.frequency);q.connect(w);w.connect(v.gain);v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(.4,t+.02);v.gain.setValueAtTime(.4,t+d-.05);v.gain.linearRampToValueAtTime(0,t+d);w.gain.setValueAtTime(.3,t+d-.05);w.gain.linearRampToValueAtTime(0,t+d);s.connect(v);s.start(t);q.start(t);s.stop(t+d+.02);q.stop(t+d+.02);if(i===n-1)s.onended=()=>G.disconnect();t+=d+.1}G.gain.value=p.g*.42}
  mode(m){if(m==='chute'&&this.md!=='chute')this.shot('chute',.95);this.md=m}
  // ---- horns
  voice(v){let s=this.seed.get(v);if(s===undefined){s=Math.random();this.seed.set(v,s)}return s}
  horn(v){const p=this.G.player,mine=!v||v===p,t=this.ac?.currentTime||0;if(!this.live)return;
    if(mine){const s=p.spec||SPECS[p.mode];if(s)this.horns.on(p.type||p.mode,this.G.jobs?.fit?.has('horn'));return}   /* it sounds as long as it is held: hornsound.js */
    if(t-this.last<.4||v.x===undefined)return;const k=(SPECS[v.type]||NONE).kind,q=this.voice(v),o=this.at(v.x,v.z,9,95);if(o.g<.02)return;this.last=t;if(k==='cycle')return void this.spatial('bell',v.x,v.z,.45,8,60,mix(.92,1.1,q));if(v.type==='AutoRickshaw'&&q*11%1<.45)return this.horns.other(v,.5);
    if(v.type==='SchoolVan'||v.type==='SchoolBus')return void this.acts.play('school',v,.6,mix(.95,1.06,q));if(k==='bus'||k==='truck')this.spatial(q<.75?'air'+(1+(q*5.3|0)):'horn2',v.x,v.z,.55,12,110,q<.75?mix(.94,1.07,q*9%1):.72);else if(k==='car'||k==='van'||k==='tractor')this.spatial(q<.5?'horn':'horn2',v.x,v.z,.5,9,95,mix(.88,1.14,q*2%1));else{this.spatial('beep',v.x,v.z,.5,8,85,mix(.86,1.16,q));if(q*7%1<.5)setTimeout(()=>this.spatial('beep',v.x,v.z,.45,8,85,mix(.86,1.16,q)),190)}}
  // ---- radio: on in anything with an engine and a cabin, silent on foot and on two wheels unless asked for
  radio(next=true){const n=this.rad.next(next);this.G.emit('radio',n);return n}
  tunein(){this.rad.tick()}
  // ---- the player's vehicle: engine, gears, tyres, brakes, springs
  engine(dt,t){const G=this.G,p=G.player,c=G.ctl,D=this.dt,s=p.spec||SPECS[p.mode]||null,A=this.a,cyc=s?.kind==='cycle',free=G.camera?.mode==='free'||G.film?.on;
    if(s!==this.spc){this.spc=s;this.tunein()}
    if(D.key!==this.key_){this.key_=D.key;this.kind=D.key;const h=Math.abs(p.v)>2;if(D.key){if(!h&&s&&START[s.kind]&&!ENGINES[D.key].elec)this.shot(START[s.kind],s.kind==='car'&&!ENGINES[D.key].knock?.5:.42,(ENGINES[D.key].knock?1.12:1)*rnd(.95,1.05));if(s?.kind==='car'&&ENGINES[D.key].knock&&!h)this.shot('diesel',.3)}this.vc.send({engine:D.key||'',seed:1+Math.random()*1e6|0,rpm:D.rpm,heat:D.heat})}
    const v=Math.abs(p.v||0),paved=this.paved!==false,wet=this.wet||0,inn=this.inside,M=this.m,two=!s||s.two,E=D.E;
    if(E){const u=clamp((D.rpm-E.idle)/(E.red-E.idle),0,1);const sl=G.extras?.slow??1;M[0]=D.rpm*(sl<1?.45+.55*sl:1);M[1]=D.load;M[2]=E.heli?(D.on&&!free?.85*G.heli.loud()*(this.playing?.8:1):0):D.on&&s/* thrown off since the last step of the gears */?LOUD[s.kind]*(E.elec?.9:1.12-.24*D.load-.02*u)*(this.playing?.8:1):0;M[3]=v;M[4]=D.lug;M[5]=D.cut?1:0;M[6]=D.heat;M[7]=D.jake}
    for(let i=0;i<D.events.length;i+=2)this.bang(D.events[i],D.events[i+1]*(two?.5:.8));D.events.length=0;
    if(E?.air){if(this.wasV>1&&v<.35)this.shot('hiss',.42,rnd(.88,1.08));this.wasV=v<.35?0:Math.max(this.wasV||0,v)}
    // springs: what the wheels hit
    const hv=p.heaveV||0,jerk=Math.abs(hv-this.hv);this.hv=hv;this.shake=Math.max(this.shake*Math.exp(-dt*5),s&&!free?clamp(jerk*1.6,0,1):0);if(s&&!free&&jerk>.3&&v>1.5&&(this.jerkT||0)<t){this.jerkT=t+.14;this.bang('hit',clamp(jerk*.55,.08,.6)*(two?.5:1)*(s.len>6?1.4:1))}
    const on=s&&s.kind!=='heli'&&!p.air&&!free;A[ai.speed]=v;A[ai.rough]=paved?0:1;A[ai.wet]=wet;A[ai.roll]=on?clamp(v/20,0,1.15)*(cyc?.17:two?.24:s.len>6?.42:.32)*(paved?1:1.9):0;
    const slip=Math.abs(p.slip||0),spin=on&&!cyc&&c.gas>.8&&D.gear===0&&v>.8&&v<4&&!two&&s.acc>4&&D.on?.22:0,sk=!on||cyc?0:clamp(Math.max((slip-1.2)/4.5,c.hand&&v>3?.35+v*.03:0,c.brake>.8&&v>11?.25:0,spin),0,1)*(two?.55:1);A[ai.skid]=sk*.6;
    // some brakes sing before a stop, some do not
    const bk=on&&(c.brake>.1||c.hand)&&p.v>.4;if(bk&&!this.brk)this.sq=Math.random()<({bus:.7,truck:.8,auto:.55,van:.35,cycle:.45}[s.kind]||.22)?rnd(.35,1):0;this.brk=bk;A[ai.squeal]=bk&&v<7?this.sq*clamp((7-v)/4,0,1)*clamp(v/1.2,0,1)*.13*(s.len>6?1.5:1):0;
    const pd=cyc&&c.gas>.05;A[ai.wheel]=on&&cyc&&!pd&&v>.5?clamp(.25+v*.05,0,.6):0;A[ai.chain]=on&&pd&&v>.2?.4:0;A[ai.creak]=on&&!two?1:0;A[ai.cabin]=on&&!two?(inn?.75:.3)*(s.len>6?1.3:s.kind==='auto'?1.4:.7):0}
  // ---- other people's vehicles: the same engines in a cheaper make, at most four at a time
  traffic(dt,t){const V=this.V,G=this.G,e=this.ears(),L=G.traffic?.list||[],N=this.near,D=this.nd,up=this.alt||0;if(!V.length)for(let i=0;i<NV;i++)V.push({v:null,d:0,dr:0,t:0,m:[0,'pulsar',0,0,0,0,1,0]});const own=G.player.spec&&!G.player.spec.two?.72:1;   /* sitting in a cabin, or behind it */N.fill(null);D.fill(1e9);let cnt=0;
    if(up<70)for(let i=0;i<L.length;i++){const v=L[i];if(!v||v.x===undefined)continue;const dx=v.x-e.x,dz=v.z-e.z;let d=dx*dx+dz*dz;if(d>4900)continue;cnt++;const s=v.spec||SPECS[v.type];if(!s||s.kind==='cycle')continue;if(s.len>6)d*=.6;for(let q=0;q<NV;q++)if(V[q].v===v){d*=.65;break}
      for(let j=0;j<NV;j++)if(d<D[j]){for(let m=NV-1;m>j;m--){D[m]=D[m-1];N[m]=N[m-1]}D[j]=d;N[j]=v;break}}this.cnt=cnt;
    for(const o of V)if(o.v&&!N.includes(o.v)){o.v=null;o.t=t+.3;o.m[4]=0}
    for(const v of N){if(!v)continue;let o=null,b=null;for(const q of V){if(q.v===v){o=q;break}if(!q.v&&t>=q.t&&!b)b=q}const s=v.spec||SPECS[v.type],q=this.voice(v),a=this.at(v.x,v.z,6,66),d=a.d,m=(o||b)?.m;if(!m)continue;if(!o){o=b;o.v=v;o.d=d;o.dr=0;m[0]=++this.ids;m[1]=engineOf(v.type,q)||'wagonr'}
      // passing by: the note drops as it goes away (a little more than in nature, so that a phone shows it)
      o.dr+=((o.d-d)/dt-o.dr)*.35;o.d=d;const dop=clamp(1+o.dr*1.6/343,.85,1.18),z=Math.abs(v.v||0),near=clamp(1-d/60,0,1),acc=v.acc||0;m[2]=rpmAt(v.type in SPECS?v.type:'WagonR',z,q)*dop*(.97+.06*q);m[3]=z<.3?0:clamp(.42+acc*.45,0,1);m[4]=STREET[s.kind]*own*a.g*(.55+.45*clamp(z/4,0,1)+.25*m[3])*1.2;m[5]=a.p;m[6]=.08+.85*near*near;m[7]=z}
    // a jam all around must not drown the player's own engine
    let S=0;for(const o of V)S+=o.m[4]*o.m[4];const top=G.player.spec?.42:.7;if(S>top*top){const k=top/Math.sqrt(S);for(const o of V)o.m[4]*=k}
    }
  // ---- the place around the player
  place(t){const G=this.G,e=this.ears(),p=G.player,film=G.film?.on,y=film?G.film.eyeY:e.y??p.pos.y,free=film||G.camera?.mode==='free',gy=G.world.height?.(e.x,e.z,free||p.air?undefined:y+.5);this.alt=p.air&&p.alt!==undefined&&!free?p.alt:gy===null||gy===undefined?this.alt||0:Math.max(0,y-gy-1.5);const hi=this.high=clamp((this.alt-8)/130,0,1);this.paved=G.world.isPaved?.(p.pos.x,p.pos.z);const W=G.weather;this.wet=W?Math.max(W.wet||0,W.rain||0):0;
    // walls left and right, and a roof of concrete: how the street answers
    const n=p.near,wd=this.wall;if(n?.cast&&!free&&!p.air&&n.n!==undefined){const a=p.h||0,b=Math.cos(a),q=-Math.sin(a);wd[0]=n.cast(p.pos.x,p.pos.y+1.6,p.pos.z,b,q,0,14,.15);wd[1]=n.cast(p.pos.x,p.pos.y+1.6,p.pos.z,-b,-q,0,14,.15)}else wd[0]=wd[1]=14;
    const roof=free||p.air?null:G.world.height?.(p.pos.x,p.pos.z);this.under=roof!==null&&roof!==undefined&&roof>p.pos.y+2.6?1:0;const E=this.echo,ca=Math.max(0,1-wd[0]/13)+Math.max(0,1-wd[1]/13);set(E.in.gain,this.under?.6:clamp(ca*.2,0,.3),.3,t);for(let i=0;i<2;i++){set(E.d[i].delayTime,this.under?.031+.013*i:clamp(2*wd[i]/343+.014+.009*i,.016,.11),.35,t);set(E.g[i].gain,this.under?.62:.12+.12*ca,.3,t)}
    const s=p.spec,shut=s&&!s.two&&!free;if(p.aloft)this.alt=G.heli.agl;this.inside=shut&&G.camera?.view==='first'?s.kind==='auto'?.45:1:0;const I=this.inside;set(this.cab.frequency,I===1?1500:I?5200:18000,.12,t);set(this.hum.gain,I*5,.12,t);set(this.eng.gain,I===1?1.15:1,.12,t);set(this.rest.frequency,I===1?2300:I?7000:18000,.12,t);this.dull=I===1?.55:1;
    let c=0,b=0;for(const q of G.places||[]){const dx=q.x-e.x,dz=q.z-e.z,d=dx*dx+dz*dz;c=Math.max(c,(BUSY[q.id]||0)*Math.exp(-d/9000));b=Math.max(b,(SHOPS[q.id]||0)*Math.exp(-d/8000))}c=Math.max(c,Math.min(.7,(this.cnt||0)*.09));this.busy=c;
    const i=clamp((e.z+1280)/50,0,47),k=Math.min(46,i|0),rx=mix(TINAU[k],TINAU[k+1],i-k),rd=Math.max(0,Math.abs(e.x-rx)*.85-12),r=1/(1+(rd/26)**2)*(rd<170?1:0);this.rv=r;/* who rides hears his own machine first */const ride=this.dt.on&&p.spec&&!free?1-.4*clamp(Math.abs(p.v)/9,0,1):1,dq=(this.playing?.72:1)*(this.dull||1)*ride,hr=G.light?.time??16.6,day=clamp(Math.min((hr-5)/2.5,(22-hr)/2.5),.12,1);this.town.place(t,e,hi,dq,r,rx,c,b);this.rad.tick();const own=1-.45*Math.min(1,(this.town.v.market+this.town.v.station)*1.4)*(this.town.g.market?1:0);
    if(this.amb){const w=1-hi*.75,q=dq;   /* sitting inside with the radio on */set(this.amb.chowk.gain,clamp(.08+c*.6,0,.62)*(.45+.55*day)*own*(1-r*.35)*w*q,.5,t);set(this.amb.bazaar.gain,b*.42*day*own*(1-hi)**2*q,.5,t);set(this.amb.lane.gain,(.42-.3*Math.max(c,b))*(.35+.65*day)*(this.town.g.dawn?.6:1)*(1-hi)**1.5,.5,t);set(this.bed.frequency,Math.min(this.inside===1?1500:16000*(1-(this.hall||0))**3+(this.hall?260:0),mix(16000,900,Math.sqrt(hi))),.4,t)}}
  spots(dt){const G=this.G,e=this.ears(),t=this.ac.currentTime;if(this.high>.35)return;this.town.frame(dt);
    if((this.spot-=dt)<0){const c=this.busy||0;this.spot=rnd(6,15);const a=rnd(0,6.283),d=rnd(22,55),x=e.x+Math.sin(a)*d,z=e.z+Math.cos(a)*d,r=Math.random();if(r<.34)this.spatial(pick(['dog1','dog2']),x,z,.6*(1-c*.5),12,90,rnd(.88,1.12));else if(r<.72)this.spatial('crow',x,z,.55,13,90,rnd(.93,1.08));else if(r<.8&&c<.4)this.spatial('rooster',x,z,.4,12,90,rnd(.95,1.04));else if(r<.9&&c<.7)this.spatial('ghanti',x,z,.3,10,80,rnd(.9,1.1))}
    let T=TEMPLES[0],td=1e9;for(const a of TEMPLES){const d=Math.hypot(e.x-a[0],e.z-a[1]);if(d<td){td=d;T=a}}if((this.bell=(this.bell??4)-dt)<0){this.bell=rnd(20,45);if(td<170){this.spatial('temple',...T,.45,26,175);if(Math.random()<.5)this.bell=rnd(1.8,2.6)}}
    // drivers here greet every corner with the horn: now and then one near the player does
    if((this.honk-=dt)<0){const c=this.busy||0;this.honk=rnd(5,12)/(.35+c);if(t-this.last>2.5){const L=G.traffic?.list||[];for(let n=0;n<6&&L.length;n++){const v=pick(L);if(!v||v.x===undefined||Math.abs(v.v)<.8)continue;const d=Math.hypot(v.x-e.x,v.z-e.z);if(d>10&&d<75){this.horn(v);break}}}}}
  steps(dt){const p=this.G.player;if(p.mode!=='walk'||p.air||this.G.camera?.mode==='free'){this.step=.3;return}const v=Math.abs(p.v);if(v<.35){this.step=.3;return}this.step+=v*dt;const L=v>2.8?1.12:.7;if(this.step>L){this.step-=L;let i=Math.random()*5|0;if(i===this.si)i=(i+1)%5;this.si=i;const run=v>2.8,wet=this.wet||0,g=(run?.5:.3)*rnd(.75,1.12),soft=this.paved===false;const bank=this.G.river?.depth?.(p.pos.x,p.pos.z)??-9;if(this.G.river?.wading>.02)return;if(p.roof&&this.acts.onTin(p.pos))this.hit('tin',p.pos,run?.12:.06,.4);if(soft&&bank>-.4&&!p.roof){this.shot('sd'+((i+1)%5),g*.6,rnd(1.1,1.5),rnd(-.2,.2),this.sfx,rnd(.02,.05));if(Math.random()<.8)this.drops.push([rnd(.03,.07),.03,rnd(-.2,.2),(run?.7:.45)*(1+bank)])}this.shot((p.roof?'sa':soft?'sd':'sa')+i,g*(p.roof?.8:1),rnd(.88,1.12)*(p.roof?.8:1));if(soft&&Math.random()<.45)this.shot('sd'+((i+2)%5),g*.35,rnd(1.15,1.45),0,this.sfx,rnd(.03,.07));if(wet>.3)this.bang('splash',(run?.32:.18)*wet*rnd(.6,1.2))}}
  air(t){const p=this.G.player,N=this.noise,v=Math.abs(p.v||0),fall=p.mode==='fall',ch=p.mode==='chute',vy=Math.abs(p.vy||0),two=!p.spec||p.spec.two,free=this.G.film?.on||this.G.camera?.mode==='free';let w=0,f=480;
    if(free){w=.05+this.high*.13;f=420}else if(fall){const k=clamp(Math.hypot(v,vy)/50,.15,1);w=.16+.95*k;f=380+620*k}else if(ch){w=.2+.012*Math.hypot(v,vy);f=430}else{const k=clamp(v/28,0,1);w=.5*k*k*(two?1:.45)+.03*k+this.high*.16;f=380+500*k}
    const A=this.a,W=this.G.weather,rain=(W?.rain||0)*(W?.shelter??1),shut=p.spec&&!p.spec.two&&!free&&!ch&&!fall;A[ai.wind]=w*.62*(this.dull||1);A[ai.windF]=f;A[ai.buffet]=fall?.9:two&&v>14?clamp((v-14)/16,0,.6):ch?.25:.12;A[ai.flap]=ch?.5:fall?.32:0;A[ai.flapF]=fall?15:7+v*.35;A[ai.leaves]=clamp((W?.storm||0)*.6+(W?.rain||0)*.15+(W?.gale||0)*.7,0,1);
    A[ai.rain]=rain*(this.inside===1?.2:shut?.34:.45);A[ai.roof]=shut?rain*(this.inside?.7:.11):0}
  // everything the engine room has to know, 30 times a second
  post(){const m={me:this.m,air:this.a,cars:this.C||=this.V.map(o=>o.m)};if(this.wa.some(v=>v>0)||this.wet_){m.water=this.wa;this.wet_=this.wa.some(v=>v>0)}if(this.hits?.length){m.hits=this.hits;this.hits=[]}if(this.drops.length){m.drops=this.drops;this.drops=[]}if(this.bangs.length){m.bang=this.bangs;this.bangs=[]}if(this.ack)m.ack=this.ack;this.vc.send(m)}
  tick(dt){this.dt.step(dt)}
  frame(dt){if(!this.live)return;this.steps(dt);if((this.acc+=dt)<.04)return;dt=Math.min(.2,this.acc);this.acc=0;this.horns.frame(dt);const t=this.ac.currentTime;if((this.slow-=dt)<0){this.slow=.25;this.place(t);this.shore()}
    if(this.jing&&(this.jingT-=dt)<0){const k=this.jing;this.shot(k,k==='coin'?.6:.75,1,0,this.ui);this.jing=null;this.jingT=undefined;this.duck=k==='win'||k==='fail'?1.6:.6}
    this.engine(dt,t);this.acts.frame(dt);this.river(dt,t);this.traffic(dt,t);if(this.G.started||this.fake)this.spots(dt);this.air(t);this.post();this.duck=Math.max(0,(this.duck||0)-dt);set(this.mus.gain,this.playing?(this.duck?.24:.5)*(this.G.settings?.radioVol??1):0,.15,t)}
}
