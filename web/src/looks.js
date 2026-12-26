import {chill} from './hours.js';
// Who looks how. Every person gets a face, skin, hair, beard, age, build, cloth with its pattern, shoes and what is worn or carried, picked by rule from
// where he is and what time it is, and compared with everybody met lately so that nobody walks past twice. The numbers are read by the shader in actors.js.
const pick=a=>a[Math.random()*a.length|0],R=Math.random,rnd=(a,b)=>a+R()*(b-a),clamp=(x,a,b)=>x<a?a:x>b?b:x,lin=v=>Math.pow(clamp(v,0,1),2.2);
// one of many with weights: [[weight, value]..]
const some=l=>{let t=0;for(const e of l)t+=e[0];t*=R();for(const e of l)if((t-=e[0])<=0)return e[1];return l[0][1]};
export const pack3=(r,g,b)=>Math.round(clamp(r,0,1)*255)*65536+Math.round(clamp(g,0,1)*255)*256+Math.round(clamp(b,0,1)*255);
// faces on the sheet (tools/crowd_2_cast.py): young or middle-aged and old ones
const FACE={m:{y:[0,2,3,4,5,6,8,9],o:[1,7,10,0,4,3]},f:{y:[11,13,14,15,16,17,18],o:[13,14,15,18]},b:[19,20,21,0,2,5],g:[19,20,21,11,14,16]};
const SKIN=[[.73,.535,.40],[.69,.495,.365],[.65,.46,.335],[.60,.415,.30],[.55,.375,.27],[.49,.33,.235],[.43,.285,.205]];
export const PAT={plain:0,pin:1,stripe:2,hoop:3,check:4,plaid:5,dots:6,flower:7,dhaka:8,yoke:9,band:10,batik:11,argyle:12,hem:13};
const P=PAT,KIDS=/^(boy|girl)$/,MAN=/^(hoodie|shirt|blazer|kurta|tshirt|halfshirt|student|denim|uncle|boy)$/;
// colours as light: a hue (0..1), how strong, how bright, with some play in all three
const hsv=(h,s,v)=>{const f=n=>{const k=(n+h*6)%6;return v-v*s*clamp(Math.min(k,4-k),0,1)};return[f(5),f(3),f(1)].map(lin)};
const hue=(h,s,v,p=.02)=>hsv(((h+rnd(-p,p))%1+1)%1,clamp(s+rnd(-.1,.1),0,1),clamp(v+rnd(-.08,.08),.04,.92));
const CLOTH={m:[[14,()=>hue(.6,.12,.82)],[10,()=>hue(.6,.45,.62)],[9,()=>hue(.61,.6,.3)],[7,()=>hue(0,.05,.18)],[7,()=>hue(0,.05,.5)],[6,()=>hue(.08,.35,.62)],[6,()=>hue(.35,.35,.35)],[6,()=>hue(.99,.72,.45)],[4,()=>hue(.05,.7,.6)],[4,()=>hue(.13,.55,.72)],[4,()=>hue(.5,.5,.5)],[3,()=>hue(.78,.35,.45)],[3,()=>hue(.93,.35,.75)],[3,()=>hue(.24,.4,.55)]],
 f:[[10,()=>hue(.98,.8,.7)],[8,()=>hue(.92,.65,.78)],[7,()=>hue(.05,.8,.78)],[7,()=>hue(.12,.72,.8)],[7,()=>hue(.48,.65,.55)],[6,()=>hue(.36,.6,.45)],[6,()=>hue(.6,.6,.55)],[6,()=>hue(.78,.5,.5)],[5,()=>hue(.55,.35,.78)],[5,()=>hue(.95,.25,.86)],[4,()=>hue(.08,.4,.6)],[4,()=>hue(0,.04,.86)],[3,()=>hue(0,.05,.17)],[3,()=>hue(.22,.5,.6)]]};
