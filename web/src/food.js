// Food in the street by the hour, after the plan of the day (hours.js): tea, coffee and the papers in the early morning, a row of carts with bulbs and smoke in the evening, sheets over the carts at closing time.
// Things join the small props of the street life (life.js) and people the scenes of the crowd (people.js), as in the vegetable market. When the hour changes it waits until nobody is near, or for a jump of the clock.
import {B,CLOTH,STEEL,DARK,WOOD,TERRA,TINT,umbrella,barrow,foodcart,stool} from './life_props.js';
import {hour,plan,talk,hard,season,COLD as C0,WET as W,MORNING as M,BY_DAY as D,EVENING as V,PACKING as K,NIGHT as NI} from './hours.js';
const S=Math.PI,E=S/2,T=128;
// ---- what the carts are made of. x along the counter, y up, z towards the guests
const BULB={col:0xffe9b0,glow:1},GOLD={col:0xc98a35,rough:.6},CLAY=0xa9552f,bulb=(b,x,y,z)=>{b.tube([x,y+.07,z],[x,y+.2,z],.006,DARK,3);b.lathe(x,y-.05,z,[[.015,0],[.05,.04],[.05,.08],[.02,.13]],6,BULB)};
const pan=(b,x,y,z,r,oil)=>{b.lathe(x,y,z,[[r*.55,0],[r,.09],[r*1.04,.1]],10,DARK,false);b.lathe(x,y+.06,z,[[r*.9,0],[.01,.004]],10,{col:oil,rough:.18},false)},stove=(b,x,z,y=.96)=>b.box(x-.2,y,z-.17,.4,.09,.34,{col:0x3b4a5a,rough:.5},null,'fklrt');
const sauce=(b,x,y,z)=>[0xc4262e,0x2f8f3a,0xe8a11c].forEach((c,i)=>b.lathe(x+i*.09,y,z,[[.028,0],[.03,.1],[.01,.16]],6,{col:c,rough:.3},false));
const cloth=(b,cell,w=1.7,z=.5,y=.27,h=.425)=>b.quad([-w/2,y,z],[w/2,y,z],[w/2,y+h,z],[-w/2,y+h,z],{cell,glow:.12,rough:.8});
const MADE={
 lassi:b=>{barrow(b);cloth(b,'cart4');b.lathe(-.5,.71,-.05,[[.2,0],[.27,.09],[.27,.34],[.21,.42],[.22,.45]],12,STEEL,false);b.lathe(-.5,1.11,-.05,[[.21,0],[.01,.01]],12,{col:0xf6f1e4,rough:.5},false);b.tube([-.46,1.0,-.05],[-.4,1.62,-.1],.014,WOOD,4);b.box(.42,.71,-.36,.36,.26,.3,{col:0x2f7fc4,rough:.45});
  for(let i=0;i<8;i++)b.lathe(-.1+(i%4)*.11,.71,.12+(i>>2)*.13,[[.026,0],[.04,.085],[.034,.09],[.005,.082]],6,{col:i%3?CLAY:0xb96238,rough:.95},false);for(let i=0;i<5;i++)b.lathe(.4+(i%3)*.1,.71,.08+(i/3|0)*.14,[[.03,0],[.036,.12],[.03,.118],[.004,.108]],7,{...STEEL},false);b.lathe(.0,.71,-.2,[[.14,0],[.16,.06],[.15,.07],[.01,.06]],9,{col:CLAY,rough:.95},false);umbrella(b,.1,.7,-.38,1.2,1.35);bulb(b,.1,1.72,.1)},
 lolly:b=>{foodcart(b,'cart5',false);stove(b,.58,-.1);pan(b,.58,1.05,-.1,.2,0x8a4a12);b.box(-.86,.96,-.12,.98,.03,.44,STEEL);for(let i=0;i<14;i++){const x=-.8+(i%7)*.14,z=(i/7|0)*.17,k=[0x9e2414,0xb0331a,0x8a1c10][i%3];b.lathe(x,.985,z,[[.02,0],[.042,.028],[.036,.06],[.012,.085]],6,{col:k,rough:.35},false);b.tube([x,1.06,z],[x+.012,1.15,z-.01],.008,{col:0xe6dcc2,rough:.6},4)}sauce(b,.2,.96,.34);b.heap(-.2,.985,.2,.3,.16,.05,'h_onion',{},3)},
 sausage:b=>{barrow(b,1.8,.9);cloth(b,'cart6',1.7,.47);b.box(-.72,.71,-.2,1.12,.15,.34,DARK,null,'fklr');b.quad([-.7,.82,.12],[.38,.82,.12],[.38,.82,-.18],[-.7,.82,-.18],{col:0xff5a1c,glow:.75,rough:.9,n:[0,1,0]});for(let i=0;i<7;i++){const x=-.6+i*.155;b.tube([x,.885,-.17],[x,.885,.2],.005,{col:0xc9a26a},3);b.tube([x,.89,-.12],[x,.89,.07],.021,{col:[0x9c3a1c,0x7f2b14,0xb04a22][i%3],rough:.3},6)}
  for(let i=0;i<9;i++){const x=.52+(i%3)*.12,z=-.2+(i/3|0)*.13;b.tube([x,.72,z],[x,.86,z],.005,{col:0xc9a26a},3);b.lathe(x,.84,z,[[.008,0],[.021,.02],[.021,.15],[.006,.175]],6,{col:i%2?0xa8431f:0x8e3318,rough:.3},false)}b.box(.44,.71,-.28,.4,.05,.42,{col:0xe8e6df,rough:.5});sauce(b,.5,.71,.3);umbrella(b,.0,.7,-.4,1.2,1.35);bulb(b,-.1,1.72,.12)},
 roll:b=>{foodcart(b,'cart7',false);stove(b,-.58,-.1);pan(b,-.58,1.05,-.1,.2,0x9a6420);for(let i=0;i<5;i++)b.tube([-.68+i*.05,1.115,-.17+i*.03],[-.62+i*.05,1.115,-.06+i*.02],.018,GOLD,5);b.box(-.2,.96,-.16,.98,.03,.46,STEEL);let n=0;for(let r=0;r<3;r++)for(let i=0;i<8-r;i++,n++)b.tube([-.12+i*.11+r*.055,1.012+r*.042,-.1],[-.12+i*.11+r*.055,1.012+r*.042,.13],.024,{col:[0xc98a35,0xb87526,0xd79a45][n%3],rough:.55},6);sauce(b,.3,.96,.36)},
 // a table with a big kettle on a stove, glasses in a wire frame, a tray of doughnuts
 kettle:b=>{b.box(-.8,.72,-.35,1.6,.04,.7,{col:0xb98d5c,rough:.8});b.quad([-.8,.18,.36],[.8,.18,.36],[.8,.75,.36],[-.8,.75,.36],{tint:1,rough:.9,kind:CLOTH});for(const x of[-.74,.74])for(const z of[-.3,.3])b.tube([x,0,z],[x,.72,z],.022,WOOD);stove(b,-.45,-.05,.76);b.lathe(-.45,.85,-.05,[[.17,0],[.21,.05],[.2,.17],[.09,.26],[.085,.28],[.02,.31]],12,STEEL);b.tube([-.27,.93,-.05],[-.1,1.09,-.05],.026,STEEL,6);b.tube([-.6,1.06,-.05],[-.45,1.24,-.05],.012,DARK,4);b.tube([-.45,1.24,-.05],[-.3,1.06,-.05],.012,DARK,4);
  for(let i=0;i<8;i++)b.lathe(.04+(i%4)*.085,.76,.12+(i>>2)*.1,[[.024,0],[.031,.085]],6,{col:i<5?0xb06a2c:0xdfe8ea,rough:.12});b.lathe(.52,.76,.02,[[.2,0],[.23,.04]],10,STEEL,false);for(let i=0;i<9;i++)b.lathe(.52+Math.sin(i*2.4)*.035*Math.sqrt(i*2),.785+(i>5?.035:0),.02+Math.cos(i*2.4)*.035*Math.sqrt(i*2),[[.03,0],[.048,.018],[.03,.036],[.01,.03]],6,{col:i%2?0xa8662a:0xbd7b36,rough:.7},false);b.lathe(.2,.76,-.2,[[.07,0],[.07,.16],[.055,.18]],8,{cell:'jars',rough:.15});b.tube([.76,0,-.32],[.76,2.1,-.32],.02,WOOD);b.tube([.76,2.08,-.32],[.2,2.02,.05],.012,WOOD);bulb(b,.2,1.82,.05)},
 // the morning papers, being sorted on a sheet on the ground
 papers:b=>{b.quad([-1,.012,.75],[1,.012,.75],[1,.012,-.75],[-1,.012,-.75],{col:0x3f78b0,rough:.85,n:[0,1,0]});for(const[x,z,h,k]of[[-.62,-.3,.24,1],[-.15,-.36,.33,0],[.4,-.3,.18,1],[-.5,.3,.12,0],[.1,.24,.2,1],[.62,.28,.08,0]])b.box(x-.2,.012,z-.14,.4,h,.28,{col:k?0xe4e0d3:0xd8d3c4,rough:.95},null,'fklr'),b.quad([x-.2,.013+h,z+.14],[x+.2,.013+h,z+.14],[x+.2,.013+h,z-.14],[x-.2,.013+h,z-.14],{cell:'news',rough:.95,n:[0,1,0]})},
 // a cart put away for the night: a sheet over it, tied with a rope
 shut:b=>{const o={tint:1,rough:.9,kind:CLOTH},p=(s,y,k)=>[[-1.02*k,y,.62*k*s],[1.02*k,y,.62*k*s]];for(const s of[1,-1]){const[a,c]=p(s,.3,1),[d,e]=p(s,1.02,.96),[f,g]=p(s,1.32,.42);s>0?(b.quad(a,c,e,d,o),b.quad(d,e,g,f,o)):(b.quad(c,a,d,e,o),b.quad(e,d,f,g,o));b.quad([-1,.66,.625*s],[1,.66,.625*s],[1,.69,.625*s],[-1,.69,.625*s],{col:0xd9c9a0})}for(const s of[1,-1]){b.quad([1.02*s,.3,.62*s],[1.02*s,.3,-.62*s],[.98*s,1.02,-.6*s],[.98*s,1.02,.6*s],o);b.quad([.98*s,1.02,.6*s],[.98*s,1.02,-.6*s],[.43*s,1.32,-.26*s],[.43*s,1.32,.26*s],o)}b.quad([-.43,1.32,.26],[.43,1.32,.26],[.43,1.32,-.26],[-.43,1.32,-.26],o);for(const x of[-.65,.65])for(const z of[-.45,.45])b.lathe(x,0,z,[[.05,0],[.16,.12],[.16,.24],[.05,.32]],7,DARK,false);
  // two cords over the sheet, tied to the frame
  const cord={col:0xd9c9a0};for(const x of[-.5,.36])for(const s of[1,-1])for(const[y0,z0,y1,z1]of[[.26,.632,1.025,.606],[1.025,.606,1.328,.272],[1.328,.272,1.328,0]]){const l=x-.012*s,r=x+.012*s;b.quad([l,y0,z0*s],[r,y0,z0*s],[r*(y1>1.1?.8:1),y1,z1*s],[l*(y1>1.1?.8:1),y1,z1*s],cord)}},
 // a small fire of sticks between stones, for cold mornings
 fire:b=>{for(let i=0;i<7;i++){const a=i*.898,r=.27+R(i)*.03;b.box(Math.sin(a)*r-.07,0,Math.cos(a)*r-.06,.14,.09+R(i+9)*.04,.12,{col:i%2?0x6f6a63:0x5b564f,rough:.95},null,'fklrt')}for(let i=0;i<6;i++){const a=i*1.05+.3;b.tube([Math.sin(a)*.24,.03,Math.cos(a)*.24],[Math.sin(a+2.9)*.07,.17,Math.cos(a+2.9)*.07],.02,{col:i%2?0x3a2718:0x20160f,rough:.95},5)}
  b.lathe(0,.03,0,[[.2,0],[.01,.03]],9,{col:0xff4a12,glow:.8},false);for(const[x,z,r,h,c]of[[0,0,.085,.38,0xff8a22],[.07,.04,.05,.27,0xffb340],[-.07,.03,.055,.3,0xff6a18],[.01,-.07,.05,.24,0xffc860]])b.lathe(x,.07,z,[[r*.5,0],[r,h*.25],[r*.55,h*.62],[.004,h]],6,{col:c,glow:1},false)},
 // corn over coals: an iron pan on a crate, cobs on it, green ones in a sack
 corn:b=>{b.box(-.42,0,-.3,.84,.42,.6,WOOD);b.lathe(0,.42,0,[[.2,0],[.33,.1],[.34,.12]],12,DARK,false);b.lathe(0,.5,0,[[.3,0],[.01,.02]],12,{col:0xff5a1c,glow:.75},false);for(let i=0;i<4;i++)b.tube([-.21+i*.14,.565,-.13],[-.19+i*.14,.565,.12],.027,{col:[0xd9a92c,0xb57a1e,0xe2b63a,0x8a5a1c][i],rough:.6},6);for(let i=0;i<9;i++)b.tube([.62+(i%3)*.075,.05+(i/3|0)*.06,-.14],[.63+(i%3)*.075,.05+(i/3|0)*.06,.12],.032,{col:i%3?0x6f9a3a:0x86ad4a,rough:.8},5);umbrella(b,-.5,0,-.42,1.15,2.05);bulb(b,-.42,1.72,-.1)},
 // bulbs on a wire from pole to pole, 3.7 m
 wire:b=>{b.tube([-1.85,0,0],[-1.85,2.62,0],.022,WOOD,5);let q=null;for(let i=0;i<=6;i++){const t=i/6,x=-1.85+3.7*t,y=2.58-.3*4*t*(1-t),p=[x,y,0];if(q)b.tube(q,p,.007,DARK,3);q=p;if(i&&i<6)b.lathe(x,y-.12,0,[[.015,0],[.046,.035],[.044,.07],[.016,.115]],5,{col:[0xffe2a0,0xffc46b,0xffe9b8][i%3],glow:1},false)}},
 two:b=>{stool(b,-.42,.1);stool(b,.42,-.05,{col:0x2563eb,rough:.4})}};
