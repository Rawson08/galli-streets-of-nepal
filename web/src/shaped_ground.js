// The ground in front of the school row west of the Tinau bridge, shaped by hand: the hollow beside the highway is filled up to the road (tools/shaped_ground.py).
// In the worker, right after the heights of a square are read: heights, bare ground, trees and things all move by the same amount. Roads stay.
import J from './shaped_ground.json';
const S=200,D=Int8Array.from(atob(J.d),c=>c.charCodeAt(0)),at=(i,j)=>i<0||j<0||i>=J.w||j>=J.h?0:D[j*J.w+i]/25;
export const raise=(x,z)=>{const u=x-J.x,v=z-J.z;if(u<-1||v<-1||u>J.w||v>J.h)return 0;const i=Math.floor(u),j=Math.floor(v),f=u-i,g=v-j;return(at(i,j)*(1-f)+at(i+1,j)*f)*(1-g)+(at(i,j+1)*(1-f)+at(i+1,j+1)*f)*g};
export function ground(out,H,a,b){const X=a*128,Z=b*128,ox=X+64,oz=Z+64;if(X>J.x+J.w||X+128<J.x||Z>J.z+J.h||Z+128<J.z)return;
  const pv=(i,j)=>i>=0&&j>=0&&i<128&&j<128&&out.paved[(j*128+i)>>3]&128>>(i&7);
  for(let j=0;j<129;j++)for(let i=0;i<129;i++){const d=raise(X+i,Z+j);if(d&&!pv(i,j)&&!pv(i-1,j)&&!pv(i,j-1)&&!pv(i-1,j-1))H[j*129+i]+=Math.round(d*50)}
  const G=out.ground;if(G){const P=G.pos,C=G.col;for(let i=0;i<P.length;i+=3){const l=C[i/3*4+3];if(l!==6&&l!==4&&(l<12||l>14))continue;const d=raise(P[i]/S+ox,P[i+2]/S+oz);if(d)P[i+1]+=Math.round(d*S)}}
  const I=out.inst.pos;for(let i=0;i<I.length;i+=3){const d=raise(I[i]/S+ox,I[i+2]/S+oz);if(d>.05)I[i+1]+=Math.round(d*S)}}
// the same for the plain town far away: one height every 8 m, G is 17 x 17
export function far(G,a,b){const X=a*128,Z=b*128;if(X>J.x+J.w||X+128<J.x||Z>J.z+J.h||Z+128<J.z)return;for(let j=0;j<17;j++)for(let i=0;i<17;i++)G[j*17+i]+=raise(X+i*8,Z+j*8)}
