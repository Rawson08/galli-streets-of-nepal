// The heights one walks on at the school row west of the Tinau bridge: platform before the shops, foot bridge, court, the two flights down to the lane (tools/landmarks/school.py writes school_ground.json).
// In the worker: the felt height is set, bare ground that would stick out of the new floors sinks.
import G from './school_ground.json';
const S=200,M=new Map(G.map(([x,z,h])=>[x+1000+(z+1000)*4096,h/50]));let X0=1e9,X1=-1e9,Z0=1e9,Z1=-1e9;for(const[x,z]of G){X0=Math.min(X0,x);X1=Math.max(X1,x);Z0=Math.min(Z0,z);Z1=Math.max(Z1,z)}
const at=(x,z)=>M.get(x+1000+(z+1000)*4096);
export function school(out,key,yb){const[a,b]=key.split('_').map(Number),X=a*128,Z=b*128;if(X>X1||X+128<X0||Z>Z1||Z+128<Z0)return;
  for(const[x,z,h]of G)if(x>=X&&x<=X+128&&z>=Z&&z<=Z+128){out.height[(z-Z)*129+x-X]=Math.max(0,h-yb*50);if(x<X+128&&z<Z+128){const c=(z-Z)*128+x-X;out.paved[c>>3]|=128>>(c&7)}/* no grass out of the floors */}
  const m=out.ground;if(!m)return;const P=m.pos,C=m.col;for(let i=0;i<P.length;i+=3){const l=C[i/3*4+3];if(l!==6&&l!==4&&(l<12||l>14))continue;const h=at(Math.round(P[i]/S+X+64),Math.round(P[i+2]/S+Z+64));if(h!==undefined&&P[i+1]/S+yb>h-.12)P[i+1]=Math.round((h-.35-yb)*S)}}
