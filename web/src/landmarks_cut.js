// Runs in the worker: takes away what the map had where a landmark is built by hand, and adds the landmarks' walls.
import J from './landmarks_data.json';
import N from './lanes_data.json';   // the lanes built house by house (public/data/n)
import {inside} from './junction.js';
for(const k of['hide','walls','gone','clear'])Object.assign(J[k],N[k]);
if(J.walls.n8)J.walls.n8=J.walls.n8.filter(w=>!inside(w[2][0],w[2][1]));   // what stood in the mouth of the road that is built new
export const HIDE=Object.values(J.hide).flat();
// [corners x,z..], only above this height, only these colours (layer,r,g,b) or null = everything built there, 1 = trees and things standing there too
const box=(a,b,c,d)=>[a,c,b,c,b,d,a,d],OLD=['7,89,55,32','1,76,76,72','1,142,144,146','1,187,60,53','1,53,53,57','1,142,118,85','1,53,76,142','1,154,162,169','1,67,66,63'];
const OLDSIGN=['1,232,232,232','1,152,152,154'];
const CUT=[
 [box(241,251.5,-27.5,-14.5),0,null],[box(258,271,-13,2),0,['0,160,128,102']],   // Traffic Chowk: old mast and booth, a left-over wall
 [[-358,-262,-119,-241,-119,-221,-358,-243],18.9,null],                       // Tinau bridge: old railings and lamps; the footpaths (18.8) stay
 [box(-468.8,-452.5,-172,-161),0,null],[box(-459,-404,-208,-172),0,['7,89,55,32','1,76,76,72']],[[-459,-182,-436,-180,-433,-172.5,-423,-169.6,-409,-175,-402.5,-190,-409,-205,-421,-207.5,-434,-206,-434,-193,-459,-190],0,null,1],[box(-452.5,-438,-179,-171),0,null,1],[box(-463,-444,-188,-182),0,['7,89,55,32']],[box(-463,-448,-177,-166),0,OLD],[box(-455,-415,-173.5,-167),0,OLD],[box(-428,-416,-226,-216),0,['1,221,223,208','7,106,64,37']],   // the fort
 [box(238.3,239.3,-33.7,-32.7),0,OLDSIGN],[box(316.7,317.7,-466.5,-465.5),0,OLDSIGN]   // two blank signs of the old map in the middle of a lane
];
// what is left of the houses that were taken away
for(const L of Object.values(J.gone))for(const v of L)CUT.push([v,0,null]);
// along these lanes the map's own things go away too: poles, wires, stalls
const LANES=N.lanes||[];for(const v of LANES)CUT.push([v,0,null,1]);
// parked things that would stand inside the new buildings or on their steps
const CLEAR=Object.values(J.clear||{}).flat();
// holy places and monuments stay closed to climbers: nothing of theirs above 2 m can be held, and no landmark gets the drainpipes that some houses have (moves/holds.js)
const SHUT=['mandir','masjid','temple','buddha','obelisk'];
const walls=[];for(const[id,L]of Object.entries(J.walls))for(const[y,h,v,up]of L){let x=0,z=0;const n=v.length/2;for(let i=0;i<n;i++){x+=v[i*2]/n;z+=v[i*2+1]/n}walls.push({shut:h>2&&SHUT.includes(id)?1:0,k:Math.floor(x/128)+'_'+Math.floor(z/128),y,h,v,up:up||0})}
const within=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c};
for(const c of CUT){const X=c[0].filter((_,i)=>!(i&1)),Z=c[0].filter((_,i)=>i&1);c.b=[Math.min(...X),Math.max(...X),Math.min(...Z),Math.max(...Z)]}
export function cut(out,key,yb){const[a,b]=key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128,L=CUT.filter(c=>c.b[0]<ox+64&&c.b[1]>ox-64&&c.b[2]<oz+64&&c.b[3]>oz-64);
  if(L.length){for(const s of['build','detail']){const m=out[s];if(!m)continue;const p=m.pos,o=[];for(let i=0;i<m.ix.length;i+=3){const u=m.ix[i],v=m.ix[i+1],w=m.ix[i+2],x=(p[u*3]+p[v*3]+p[w*3])/600+ox,y=(p[u*3+1]+p[v*3+1]+p[w*3+1])/600+yb,z=(p[u*3+2]+p[v*3+2]+p[w*3+2])/600+oz;
      if(!L.some(c=>x>c.b[0]&&x<c.b[1]&&z>c.b[2]&&z<c.b[3]&&y>c[1]&&within(c[0],x,z)&&(!c[2]||c[2].includes(m.col[u*4+3]+','+m.col[u*4]+','+m.col[u*4+1]+','+m.col[u*4+2]))))o.push(u,v,w)}m.ix=m.ix.constructor.from(o)}
    out.polys=out.polys.filter(q=>{if(q.h>=1.5)return true;let x=0,z=0;const n=q.v.length/2;for(let i=0;i<n;i++){x+=q.v[i*2]/n;z+=q.v[i*2+1]/n}return!L.some(c=>within(c[0],x,z))})}
  const I=out.inst,G=L.filter(c=>!c[2]),K=CLEAR.filter(v=>v[0]>ox-90&&v[0]<ox+90&&v[1]>oz-90&&v[1]<oz+90);if((G.length||K.length)&&I){const S=200,keep=[];for(let i=0;i<I.n;i++){const x=I.pos[i*3]/S+ox,z=I.pos[i*3+2]/S+oz;if(!K.some(v=>within(v,x,z))&&!G.some(c=>(I.kind[i]<100||c[3])&&within(c[0],x,z)))keep.push(i)}const P=I.pos;I.n=keep.length;for(const k of['kind','yaw','scale'])I[k]=I[k].constructor.from(keep,i=>I[k][i]);I.pos=Int16Array.from({length:keep.length*3},(_,j)=>P[keep[j/3|0]*3+j%3])}
  if(out.cable&&LANES.length){const P=out.cable.pos,o=[];for(let i=0;i<P.length;i+=6){const x=P[i]/200+ox,z=P[i+2]/200+oz,a=P[i+3]/200+ox,b=P[i+5]/200+oz;if(!LANES.some(v=>within(v,x,z)||within(v,a,b)))o.push(P[i],P[i+1],P[i+2],P[i+3],P[i+4],P[i+5])}out.cable.pos=Int16Array.from(o)}
  const V=(N.park||[]).filter(p=>Math.floor(p[1]/128)===a&&Math.floor(p[3]/128)===b);if(V.length&&I){const n=I.n,g=(A,k)=>{const o=new A.constructor((n+V.length)*k);o.set(A.subarray(0,n*k));return o},K=g(I.kind,1),P=g(I.pos,3),Y=g(I.yaw,1),Q=g(I.scale,1);V.forEach((p,i)=>{K[n+i]=100+p[0];P.set([(p[1]-ox)*200,(p[2]-yb)*200,(p[3]-oz)*200],(n+i)*3);Y[n+i]=p[4]/6.283185*65536;Q[n+i]=100});Object.assign(I,{n:n+V.length,kind:K,pos:P,yaw:Y,scale:Q})}
  for(const w of walls)if(w.k===key)out.polys.push({own:1,up:w.up,shut:w.shut,slab:0,y:w.y,h:w.h,v:Float32Array.from(w.v)})}