const made={},geo=n=>made[n]??=(()=>{const b=new B;MADE[n](b);const g=b.bake();g.big=0;return g})();
const HALF={lassi:[.95,.5,1.1],lolly:[1,.5,2],sausage:[.95,.5,1.1],roll:[1,.5,2],kettle:[.82,.38,1],corn:[.45,.34,.6],fire:[.3,.3,.4],shut:[1.02,.62,1.2],papers:null,momo:[.95,.5,2],panipuri:[.95,.5,2],tea:[.95,.5,2]};
// ---- what is sold: [the thing that stands there, word on the button, kind for jobs/street.js, where it steams or smokes, light]
const SELLS={lassi:['lassi','Drink lassi','lassi',null],lolly:['lolly','Eat chicken lollipop','lollipop',[.58,1.3,-.1,'smoke']],sausage:['sausage','Eat a sausage','sausage',[-.2,1.0,-.04,'smoke']],roll:['roll','Eat a spring roll','springroll',[-.58,1.25,-.1,'steam']],momo:['momo','Eat momo','momo',[-.45,1.45,0,'steam']],fulki:['panipuri','Eat fulki','panipuri',null],chiya:['tea','Drink chiya','tea',[.35,1.3,.05,'steam']],coffee:['tea','Drink coffee','coffee',[.35,1.3,.05,'steam']],kettle:['kettle','Drink chiya','tea',[-.08,1.12,-.05,'steam']]};
SELLS.corn=['corn','Eat roasted corn','corn',[0,.7,0,'smoke']];
const CALL={corn:['Poleko makai! Tato tato!','Makai khanus!'],lassi:['Chiso lassi! Bakkal ko lassi!','Matka lassi, hajur?'],lolly:['Tato tato lollipop!','Lollipop, dui ota?'],sausage:['Sausage! Garam sausage!','Piro ki sada?'],roll:['Spring roll, tato!','Ek plate roll?'],momo:['Tato tato momo!','Momo khanus!'],fulki:['Fulki! Piro ki amilo?','Ajhai ek?'],chiya:['Chiya, chiya!'],coffee:['Coffee, chiya, tato!','Bihana ko coffee, hajur?'],kettle:['Chiya garam!','Ek cup chiya, hajur?']};
const CUP={lassi:[.42,.16,.07],chiya:[.62,.36,.16],coffee:[.75,.72,.66],kettle:[.62,.36,.16]},BITE={corn:[.72,.45,.08],lolly:[.42,.05,.02],sausage:[.38,.09,.03],roll:[.62,.32,.08],momo:[.8,.76,.66],fulki:[.66,.42,.14]};
const MEN=['shirt','uncle','halfshirt','tshirt','denim','hoodie','blazer','kurta'],WOM=['kurti','jacket','blouse','cardigan','sari','sari2','shawl'],YOUNG=['tshirt','hoodie','student','denim','jacket','kurti'],COOK=['halfshirt','tshirt','uncle','shirt','blouse'];
// ---- places. Every road side is a line: the kerb runs from (x, z) with dx a metre of z, out = away from the road; h = facing the road
const line=(x,z,k,side)=>{const l=Math.hypot(k,1),nx=side/l,nz=-k*side/l;return{at:(Z,o)=>[x+k*(Z-z)+nx*o,Z+nz*o],h:Math.atan2(-nx,-nz)}};
const EAST=line(256.9,-23,-.172,1),WEST=line(224.9,-22.3,-.172,-1);
const items=[],GROUPS=[],stands=[],R=i=>Math.abs(Math.sin(i*127.1+3)*43758.5)%1;
// every place has its own people
let people;const place=(id,x,z)=>GROUPS.push({id:'yard_food'+id,x,z,people:people=[],folk,turn});place('',243,-20);
const put=(L,z,o,n,m,more={})=>{const[x,Z]=L.at(z,o),q={n,x,z:Z,h:L.h+(more.turn||0),m,s:1,t:more.t||[1,1,1],sell:more.sell};items.push(q);return q};
// somebody at a cart q: u along the counter, v towards the road, look = turn from facing the cart
const who=(q,u,v,look,act,m,w,o={})=>{const s=Math.sin(q.h),c=Math.cos(q.h);people.push({out:v>1.3&&m!==C0/* not under the roof of the cart */,x:q.x+c*u+s*v,z:q.z-s*u+c*v,h:q.h+S+look,act,m,who:w,...o})};
// the turn from facing the cart that makes one at (u, v) look at (a, b)
const aim=(u,v,a=0,b=0)=>Math.atan2(a-u,b-v)-S;
let N=0;
// a cart with the one who cooks, people who wait their turn, some who eat; busy 0..1
function stand(L,z,o,k,m,busy,t){const q=put(L,z,o,SELLS[k][0],m,{sell:k,t}),i=++N,c=CUP[k]||BITE[k],g=CUP[k]?'cup':'bite',r=R(i),d=i&1?1:-1,W=[MEN,WOM,YOUNG],w=j=>W[(i+j)%3];q.lamp=1;stands.push([q.x,q.z]);
  who(q,k==='lolly'?.5:k==='roll'?-.5:-.15,-.98,S,'stir',m,COOK,{call:CALL[k],cook:1});
  who(q,.1*d,1.12,aim(.1*d,1.12),r<.5?'talk':'idle2',m,w(0));if(busy>.3)who(q,.78*d,1.55,aim(.78*d,1.55),['wait','fold','iBehind','text'][i%4],m,w(1));if(busy>.55)who(q,1.05*d,2.0,aim(1.05*d,2),['idle','listen','iWait'][i%3],m,w(2));
  // two who eat and talk, facing each other
  who(q,-1.0*d,1.45,aim(-d,1.45,-1.75*d,1.75),'sip',m,w(2),{gear:[[g,c]]});if(busy>.4)who(q,-1.75*d,1.75,aim(-1.75*d,1.75,-d,1.45),i%3?'talk2':'laugh',m,w(0),{gear:i%3?undefined:[[g,c]]});
  if(busy>.6){who(q,-.95*d,2.3,aim(-.95*d,2.3,i%2?-1.7*d:-.2*d,i%2?1.9:.4),'sipSit',m,w(1),{gear:[[g,c]],stool:-.04,col:i&1?[.5,.03,.03]:[.02,.12,.45]});if(i%2)who(q,-1.7*d,2.45,aim(-1.7*d,2.45,-.95*d,1.9),'sitTalk',m,w(0),{stool:-.04,col:[.02,.25,.1]})}return q}
