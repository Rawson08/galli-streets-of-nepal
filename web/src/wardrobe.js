// What the player owns and wears. Kept in the save as d.cloth (list of things owned, "tee:2" = that thing in its third colour) and d.look (what is on, and his or her face).
// No d.look.top = today's look: the red and black jacket, as in the film. Everything here is bought with money earned in the game, nothing else.
import {PAT} from './looks.js';
const lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2)),c=(name,top,pat,a1,low)=>({name,top:lin(top),pat:pat?PAT[pat]:0,a1:a1?lin(a1):null,low:low?lin(low):null});
// kind of thing: name, Nepali name, price, the body it is cut on (tools/crowd_2_cast.py), and its colours. set = the lower part belongs to it
export const TOPS={
 track:{name:'Your own jacket',ne:'आफ्नै ज्याकेट',p:0,who:'track',set:1,c:[c('Red and black','#8f1612',0,0,'#35507f')]},
 tee:{name:'T-shirt',ne:'टिसर्ट',p:150,who:'tshirt',c:[c('White','#e8e6df'),c('Sky blue','#6fa3cf'),c('Black','#1d1e21'),c('Yellow check','#e0c14a','check','#f3efe0'),c('Red stripes','#a8252b','hoop','#ece7da')]},
 half:{name:'Half-sleeve shirt',ne:'हाफ सर्ट',p:350,who:'halfshirt',c:[c('Cream','#dfd3b4'),c('Leaf green','#4d7a4c'),c('Blue check','#4a6f9f','check','#dfe6ea'),c('Batik','#1f5a5c','batik','#d8c48a')]},
 shirt:{name:'Shirt',ne:'सर्ट',p:450,who:'shirt',c:[c('Blue plaid','#7fb0dc','plaid','#e9eef2'),c('White','#e9e7e1'),c('Maroon','#6e1f28'),c('Pin stripes','#dfe3e8','pin','#33507c')]},
 hoodie:{name:'Hoodie',ne:'हुडी',p:900,who:'hoodie',c:[c('Grey','#8b8d91'),c('Navy','#1f2d4d'),c('Marigold yoke','#b5611c','yoke','#4a1d10'),c('Bottle green','#1d4a38')]},
 denim:{name:'Denim jacket',ne:'जिन ज्याकेट',p:1300,who:'denim',c:[c('Blue','#4d6d94'),c('Black','#25272c'),c('Light blue','#8aa7c4')]},
 blazer:{name:'Blazer',ne:'कोट',p:2500,who:'blazer',c:[c('Charcoal','#33353b'),c('Brown','#4f3b2c'),c('Navy','#1d2740')]},
 kurta:{name:'Kurta suruwal',ne:'कुर्ता सुरुवाल',p:1200,who:'kurta',set:1,c:[c('Cream','#d8d1bb',0,0,'#dcd7c8'),c('Sky','#8fb0c6',0,0,'#e2dfd6'),c('Maroon','#5e1a26',0,0,'#d9d3c4'),c('Mustard','#b98a34',0,0,'#dcd5c2')]},
 blouse:{name:'Short-sleeve top',ne:'टप',p:350,who:'blouse',c:[c('Pink','#cf6f8f'),c('White dots','#1f3d6b','dots','#e9e6dc'),c('Mint','#8fc4ae'),c('Flowers','#efe6d6','flower','#b43a54')]},
 knit:{name:'Knitted jacket',ne:'स्विटर',p:850,who:'jacket',c:[c('Blue','#3d86b8'),c('Wine','#7a2138'),c('Cream','#d9ccb1'),c('Grey','#7b7f86')]},
 cardigan:{name:'Cardigan',ne:'कार्डिगन',p:950,who:'cardigan',c:[c('Red','#a92b33'),c('Forest','#275244'),c('Lilac','#8e7aa8'),c('Black','#222327')]},
 kurti:{name:'Kurti set',ne:'कुर्ती',p:600,who:'kurti',set:1,c:[c('Teal batik','#1f7f7b','batik','#d9c98f','#d9a72e'),c('Rose','#b9375e',0,0,'#e6dcc8'),c('Blue flowers','#2f5597','flower','#efe7d4','#e8e3d5'),c('Green','#3e7a4a','hem','#d9b64a','#d9b64a')]},
 sari:{name:'Sari',ne:'साडी',p:1800,who:'sari',set:1,c:[c('Red with flowers','#a11c3c',0,0,'#c02a42'),c('Black with red border','#8c1522',0,0,'#1d1b1f'),c('Green','#c08a2b',0,0,'#1f6a4f'),c('Blue','#274a86',0,0,'#3767ad')],l:[['flower','#dca63b'],[0,'#a5121f'],['dots','#d9b64a'],['batik','#cfd6e8']]}};
