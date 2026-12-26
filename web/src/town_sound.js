// The town round the player, from field recordings: bazaar and bus station, street sellers, rain on tin, the night by the river, the birds of the morning, the evening bells.
// Each file is fetched only when its place, hour or weather comes near, one at a time, never before the first sounds are in; what was not needed for a while is let go again.
import MAP from './snd_map.js';
import SAY from './voice_text.js';
import {heard} from './food.js';
const clamp=(v,a,b)=>v<a?a:v>b?b:v,rnd=(a,b)=>a+Math.random()*(b-a),near=(d,r)=>Math.exp(-d*d/(r*r)),ramp=(h,a,b,c,d)=>clamp((h-a)/(b-a),0,1)*clamp((d-h)/(d-c),0,1);
// [x, z, how far it reaches, buying and selling, buses and waiting people]
const SPOTS=[[-14,-538,85,1,.1],[78,775,95,.45,1],[232,-22,75,.35,.6],[126,-24,75,.75,.35],[73,-96,80,.85,.15],[182,-76,65,.6,.1],[151,368,80,.5,.55],[221,462,70,.45,.2],[285,-1142,75,.4,.4]];
export const TIN_ROOFS=[[-14,-538,45],[78,760,60]];
const TIN=TIN_ROOFS,CART={panipuri:1,momo:1,juice:1,tea:1,chatpate:1};
const SELL={momo:'vendor_momo',tea:'vendor_chiya',coffee:'vendor_chiya',fruitcart:'vendor_fruit',teashop:'vendor_chiya',momoshop:'vendor_momo',fruitshop:'vendor_fruit'},WOMAN=/sari|kurti|blouse/,BUS=/HiAce|IndianBus/;
// sellers without a recorded voice answer in a speech bubble only
const THANKS={corn:['Nun khursani pugyo?','Poleko makai, tato!'],sweets:['Tato jeri, hajur!','Aunus hai, feri!'],panipuri:['Piro chha hai!','Ajhai ek?'],chatpate:['Piro chha hai!','Mitho chha, hajur!'],lassi:['Chiso chha, hajur!','Matka pani lanus, hajur!'],lollipop:['Piro chha hai!','Tato chha, bistari!'],sausage:['Sauce haldiu, hajur?','Tato chha hai!'],springroll:['Mitho chha, hajur!','Achar thapau?'],coffee:['Chini pugyo, hajur?','Tato chha hai!'],juice:['Chiso chha, hajur!','Kagati haldinchhu hai!']};
export const TEMPLES=[[164,-184],[196,107]];
export class Town{
  constructor(S){this.S=S;this.G=S.G;this.g={};this.src={};this.idle={};this.busy=false;this.fail={};this.call=6;this.croak=3;this.caw=2;this.last=-1;this.look=1;this.quietT=3;this.said=new WeakMap;this.moo=5;this.G.on?.('buy',e=>e?.o&&setTimeout(()=>this.answer(e),650))/* the garage buys too, there is no seller */;this.v={market:0,station:0,tin:0,night:0,dawn:0,bells:0}}
  // a file: wanted now? then fetch, and start its loops silently
  need(f,on,dt){const S=this.S;if(on){this.idle[f]=0;if(!S.buf[f]&&!this.busy&&S.get&&S.buf.amb&&!(this.fail[f]>2)){this.busy=true;S.get(f).then(()=>{this.busy=false;if(!S.buf[f])this.fail[f]=(this.fail[f]||0)+1})}}
    else if(S.buf[f]&&(this.idle[f]=(this.idle[f]||0)+dt)>90){for(const n of this.src[f]||[]){try{n.stop()}catch(e){}n.disconnect()}for(const k in MAP[f])if(this.g[k]){this.g[k].disconnect();delete this.g[k]}delete this.src[f];delete S.buf[f]}
    if(S.buf[f]&&!this.src[f]){const L=this.src[f]=[];for(const k in MAP[f])if(MAP[f][k][2]){const g=this.g[k]=S.g_(0,S.bed);
      if(k==='bells'){const lp=this.lp=S.f_('lowpass',5000,.3,g),p=this.pn=S.pan(0,lp);L.push(S.loop(f,k,p,1,Math.random()))}
      else for(const s of[-1,1])L.push(S.loop(f,k,S.pan(.75*s,g),s<0?1:.983,s<0?.1:.57))}}}
  // twice a second: who near the player has a reason to say something?
  talk(e){const G=this.G,S=this.S,t=G.time||0,P=G.player;let want=false,bus=null,bd=30,st=null,sd=9.5;
    for(const v of G.traffic?.list||[])if(v.stop===2&&BUS.test(v.type)){const d=Math.hypot(v.x-e.x,v.z-e.z);if(d<60)want=true;if(d<bd&&!(this.said.get(v)>t)){bd=d;bus=v}}
    for(const q of G.life?.stalls||[])if(SELL[q.kind]&&Math.abs(q.x-e.x)<30&&Math.abs(q.z-e.z)<30){const d=Math.hypot(q.x-e.x,q.z-e.z);want=true;if(d<sd&&!(this.said.get(q)>t)&&G.crowd?.posted?.get(q)?.on){sd=d;st=q}}
    if(!want&&P.mode==='walk')for(const o of G.life?.list||[])if(o.shop&&Math.abs(o.x-e.x)<9&&Math.abs(o.z-e.z)<9){want=true;break}
    this.need('voice',want||this.beasts,.5);if(!S.buf.voice||this.quietT>0||G.film?.on)return;
    if(bus&&!(st&&sd<5)){this.said.set(bus,t+rnd(3.4,6));const l=SAY.conductor,n=l.length,i=this.other('b',Math.random()<.55?n-3+(Math.random()*3|0):Math.random()*(n-3)|0,n);this.quietT=2.6;this.one('voice',l[i][0],bus.x,bus.z,.85,6,45,this.pitch(bus))}
    else if(st&&Math.abs(P.v||0)<7){const p=G.crowd.posted.get(st),f=WOMAN.test(p.who)?'f':'m',l=SAY[SELL[st.kind]].filter(q=>q[1]===f),q=l[this.other(st.kind+f,Math.random()*l.length|0,l.length)];this.said.set(st,t+rnd(28,55));this.quietT=4;G.crowd.hello=t+3.5;const top=(p.stool!==undefined?1.3:1.8)*p.scale;
      if(this.one('voice',q[0],p.x,p.z,.85,5,32,this.pitch(p)))G.emit('greet',{who:{get x(){return p.x},get y(){return p.y+top},get z(){return p.z}},x:p.x,y:p.y+top,z:p.z,text:q[2]})}}
  // somebody bought a bite: the one who sold it says a word, whether the calling is quiet at the moment or not
  answer({o,x,z}){if(!o)return;/* bought in the garage: no seller */const G=this.G,k=SELL[o.kind];let p=null,f,at;if(o.shop){const[a,y,b,w]=o.shop;f=[1,3,4,7].includes(w)?'f':'m';at={x:a,y:y+1.85,z:b}}
    else{let d=2.6;for(const[s,q]of G.crowd?.posted||[]){if(o.at&&!s.cook)continue;const e=Math.hypot(s.x-x,s.z-z);if(q.on&&e<d){d=e;p=q}}if(!p)return;f=WOMAN.test(p.who)?'f':'m';const top=(p.stool!==undefined?1.3:1.8)*p.scale;at={get x(){return p.x},get y(){return p.y+top},get z(){return p.z}};this.said.set(o,(G.time||0)+40)}
    let text;if(k){const l=SAY[k].filter(q=>q[1]===f),L=l.length?l:SAY[k],q=L[this.other(o.kind+f,Math.random()*L.length|0,L.length)];text=q[2];this.one('voice',q[0],at.x,at.z,.95,5,32,this.pitch(p||o))}else{const l=THANKS[o.kind];if(!l)return;text=l[this.other(o.kind,Math.random()*l.length|0,l.length)]}
    this.quietT=Math.max(this.quietT,6);G.emit('greet',{who:at,x:at.x,y:at.y,z:at.z,text})}
  other(k,i,n){const L=this.before??={};if(n>1&&L[k]===i)i=(i+1)%n;return L[k]=i}
  // everybody keeps his own pitch
  pitch(o){let r=this.tone??=new WeakMap,v=r.get(o);if(!v)r.set(o,v=rnd(.93,1.07));return v}
  reset(){this.g={};this.src={}}
  // four times a second. e = ears, r = nearness of the river 0..1, c, b = busy road and shops 0..1, q = how much comes in here
  place(t,e,hi,q,r,rx,c,b){const G=this.G,S=this.S,v=this.v,dt=.25,h=G.light?.time??16.6,nt=G.light?.night||0,W=G.weather,rain=W?.rain||0,day=.06+.94*ramp(h,5.2,8.2,18.6,21.2),down=(1-hi)**2;let m=0,s=0;
    for(const p of SPOTS){const k=near(Math.hypot(e.x-p[0],e.z-p[1]),p[2]);m=Math.max(m,k*p[3]);s=Math.max(s,k*p[4])}
    // people really standing and walking here make the voices
    let n=0;for(const w of G.crowd?.list||[]){const dx=w.x-e.x,dz=w.z-e.z,d=dx*dx+dz*dz;if(d<900)n+=1-d/900}this.cr=(this.cr||0)+(clamp(n/7,0,1)-(this.cr||0))*.2;
    const p=day*(1-.45*rain)*(.5+.5*this.cr);this.m=m*day;v.market=Math.max((m*.62+.12*this.cr*b)*p,.5*heard(G,e.x,e.z)*(1-.4*rain))*down*q;v.station=s*.5*(.35+.65*day)*down*q;
    let k=0;if(rain>.03){for(const a of TIN)k=Math.max(k,near(Math.max(0,Math.hypot(e.x-a[0],e.z-a[1])-a[2]*.6),22));for(const a of G.life?.stalls||[])if(CART[a.kind]){const d=Math.abs(a.x-e.x)+Math.abs(a.z-e.z);if(d<14)k=Math.max(k,.55*(1-d/14))}}
    v.tin=rain>.03?Math.sqrt(rain)*(.1*b+.75*k)*(S.under&&k>.4?1.25:1)*down*q:0;
    const quiet=1-.8*Math.max(c,b);this.quiet=quiet*Math.max(.35,r);v.night=nt*(.16+.5*Math.max(r,.55*quiet))*quiet*(1-.5*rain)*(1-hi)*q;
    const dw=this.dw=ramp(h,4.4,5.2,7,10.4)*(1-.8*rain);v.dawn=dw*(.2+.4*quiet)*(1-hi*.6)*q;
    // evening prayer, and a shorter one in the morning
    const pr=Math.max(ramp(h,17.3,17.7,19,19.6),.6*ramp(h,4.8,5.3,8.3,8.8));let bd=1e9,bt=null;for(const a of TEMPLES){const d=Math.hypot(e.x-a[0],e.z-a[1]);if(d<bd){bd=d;bt=a}}v.bells=pr*14/(14+bd)*clamp((150-bd)/60,0,1)*down*q*1.1;
    this.need('market',Math.max(m,s)>.12,dt);this.need('tin',rain>.03,dt);this.need('night',nt>.3,dt);this.need('dawn',dw>.05,dt);this.need('bells',pr>.05&&bd<190,dt);
    for(const n in v)if(this.g[n])S.knob(this.g[n].gain,v[n],.6,t);
    if(bt&&this.g.bells){const o=S.at(bt[0],bt[1],14,150);if(this.pn.pan)S.knob(this.pn.pan,o.p,.3,t);S.knob(this.lp.frequency,clamp(9000*Math.exp(-bd/60),700,9000),.4,t)}this.rx=rx;this.r=r}
  // a single sound out of file f at a place
  one(f,k,x,z,g,ref,far,rate){const S=this.S;if(!S.buf[f])return;const o=S.at(x,z,ref,far);return S.shot(k,g*o.g*1.6,rate,o.p,S.bed,Math.min(.25,o.d/343),clamp(15000*Math.exp(-o.d/45),1100,15000),f)}
  frame(dt){const S=this.S,G=this.G;if(S.high>.35)return;const e=S.ears(),round=(a,b)=>{const w=rnd(0,6.283),d=rnd(a,b);return[e.x+Math.sin(w)*d,e.z+Math.cos(w)*d]};
    this.quietT-=dt;if((this.look-=dt)<0){this.look=.5;this.talk(e)}
    if((this.moo-=dt)<0){this.moo=rnd(7,20);const L=(G.life?.animals?.live||[]).filter(a=>(a.kind==='cow'||a.kind==='goat')&&Math.hypot(a.x-e.x,a.z-e.z)<32);this.beasts=L.length>0;if(L.length&&S.buf.voice){const a=L[Math.random()*L.length|0];this.one('voice',a.kind==='goat'?'goat':'cow'+(Math.random()*3|0),a.x,a.z,.6,7,55,this.pitch(a))}else if(L.length)this.moo=3}
    // a seller calls two or three times from the same corner, then it is quiet for a while
    if((this.call-=dt)<0){if(S.buf.market&&this.m>.25&&!((G.weather?.rain||0)>.5)){if(!(this.left>0)){let i=Math.random()*6|0;if(i===this.last)i=(i+1)%6;this.last=i;this.left=2+(Math.random()*2|0);this.spot=round(20,48);this.rt=rnd(.94,1.05)}this.one('market','call'+this.last,this.spot[0],this.spot[1],.6,13,95,this.rt*rnd(.985,1.015));this.call=--this.left>0?rnd(3.6,6):rnd(16,38)}else{this.left=0;this.call=5}}
    if((this.croak-=dt)<0){this.croak=rnd(1.2,6)/(1+(G.weather?.wet||0));if(S.buf.night&&this.v.night>.02&&(this.r>.12||Math.random()<.2*this.quiet)){const R=this.r>.12,x=R?this.rx+(e.x>this.rx?1:-1)*rnd(9,16):e.x+rnd(-30,30);this.one('night','frog'+(Math.random()*4|0),x,e.z+rnd(-28,28),.4,9,70,rnd(.86,1.12))}}
    if((this.caw-=dt)<0){this.caw=rnd(2.5,8);if(S.buf.dawn&&this.dw>.05){const a=round(14,50);if(Math.random()<.62){const i='caw'+(Math.random()*6|0),r=rnd(.93,1.07),n=Math.random()*3|0;this.one('dawn',i,a[0],a[1],.42,13,90,r);if(n)this.again=[n,.62,i,a,r]}else this.one('dawn','song'+(Math.random()*3|0),a[0],a[1],.35,11,80,rnd(.96,1.05))}}
    const A=this.again;if(A&&(A[1]-=dt)<0){this.one('dawn',A[2],A[3][0],A[3][1],.42,13,90,A[4]*rnd(.98,1.02));A[1]=rnd(.6,.85);if(--A[0]<=0)this.again=null}}
}