// ---- Traffic Chowk. Evening: the wide pavement south-east of the junction, 7 m and more from the corner, carts at the back of it, guests in front, the kerb stays free for walkers
const EVE=['lassi','roll','momo','sausage','lolly','fulki','chiya'],BUSY=[.7,.5,.9,.7,1,.8,.45],TARP=[[.1,.25,.6],[.08,.4,.25],[.55,.35,.08],[.12,.3,.62]];
EVE.forEach((k,i)=>{const z=-15.5+i*3.7,q=stand(EAST,z,4.9,k,V,BUSY[i],[[.1,.32,.7],[.8,.12,.1],[.75,.1,.1],[.1,.42,.25],[.85,.3,.06],[.9,.62,.1],[.35,.2,.1]][i]);put(EAST,z+1.85,4.6,'wire',V|K);if(i%2===0)put(EAST,z+1.75,3.1,'two',V,{t:[.7,.1,.1]});
  if(i<6)put(EAST,z,5.1,'shut',K,{t:TARP[i%4]});if(i%3===0)who(q,.8,1.4,2.2,'sweep',K,COOK,{gear:[['broom',[1,1,1]]]});else if(i%3===1)who(q,0,1.2,.2,'push',K,COOK)});
// somebody takes a picture of the plate, friends beside him
{const q=items.find(q=>q.sell==='lolly');who(q,.2,3.1,0,'film',V,YOUNG,{gear:[['phone',[.05,.05,.06]]]});who(q,.85,3.2,aim(.85,3.2,.2,2.7),'laugh',V,YOUNG)}
// a fire in the cold of the morning and those who warm their hands, an arm's length and more from the flames
function warm(L,z,o,n){const q=put(L,z,o,'fire',C0);for(let i=0;i<n;i++){const a=i*6.283/n+.4,r=1.2;who(q,Math.sin(a)*r,Math.cos(a)*r,aim(Math.sin(a)*r,Math.cos(a)*r),i%3===1?'idle2':'squat',C0,i%3===2?['shawl','kurta','sari2']:['uncle','kurta','hoodie','denim','shirt'])}return q}
warm(WEST,9.6,3.4,5);warm(EAST,-39,4.6,4);
{const q=stand(WEST,-9.5,4.4,'corn',W,.4,[1,1,1])}
// Morning: coffee and tea on both sides, benches, the papers; people who wait for the first buses with a glass in the hand
{const a=stand(WEST,-9.5,4.6,'coffee',M,.7,[.35,.2,.1]),b=stand(WEST,3.6,4.6,'kettle',M,.6,[.5,.12,.1]),c=stand(EAST,-46.5,4.4,'kettle',M,.6,[.1,.3,.5]),d=stand(EAST,-12,5.4,'coffee',M,.45,[.12,.35,.2]);for(const[L,z,o]of[[WEST,-12.2,3.2],[WEST,6.3,3],[EAST,-43.8,3.2],[EAST,-9.6,3.6]])put(L,z,o,'two',M,{t:[.75,.1,.08]});
 const p=put(WEST,-16.6,4,'papers',M);who(p,-.5,1.05,.2,'squat',M,MEN);who(p,.6,-1.05,S,'iSquat',M,['uncle','kurta']);who(p,.35,1.5,0,'look',M,MEN,{gear:[['bag',[.5,.42,.3]]]});
 // porters between the shops and the corner
 for(const[z0,o0,z1,o1,k]of[[12,5.6,-13.2,2.2,'doko'],[-1,6.2,9,2.4,'sack']]){const f=WEST.at(z0,o0),t=WEST.at(z1,o1);people.push({x:f[0],z:f[1],h:0,act:'idle',m:M,who:['kurta','uncle','halfshirt'],haul:[...f,...t,k]})}}
