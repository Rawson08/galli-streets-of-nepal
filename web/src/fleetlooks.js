// Which look a vehicle has: worked out from one number, so the same vehicle always looks the same and two neighbours do not.
import {ROUTES} from './names.js';
import {PAL,P_,pack} from './suit.js';
import {COMPANY} from './coach.js';
const LOCAL=[[.005,.179,.214],[.05,.15,.42],[.42,.035,.02],[.02,.2,.06],[.55,.2,.02],[.16,.02,.1]];   // the local buses under the cream roof: teal, blue, red, green, orange, plum
const lin=h=>[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});
export const OPT={garland:1,loadA:2,loadB:3,curtain:4,flaps:5,skirt:6,sticker:7,horns:8,rack:9,board:10,x1:11,x2:12,x3:13,x4:14,x5:15};
// small dice that always fall the same way for one number
export const dice=n=>{let s=(Math.imul(n|0,2654435761)^0x5bd1e995)>>>0;return()=>{s=(s+0x6d2b79f5)>>>0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const W=(r,l)=>{let t=0;for(const q of l)t+=q[1];let x=r()*t;for(const q of l)if((x-=q[1])<0)return q[0];return l[0][0]};
const C=o=>Object.entries(o).map(([k,w])=>[k,w]);
// paints as they are on the road, with how common they are
// four to seven of each, never anything else: mostly white, silver, grey and black for cars; two-wheelers mostly black, white, red and blue
const CAR=C({'#eceae4':32,'#c4c6c8':18,'#7c8084':12,'#2b2e31':9,'#8e1519':9,'#1c3f7c':8}),BIGC=C({'#eceae4':28,'#c4c6c8':14,'#25282b':16,'#6e7275':10,'#5b1a20':6,'#24456f':5}),EV=C({'#f2f2ee':28,'#c9ccd0':14,'#2a2e32':10,'#1d4e8f':9,'#5f9a90':6}),OLD=C({'#e8e2cf':18,'#eceae4':14,'#8a2a24':11,'#2f5f86':10,'#a9b7a6':6}),
 BUS=C({'#f1efe8':30,'#1b4f9c':10,'#b0161c':10,'#e8a814':8,'#0d7a5a':6,'#e05a12':6,'#16828e':6}),TRUCK=C({'#c8541a':10,'#1d4f9a':9,'#b01a1e':8,'#d9a21c':8,'#e9e5d8':7,'#1f7a46':5}),
 MOTO=C({'#17181a':14,'#9c1016':8,'#16357a':7,'#4a4e53':4}),SCOOT=C({'#e8e6df':10,'#b01c24':9,'#1b1c1f':8,'#1f4f98':6,'#6a6f74':4,'#5fa39b':2}),PICK=C({'#eceae2':30,'#bfc2c4':10,'#5e6164':6,'#24456f':6,'#7a1c20':5}),TRAC=C({'#b81e1e':14,'#1c4f9c':12,'#d8641a':6,'#1f7a3a':6});
const AGE={new:[0,.16],good:[.16,.42],worn:[.42,.72],old:[.72,1]};
const ages=(r,w)=>{const a=AGE[W(r,C(w))];return a[0]+(a[1]-a[0])*r()};
const by=k=>ROUTES.map((q,i)=>[i,q.by===k?4:q.by==='any'?.5:0]).filter(q=>q[1]);
const LIV2=[['1',5],['2',3],['3',3],['4',2],['5',4],['6',1],['7',2],['0',.5]],pick2=(r,not)=>{for(let i=0;i<9;i++){const k=r()*16|0;if(!not.includes(k))return k}return 9};
// two stripes that can be told from the paint: light on dark, dark on light
const far=L=>PAL.map((q,i)=>Math.abs(lum(q)**.5-L**.5)<.22?i:-1).filter(i=>i>=0);
const near=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])+Math.abs(a[2]-b[2])<.22;
// what each kind may be: paint list, how old, stripes, chance of each option
// m = the mesh a kind uses when it is not its own; on / off = options that must or may not be fitted
const carO={garland:.10,curtain:.45,flaps:.45,horns:0,skirt:.35,sticker:.45,x1:.16,x4:.10,x5:.05,rack:.10,loadA:.04,loadB:.03},big={...carO,rack:.45,loadA:.16,loadB:.10,horns:.4,x2:.6};
/* taxis are white here, whatever their age */const HIRE=C({'#f1efe8':1}),WAG=C({'#eceae4':16,'#c4c6c8':8,'#7c8084':6,'#2f4f74':4,'#8a2a24':3});
export const RULE={
 Coach:{c:BUS,age:{new:5,good:4,worn:1.2},liv:LIV2,by:'coach',o:{garland:.35,curtain:.8,flaps:.85,sticker:.4}},MidiBus:{c:BUS,age:{good:3,worn:5,old:2.5},liv:[['6',4],['7',4],['2',2],['1',2],['4',2],['0',1]],by:'city',o:{garland:.45,rack:.6,loadA:.25,flaps:.7,sticker:.6,horns:.6}},
 SchoolBus:{c:C({'#e9a80c':10,'#f0b41c':5}),b:1,cc:1,age:{good:5,worn:4,old:.7},by:'any',o:{flaps:.6,garland:.12},on:['x1']},
 Hatch2:{c:C({'#ece6d8':12,'#3f86b0':9,'#c3c6c8':9,'#a8412f':6,'#4b5054':5}),age:{new:3,good:5,worn:3},o:{...carO,flaps:.5}},
 BusLong:{c:C({'#b3241f':6,'#1f5aa6':5,'#1f7a52':5,'#e9e6dc':6,'#c98a1c':3,'#2f8f9c':3,'#7a2030':2}),age:{good:4,worn:5,old:2},by:'coach',o:{garland:.5,flaps:.8,sticker:.6,horns:.6}},TruckNose:{c:TRUCK,cs:[0,12,2,4,8,3,5,6,7,10],age:{good:3,worn:5,old:3},o:{garland:.5,loadA:.35,loadB:.3,flaps:.85,sticker:.7,horns:.7}},
 HighAmbulance:{c:C({'#f3f3ef':10}),b:2,cc:8,age:{good:6,worn:3},o:{flaps:.6},on:['x3']},JeepPolice:{c:C({'#1d2f63':6,'#27528f':4}),b:0,cc:0,age:{good:5,worn:5},o:{flaps:.6},on:['x4'],gov:1},JeepLong:{c:C({'#eceae4':12,'#5a5f4a':4,'#7c8084':5,'#5b1a20':3,'#24456f':3,'#d8d4c8':4}),age:{good:3,worn:6,old:2.5},o:{garland:.3,flaps:.6,sticker:.6}},
 Micro2:{c:C({'#eeece6':18,'#d8d4c8':6,'#2f6d8f':2,'#8fa6a0':2}),age:{good:3,worn:6,old:2},by:'city',o:{garland:.35,flaps:.7,sticker:.7},on:['board'],hire:1},PickupS:{c:PICK,age:{good:3,worn:6,old:3},o:{garland:.25,flaps:.7,sticker:.6,loadA:.35,loadB:.35}},
 EMicro:{c:C({'#f2f1ec':30,'#1f7f9c':5,'#2e8f57':6,'#d9dcde':8,'#16508f':3}),age:{new:6,good:4,worn:.5},liv:[['0',4],['7',3],['5',2],['1',2],['2',2]],by:'city',o:{garland:.2,curtain:.25,sticker:.5}},
 TipperOld:{c:TRUCK,age:{worn:4,old:6},liv:[['0',5],['6',2],['7',2]],by:'any',o:{garland:.4,loadA:.4,loadB:.35,flaps:.8,sticker:.7,horns:.8}},TipperNew:{c:C({'#e8a01c':9,'#eceae2':7,'#c4221c':5,'#1d5fa8':5,'#d9641a':4}),age:{new:2,good:5,worn:4},liv:[['0',6],['7',2],['3',1]],by:'any',o:{garland:.2,loadA:.45,loadB:.35,flaps:.8,sticker:.4}},
 Tipper:{c:C({'#e88f1a':9,'#eceae2':6,'#c4221c':5,'#1d5fa8':6,'#d9641a':4,'#2f8f4a':3}),age:{new:1.5,good:5,worn:5,old:1.2},o:{}},Scooter2:{c:C({'#1f6f78':7,'#e8e6df':10,'#a81c24':9,'#1b1c1f':9,'#1f3f86':8,'#d9a62a':3,'#8a8f94':6}),age:{new:4,good:5,worn:2,old:.4},o:{}},Trolley:{c:C({'#1c4f9c':10,'#b81e1e':9,'#d8641a':5,'#1f7a3a':5}),age:{good:2,worn:6,old:4},o:{}},
 Tractor:{c:TRAC,age:{good:2,worn:5,old:4},o:{garland:.35,loadA:.35,loadB:.35,sticker:.5,x1:.5}},
 EScooter:{c:C({'#e9ebea':10,'#2a2d30':8,'#9fc7c0':6,'#3f78b8':5,'#d8533a':4,'#c9d06a':2}),age:{new:6,good:4},o:{sticker:.3}},SportScooter:{c:SCOOT,age:{new:4,good:5,worn:2},liv:[['0',3],['3',4],['5',2]],o:{sticker:.5}},
 AdvBike:{c:C({'#d8d6ce':6,'#1c1d1f':9,'#5a5f4a':5,'#1f4a86':5,'#c8481a':4,'#a8321e':3}),age:{new:4,good:5,worn:1.5},o:{rack:.6,sticker:.4,x1:.45}},Classic350:{c:C({'#161719':14,'#4d1419':7,'#3d4a38':6,'#27405e':6,'#8a8c86':5,'#b98a3a':2}),age:{new:3,good:5,worn:3},o:{rack:.35,sticker:.3,x1:.3}},
 Compact:{c:CAR,age:{new:.7,good:3,worn:6,old:2.4},o:{...carO,flaps:.6,sticker:.6}},Hatch:{c:CAR,age:{new:3,good:5,worn:2.5,old:.5},o:carO},Hatch80:{c:OLD,age:{worn:5,old:5},o:{...carO,x1:.25,rack:.2,loadA:.08}},Sedan:{c:CAR,age:{new:2,good:5,worn:3},o:carO},
 EHatch:{m:'Compact',c:EV,age:{new:6,good:4},o:{garland:.08,curtain:.4,sticker:.3,skirt:.4},on:['horns'],ev:1},ECar:{m:'Hatch',c:EV,age:{new:7,good:3},o:{garland:.08,curtain:.4,sticker:.3,skirt:.4},on:['horns'],ev:1},
 OldTaxi:{m:'Sedan',c:HIRE,age:{worn:5,old:5},liv:[['7',4],['0',3],['6',1]],o:{...carO,garland:.3,flaps:.7},on:['board'],hire:1},Wagon:{c:WAG,age:{good:2,worn:5,old:3},o:{...carO,rack:.35,loadA:.12,loadB:.1}},WagonTaxi:{m:'Wagon',c:HIRE,age:{worn:5,old:4},liv:[['7',4],['0',2]],o:{...carO,garland:.3,flaps:.7},on:['board'],hire:1},
 VanHire:{c:C({'#eeece6':20,'#c6c8ca':8,'#5e6164':4,'#24456f':3,'#7a1c20':3}),age:{new:2,good:5,worn:4},liv:[['0',6],['7',1.5],['5',1.5]],o:{garland:.25,curtain:.6,flaps:.7,skirt:.4,sticker:.6,rack:.4,loadA:.2,loadB:.1,horns:.2,x2:.4},hire:1},
 SchoolVan:{m:'VanHire',c:C({'#e9a80c':10,'#f0b41c':5}),b:1,cc:1,age:{good:4,worn:5},o:{flaps:.6,garland:.12,curtain:.4},on:['x1'],hire:1},Ambulance:{m:'VanHire',c:C({'#f3f3ef':10}),b:2,cc:8,liv:[['7',3],['1',2]],age:{good:6,worn:3},o:{flaps:.5},on:['board','x3']},PoliceVan:{m:'VanHire',c:C({'#27528f':10}),b:0,cc:0,liv:[['7',1]],age:{good:5,worn:4},o:{flaps:.6,horns:.5},on:['board','x4'],gov:1},
 PickupD:{c:PICK,age:{new:1,good:4,worn:5,old:2},liv:[['0',6],['7',1]],o:{garland:.2,curtain:.4,flaps:.7,skirt:.3,sticker:.6,rack:.75,loadA:.4,loadB:.35,horns:.55,x1:.2,x2:.5,x4:.12}},Suv:{c:BIGC,age:{new:3,good:5,worn:3},o:{...big,x3:.7}},Jeep:{c:C({'#1e2b22':6,'#5b1a20':5,'#17181a':6,'#eceae4':6,'#5a5f4a':5,'#24456f':3}),age:{good:4,worn:5,old:2},o:{...big,horns:0}}};