const PANTS={m:[[10,()=>hue(.61,.5,.3)],[8,()=>hue(.6,.45,.45)],[8,()=>hue(0,.05,.15)],[6,()=>hue(.09,.35,.5)],[5,()=>hue(0,.04,.4)],[4,()=>hue(.09,.25,.66)],[3,()=>hue(.2,.3,.32)],[3,()=>hue(.05,.4,.3)]],f:CLOTH.f};
const accent=c=>{const y=c[0]*.3+c[1]*.59+c[2]*.11;return some([[3,()=>y>.25?c.map(v=>v*.25):[.75,.73,.68]],[2,()=>some(CLOTH.f)()],[2,()=>[.7,.5,.12]],[2,()=>y>.12?[.03,.03,.05]:[.6,.58,.52]]])()};
// several schools, each with its own shirt, trousers or skirt, pattern and tie colour
const SCHOOL=[{t:[.62,.64,.66],l:[.02,.03,.09]},{t:[.30,.48,.72],l:[.03,.045,.13]},{t:[.62,.62,.6],l:[.17,.02,.03]},{t:[.62,.6,.52],l:[.012,.045,.028]},{t:[.46,.58,.48],l:[.03,.03,.035],p:P.check,a:[.1,.25,.15]},{t:[.62,.64,.68],l:[.13,.13,.14],p:P.pin,a:[.2,.3,.6]},{t:[.55,.5,.36],l:[.05,.03,.022]},/* PALE in school_run.js */{t:[.44,.6,.8],l:[.025,.04,.12]}];
const PACK=[[.03,.05,.16],[.35,.03,.03],[.05,.05,.05],[.05,.2,.1],[.4,.1,.25],[.03,.25,.35],[.5,.25,.03],[.25,.25,.27]];
export const NOW=G=>{const h=G.light?.time;return typeof h==='number'?h:10};
// what sort of place this is: near which of the named places
const KIND=[[/campus/,'campus',150],[/kanti|school/,'school',150],[/hatbazar/,'market',150],[/mandir/,'temple',80],[/masjid/,'mosque',110],[/hospital|lions/,'hospital',90],[/bus_park/,'bus',150],[/amarpath/,'bazaar',170],[/fulbari|jitgadhi|golpark/,'park',110]];
export function zone(G,x,z){let b='street',m=1e9;for(const p of G.places?.list||G.places||[]){if(p.x===undefined)continue;const k=KIND.find(k=>k[0].test(p.id));if(!k)continue;const d=Math.hypot(p.x-x,p.z-z);if(d<k[2]&&d<m){m=d;b=k[1]}}return b}
// the parts everybody has by nature. o: age 'y' 'm' 'o', sex by the body
export function nature(who,o={}){const kid=KIDS.test(who),man=MAN.test(who),age=o.age||(kid?'c':some([[/uncle|kurta|blazer/.test(who)?3:7,'y'],[4,'m'],[/student|hoodie|tshirt|jacket/.test(who)?0:/uncle|kurta|shawl|sari/.test(who)?4:2,'o']]));
  const f=kid?(man?FACE.b:FACE.g):FACE[man?'m':'f'][age==='o'?'o':'y'],s=pick(SKIN),j=rnd(.95,1.05),L={age,face:pick(f),flip:R()<.5?1:0,beard:0,tika:0,glasses:0,mask:0,skin:s.map(v=>v*j),hair:0,shoe:0,shoeC:0,pat:0,patl:0,a1:[.5,.5,.5],a2:[.5,.5,.5],cop:0};
  L.hair=kid?(R()<.75?0:1):age==='y'?some([[8,0],[3,1],[man?0:.6,5]]):age==='m'?some([[5,0],[3,2],[1,1],[man?.3:.8,5]]):some(man?[[3,3],[3,4],[2,2]]:/kurti|^sari$/.test(who)?[[2,2],[3,0]]:[[2,3],[1,4],[4,2]]);
  if(man&&!kid&&L.face!==1&&L.face!==8&&L.face!==9)L.beard=age==='y'?some([[7,0],[4,1],[2,3],[1,2],[1,4]]):some([[4,0],[5,1],[2,2],[1,3]]);if(L.face===1&&L.hair<2)L.hair=3;
  L.glasses=kid?(R()<.08?1:0):age==='o'?(R()<.4?1:0):some([[8,0],[1.4,1],[.9,2]]);L.mask=R()<(kid?.04:.09)?1+(R()*3|0):0;if(L.mask&&L.glasses===2)L.glasses=0;
  L.tika=man?(R()<(age==='o'?.22:.08)?1:0):kid?0:some([[4,0],[5,2],[2,1]]);
  // build: belly, girth, width of the head, jaw, nose
  const fat=kid?rnd(0,.5):age==='y'?R()*R():rnd(.05,1)*.95;L.shape=[clamp(fat*(man?1:.6),0,1),clamp(.12+fat*.6+rnd(-.12,.3),0,1),R(),R(),R()];
  L.size=kid?rnd(.74,1.0):man?rnd(.86,1.02)-(age==='o'?.02:0):rnd(.83,.97)-(age==='o'?.02:0);L.beat=rnd(.95,1.06);
  L.shoe=some(man?[[5,0],[4,1],[age==='o'?1:3,2]]:[[4,1],[3,0],[2,3]]);L.shoeC=R()*8|0;return L}