// ---- The other places, the same day in a smaller size. Every cart is a place of its own with its own people, so they are there as soon as its piece of the map is. Single free spots beside the road: [x, z, heading to the road], measured on the ground (off the road, flat, nothing in the way)
{const at=(x,z,h)=>({h,at:()=>[x,z]}),one=(x,z,h,...l)=>{place('_'+x+'_'+z,x,z);for(const[k,m,busy,t]of l)stand(at(x,z,h),0,0,k,m,busy,t)},RED=[.75,.1,.1],BLUE=[.1,.32,.7],GREEN=[.1,.42,.25],SUN=[.85,.3,.06],WOOD=[.35,.2,.1];
 // Purano Buspark: tea before the first buses, supper for those who come late
 one(-26.4,-13,-3.09,['kettle',M,.7,WOOD],['momo',V,.9,RED]);one(26,-54,-1.43,['coffee',M,.6,WOOD],['lassi',V,.6,BLUE]);one(-56,16,-1.5,['roll',V,.6,SUN]);
 // Amarpath
 one(69,-42.8,1.63,['kettle',M,.6,WOOD],['momo',V,.8,RED]);one(69,-38.6,1.63,['roll',V,.6,SUN]);put(at(68.4,-40.7,1.63),0,0,'wire',V|K);one(99,-50,1.88,['lassi',V,.6,BLUE]);one(86,-87,1.88,['lolly',V,.7,GREEN]);one(57,-131,-3.11,['coffee',M,.6,WOOD],['sausage',V,.5,GREEN]);
 // the streets under the ramp of the Tinau bridge: people come for the wind from the river when the sun is down
 one(-160,-212,-1.74,['fulki',V,.7,BLUE]);one(-166,-245,2.28,['roll',V,.6,SUN]);
 // Hospital: those who watch over the sick drink tea at every hour of the night
 one(58,530,-1.78,['kettle',M|D|V|K,.4,WOOD]);
 {const q=put(at(58,530,-1.78),0,0,'kettle',NI,{sell:'kettle',t:WOOD}),g={gear:[['cup',CUP.kettle]]};who(q,-.15,-.98,S,'stir',NI,COOK,{call:CALL.kettle,cook:1});who(q,-.6,1.15,aim(-.6,1.15),'sip',NI,['uncle','shirt'],g);who(q,.85,1.45,aim(.85,1.45),'sipSit',NI,['shawl','sari'],{gear:[...g.gear,['scarf',[.42,.10,.07]]],own:1,stool:-.04,col:[.02,.12,.45]})}one(49,536,1.37,['momo',V,.3,RED]);one(131,463,1.49,['kettle',M,.3,WOOD],['sausage',V,.3,GREEN]);
 // Bus Park
 one(94,782,-1.49,['kettle',M,.4,WOOD],['momo',V,.4,RED]);one(92,724,-1.54,['coffee',M,.4,WOOD],['lassi',V,.4,BLUE]);one(87,789,1.65,['roll',V,.4,SUN]);
 {const w=(x,z,h,n)=>{place('_'+x+'_'+z,x,z);warm(at(x,z,h),0,0,n)};w(-58,20,-1.5,4);w(93,-67,1.88,4);w(52,522,1.37,4);w(64,780,2.67,5);w(-85,59,-1.17,4)}
 one(-58,11,-1.8,['corn',W,.3,[1,1,1]]);one(87,820,1.56,['corn',W,.3,[1,1,1]]);
 // vegetable market: tea for those who carry since four
 one(-89,44,-1.25,['kettle',M,.8,WOOD])}