export const LOWS={jeans:{name:'Jeans',ne:'जिन',p:500,c:[c('Blue','#3a5478'),c('Dark blue','#1f2a40'),c('Black','#1c1d21')]},pants:{name:'Trousers',ne:'पाइन्ट',p:500,c:[c('Khaki','#9a8560'),c('Grey','#6d6f75'),c('Brown','#4d3a2c'),c('Olive','#55583a')]}};
// kind 0 laced, 1 sandals, 2 slippers of one colour, 3 straps
export const SHOES={trainers:{name:'Trainers',ne:'जुत्ता',p:900,k:0,c:[['White',2],['Black',0],['Blue',3],['Brown',1]]},sandals:{name:'Sandals',ne:'चप्पल',p:300,k:1,c:[['Tan',4],['Black',0],['Maroon',5]]},leather:{name:'Leather shoes',ne:'छालाको जुत्ता',p:1200,k:2,c:[['Black',0],['Brown',1]]}};
export const HATS={topi:{name:'Dhaka topi',ne:'ढाका टोपी',p:200,k:'topi',c:[['Dhaka','#b03a34']]},btopi:{name:'Black topi',ne:'भादगाउँले टोपी',p:250,k:'topi2',c:[['Black','#1b1b1e']]},cap:{name:'Cap',ne:'क्याप',p:200,k:'cap',c:[['Navy','#1f2d4d'],['Red','#a3242b'],['Cream','#d8ceb4']]},beanie:{name:'Wool hat',ne:'ऊनी टोपी',p:250,k:'beanie',c:[['Rose','#a33a5c'],['Grey','#6f7277'],['Mustard','#b98a34']]},sun:{name:'Sun hat',ne:'घाम टोपी',p:300,k:'sun',c:[['Straw','#cdb27a'],['Olive','#5b6242']]}};
export const SCARFS={dhaka:{name:'Dhaka scarf',ne:'ढाका मफलर',p:350,c:[['Dhaka','dhaka']]},wool:{name:'Wool scarf',ne:'मफलर',p:300,c:[['Red','#8c1f26'],['Grey','#77797e'],['Green','#2c5a44'],['Cream','#d6cab0']]}};
export const BAGS={sling:{name:'Small bag',ne:'झोला',p:400,c:[['Olive','#4c5a3c'],['Black','#232428'],['Brown','#6b4427'],['Dhaka','dhaka']]}};
export const SKINS=[[.73,.535,.40],[.69,.495,.365],[.65,.46,.335],[.60,.415,.30],[.55,.375,.27],[.49,.33,.235],[.43,.285,.205],[.36,.235,.17]];
export const SLOT={top:TOPS,low:LOWS,shoe:SHOES,hat:HATS,scarf:SCARFS,bag:BAGS};
export {COLORS as UMB} from './umbrella.js';
export const HEADS=['m1','m2','m5','m3','m4','m6','m7','f2','f1','f3','f5','f4','f6'],OLD=['m7','f6'],TONE={m1:1,m2:1,m5:3,m3:2,m4:2,m6:4,m7:5,f2:2,f1:1,f3:3,f5:2,f4:1,f6:4};   // TONE: the skin a face comes with, until one is chosen
const at=(T,id)=>{const[k,n]=String(id||'').split(':'),t=T[k];return t&&t.c[+n]?[t,t.c[+n],+n]:null},col=v=>v==='dhaka'?v:lin(v);
export const thing=id=>{for(const s in SLOT){const t=at(SLOT[s],id);if(t)return{slot:s,t:t[0],v:t[1],n:t[2],id,name:`${t[0].name}, ${(t[1].name||t[1][0]).toLowerCase()}`}}return null};
// what the body (body.js) needs to be told
export function dress(L){const T=at(TOPS,L.top);if(!T)return null;const[t,v,n]=T,w=at(LOWS,L.low)||at(LOWS,'jeans:0'),s=at(SHOES,L.shoe)||at(SHOES,'sandals:0'),h=at(HATS,L.hat),f=at(SCARFS,L.scarf),b=at(BAGS,L.bag),l=t.l?.[n];
  return{head:HEADS.includes(L.head)?L.head:'m1',skin:SKINS[L.skin??2]||SKINS[2],hair:L.hair|0,bald:L.bald|0,beard:L.beard|0,tika:L.tika|0,glasses:L.glasses|0,who:t.who,top:v.top,low:t.set?v.low:w[1].top,hat:h&&[h[0].k,lin(h[1][1])],scarf:f&&col(f[1][1]),bag:b&&col(b[1][1]),
    look:{age:'y',flip:0,cop:0,shoe:s[0].k,shoeC:s[1][1],pat:v.pat,patl:l?.[0]?PAT[l[0]]:0,a1:v.a1||[.5,.5,.5],a2:l?lin(l[1]):[.5,.5,.5],shape:[.08,.3,.5,.5,.5],seed:.3,seed2:.35}}}