for(const[n,m]of[['SwiftA','Hatch'],['TallA','Compact']])RULE[n]={...RULE[m],m:undefined};RULE.SuvA={...RULE.Suv,o:{...big,x3:0}};
RULE.ERick=RULE.ERick2=RULE.ERick3={c:C({'#1f62ae':8,'#b8231f':6,'#1f8a4c':6,'#17878a':5,'#d8a81f':3,'#e4e2da':2}),age:{new:2,good:4,worn:4,old:1},o:{}};
// delivery ones: the load body has a paint of its own (second colour), not that of the cab
for(const[k,bs]of[['Open',[2,5,8,3,4,6,2,15]],['Box',[0,12,13,0,12]],['Cage',[5,8,15,3,6,2,13]],['Tarp',[12,5,8,15,12,9]]])RULE['ELoad'+k]={...RULE.ERick,bs};
RULE.TukTuk={c:C({'#c4aa26':2,'#307c4b':4,'#b43026':2,'#2661ae':2,'#268186':2}),age:{good:3,worn:5,old:1.6}};
// older models: paint and age only
const AG={new:2,good:5,worn:3,old:.7},only=(c,age=AG)=>({c:C(c),age,o:{}});
Object.assign(RULE,{Pulsar135:only({'#17181a':14,'#9c1016':8,'#16357a':6,'#7d8287':3}),TVS_Apache:only({'#17181a':8,'#e2e2de':7,'#a8141a':6,'#4a4e53':4}),FZ16:only({'#1a1b1e':9,'#16357a':6,'#9c1016':4,'#6a6f74':4}),RX100:only({'#17181a':9,'#6d1218':6,'#1a3f86':5,'#8d9296':2},{good:2,worn:5,old:4}),
 scooter:{c:SCOOT,age:AG,o:{}},bike:only({'#1a1b1d':8,'#9c1016':5,'#1d4a8c':5,'#1f6a42':4,'#a9adb0':2},{good:3,worn:5,old:3}),Maruti800:{c:OLD,age:{good:2,worn:5,old:3},o:{}},Scorpio:{c:BIGC,age:AG,o:{}},Innova:{c:C({'#eceae4':14,'#c4c6c8':14,'#6e7275':7,'#25282b':4,'#b9ab8c':4}),age:{new:3,good:5,worn:3},o:{...carO,x2:.4,rack:.25,loadA:.08}},
 HiAce:{c:C({'#f1efe9':26,'#c9ccce':7,'#d8cfb8':4,'#2a4f7c':2}),age:{new:2,good:5,worn:4},liv:[['0',4],['7',3],['5',2],['1',1]],by:'city',o:{garland:.4,curtain:.5,flaps:.7,sticker:.7,horns:.3},on:['board'],hire:1},Tata2515:{c:TRUCK,age:{good:2,worn:5,old:3},o:{}}});