export const PLACES=GROUPS;
// ---- change of the hour
// trodden bare: no grass where so many stand and eat
export const trod=(x,z)=>{for(const s of stands)if((s[0]-x)**2+(s[1]-z)**2<7.5)return true;if(z<-53||z>14||x<205||x>272)return false;const e=x-(256.9-.172*(z+23)),w=(224.9-.172*(z+22.3))-x;return e>0&&e<9&&(z>-20||z<-39)||w>0&&w<8&&z>-20};
// ---- the fruit carts by season: the left heap and the middle one change, bananas are there all year. Winter: apples and oranges as they were made
const HEAP=[null,[[196,84,86],[238,172,44]],[[176,180,78],[214,176,52]],[[176,44,34],[158,190,92]]],MEAN=[[150,36,28],[189,96,16]];let fruit=0;
function fruits(L){const s=season();if(s===fruit)return;const g=L.geo[L.id.fruitcart];if(!g?.col)return;fruit=s;const c0=g.col0??=g.col.slice(),c=g.col,t=HEAP[s];c.set(c0);if(t)for(let i=0;i<g.n;i++){const x=g.pos[i*3],y=g.pos[i*3+1],k=i*4,r=c0[k];if(y<.73||y>1.12||x<-.86||x>.28||r<90||r-c0[k+2]<r*.6)continue;const j=x<-.28?0:1;for(let a=0;a<3;a++)c[k+a]=Math.min(255,t[j][a]*r/MEAN[j][0])}
  for(const P of L.pools)for(const e of P.values())if(e.items.some(i=>i.g===g)){e.v++;e.stale=true}}