// his things from the first day, and the look that all other looks begin with
const BASE=['track:0','dhaka:0','sling:0','trainers:3'],SEED={head:'m1',skin:1,hair:0,bald:0,beard:0,tika:0,glasses:0,top:'track:0',low:null,shoe:'trainers:3',hat:null,scarf:null,bag:null};
export class Wardrobe{
  constructor(G){this.G=G;this.try=null;this.k='';G.on('begin',()=>this.sync())}
  get d(){return this.G.jobs.save.d}
  // what is on now, with a thing that is only tried on
  get look(){const L=this.d.look;return this.try&&!L.top?{...SEED,...this.try}:{...L,...this.try}}
  owns(id){return BASE.includes(id)||this.d.cloth.includes(id)}
  get all(){return[...BASE,...this.d.cloth]}
  // from today's look to one that can be changed, and back
  seed(){if(!this.d.look.top)Object.assign(this.d.look,SEED)}
  home(){for(const k in this.d.look)this.d.look[k]=null;this.try=null;this.G.jobs.save.put();return this.sync()}
  // the clothes shop, the menu: a file of its own, fetched when first needed
  async open(how){this.ui??=new(await import('./closet.js')).default(this.G,this);this.ui.show(how)}
  // puts on what the save says (and what is being tried); does nothing when nothing changed
  sync(){const P=this.G.player,L=this.look,k=JSON.stringify(L);if(k===this.k)return this.job;this.k=k;const o=dress(L);if(!o&&!P.body.now)return;return this.job=P.body.wear(o).then(other=>{P.outfit.noScarf=P.outfit.noBag=!!P.body.now;if(other)this.G.emit('build');this.G.emit('dressed',L)}).catch(e=>{this.k='';console.warn('clothes',e)})}
  set(q){this.seed();Object.assign(this.d.look,q);for(const s in q)if(q[s]===undefined)this.d.look[s]=null;this.G.jobs.save.put();return this.sync()}
  give(id){if(!this.owns(id))this.d.cloth.push(id);this.G.jobs.save.put()}
  buy(id,price){const J=this.G.jobs;if(this.d.money<price)return false;if(price)J.pay(-price);this.give(id);this.G.emit('buy','cloth');return true}
}
