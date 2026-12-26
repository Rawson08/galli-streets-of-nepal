// The horns and the melodies for going back. A horn sounds as long as it is held: a steady one is a loop cut from its own recording, an air horn plays one tune after the other,
// a rubber bulb and a bell are pressed again and again.
import MAP from './snd_map.js';
import {controls,REV} from './controls.js';
// recorded: a rubber bulb horn three times and an electric rickshaw's horn (data/snd/horn.mp3, fetched when the first one is near): [start, length] in s
const REAL={b0:[0.25,0.2397],b1:[0.5897,0.2872],b2:[0.9769,0.3134],tuk:[1.3903,0.8652]};
// the horns of the workshop: [recording, height, loudness, which tune]
export const HORNS={beep:['beep',1,.5],two:['horn',1,.5],deep:['horn2',.78,.6],bulb:['bulb',1,.6],tuk:['tuk',1,.5],air1:['air',1,.5,1],air2:['air',1,.5,2],air3:['air',.94,.5,3],air4:['air',1,.5,4]};
export class HornSound{
  constructor(S){this.S=S;this.G=S.G;this.now=null;this.cut={};this.tune=Math.random()*4|0;this.t=0;this.note=0;this.next=0}
  // is the file with the recorded ones here? Asks for it the first time
  get real(){const S=this.S;if(!this.asked&&S.get){this.asked=true;S.get('horn')}return S.buf.horn}
  // a piece from the middle of a steady tone that can be repeated without a click: the end is where the wave looks most like the start
  loop(k){if(this.cut[k])return this.cut[k];const f=REAL[k]?'horn':'fx',b=this.S.buf[f],r=b.sampleRate,d=b.getChannelData(0),[s,l]=REAL[k]||MAP.fx[k],o=s+this.S.lag[f],a=(o+l*.32)*r|0,W=r*.012|0;let best=1e9,e=0;for(let i=(o+l*.6)*r|0,z=(o+l*.78)*r|0;i<z;i++){let q=0;for(let j=0;j<W;j+=3){const x=d[a+j]-d[i+j];q+=x*x;if(q>best)break}if(q<best){best=q;e=i}}return this.cut[k]=[a/r,e/r]}
  // one recording with its own volume, so that it can be let go softly
  play(o,k,g,r,loop){const S=this.S,a=S.ac,n=a.createBufferSource(),G=a.createGain(),f=REAL[k]?'horn':'fx',[s,l]=REAL[k]||MAP.fx[k],at=s+S.lag[f];G.gain.value=g;n.buffer=S.buf[f];n.playbackRate.value=r;n.connect(G);G.connect(S.sfx);n.onended=()=>{n.disconnect();G.disconnect()};if(loop){n.loop=true;[n.loopStart,n.loopEnd]=this.loop(k);n.start(0,at)}else n.start(0,at,l+.03);o.L.push([n,G])}
  on(type,big){const S=this.S;if(!S.live||!S.buf.fx)return;const a=S.ac,t=a.currentTime;this.stop(.03);const own=HORNS[this.G.player?.fit?.horn];let[k,r0,g,tune]=own||controls(type).snd;if(k==='tuk'&&!this.real){k='beep';r0=.84}if(own)big=false;const r=r0*(big?.86:1),o=this.now={k,tune,r,g:g*(big?1.5:1),t0:t,held:true,L:[]};S.last=t;
    if(k==='air')return this.air(o);if(k==='bulb'||k==='bell'||k==='school')return this.again(o);
    this.play(o,k,o.g,r,1);if(k[0]==='h'||big)this.play(o,'horn2',big?.5:.18,r,1);o.min=k==='beep'||k==='tuk'?.13:.19}
  air(o){const S=this.S,k='air'+(o.tune||1+(this.tune++)%4),l=MAP.fx[k][1]/o.r;o.L=[];this.play(o,k,o.g,o.r);o.min=.45;o.till=S.ac.currentTime+l*.97}
  again(o){const S=this.S;o.min=0;if(o.k==='school'){if(!S.shot('school',o.g*(o.n?.8:1),o.r,0,S.sfx,0,0,'acts'))S.shot('horn2',o.g,1.2);o.till=S.ac.currentTime+1.05;o.n=1;return}if(o.k==='bell'){S.shot('bell',o.g*.42,1+Math.random()*.03);o.till=S.ac.currentTime+.34}else{this.bulb(o.g,0,.26,1);o.till=S.ac.currentTime+.52}o.n=(o.n||0)+1}
  // paa: a reed blown by a rubber ball. up = the ball fills again: short and higher
  bulb(g,pan,len,f){const S=this.S,a=S.ac;if(this.real&&S.ac){const k='b'+(Math.random()*3|0),[s,l]=REAL[k],n=a.createBufferSource(),G=S.g_(g*1.7,pan?S.pan(pan,S.sfx):S.sfx);n.buffer=S.buf.horn;n.playbackRate.value=f*(.98+Math.random()*.04);n.connect(G);n.onended=()=>G.disconnect();n.start(0,s+S.lag.horn,l);return}const t=a.currentTime+.005,G=S.g_(0,pan?S.pan(pan,S.sfx):S.sfx),p=S.f_('bandpass',1050*f,1.1,G),h=S.f_('bandpass',2500*f,2.2,G),W=[[1,.6],[2.01,.25],[.996,.35]];for(const[m,v]of W){const o=a.createOscillator(),q=S.g_(v);o.type='sawtooth';o.frequency.setValueAtTime(330*f*m*.86,t);o.frequency.exponentialRampToValueAtTime(330*f*m,t+.045);o.frequency.setValueAtTime(330*f*m,t+len*.6);o.frequency.exponentialRampToValueAtTime(330*f*m*.9,t+len);o.connect(q);q.connect(p);q.connect(h);o.start(t);o.stop(t+len+.03);if(m===1)o.onended=()=>G.disconnect()}
    G.gain.setValueAtTime(0,t);G.gain.linearRampToValueAtTime(g*1.25,t+.018);G.gain.setValueAtTime(g*1.1,t+len*.55);G.gain.linearRampToValueAtTime(0,t+len)}
  off(){const o=this.now;if(o)o.held=false}
  stop(f=.05){const o=this.now;if(!o)return;this.now=null;const t=this.S.ac.currentTime;for(const[n,G]of o.L){G.gain.setTargetAtTime(0,t,f/3);n.stop(t+f*2)}}
  // someone else's bulb
  other(v,g){const S=this.S,o=S.at(v.x,v.z,8,85),q=S.voice(v);if(o.g>.03){this.bulb(g*o.g*1.5,o.p,.2+.1*q,.88+.3*q);if(q<.5)setTimeout(()=>S.live&&this.bulb(g*o.g*1.4,o.p,.16,.9+.3*q),260)}}
  // called 30 times a second or so
  frame(dt){const S=this.S,a=S.ac;if(!S.live)return;const t=a.currentTime,o=this.now;if(o){const d=t-o.t0;if(o.k==='air'){if(t>=o.till){if(o.held)this.air(o);else this.now=null}else if(!o.held&&d>o.min)this.stop(.09)}else if(o.k==='bulb'||o.k==='bell'||o.k==='school'){if(!o.held)this.now=null;else if(t>o.till)this.again(o)}else if(!o.held&&d>o.min)this.stop();else if(d>20)this.stop()}
    this.back(dt,t)}
  // going back: a small box under the vehicle plays its tune
  back(dt,t){const p=this.G.player,s=p.spec,k=s?controls(p.type).rev:null,on=k&&p.v<-.35&&!p.air;if(!on){if(this.note){this.note=0;this.next=0}return}if(t<this.next)return;if(k==='beep'){this.next=t+.62;this.note=1;this.S.shot('beep',.09,1.5);return}
    const M=REV[k],[n,d]=M[this.note%M.length];this.note++;this.next=Math.max(t,this.next||0)+d;if(n===null)return;this.tone(440*2**(n/12),d*.95,.05,0)}
  tone(f,d,g,pan,far=5200){const S=this.S,a=S.ac,t=a.currentTime+.01,G=S.g_(0,S.f_('lowpass',far,.5,pan?S.pan(pan,S.sfx):S.sfx)),o=a.createOscillator();o.type='square';o.frequency.value=f*2;o.connect(G);G.gain.setValueAtTime(0,t);G.gain.linearRampToValueAtTime(g,t+.006);G.gain.setTargetAtTime(g*.55,t+.02,.05);G.gain.setTargetAtTime(0,t+d*.8,.02);o.start(t);o.stop(t+d+.08);o.onended=()=>G.disconnect()}
}