const KEY=o=>Math.floor(o.x/T)+'_'+Math.floor(o.z/T),BY=new Map;for(const o of items){const k=KEY(o);BY.has(k)?BY.get(k).push(o):BY.set(k,[o])}
let now=0,seen=0,late=0,turnNo=0,jump=-9;const has=new Map;
export const open=()=>now;
export function food(L){const G=L.G,w=G.world,h=hour(G),p=plan(G),f=G.camera?.focus||G.player.pos,d=Math.sqrt(GROUPS.reduce((b,q)=>Math.min(b,(f.x-q.x)**2+(f.z-q.z)**2),1e9));L.hot??=[];fruits(L);
  if(p!==now){if(!now||d>150||Math.abs(h-seen)>.5||Math.abs(h-late)>.5){if(Math.abs(h-seen)>.5)jump=G.time||0;now=p}}else late=h;seen=h;if(d>420)return;
  for(const[k,l]of BY){const e=L.done.get(k),t=w.tiles.get(k);if(!e||!t||has.get(k)===now)continue;has.set(k,now);const old=new Set;for(const o of l)if(o.it){old.add(o.it);o.it=null}
    if(old.size){for(const P of L.pools[0].values()){const n=P.items.filter(i=>!old.has(i));if(n.length!==P.items.length){P.items=n;P.v++;P.stale=true}}const keep=q=>!old.has(q.it);e.polys=e.polys.filter(keep);t.polys=t.polys.filter(keep);L.list=L.list.filter(keep);L.hot=L.hot.filter(keep);if(e.sits)e.sits=e.sits.filter(keep)}
    for(const o of l){if(!(o.m&now))continue;const y=w.height(o.x,o.z);if(y===null)continue;const g=MADE[o.n]?geo(o.n):L.geo[L.id[o.n]],a=E-o.h,it=o.it={g,x:o.x,y,z:o.z,a,s:1,t:o.t};L.add(it);const H=HALF[o.n],s=Math.sin(o.h),c=Math.cos(o.h);
      if(H){const q={...L.boxPoly(o.x,y,o.z,H[0],H[1],H[2],a),it};e.polys.push(q);t.polys.push(q)}else if(o.n==='two'){const q=[o.x,o.z,.62];q.it=it;(e.sits??=[]).push(q)}
      if(o.sell){const[,label,kind,puff]=SELLS[o.sell];L.list.push({it,x:o.x+s*1.0,z:o.z+c*1.0,y,kind,label,at:[o.x,o.z]});const q=[o.x+s*1.1,y,o.z+c*1.1,1.15,.78,.36,5.5];q.it=it;q.up=[o.x+s*.15,y+1.78,o.z+c*.15];q.puff=puff&&[o.x+c*puff[0]+s*puff[2],y+puff[1],o.z-s*puff[0]+c*puff[2],puff[3]];L.hot.push(q)}else if(o.n==='fire'){const q=[o.x,y+.55,o.z,1.2,.5,.16,5];q.it=it;q.up=[o.x,y+.32,o.z];q.puff=[o.x,y+.6,o.z,'smoke',.3];L.hot.push(q)}}
    if(G.lamps)G.lamps.lit=false}
  // the nearest one and one of the others steam at a time, so the small pool of puffs is enough
  const H=L.hot;if(H.length&&d<90){let n=null,b=225;for(const q of H)if(q.puff){const e=(q[0]-f.x)**2+(q[2]-f.z)**2;if(e<b){b=e;n=q}}for(let i=0;i<2;i++){const q=(i||!n?H[turnNo++%H.length]:n).puff;if(q&&(q[4]===undefined||Math.random()<q[4])&&Math.abs(q[0]-f.x)<45&&Math.abs(q[2]-f.z)<45)L.puffs.puff(q[0],q[1],q[2],q[3],i||!n||q[4]?1:2)}}}