// true where a landmark stands (for planted trees)
// (56 000 trees ask this at the start: only the outlines that reach into the same 32 m square are looked at)
const SQ=new Map,sq=(x,z)=>(Math.floor(x/32)+500)*1000+Math.floor(z/32)+500;for(const v of CLEAR){const X=v.filter((_,i)=>!(i&1)),Z=v.filter((_,i)=>i&1),x1=Math.max(...X),z1=Math.max(...Z);for(let a=Math.floor(Math.min(...X)/32);a<=Math.floor(x1/32);a++)for(let b=Math.floor(Math.min(...Z)/32);b<=Math.floor(z1/32);b++){const k=sq(a*32,b*32),l=SQ.get(k);l?l.push(v):SQ.set(k,[v])}}
export const taken=(x,z)=>!!SQ.get(sq(x,z))?.some(v=>within(v,x,z));
// here the town's rule plants no palms, only broad-leaved trees
export const broad=(x,z)=>(N.broad||[]).some(b=>x>b[0]&&z>b[1]&&x<b[2]&&z<b[3]);
// paint of the things parked along the lanes, or undefined
export const coat=(x,z)=>(N.park||[]).find(p=>p[5]&&Math.abs(p[1]-x)+Math.abs(p[3]-z)<.4)?.[5];
// Painted houses around the lanes take the colours seen there most, in about the share they were seen. Bare cement and brick keep theirs.
// Only the position picks the paint, so the plain house far away and the detailed one near by come out the same.
const PAINT=[[[150,184,214],11],[[228,170,182],10],[[228,224,212],9],[[170,212,188],6],[[140,190,218],5],[[136,178,124],5],[[232,216,176],6],[[186,92,78],5],[[96,164,170],3],[[236,190,154],3],[[228,196,104],2],[[178,158,196],2],[[224,150,92],2]],PSUM=PAINT.reduce((a,p)=>a+p[1],0);
export function paint(x,z,c){if(!(N.paint||[]).some(b=>x>b[0]&&z>b[1]&&x<b[2]&&z<b[3]))return c;const hi=Math.max(...c),lo=Math.min(...c);if(hi-lo<16&&hi<186||c[0]-c[2]>50&&c[0]<186&&c[1]<c[0]*.74)return c;
  let h=Math.imul(Math.round(x/5)*73856093^Math.round(z/5)*19349663,2654435761)>>>8,q=h%PSUM;for(const[p,w]of PAINT)if((q-=w)<0){const k=.9+(h>>>10&15)/100;return[p[0]*k|0,p[1]*k|0,p[2]*k|0]}return c}
