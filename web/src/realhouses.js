// Worker: houses along the main streets with the storeys and colours seen in Street View (tools/bake_real_houses.py). Found by the middle of the house's box, near and far alike.
import R from './realhouses_data.json';
import MID from './median_data.json';
const at=new Map;for(const r of R)at.set((r[0]/40|0)+'_'+(r[1]/40|0),[...(at.get((r[0]/40|0)+'_'+(r[1]/40|0))||[]),r]);
// v = corners x,z..; ox,oz = what to add to get places on the map
export function real(v,ox=0,oz=0){let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i<v.length;i+=2){if(v[i]<a)a=v[i];if(v[i]>b)b=v[i];if(v[i+1]<c)c=v[i+1];if(v[i+1]>d)d=v[i+1]}const x=((a+b)/2+ox)*10,z=((c+d)/2+oz)*10;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const L=at.get(((x/40|0)+i)+'_'+((z/40|0)+j));if(L)for(const r of L)if(Math.abs(r[0]-x)<6&&Math.abs(r[1]-z)<6)return r}}
const within=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c};
// a stair hut is placed by its corner, which may lie on the edge of the roof
export const on=(v,x,z)=>within(v,x,z)||within(v,x+1.6,z)+within(v,x-1.6,z)+within(v,x,z+1.6)+within(v,x,z-1.6)>1;
// one house of a near tile: q = its solid {v,y,h}, H = its record; what stands on the roof goes up or down with it
export function rebuild(q,H,inst,ox,oz,yb){const r=real(q.v);if(!r)return;const up=(r[2]-H.st)*3;H.front=r[3];if(r[4])H.trim=r[4];H.ff=r[5];if(r[6]>=0)H.arch=r[6];if(r[7])H.win='ribbon';H.st=r[2];if(!up)return;const top=q.y+q.h-1.9-yb;q.h+=up;
  for(let i=0;i<inst.n;i++)if(inst.pos[i*3+1]/200>top&&inst.pos[i*3+1]/200<top+5&&on(q.v,inst.pos[i*3]/200+ox,inst.pos[i*3+2]/200+oz))inst.pos[i*3+1]+=up*200}

// the highway's middle strip north of Traffic Chowk: dark blue pipes and a low wall painted brick red, not green and yellow-black (Street View, May 2024). m = mesh 'build' of a near tile
const BLUE=[44,62,122],ZINC=[150,156,160],GOLD=[214,168,40]; // the pipes change on the way north
export function strip(m,ox,oz){if(!m||oz>0||ox<150||ox>420)return;const Q=MID.filter(q=>Math.abs(q[1]-oz)<84);if(!Q.length)return;const c=m.col,p=m.pos;for(let i=0,k=0;i<c.length;i+=4,k+=3){const r=c[i],g=c[i+1],b=c[i+2],f=r===53&&g===142&&b===85,e=r===53&&g===53&&b===57||r===227&&g===201&&b===60;if(!f&&!e)continue;const x=p[k]/200+ox,z=p[k+2]/200+oz;
  if(e&&!Q.some(q=>Math.abs(q[1]-z)<9&&Math.abs(q[0]-x)<4))continue;const n=e?((r*7+(z*2|0))%3+3)%3*5:0;const w=z>-800?BLUE:z>-960?ZINC:GOLD;c[i]=f?w[0]:158+n;c[i+1]=f?w[1]:62+n;c[i+2]=f?w[2]:44+n}}
