// What was chosen for one certain vehicle in the garage. It belongs to that vehicle, never to its kind: one object, a "fit", for example {paint:'pink'}.
// A key that is missing means "as it came". Nobody changes a fit in place: every change makes a new object, so whoever draws it sees at once that it is another one.
//   player.fit          the one of the vehicle he drives (null = nothing chosen)
//   record.fit          the same on a vehicle that stands or lies about (world.extra, a fallen bike)
//   save.d.fits[type]   the same for his own one of a kind, as text ('' = nothing chosen)
import {look} from './fleetlooks.js';
import {SPECS} from './specs.js';
export const PAINTS=[['plain','Factory',0,null],['red','Sindur red',250,'#c81e2e'],['blue','Tinau blue',250,'#1d5fbf'],['green','Terai green',250,'#1f8a4c'],['marigold','Marigold',400,'#ffa31a'],['pink','Bougainvillea',400,'#e0388a'],['black','Night bus',600,'#17181b'],['kite','Kite (10 kites)',null,'#7a4be0']];
// whole paint schemes of the workshop: main colour, second colour, stripes and name, pattern
export const SCHEMES={green:['#0f7a45','#f4f3ee','#f5c21a',2],blue:['#f4f3ee','#1551a8','#c4161c',1],tri:['#f4f3ee','#c4161c','#f5c21a',5],red:['#b0161c','#f4f3ee','#f5c21a',3],
  /* for cars: null = the colour of the car itself; 10 = roof in the second colour, 11 = a stripe over bonnet, roof and tail */roofw:[null,'#f4f3ee','#c4161c',10],roofb:[null,'#121317','#c4161c',10],stripew:[null,'#f4f3ee','#c4161c',11],stripeb:[null,'#121317','#f5c21a',11]};
const rgbOf=c=>[1,3,5].map(i=>(parseInt(c.slice(i,i+2),16)/255)**2.2);
// the colour as light, or null for the one it came with. paint is a name from PAINTS or already [r,g,b]
export const paintOf=f=>{if(f?.c1&&!SCHEMES[f.livery]?.[0])return rgbOf(f.c1);const p=f?.paint;if(!p)return null;if(Array.isArray(p))return p;const c=PAINTS.find(q=>q[0]===p)?.[3];return c?rgbOf(c):null};
// the main colour of a vehicle seen from far, where only one is drawn
export const farPaint=f=>{const c=f?.c1||SCHEMES[f?.livery]?.[0];return c?rgbOf(c):paintOf(f)};
const tidy=f=>{const o={};for(const k in f)if(f[k]!=null)o[k]=f[k];return Object.keys(o).length?o:null};
// his own one of this kind. Saves from before had a colour per kind: that one goes over to his own, once
export function ownFit(G,type){const d=G.jobs?.save?.d;if(!d?.fits)return null;if(d.fits[type]==null){const p=d.paint?.[type];if(!p||p==='plain')return null;d.fits[type]=JSON.stringify({paint:p});G.jobs.save.put()}try{return d.fits[type]?JSON.parse(d.fits[type]):null}catch(e){return null}}
export function setOwnFit(G,type,patch){const S=G.jobs?.save;if(!S)return null;const f=tidy({...ownFit(G,type),...patch});S.d.fits[type]=f?JSON.stringify(f):'';S.put();return f}
// what a vehicle has that he is about to take: a record, one from traffic, or nothing = his own
export function readFit(G,type,r){if(!r||r.own)return ownFit(G,type);if(r.fit)return r.fit;if(!(r.pr>=0))return null;/* some in traffic (races, children) have a colour of their own */const a=look(type,r.no??r.id*4+2,SPECS[type].kind).paint,b=[r.pr,r.pg,r.pb];return b.some((q,i)=>Math.abs(q-a[i])>.004)?{paint:b}:null}
// changes something on the vehicle he sits in: writeFit(G,{paint:'pink'}), null takes a thing off again. His own is kept in the save, any other as long as it is about
export function writeFit(G,patch){const p=G.player;if(!p.type)return null;p.fit=p.dmg.own?setOwnFit(G,p.type,patch):tidy({...p.fit,...patch});p.refit();return p.fit}