const PLAIN={car:{c:CAR,age:{new:2,good:5,worn:3,old:.8}},moto:{c:MOTO,age:{new:2,good:5,worn:3,old:.6}},auto:{c:CAR,age:{good:3,worn:5,old:1.6}},van:{c:PICK,age:{good:4,worn:5,old:1.5}},bus:{c:BUS,age:{good:2,worn:5,old:3}},truck:{c:TRUCK,age:{good:2,worn:5,old:3}},cycle:{c:MOTO,age:{good:3,worn:5,old:3}}};
const lum=q=>q[0]*.3+q[1]*.6+q[2]*.1;
// id -> {paint:[r,g,b], age, seed, z, bits, route, name, words}
export function look(type,id,kind){let h=id|0;for(const q of type)h=Math.imul(h^q.charCodeAt(0),16777619);const r=dice(h),R=RULE[type]||PLAIN[kind]||PLAIN.car;for(let i=0;i<4;i++)r();
  let p;const hue=W(r,R.c);p=lin(hue);const m=.92+.14*r();p=type==='MidiBus'?LOCAL[(id>>2)%6]:type==='CoachA'?COMPANY[(id>>2)%5]:p.map(v=>Math.min(.95,v*m));
  const age=ages(r,R.age),L=p[0]*.3+p[1]*.6+p[2]*.1,pn=P_.map((n,i)=>near(PAL[i],p)?i:-1).filter(i=>i>=0),b=R.b??(R.bs&&R.bs[r()*R.bs.length|0])??pick2(r,[...pn,...far(L),15]),c=R.cc??(R.cs&&R.cs[r()*R.cs.length|0])??pick2(r,[...pn,b,...(L>.4?[0,12]:[1])]),d=R.liv?+W(r,R.liv):0,route=R.by?W(r,by(R.by)):15,name=r()*16|0;let bits=0;for(const k in OPT)if(r()<(R.o?.[k]??0))bits|=1<<OPT[k];
  const has=k=>bits&(1<<OPT[k]);for(const k of R.on||[])bits|=1<<OPT[k];if((has('board')||R.on)&&R.on)bits&=~((1<<OPT.rack)|(1<<OPT.loadA)|(1<<OPT.loadB));if((has('loadA')||has('loadB'))&&!/Tipper|Tractor/.test(type))bits|=1<<OPT.rack;
  if(bits&(1<<OPT.loadA)&&bits&(1<<OPT.loadB))bits&=~(1<<(r()<.5?OPT.loadA:OPT.loadB));
  if(age>.68&&r()<.45&&!/^(BusLong|MidiBus)$/.test(type)/* the panel would cut their wheel arch */)/* a door from another car, only where it sits on the real door (tools/odd_door.mjs) */bits+=65536*(/^(Maruti800|WagonR|Swift|Hatch|Hatch80|Hatch2|Sedan|Wagon|OldTaxi|WagonTaxi)$/.test(type)?1:kind==='car'||kind==='van'||/Hatch|Suv|Sedan|Wagon|Pickup|ECar|Compact|OldTaxi|SwiftA|TallA/.test(type)?0:2);
  const o={id,paint:p,/* which of its colours: to keep two equal ones apart */ci:type==='MidiBus'?(id>>2)%6:type==='CoachA'?(id>>2)%5:hue,age,seed:r(),b,c,d,route,name,bits,hire:!!R.hire,gov:!!R.gov,ev:!!R.ev};o.z=pack(o);return o}
// the mesh a kind stands on
export const meshOf=t=>RULE[t]?.m||t;
// the same vehicle with another number, if its colour is already there. clash(ci) says so; the last two bits (where it belongs) stay as they are
export const apart=(type,no,kind,clash)=>{for(let k=0,n=no;k<12;k++,n+=388)if(!clash(look(type,n,kind).ci))return n;return no};
