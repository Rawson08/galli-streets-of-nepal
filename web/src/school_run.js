// The way to school: from 9:30 to 10 children come in small groups to Kanti school and to the school at the west junction, at four they go home.
// Pale blue shirts, no badge, no names. They are part of the ordinary crowd (people.js), so there are never more people than before.
import {NOW} from './looks.js';import {DAY} from './hours.js';
export const PALE=7;                                    // their shirt in the list SCHOOL of looks.js
// gate = the place in the street before the gate, way = from there into the yard
const S=[{gate:[109,-542.5],way:[[109,-549],[110,-561]]},{gate:[-592.9,-219.2],way:[[-592.3,-226],[-595.2,-235.3]]}];
const {go:GO,home:HOME}=DAY.school;export const when=h=>h>=GO[0]&&h<GO[1]?1:h>=HOME[0]&&h<HOME[1]?-1:0;
const far=(s,x,z)=>Math.hypot(s.gate[0]-x,s.gate[1]-z);
// is there a school near, and is it the hour? {s, to}: to = 1 there, -1 home
export function run(P){const to=when(NOW(P.G));if(!to)return null;const f=P.G.camera.focus;for(const s of S)if(far(s,f.x,f.z)<170){let n=0;for(const p of P.list)if(p.pupil&&p.state!=='still')n++;return n<(P.G.q.low?16:30)?s[to]??={s,to}:null}return null}
// how far it is along the roads: worked out once for every school, up to 400 m
function walkTo(s,g){if(s.D)return s.D;const D=s.D=new Map,m=g.nearest(...s.gate);s.e=m.e;s.s=m.s;const Q=[[m.e.a,m.s],[m.e.b,m.e.len-m.s]];while(Q.length){let k=0;for(let i=1;i<Q.length;i++)if(Q[i][1]<Q[k][1])k=i;const[n,d]=Q.splice(k,1)[0];if(D.has(n)||d>400)continue;D.set(n,d);for(const e of g.nodes[n].e)if(e.main)Q.push([e.a===n?e.b:e.a,d+e.len])}return D}
const road=(q,g,e,s)=>{const D=walkTo(q,g),v=Math.min((D.get(e.a)??999)+s,(D.get(e.b)??999)+e.len-s);return e===q.e?Math.min(v,Math.abs(s-q.s)):v};
// which way along the road
export function course(P,r,e,s){const g=P.G.graph;return(road(r.s,g,e,Math.min(e.len,s+2))<road(r.s,g,e,Math.max(0,s-2))?1:-1)*r.to}
// at a corner: how gladly this way (ways.js)
export function likes(r,g,p,c){return(road(r.s,g,c.e,c.s)-road(r.s,g,c.e,Math.max(0,Math.min(c.e.len,c.s+c.dir*3))))*r.to>0?9:.08}
// close to the gate: leave the road and go in. True when he does
export function turn(P,p){const r=p.goal;if(r.to<0||far(r.s,p.x,p.z)>12)return false;P.head(p,{x:r.s.gate[0],z:r.s.gate[1],run:1,yard:0});return true}
// the next point of the way through the gate; at the end they stand about in the yard until nobody looks
export function through(P,p,c){const r=p.goal;if(c.yard===undefined||!r)return false;const w=r.to>0?r.s.way:[r.s.way[0],r.s.gate],q=w[c.yard];if(q){P.head(p,{x:q[0]+(c.yard?p.i%5-2:0)*(r.to>0?1:0),z:q[1],run:1,yard:c.yard+1});return true}
  if(r.to<0){P.settle(p);return true}p.goal=null;let k=0;for(const f of P.list)if(f===p||f.lead===p){f.lead=null;f.state='still';f.stand=true;f.lost=true;f.act=['talk','listen','idle2','look'][k++%4];f.a.play(f.act)}return true}
// home time: a group starts in the yard
export const yard=r=>r.to<0?r.s.way[1]:null;
