// The mouth of the road that leaves the highway west of the Tinau bridge (tools/landmarks/mouth.py makes junction.json and the kerbs, footways and island as place 'mouth').
// In the worker: takes the map's old narrow mouth away, puts the new tarmac in and sets the ground the wheels feel.
import J from './junction.json';
const S=200,[OX,OZ]=J.o,far=(x,z)=>(x-OX)*J.n[0]+(z-OZ)*J.n[1],along=(x,z)=>(x-OX)*J.e[0]+(z-OZ)*J.e[1],down=(x,z)=>(x-OX)*J.a[0]+(z-OZ)*J.a[1];
const within=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c};
// on the old mouth: from the highway's edge to the row where the old road goes on
export const inside=(x,z)=>Math.abs(along(x,z))<24&&far(x,z)>-.4&&down(x,z)<J.end-.02;
// pack n8 without its first metres of road; returns how many corners are left. P = metres * 200 round the place, 4 numbers a point
export function free(P,X,p){let n=0;for(let i=0;i<X.length;i+=3){const a=X[i]*4,b=X[i+1]*4,c=X[i+2]*4;if(inside(p.x+(P[a]+P[b]+P[c])/600,p.z+(P[a+2]+P[b+2]+P[c+2])/600))continue;X[n]=X[i];X[n+1]=X[i+1];X[n+2]=X[i+2];n+=3}X.fill(X[n-1]||0,n);return n}
// raised footpaths of the lanes: cut where the new ones begin, and the new ones
export const paths=L=>L.map(d=>{const p=[];for(let i=0;i<d.p.length;i+=3)if(!inside(d.p[i],d.p[i+2]))p.push(d.p[i],d.p[i+1],d.p[i+2]);return{...d,p}}).concat(J.paths.map(p=>({w:2,p})));
export function mouth(out,key,yb){const[a,b]=key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128;if(Math.abs(OX-ox)>90||Math.abs(OZ+8-oz)>82)return;
  const H=out.height,W=J.w,at=(x,z)=>{const i=x-J.x0,j=z-J.z0;return i<0||j<0||i>=W||j*W+i>=J.g.length?0:J.g[j*W+i]};
  const L0=along(...J.ed[0]),L1=along(...J.ed[1]),top=(x,z)=>{let m=0;for(const[u,v]of[[0,0],[1,0],[0,1],[1,1]]){const h=at(Math.floor(x)+u,Math.floor(z)+v);if(h&&(!m||h<m))m=h}return m/50};   // lowest new ground near a point
  // the bare ground sinks under the new mouth
  for(const s of['ground','build','detail']){const m=out[s];if(!m)continue;const P=m.pos,keep=[],low=new Set;for(let i=0;i<m.ix.length;i+=3){const I=[m.ix[i],m.ix[i+1],m.ix[i+2]],x=(P[I[0]*3]+P[I[1]*3]+P[I[2]*3])/600+ox,z=(P[I[0]*3+2]+P[I[1]*3+2]+P[I[2]*3+2])/600+oz,l=along(x,z),f=far(x,z);
      if(Math.abs(l)>26||f<-6||f>19){keep.push(...I);continue}const q=I[0]*4,lay=m.col[q+3],y=m.col[q]+','+m.col[q+1]+','+m.col[q+2];
      if(s==='ground'&&(lay===6&&y!=='68,57,14'||lay===13||lay===14||lay===12)){let k=0;for(const i of I){const vx=P[i*3]/S+ox,vz=P[i*3+2]/S+oz;if(within(J.out,vx,vz)&&far(vx,vz)>-.05){k++;low.add(i)}}if(k<3)keep.push(...I);continue}
      const strip=lay===1&&(y==='117,115,107'||y==='76,76,72'||y==='67,66,63')||lay===5&&y==='102,93,82'||lay===10&&y==='117,115,107';   // the old bends reached into the highway
      if(strip&&f>-5&&down(x,z)<17||f>.03&&down(x,z)<J.end+.5&&l>L0&&l<L1||f>-.6&&lay===17&&m.col[q]>210&&m.col[q+2]<90&&l>L0+1&&l<L1-1)continue;keep.push(...I)}
    for(const i of low){const h=top(P[i*3]/S+ox,P[i*3+2]/S+oz);if(h)P[i*3+1]=Math.min(P[i*3+1],Math.round((h-.45-yb)*S))}m.ix=m.ix.constructor.from(keep)}
  // new tarmac, each triangle in the square of its middle
  const G=out.ground;if(G){const V=J.v,I=[],map=new Map,add=[];const n0=G.pos.length/3;for(let i=0;i<J.i.length;i+=3){let x=0,z=0;for(let k=0;k<3;k++){x+=V[J.i[i+k]*3]/3;z+=V[J.i[i+k]*3+2]/3}if(Math.floor(x/128)!==a||Math.floor(z/128)!==b)continue;for(let k=0;k<3;k++){const v=J.i[i+k];let n=map.get(v);if(n===undefined){map.set(v,n=n0+add.length);add.push(v)}I.push(n)}}
    if(add.length){const n=n0+add.length,grow=(A,k)=>{const o=new A.constructor(n*k);o.set(A);return o};G.pos=grow(G.pos,3);G.nor=grow(G.nor,4);G.col=grow(G.col,4);if(G.uv)G.uv=grow(G.uv,2);add.forEach((v,i)=>{G.pos.set([Math.round((V[v*3]-ox)*S),Math.round((V[v*3+1]-yb)*S),Math.round((V[v*3+2]-oz)*S)],(n0+i)*3);G.nor.set([0,127,0,0],(n0+i)*4);G.col.set([79,77,75,2],(n0+i)*4)});const ix=n>65535?new Uint32Array(G.ix.length+I.length):new Uint16Array(G.ix.length+I.length);ix.set(G.ix);ix.set(I,G.ix.length);G.ix=ix}}
  const X0=ox-64,Z0=oz-64;for(let j=0;j*W<J.g.length;j++)for(let i=0;i<W;i++){const x=J.x0+i-X0,z=J.z0+j-Z0,h=J.g[j*W+i],k=J.q[j*W+i];if(h&&x>=0&&x<=128&&z>=0&&z<=128)H[z*129+x]=Math.max(0,Math.round(h-yb*50));
    if(k!=='0'&&x>=0&&x<128&&z>=0&&z<128){const c=z*128+x,m=128>>(c&7);if(k==='1')out.paved[c>>3]|=m;else out.paved[c>>3]&=~m}}
  out.polys=out.polys.filter(q=>q.own||q.h>5||!inside(q.v[0],q.v[1]))}
