// Runs in the worker. The map gave bridges and highways their railings, kerbs and raised footways over the full length, also where a side street comes in.
// Here the street gets its way: what stands on it is cut off over its full width and the cut ends are closed (a rail ends at a post). The sides of bridge decks that stick out of the road are sunk into it.
// tools/roads_free.mjs looks for places that need a line here.
import L from './road_open.json';   // [x, z, direction of the side street x, z, half length along it, half width]
const S=200,DECK='67,66,63',WALK='76,76,72',PAINTED=new Set(['142,144,146','53,53,57','227,227,223',WALK,DECK]);
const R=L.map(([x,z,a,b,l,w])=>{const n=Math.hypot(a,b);return{x,z,a:a/n,b:b/n,l,w,r:Math.hypot(l,w)}});
// is this place on a side street that got its way? (bridge_ends.js leaves the ground there as it is: what was let down to it would stick out again)
export const opened=(x,z)=>R.some(r=>{const u=x-r.x,v=z-r.z;return Math.abs(u*r.a+v*r.b)<r.l+1&&Math.abs(v*r.a-u*r.b)<r.w+1});
// one side of a line through a polygon: keep = what lies at f<=c
const half=(P,f,c)=>{const o=[];for(let i=0,j=P.length-1;i<P.length;j=i++){const a=f(P[j]),b=f(P[i]);if((a<=c)!==(b<=c)){const t=(c-a)/(b-a);o.push(P[j].map((v,k)=>v+(P[i][k]-v)*t))}if(b<=c)o.push(P[i])}return o};
export function open(out,key,yb){const[a,b]=key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128,Q=R.filter(r=>r.x+r.r>ox-64&&r.x-r.r<ox+64&&r.z+r.r>oz-64&&r.z-r.r<oz+64);if(!Q.length)return;
  const H=out.height,gy=(x,z)=>{const u=Math.max(0,Math.min(127.99,x+64)),v=Math.max(0,Math.min(127.99,z+64)),i=u|0,j=v|0,f=u-i,g=v-j,k=j*129+i;return((H[k]*(1-f)+H[k+1]*f)*(1-g)+(H[k+129]*(1-f)+H[k+130]*f)*g)/50};
  for(const r of Q){const X=r.x-ox,Z=r.z-oz,along=p=>(p[0]-X)*r.a+(p[2]-Z)*r.b,over=p=>(p[2]-Z)*r.a-(p[0]-X)*r.b,back=p=>-along(p),side=p=>-over(p);
    for(const s of['build','detail']){const m=out[s];if(!m)continue;const ends=[],keep=[],nv=[];let hit=0;
      const vert=i=>[m.pos[i*3]/S,m.pos[i*3+1]/S,m.pos[i*3+2]/S,m.nor[i*4],m.nor[i*4+1],m.nor[i*4+2],...(m.uv?[m.uv[i*2],m.uv[i*2+1]]:[0,0])];
      const fan=(P,c)=>{const o=m.pos.length/3+nv.length;for(const p of P)nv.push([p,c]);for(let i=2;i<P.length;i++)keep.push(o,o+i-1,o+i)};
      for(let i=0;i<m.ix.length;i+=3){const I=[m.ix[i],m.ix[i+1],m.ix[i+2]],c=I[0]*4,col=m.col[c]+','+m.col[c+1]+','+m.col[c+2],x=m.pos[I[0]*3]/S,z=m.pos[I[0]*3+2]/S;let P;
        if(!PAINTED.has(col)||(P=I.map(vert),P.every(p=>along(p)>r.l)||P.every(p=>along(p)<-r.l)||P.every(p=>over(p)>r.w)||P.every(p=>over(p)<-r.w)||P.every(p=>p[1]<gy(p[0],p[2])-(col===DECK?.18:-.06))||P.every(p=>p[1]>gy(p[0],p[2])+2.6))){keep.push(...I);continue}
        // four cuts; what is left in the middle stands on the road
        const C=[m.col[c],m.col[c+1],m.col[c+2],m.col[c+3]],O=[];let M=P;for(const[f,k]of[[over,r.w],[side,r.w],[along,r.l],[back,r.l]]){const q=half(M,p=>-f(p),-k);if(q.length>2)O.push(q);M=half(M,f,k);if(M.length<3)break}
        if(M.length<3){keep.push(...I);continue}hit++;for(const q of O)fan(q,C);
        if(col===DECK)fan(M.map(p=>[p[0],Math.min(p[1],gy(p[0],p[2])-.2),...p.slice(2)]),C);
        else if(col===WALK&&M[0][4]>90)fan(M.map(p=>[p[0],gy(p[0],p[2])+.015,...p.slice(2)]),C);   // the footway is let down to the road
        else for(const p of M){const o=over(p);if(Math.abs(Math.abs(o)-r.w)<.01)ends.push([Math.sign(o),along(p),p[1],C])}}
      if(!hit)continue;
      // close the ends: points of one cut that lie together become one post or cap
      const post=(g,o)=>{const l0=Math.min(...g.map(e=>e[1]))-.02,l1=Math.max(...g.map(e=>e[1]))+.02,y1=Math.max(...g.map(e=>e[2]))+.01,o0=o*r.w,o1=o*(r.w+.07),at=(l,q)=>[X+r.a*l-r.b*q,Z+r.b*l+r.a*q],y0=gy(...at((l0+l1)/2,o0))-.05;if(y1-y0<.12)return;const c=g.reduce((a,e)=>e[2]>a[2]?e:a)[3],F=(p,n)=>fan(p.map(([l,q,y])=>{const[x,z]=at(l,q);return[x,y,z,...n,0,0]}),c),d=(l,q)=>[Math.round((r.a*l-r.b*q)*127),0,Math.round((r.b*l+r.a*q)*127)];
        const two=(p,n)=>{F(p,n);F([...p].reverse(),n)};two([[l0,o0,y0],[l1,o0,y0],[l1,o0,y1],[l0,o0,y1]],d(0,-o));two([[l0,o1,y0],[l1,o1,y0],[l1,o1,y1],[l0,o1,y1]],d(0,o));two([[l0,o0,y0],[l0,o1,y0],[l0,o1,y1],[l0,o0,y1]],d(-1,0));two([[l1,o0,y0],[l1,o1,y0],[l1,o1,y1],[l1,o0,y1]],d(1,0));two([[l0,o0,y1],[l1,o0,y1],[l1,o1,y1],[l0,o1,y1]],[0,127,0])};
      for(const o of[-1,1]){const E=ends.filter(e=>e[0]===o).sort((a,b)=>a[1]-b[1]);let g=[];for(const e of E){if(g.length&&e[1]-g[g.length-1][1]>.45){post(g,o);g=[]}g.push(e)}if(g.length)post(g,o)}
      const n0=m.pos.length/3,n=n0+nv.length,grow=(A,k)=>{const q=new A.constructor(n*k);q.set(A);return q},pos=grow(m.pos,3),nor=grow(m.nor,4),cl=grow(m.col,4),uv=m.uv&&grow(m.uv,2);
      nv.forEach(([p,c],i)=>{const q=n0+i;pos.set([Math.round(p[0]*S),Math.round(p[1]*S),Math.round(p[2]*S)],q*3);nor.set([p[3],p[4],p[5],0],q*4);cl.set(c,q*4);if(uv)uv.set([p[6],p[7]],q*2)});Object.assign(m,{pos,nor,col:cl,uv,ix:n>65535?Uint32Array.from(keep):Uint16Array.from(keep)})}
    // the walls one bumps into: long thin ones are parted
    out.polys=out.polys.flatMap(q=>{if(q.home||q.own||q.h>=2.4)return[q];const n=q.v.length/2,P=Array.from({length:n},(_,i)=>[q.v[i*2]-ox,q.y,q.v[i*2+1]-oz]),f=[...P];if(q.y+q.h-yb<gy(P[0][0],P[0][2])+.12||f.every(p=>along(p)>r.l)||f.every(p=>along(p)<-r.l)||f.every(p=>over(p)>r.w)||f.every(p=>over(p)<-r.w))return[q];
      const parts=[half(P,p=>-over(p),-r.w),half(P,over,-r.w)].filter(p=>p.length>2);return parts.map(p=>({...q,v:Float32Array.from(p.flatMap(t=>[t[0]+ox,t[2]+oz]))}))})}}