// clothes for a body, in a kind of place, at an hour. gives {top,low,gear,look}
export function outfit(who,z='street',hour=10,o={}){const kid=KIDS.test(who),man=MAN.test(who),g=man?'m':'f',L=nature(who,o),cold=R()<chill(hour,o.misty),out={top:some(CLOTH[g])(),low:some(PANTS[g])(),gear:[],look:L},wear=(k,c=[1,1,1])=>out.gear.push([k,c]);
  L.pat=0;const role=o.role||'';L.role=role;
  if(role==='school'||!role&&(who==='student'||kid&&R()<.6)){const s=SCHOOL[o.school??(R()*SCHOOL.length|0)];out.top=s.t;out.low=s.l;L.pat=s.p||0;L.a1=s.a||L.a1;L.glasses=R()<.15?1:0;L.beard=0;L.shoe=0;L.shoeC=0;L.mask=R()<.05?1:0;if(R()<.88)wear('pack',pick(PACK));if(cold&&!kid)wear('scarf',some(CLOTH.f)());return done(out)}
  if(who==='kurta'){out.top=some([[5,[.60,.58,.52]],[3,[.5,.46,.36]],[2,[.33,.35,.38]],[2,[.48,.34,.14]],[1,[.2,.26,.36]]]).map(v=>v*rnd(.85,1.1));out.low=R()<.75?out.top.map(v=>v*.97):[.6,.58,.53]}
  if(who==='blazer'){out.top=hue(pick([.6,.07,0,.3]),.25,rnd(.15,.42));if(R()<.25){L.pat=P.check;L.a1=out.top.map(v=>v*1.8+.02)}}
  if(/^(shirt|halfshirt|uncle)$/.test(who)){L.pat=some([[7,0],[3,P.check],[3,P.plaid],[3,P.pin],[2,P.stripe],[1,P.dots],[1,P.batik]]);L.a1=accent(out.top)}
  if(/^(tshirt|hoodie)$/.test(who)){L.pat=some([[6,0],[who==='tshirt'?3:.4,P.hoop],[3,P.band],[3,P.yoke]]);L.a1=accent(out.top)}
  if(/^denim$/.test(who)){if(R()<.6)out.top=hue(.6,.45,rnd(.3,.6));else L.pat=R()<.5?P.plaid:0,L.a1=accent(out.top)}
  if(/^(blouse|jacket|cardigan)$/.test(who)){L.pat=some([[6,0],[3,P.flower],[2,P.dots],[2,P.hoop],[2,P.batik],[1,P.plaid]]);L.a1=accent(out.top);if(R()<.6)out.low=some(PANTS.m)()}
  if(/^(kurti|shawl)$/.test(who)){L.pat=some([[2,0],[4,P.flower],[3,P.batik],[2,P.dots],[2,P.hem],[1,P.stripe],[1,P.argyle]]);L.a1=accent(out.top);L.patl=some([[4,0],[1,P.flower],[1,P.dots]]);L.a2=accent(out.low)}
  if(/sari/.test(who)){out.low=some(CLOTH.f)();out.top=R()<.5?out.low.map(v=>v*.55):some(CLOTH.f)();L.patl=some([[3,0],[4,P.flower],[3,P.batik],[2,P.dots],[1,P.argyle],[1,P.stripe]]);L.a2=accent(out.low);L.a1=some([[4,[.62,.42,.08]],[2,[.5,.03,.05]],[1,[.55,.55,.52]],[1,[.04,.2,.1]]]);
    // the black cotton sari with the red border worn by Newar women; the bright checked cloth of the hills
    if(!role&&R()<.09){out.low=[.013,.012,.015];out.top=some([[2,[.35,.02,.03]],[2,[.02,.02,.025]],[1,[.05,.16,.1]],[1,[.42,.3,.05]],[1,[.3,.05,.2]]]);L.a1=[.55,.02,.03];L.patl=0;L.kin='haku'}else if(!role&&R()<.12){out.top=[.3,.02,.05];L.patl=P.plaid;L.a2=[.5,.4,.3];L.kin='gunyu'}}
  if(kid){L.pat=some([[4,0],[3,P.hoop],[2,P.band],[2,P.yoke],[2,P.dots]]);L.a1=accent(out.top)}
  // headwear by age and hour
  if(man&&!kid&&!role){const old=L.age==='o',t=/kurta|blazer|uncle/.test(who)?.55:old?.4:L.age==='m'?.14:.03;if(R()<t)topi(out,L);else if(cold&&R()<.6)wear('beanie',some(CLOTH.m)());else if(z==='market'&&R()<.3||who==='halfshirt'&&R()<.1)wear('turban',some([[3,[.45,.04,.04]],[2,[.55,.5,.42]],[2,[.1,.22,.12]]]));else if(L.age==='y'&&R()<.09)wear('hat',some(CLOTH.m)())}
  if(!man&&!kid&&cold&&!/shawl|sari/.test(who)&&R()<.4)wear('beanie',some(CLOTH.f)());if(cold&&R()<.6&&!/sari|shawl/.test(who))wear('scarf',some(CLOTH[g])());
  if(role==='monk'){out.top=[.23,.018,.02];out.low=[.2,.015,.02];L.pat=P.yoke;L.a1=[.5,.24,.02];L.beard=0;L.hair=0;L.tika=0;L.mask=0;L.shoe=1;L.bald=1;L.face=pick([0,2,3,4,5,6]);out.gear=[]}
  if(role==='sadhu'){out.top=[.62,.2,.015];out.low=[.58,.17,.012];L.pat=0;L.hair=3;L.age='o';L.face=1;L.beard=0;L.tika=3;L.glasses=L.mask=0;L.shoe=1;L.shape[0]=.05;L.shape[1]=.05;out.gear=[['turban',[.62,.2,.02]],['beard',[.10,.098,.094]]]}
  if(role==='labour'){out.top=some([[2,[.3,.3,.28]],[2,[.16,.22,.3]],[2,[.3,.1,.05]],[1,[.4,.36,.25]]]).map(v=>v*rnd(.7,1.1));out.low=some([[1,[.12,.1,.08]],[1,[.08,.09,.13]],[1,[.2,.18,.15]]]);L.shoe=1;L.skin=pick(SKIN.slice(3));L.glasses=0;out.gear=R()<.7?[['turban',some([[3,[.45,.05,.04]],[2,[.55,.52,.45]],[1,[.1,.2,.35]]])]]:[]}
  if(role==='farmer'){L.skin=pick(SKIN.slice(3));L.shoe=1;L.glasses=L.mask=0;if(man&&R()<.6)out.gear=[R()<.5?['topi',[1,1,1]]:['turban',[.5,.45,.35]]]}
  if(role==='imam'||z==='mosque'&&who==='kurta'){out.gear=[['skull',[.68,.68,.66]]];L.beard=2;L.tika=0}
  if(z==='mosque')L.tika=0;if(z==='temple'&&!L.mask&&R()<.5)L.tika=1;
  return done(out)}