// how much talk and frying is heard at x, z: 0 to 1
export function heard(G,x,z){const H=G.life?.hot;if(!H?.length)return 0;let b=1e9;for(const q of H){const d=(q[0]-x)**2+(q[2]-z)**2;if(d<b)b=d}return talk(hour(G))*Math.exp(-b/400)}
// phones: fewer kinds of bodies, each kind is a draw of its own
const FEW={uncle:'shirt',hoodie:'tshirt',denim:'tshirt',blazer:'shirt',student:'tshirt',jacket:'kurti',blouse:'kurti',cardigan:'kurti',sari2:'sari',shawl:'sari',kurta:'shirt',halfshirt:'shirt'};
const nearest=(L,f)=>{for(const k of L)k.d=((k.x-f.x)**2+(k.z-f.z)**2)*(k.cook?.4:1);L.sort((a,b)=>a.d-b.d);L.forEach((k,i)=>k.off=k.d>1600||i>21);return L};
// ---- people (people.js asks for them)
function folk(C){const G=C.G,out=[],c=G.cam.position,fresh=!C.seeded||!G.started||(G.time||0)-jump<6/* the clock was set to another hour: they are all there at once */,p=now||plan(G);for(const k of this.people){if(!(k.m&p))continue;const old=this.kept?.get(k);if(old){out.push(old);continue}const y=C.w.height(k.x,k.z);if(y===null){this.holes=2;continue}if(C.w.collide({x:k.x,z:k.z},.2,y+.5)){this.holes||=1;G.yardLost?.push(['food',k.act,k.x,k.z]);continue}out.push({...k,src:k,who:G.q.low&&!k.own?k.who.map(n=>FEW[n]||n):k.who,y,food:k.m,now:fresh||this.tries>0||Math.hypot(k.x-c.x,k.z-c.z)>40})}return G.q.low?nearest(out,G.camera.focus):out}
// at another hour there are others; those who have nothing to do there any more walk off. On a phone only the nearest are there
function turn(C,P){const p=now||plan(C.G),wet=hard(C.G),f=C.G.camera.focus,low=C.G.q.low;
  // he came by taxi or a job put him here: everybody is there at once
  if(Math.hypot(f.x-(P.lx??f.x),f.z-(P.lz??f.z))>25){jump=C.G.time||0;P.tries=0;for(const k of P.plan||[])k.now=true}P.lx=f.x;P.lz=f.z;const L=P.plan;if(L&&low&&(f.x-(P.fx??1e9))**2+(f.z-(P.fz??0))**2>64){P.fx=f.x;P.fz=f.z;nearest(L,f);for(let i=C.list.length;i--;){const q=C.list[i],k=q.post;if(k?.off&&k.food&&!q.a.seen){C.posted?.delete(k);C.drop(q)}}}
  // it pours: who has no roof at the cart goes and finds one, and is back when it is over
  if(P.wet!==wet&&P.plan){P.wet=wet;for(const k of P.plan)k.wet=wet&&k.out;if(wet)for(const q of[...C.list])if(q.post?.food&&q.post.out){if(q.a.seen||q.stool!==undefined){free(C,q);if(q.on)C.shelter(q);continue}
    /* nobody sees him: he has run already and stands there */q.a.seen=true;free(C,q);q.a.seen=false;const s=C.shelter(q)&&q.awn,y=s&&C.w.height(s.x,s.z,q.y+1);if(s&&y!=null&&C.hidden(s.x,y,s.z)){q.x=s.x;q.z=s.z;q.y=y}else C.drop(q)}}
  const T=C.G.time||0;if(P.part===p){/* the ground was not there yet when they were counted, or the goods of the hour before still stood in their place: once more every second, ten times at most */if(P.holes&&L&&T>(P.again||0)&&(P.holes>1||P.tries<10)){P.again=T+1;if(P.holes<2)P.tries++;P.holes=0;P.kept=new Map(L.map(k=>[k.src,k]));P.plan=null}return}P.holes=P.tries=0;P.again=T+.5;P.part=p;if(!L)return;P.plan=null;P.fx=1e9;/* who belongs to the new hour too stays where he is; a shower or the end of the cold changes only a few */P.kept=new Map;for(const k of L)if(k.food&p)P.kept.set(k.src,k);for(const q of[...C.list]){if(q.post?.food&&!(q.post.food&p)&&L.includes(q.post))free(C,q)}}
function free(C,q){C.posted?.delete(q.post);if(!q.a.seen||q.stool!==undefined)return C.drop(q);q.post=q.call=q.haul=q.act=null;q.till=undefined;q.a.gear=q.a.gear.filter(g=>!/cup|bite|bundle|broom|phone/.test(g[0]));q.stand=false;C.settle(q)}
