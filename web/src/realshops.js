// The real shops seen in Street View (docs/streetview_butwal.json), put on the houses of the map: runs in the worker.
import J from './realshops_data.json';import {inWear} from './wear_plan.js';
const F=[[0,-1],[1,0],[0,1],[-1,0]];
// gives each house of a tile its real shops: rec.real = [{x,z (tile metres), w, b: board, g: goods, gl: glass}]; x,z lies on the outline
export function dress(homes,cx,cz){const L=J.filter(s=>Math.abs(s[0]/10-cx)<90&&Math.abs(s[1]/10-cz)<90);if(!L.length)return;
  for(const s of L){const x=s[0]/10-cx,z=s[1]/10-cz,f=F[s[2]];let best=.6,h0=null,e0=0;
    for(const h of homes){const V=h.V,n=V.length/2;let A=0;for(let i=0;i<n;i++){const j=(i+1)%n;A+=V[i*2]*V[j*2+1]-V[j*2]*V[i*2+1]}const g=A<0?-1:1;
      for(let i=0;i<n;i++){const j=(i+1)%n,ax=V[i*2],az=V[i*2+1],ex=V[j*2]-ax,ez=V[j*2+1]-az,l=Math.hypot(ex,ez);if(l<2.3||(ez*f[0]-ex*f[1])*g/l<.55)continue;const t=Math.max(0,Math.min(1,((x-ax)*ex+(z-az)*ez)/l/l)),d=Math.hypot(ax+t*ex-x,az+t*ez-z);if(d<best){best=d;h0=h;e0=i}}}
    if(!h0)continue;let r=h0.rec;if(!r.real){r=h0.rec={...r,real:[],fl:r.fl|1,cls:[...r.cls]}}if(r.cls[e0]!==1&&r.cls[e0]!==2)r.cls[e0]=1;r.real.push({x,z,w:s[3]/10,b:s[4]>=0&&inWear(s[0]/10,s[1]/10)?-1/* two real shops, Yuwa and Rojni Fancy Stores: their names are not put over the made-up clothes shop */:s[4],g:s[5],gl:s[6],k:s[7],sc:s[8]})}}
// which bay of a row belongs to which shop. at = where each shop stands along the wall
export function bays(real,at,x0,bay,nb){const o=new Array(nb).fill(null),L=real.map((s,i)=>({s,t:(at[i]-x0)/bay})).filter(q=>q.t>-.6&&q.t<nb+.6).sort((a,b)=>a.t-b.t);
  for(const{s,t}of L){let i=Math.max(0,Math.min(nb-1,Math.floor(t))),d=0;while(d<nb&&!(o[i+d]===null&&i+d<nb)&&!(i-d>=0&&o[i-d]===null))d++;if(d>=nb)break;i=o[i+d]===null&&i+d<nb?i+d:i-d;o[i]={s,n:1}}
  for(let i=0;i<nb;i++)if(o[i]&&o[i].n){let m=Math.min(3,Math.round(o[i].s.w/bay));for(let k=1;k<m&&i+k<nb&&o[i+k]===null;k++){o[i+k]={s:o[i].s,n:0};o[i].n++}}
  return o}