const topi=(o,L)=>{const k=some([[6,'dhaka'],[3,'black'],[1,'grey']]);o.gear.push(k==='dhaka'?['topi',[1,1,1]]:['topi2',k==='black'?[.02,.02,.022]:[.2,.2,.21]]);L.topi=k};
const done=o=>{const j=rnd(.86,1.1);o.top=o.top.map(v=>v*j);return o};
// ---- how alike two people look: 0 = twins. Same body counts most, then face and hair, then colours and what is on the head
const g3=(a,i,b)=>{const x=a[i]-b[i],y=a[i+1]-b[i+1],z=a[i+2]-b[i+2];return Math.sqrt(x*x+y*y+z*z)},eye=o=>o.cv??=[...o.top,...o.low].map(v=>Math.pow(v,.45));
const HEADS=/topi|cap|hat|skull|beanie|turban|umbrella/,head=o=>o.hd??=(o.gear.find(g=>HEADS.test(g[0]))||[''])[0];
// colours are only looked at when the rest is not different enough already
export function apart(a,b){const A=a.look,B=b.look;let d=(a.who===b.who?0:.55)+(A.face!==B.face?.35:A.flip!==B.flip?.08:0)+(Math.abs(A.hair-B.hair)>1?.15:0)+(A.beard!==B.beard?.12:0)+(A.pat!==B.pat||A.patl!==B.patl?.2:0);if(d>1.3)return d;if(head(a)!==head(b))d+=.2;if(d>=.8)return d;const x=eye(a),y=eye(b);return d+Math.min(.5,g3(x,0,y)*1.2)+Math.min(.35,g3(x,3,y)*.7)}
// everybody seen in the last minutes, so that nobody comes back as somebody else
export class Memory{
  constructor(n){this.l=[];this.n=n;this.i=0}
  // the least familiar of some tries: near = people standing close by, who must differ most
  best(make,near,far=near){let b=null,bs=-1;for(let k=0;k<26;k++){const o=make(k);let s=9;for(const q of far)if(q.who===o.who&&q.look.face===o.look.face){s=q.look.beard===o.look.beard&&q.look.hair===o.look.hair?-.9:-.5;break}if(s>0)for(const q of this.l){const d=apart(o,q);if(d<s)s=d;if(s<bs)break}if(s>bs)for(const q of near){const d=apart(o,q)-(q.who===o.who?.35:0)-(q.look.face===o.look.face?.35:0);if(d<s)s=d;if(s<bs)break}if(s>bs){bs=s;b=o}if(bs>.75)break}this.add(b);return b}
  add(o){this.l[this.i]=o;this.i=(this.i+1)%this.n}
}
// the eight numbers the shader reads
export function code(L,out,hat){const s=L.shape,q=v=>Math.round(clamp(v,0,1)*7);out[0]=L.pat+(L.seed??=R()*.9);out[1]=L.patl+(L.seed2??=R()*.9);out[2]=pack3(...L.a1.map(v=>Math.sqrt(v)));out[3]=pack3(...L.a2.map(v=>Math.sqrt(v)));out[4]=pack3(...L.skin);
  out[5]=L.hair+8*L.beard+64*L.tika+256*(L.bald?1:0)+512*(hat?1:0);out[6]=L.face+32*L.flip+64*L.glasses+256*L.mask+1024*L.shoe+4096*L.shoeC+32768*L.cop;out[7]=q(s[0])+8*q(s[1])+64*q(s[2])+512*q(s[3])+4096*q(s[4]);return out}
// parts of a two-wheeler that share a picture with the painted panels but are metal: engine, exhaust guard, frame. In metres, x forward
export const bare=(name,x,y,z)=>name==='Pulsar135'&&y<.64&&x>-.78&&x<.27&&!(y>.54&&x<.02&&x>-.38&&Math.abs(z)>.075&&Math.abs(z)<.125);
