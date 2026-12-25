// The radio: in the cabin, from outside when the driver has got out and left it on, and at some tea shops. A programme comes in pieces of 24 s, never more than two in memory;
// nothing is fetched before a radio really plays. The programme runs on by the clock, whether somebody listens or not.
import MAP from './snd_map.js';
import SEG,{LAP} from './stations.js';
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
export const STATIONS=[['radio1','Tinau FM'],['radio2','Jhari FM'],['dohori','Lok Dohori'],['beats','Butwal Beats'],['lofi','Chiya Lo-fi'],['rock','Pahadi Rock']];
// what is on when nobody has chosen yet
const FIRST={truck:2,auto:2,bus:3,van:3};
class Stream{
  constructor(S,key){const a=S.ac;this.S=S;this.key=key;this.g=S.g_(0);this.src=[];this.dead=false;[this.n,this.len]=SEG[key]||[1,MAP[key][key][1]];
    // two ways out: the loudspeaker in the cabin, and through metal and air to somebody outside
    this.a=S.g_(0,S.small);this.la=S.f_('lowpass',16000,.4,this.a);this.b=S.g_(0,S.sum);this.pn=S.pan(0,this.b);this.lb=S.f_('lowpass',900,.5,S.f_('highpass',160,.5,this.pn));this.g.connect(this.la);this.g.connect(this.lb);
    this.i=-1;this.when=0;this.at=(Date.now()/1000+key.length*37)%(this.n*this.len);this.need()}
  name(i){return SEG[this.key]?this.key+'_'+i:this.key}
  need(){const S=this.S,i=this.i<0?this.at/this.len|0:this.i%this.n,f=this.name(i),A=S.asked||={};if(!S.buf[f]&&!A[f]&&S.get){A[f]=1;S.get(f).then(()=>{delete A[f]})}return S.buf[f]}
  // four times a second: put the next piece behind the one that plays
  tick(){const S=this.S,t=S.ac.currentTime;if(this.dead)return;if(!SEG[this.key]){if(this.i<0&&this.need()){this.i=0;this.put(S.loop(this.key,this.key,this.g,1,this.at/this.len));this.g.gain.setTargetAtTime(1,t+.1,.25)}return}
    if(this.i>=0&&t<this.when-14)return;const b=this.need();if(!b)return;const first=this.i<0;let off=0;if(first){this.i=this.at/this.len|0;off=this.at-this.i*this.len;if(this.len-off<3)off=this.len-3}
    const i=this.i%this.n,f=this.name(i),late=!first&&this.when<t+.02,w=first||late?t+.05:this.when,s=S.ac.createBufferSource(),g=S.g_(0,this.g);s.buffer=b;s.connect(g);g.gain.setValueAtTime(0,w);g.gain.linearRampToValueAtTime(1,w+LAP);const end=w+this.len-off;g.gain.setValueAtTime(1,end);g.gain.linearRampToValueAtTime(0,end+LAP);s.start(w,MAP[f].p[0]+S.lag[f]+off,this.len-off+LAP);s.stop(end+LAP);
    s.onended=()=>{s.disconnect();g.disconnect();if(this.n>1&&!(this.S.rad.st?.key===this.key&&!this.dead&&this.name(this.i%this.n)===f))delete S.buf[f]};this.put(s);if(first)this.g.gain.setTargetAtTime(1,t,.2);this.when=end;this.i=i+1}
  put(s){this.src.push(s);if(this.src.length>2)this.src.shift()}
  get on(){return this.i>=0}
  stop(){const S=this.S,t=S.ac.currentTime;this.dead=true;this.g.gain.cancelScheduledValues?.(t);this.g.gain.setTargetAtTime(0,t,.12);for(const s of this.src)try{s.stop(t+.8)}catch(e){}setTimeout(()=>{this.g.disconnect();this.a.disconnect();this.b.disconnect()},1200)}
}
export class Radio{
  constructor(S){this.S=S;this.G=S.G;this.st=null;this.left=null;this.pick=false;this.shop=null;this.how=''}
  reset(){this.st=null}
  // which station does this vehicle have?
  tune(s){const S=this.S;return S.st<0?null:STATIONS[!this.pick&&!S.manual&&s?FIRST[s.kind]??0:S.st]}
  next(n){const S=this.S,N=STATIONS.length,s=this.G.player?.spec,now=S.playing?STATIONS.findIndex(q=>q[0]===S.playing):S.st;if(n===false)S.st=-1;else if(typeof n==='number')S.st=clamp(n|0,-1,N-1);else if(S.playing||S.manual||S.st<0)S.st=now+1>=N?-1:now+1;this.pick=true;S.manual=S.st>=0;this.tick();return S.st<0?'Radio off':STATIONS[S.st][1]}
  // four times a second, and at every change
  tick(){const S=this.S,G=this.G,a=S.ac;if(!a||!S.small)return;const p=G.player,s=p?.spec,cab=s&&!s.two,t=a.currentTime,e=S.ears(),hour=G.light?.time??16.6;let key=null,how='',ga=0,la=16000,gb=0,lb=900,o=null;
    if(cab||s&&S.manual){const q=this.tune(s);key=q?.[0]||null;how='in';const I=S.inside;ga=I===1||s.two?1:I?.9:.62;la=I===1||s.two?16000:I?9000:4200;this.left=key&&cab?{x:p.pos.x,z:p.pos.z,key,t:G.time||0}:null}
    else{const L=this.left;let d=0;if(L&&((d=Math.hypot(L.x-e.x,L.z-e.z))>45||(G.time||0)-L.t>150))this.left=null;
      if(this.left){key=L.key;how='left';o=S.at(L.x,L.z,3.5,42);gb=o.g*.55;lb=1050}
      else{// some tea shops have one on the shelf
        let b=null,bd=this.shop?22:17;if(hour>6&&hour<20.5&&!s)for(const q of G.life?.stalls||[])if(q.kind==='tea'&&Math.abs(q.x-e.x)<22&&Math.abs(q.z-e.z)<22){const r=Math.abs(Math.sin(q.x*7.31+q.z*3.77)*1000)%1;if(r<.55){const m=Math.hypot(q.x-e.x,q.z-e.z);if(m<bd){bd=m;b=q;b.st=STATIONS[r<.25?2:r<.42?0:4][0]}}}
        this.shop=b;if(b){key=b.st;how='shop';o=S.at(b.x,b.z,3,24);gb=o.g*.34;lb=3400}}}
    if(S.high>.3||G.film?.on&&how!=='in')gb=0;
    if(this.st?.key!==key){this.st?.stop();this.st=key?new Stream(S,key):null}this.how=how;const R=this.st;S.playing=how==='in'&&R?.on?key:null;if(!R)return;R.tick();S.playing=how==='in'&&R.on?key:null;const v=G.settings?.radioVol??1;
    S.knob(R.a.gain,ga,.15,t);S.knob(R.la.frequency,la,.15,t);S.knob(R.b.gain,gb*v,.2,t);S.knob(R.lb.frequency,lb,.2,t);if(o&&R.pn.pan)S.knob(R.pn.pan,o.p,.2,t)}
}
