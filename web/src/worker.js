import {facades,record} from './facades.js';import {dress} from './realshops.js';
import {open} from './road_open.js';import {aside} from './aside.js';import {ends} from './bridge_ends.js';import {mouth} from './junction.js';import {school} from './school.js';import {ground as owned,far as ownedFar} from './shaped_ground.js';import {bikes} from './cycle_shop.js';
import {cut,HIDE,paint} from './landmarks_cut.js';
import {real,rebuild,on,strip} from './realhouses.js';
const mid=V=>{let x=0,z=0;for(let i=0;i<V.length;i+=2){x+=V[i];z+=V[i+1]}return[x*2/V.length,z*2/V.length]};   // middle of a house
import {unzip} from './unzip.js';
// Downloads, unpacks and expands one city tile off the main thread.
import {open as openPit} from './pit.js';
import {unpack,cut as cutRiver,relevel} from './river_data.js';
import {door} from './wear_door.js';import {sortCells,ROW} from './cells.js';
let cfg;const pieces={};let rivers=null;
// the river comes in pieces of 512 m; tz = row of tiles. A tile that touches a piece waits for it
const river=tz=>{const i=Math.floor(tz/4);return rivers?pieces[i]??=gun(rivers+i+'.bin').then(unpack).catch(()=>null):null};
const gun=async u=>{const c=new AbortController,t=setTimeout(()=>c.abort(),15000);try{const r=await fetch(u,{signal:c.signal});if(!r.ok)throw Error(u+' '+r.status);return await unzip(r)}finally{clearTimeout(t)}};
const planes16=(b,o,n,k,delta)=>{const out=new Int16Array(n*k),st=2*n;for(let c=0;c<k;c++){let p=0,lo=o+c*st,hi=lo+n;for(let i=0;i<n;i++){let v=b[lo+i]|b[hi+i]<<8;p=delta?(p+v)&65535:v;out[i*k+c]=p}}return out};
function mesh(b,dv,o,len){
  if(!len)return null;const n=dv.getUint32(o,true),t=dv.getUint32(o+4,true),uvs=dv.getUint32(o+8,true);let p=o+16;
  const pos=planes16(b,p,n,3,true);p+=6*n;const nor=new Int8Array(n*4),col=new Uint8Array(n*4);
  for(let c=0;c<3;c++,p+=n)for(let i=0;i<n;i++)nor[i*4+c]=b[p+i];
  for(let i=0;i<n;i++)col[i*4+3]=b[p+i];p+=n;
  for(let c=0;c<3;c++,p+=n)for(let i=0;i<n;i++)col[i*4+c]=b[p+i];
  let uv=null;if(uvs){uv=new Uint16Array(planes16(b,p,n,2,true).buffer);p+=4*n}
  const m=t*3,ix=n>65535?new Uint32Array(m):new Uint16Array(m);let v=0;
  for(let i=0;i<m;i++){const z=(b[p+i]|b[p+m+i]<<8|b[p+2*m+i]<<16|b[p+3*m+i]<<24)>>>0;v=(v+((z>>>1)^-(z&1)))|0;ix[i]=v}
  return{pos,nor,col,uv,ix};
}
const S=200;
// several meshes of one material become one
function join(list){list=list.filter(Boolean);if(list.length<2)return list[0]||null;let n=0,t=0;for(const m of list){n+=m.pos.length/3;t+=m.ix.length}const o={pos:new Int16Array(n*3),nor:new Int8Array(n*4),col:new Uint8Array(n*4),uv:list[0].uv?new Uint16Array(n*2):null,ix:n>65535?new Uint32Array(t):new Uint16Array(t)};let a=0,b=0;for(const m of list){o.pos.set(m.pos,a*3);o.nor.set(m.nor,a*4);o.col.set(m.col,a*4);if(o.uv)o.uv.set(m.uv,a*2);for(let i=0;i<m.ix.length;i++)o.ix[b+i]=m.ix[i]+a;a+=m.pos.length/3;b+=m.ix.length}return o}
// spare byte of the normal = height above the ground (5 steps per metre), for damp and dirt at the foot of walls
const local=(L,key,yb)=>{const[a,b]=key.split('_').map(k=>(+k+.5)*128);return L.map(p=>{const v=Float64Array.from(p.v,(t,i)=>t-(i&1?b:a));let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<v.length;i+=2){x0=Math.min(x0,v[i]);x1=Math.max(x1,v[i]);z0=Math.min(z0,v[i+1]);z1=Math.max(z1,v[i+1])}return{v,y:p.y-yb,h:p.h,up:p.up,x0,x1,z0,z1}})};
function lift(m,H){if(!m)return;const p=m.pos,n=p.length/3;for(let i=0;i<n;i++){const x=Math.max(0,Math.min(127.99,p[i*3]/S+64)),z=Math.max(0,Math.min(127.99,p[i*3+2]/S+64)),a=x|0,b=z|0,f=x-a,g=z-b,k=b*129+a,h=((H[k]*(1-f)+H[k+1]*f)*(1-g)+(H[k+129]*(1-f)+H[k+130]*f)*g)/50;m.nor[i*4+3]=Math.max(-10,Math.min(127,(p[i*3+1]/S-h)*5))}}
// ---- the whole town as plain blocks: one light mesh per tile
function ears(v){const n=v.length/2,ix=[...Array(n).keys()],o=[],X=i=>v[i*2],Z=i=>v[i*2+1],cr=(a,b,c)=>(X(b)-X(a))*(Z(c)-Z(a))-(Z(b)-Z(a))*(X(c)-X(a));let g=0;while(ix.length>3&&g++<400){let hit=false;for(let i=0;i<ix.length;i++){const a=ix[(i+ix.length-1)%ix.length],b=ix[i],c=ix[(i+1)%ix.length];if(cr(a,b,c)<=1e-6)continue;let ok=true;for(const k of ix)if(k!==a&&k!==b&&k!==c&&cr(a,b,k)>=0&&cr(b,c,k)>=0&&cr(c,a,k)>=0){ok=false;break}if(ok){o.push(a,b,c);ix.splice(i,1);hit=true;break}}if(!hit)break}if(ix.length>=3)for(let i=1;i+1<ix.length;i++)o.push(ix[0],ix[i],ix[i+1]);return o}
let hide=HIDE;const within=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c},grown=(v,d)=>{let x=0,z=0;const n=v.length/2;for(let i=0;i<n;i++){x+=v[i*2]/n;z+=v[i*2+1]/n}return Float32Array.from(v,(t,i)=>{const c=i&1?z:x,o=[v[i&~1]-x,v[i|1]-z],l=Math.hypot(...o)||1;return t+(t-c)/l*d})};
// drop all triangles standing on these outlines
function clear(m,Q,ox,oz,yb){if(!m)return;const p=m.pos,o=[];for(let i=0;i<m.ix.length;i+=3){let x=0,y=0,z=0;for(let k=0;k<3;k++){const v=m.ix[i+k]*3;x+=p[v]/600;y+=p[v+1]/600;z+=p[v+2]/600}if(!Q.some(q=>x+ox>q.x0&&x+ox<q.x1&&z+oz>q.z0&&z+oz<q.z1&&y+yb>q.y-3&&within(q.v,x+ox,z+oz)))o.push(m.ix[i],m.ix[i+1],m.ix[i+2])}m.ix=m.ix.constructor.from(o)}
async function town(url,tiles){const b=await gun(url),dv=new DataView(b.buffer);let p=0;const u8=n=>{const r=b.subarray(p,p+n);p+=n;return r},i16=n=>{const o=new Int16Array(n);for(let i=0;i<n;i++)o[i]=b[p+i]|b[p+n+i]<<8;p+=2*n;return o},grid={},out=[];
  for(const[key,yb]of tiles){const nb=dv.getUint16(p,true),nv=dv.getUint16(p+2,true),nt=dv.getUint16(p+4,true);p+=6;const cnt=u8(nb),fy=i16(nb),hh=u8(nb),fl=u8(nb),wc=u8(nb*3),sc=u8(nb*3),rc=u8(nb*3),dx=i16(nv),dz=i16(nv),fe=u8(nv),tx=i16(nt),ty=i16(nt),tz=i16(nt),tw=u8(nt),tk=u8(nt),gh=(()=>{const o=new Uint16Array(289);for(let i=0;i<289;i++)o[i]=b[p+i]|b[p+289+i]<<8;p+=578;return o})();const nd=dv.getUint16(p,true);p+=2;const D=[i16(nd),i16(nd),i16(nd)];
    const P=[],N=[],C=[],I=[],v=(x,y,z,nx,ny,nz,h,r,g,bl,l)=>{P.push(x*S,(y-yb)*S,z*S);N.push(nx*127,ny*127,nz*127,Math.max(-10,Math.min(127,h*5)));C.push(r,g,bl,l);return P.length/3-1};const G=grid[key]=new Float32Array(289);
    for(let i=0;i<289;i++)G[i]=gh[i]/50-60;{const[a,c]=key.split('_').map(Number);ownedFar(G,a,c)}
    // ground with a skirt all round, so that no gap shows between a plain tile and a detailed one
    for(let j=0;j<17;j++)for(let i=0;i<17;i++){const k=j*17+i,a=G[j*17+Math.max(0,i-1)]-G[j*17+Math.min(16,i+1)],c=G[Math.max(0,j-1)*17+i]-G[Math.min(16,j+1)*17+i],l=Math.hypot(a,16,c);v(i*8-64,G[k],j*8-64,a/l,16/l,c/l,0,128,128,128,15)}
    for(let j=0;j<16;j++)for(let i=0;i<16;i++){const a=j*17+i;I.push(a,a+17,a+1,a+1,a+17,a+18)}
    const rim=[];for(let i=0;i<17;i++)rim.push(i);for(let j=1;j<17;j++)rim.push(j*17+16);for(let i=15;i>=0;i--)rim.push(272+i);for(let j=15;j>=0;j--)rim.push(j*17);for(let q=0;q+1<rim.length;q++){const a=rim[q],c=rim[q+1],y=k=>[k%17*8-64,G[k]-14,(k/17|0)*8-64],A=v(...y(a),0,1,0,0,128,128,128,15),B=v(...y(c),0,1,0,0,128,128,128,15);I.push(a,c,A,c,B,A,a,A,c,c,A,B)}const ng=I.length;
    for(let i=0;i+2<nd;i+=3){const q=k=>[D[0][k]/10,D[1][k]/20,D[2][k]/10],a=q(i),c=q(i+1),d=q(i+2),e=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],f=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],n=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]],l=Math.hypot(...n)||1,up=n[1]/l>.6,k=up?[128,128,128,15]:[172,168,160,1];if(n[1]/l<-.6)continue;const w=[a,c,d].map(t=>v(...t,n[0]/l,n[1]/l,n[2]/l,9,...k));I.push(...w)}
    const gone=[],moved=[];let o=0,x=0,z=0;for(let i=0;i<nb;i++){const n=cnt[i],V=new Float64Array(n*2);for(let k=0;k<n;k++){x+=dx[o+k];z+=dz[o+k];V[k*2]=x/10;V[k*2+1]=z/10}o+=n;{const[cx,cz]=key.split('_').map(t=>(+t+.5)*128);if(hide.some(h=>within(V,h[0]-cx,h[1]-cz))){gone.push(V);continue}}const[mx,mz]=mid(V),[kx,kz]=key.split('_').map(t=>(+t+.5)*128),dye=c=>paint(mx+kx,mz+kz,c),rh=real(V,kx,kz),y0=fy[i]/20,top=y0+(rh?rh[2]*3:hh[i]/8)+(fl[i]&2?.75:.12),w0=rh?rh[3]:dye([wc[i],wc[nb+i],wc[2*nb+i]]),w1=dye([sc[i],sc[nb+i],sc[2*nb+i]]),r=[rc[i],rc[nb+i],rc[2*nb+i]];
      for(let k=0;k<n;k++){const a=k*2,c=(k+1)%n*2,ex=V[c]-V[a],ez=V[c+1]-V[a+1],l=Math.hypot(ex,ez);if(l<.05)continue;const w=fe[o-n+k]?w0:w1,nx=ez/l,nz=-ex/l,H=top-y0,g=v(V[a],y0-1.2,V[a+1],nx,0,nz,-1.2,...w,240);v(V[c],y0-1.2,V[c+1],nx,0,nz,-1.2,...w,240);v(V[c],top,V[c+1],nx,0,nz,H,...w,240);v(V[a],top,V[a+1],nx,0,nz,H,...w,240);I.push(g,g+2,g+1,g,g+3,g+2)}
      if(rh)moved.push([V,rh[2]*3-hh[i]/8]);const T=ears(V),q=P.length/3,rf=fl[i]&1?[168,174,178,9]:[...r,1];
      if(fl[i]&2&&!(fl[i]&1)){ // pale parapet round a roof of another colour
        let cx=[];for(let k=0;k<n;k++){const a=(k+n-1)%n*2,c=k*2,d=(k+1)%n*2;let ax=V[c]-V[a],az=V[c+1]-V[a+1],bx=V[d]-V[c],bz=V[d+1]-V[c+1];const la=Math.hypot(ax,az)||1,lb=Math.hypot(bx,bz)||1;ax/=la;az/=la;bx/=lb;bz/=lb;const mx=-az-bz,mz=ax+bx,dt=1+ax*bx+az*bz,s=.32/Math.max(.45,dt);cx.push(V[c]+mx*s,V[c+1]+mz*s)}
        const pc=w1.map(u=>Math.min(225,u*.55+95));for(let k=0;k<n;k++){v(V[k*2],top,V[k*2+1],0,1,0,9,...pc,1);v(cx[k*2],top,cx[k*2+1],0,1,0,9,...pc,1)}for(let k=0;k<n;k++){const a=q+k*2,c=q+(k+1)%n*2;I.push(a,a+1,c,c,a+1,c+1)}const q2=P.length/3;for(let k=0;k<n;k++)v(cx[k*2],top-.02,cx[k*2+1],0,1,0,9,...rf);for(let k=0;k<T.length;k+=3)I.push(q2+T[k],q2+T[k+2],q2+T[k+1])}
      else{for(let k=0;k<n;k++)v(V[k*2],top,V[k*2+1],0,1,0,9,...rf);for(let k=0;k<T.length;k+=3)I.push(q+T[k],q+T[k+2],q+T[k+1])}}
    // water tanks and stair rooms
    for(let i=0;i<nt;i++){const X=tx[i]/10,Z=tz[i]/10;if(gone.some(v=>within(v,X,Z)))continue;const Y=ty[i]/20+(moved.find(m=>on(m[0],X,Z))?.[1]||0);const k=tk[i],a=tw[i]/256*6.2832,c=Math.cos(a),s=Math.sin(a),st=k===3,sx=st?1.25:.5,sz=st?1.45:.5,h=st?2.7:1.4,col=st?[205,201,190,0]:[...[[38,38,42],[42,112,178],[214,216,210]][k],1],ox=st?1.2:.58,oz=st?-1.45:-.58,w=(x,z)=>[X+x*s+z*c,Z-x*c+z*s],q=[w(ox-sx,oz-sz),w(ox+sx,oz-sz),w(ox+sx,oz+sz),w(ox-sx,oz+sz)];
      for(let e=0;e<4;e++){const A=q[e],B=q[(e+1)%4],ex=B[0]-A[0],ez=B[1]-A[1],l=Math.hypot(ex,ez),nx=ez/l,nz=-ex/l,g=v(A[0],Y,A[1],nx,0,nz,9,...col);v(B[0],Y,B[1],nx,0,nz,9,...col);v(B[0],Y+h,B[1],nx,0,nz,9,...col);v(A[0],Y+h,A[1],nx,0,nz,9,...col);I.push(g,g+2,g+1,g,g+3,g+2)}
      const g=v(...[q[0][0],Y+h,q[0][1]],0,1,0,9,...col);for(let e=1;e<4;e++)v(q[e][0],Y+h,q[e][1],0,1,0,9,...col);I.push(g,g+2,g+1,g,g+3,g+2)}
    const n=P.length/3;{const[a,c]=key.split('_').map(Number);out.push(cutRiver({key,yb,pos:Int16Array.from(P,t=>Math.max(-32767,Math.min(32767,Math.round(t)))),nor:Int8Array.from(N),col:Uint8Array.from(C),ix:n>65535?Uint32Array.from(I):Uint16Array.from(I)},await river(c),(a+.5)*128,(c+.5)*128,ng))}}
  return{list:out,grid}}
// the plain town round the player as one mesh, so that it costs one draw: steps of 1/ts metre round the point (ox,oz). rows: which rows of the cell list belong to a tile.
// It is put together anew when squares of 2 x 2 tiles come or go; what was read once stays here as long as it is wanted
let TC=new Map;
async function townRound(m){const C=TC,want=new Set(m.pieces.map(p=>p[0])),grid={};for(const k of C.keys())if(!want.has(k))C.delete(k);
  await Promise.all(m.pieces.map(async([n,tiles])=>{if(C.has(n))return;const t=await town(m.town+'r'+n+'.bin',tiles);Object.assign(grid,t.grid);C.set(n,t.list)}));return{town:whole(m.pieces.flatMap(p=>C.get(p[0])),m.ox,m.oz,m.ts),grid,ox:m.ox,oz:m.oz,ts:m.ts}}
function whole(list,ox,oz,TS){let n=0,t=0;for(const m of list){n+=m.pos.length/3;t+=m.ix.length}const o={pos:new Int16Array(n*3),nor:new Int8Array(n*4),col:new Uint8Array(n*4),ix:new Uint32Array(t),rows:{}},C=[];let a=0,b=0,r=0;
  for(const m of list){const c=(m.sorted??=sortCells(m.pos,3,m.ix,64*S)).slice(),[x,z]=m.key.split('_').map(k=>(+k+.5)*128),ax=x-ox,ay=m.yb,az=z-oz,at=[ax,ay,az],P=m.pos,k=TS/S;for(let i=0,j=a*3;i<P.length;i+=3,j+=3){o.pos[j]=Math.round(P[i]*k+ax*TS);o.pos[j+1]=Math.round(P[i+1]*k+ay*TS);o.pos[j+2]=Math.round(P[i+2]*k+az*TS)}o.nor.set(m.nor,a*4);o.col.set(m.col,a*4);for(let i=0;i<m.ix.length;i++)o.ix[b+i]=m.ix[i]+a;
    for(let i=0;i<c.length;i+=ROW){c[i]+=b;for(let k=0;k<3;k++){c[i+2+k]=Math.floor((c[i+2+k]/S+at[k])*TS)-1;c[i+5+k]=Math.ceil((c[i+5+k]/S+at[k])*TS)+1}}C.push(c);o.rows[m.key]=[r,r+=c.length/ROW];a+=P.length/3;b+=m.ix.length}
  o.cells=new Float32Array(r*ROW);let k=0;for(const c of C){o.cells.set(c,k);k+=c.length}return o}
// the ball round a mesh, as three would work it out on the page
const ball=p=>{let a=1e9,b=1e9,c=1e9,A=-1e9,B=-1e9,C=-1e9;for(let i=0;i<p.length;i+=3){const x=p[i],y=p[i+1],z=p[i+2];if(x<a)a=x;if(x>A)A=x;if(y<b)b=y;if(y>B)B=y;if(z<c)c=z;if(z>C)C=z}const x=(a+A)/2,y=(b+B)/2,z=(c+C)/2;let r=0;for(let i=0;i<p.length;i+=3){const d=(p[i]-x)**2+(p[i+1]-y)**2+(p[i+2]-z)**2;if(d>r)r=d}return[x,y,z,Math.sqrt(r)]};
onmessage=async e=>{const m=e.data;
  if(m.cfg){cfg=m.cfg;rivers=m.river;return}
  if('bed'in m){const D=await river(m.bed*4);postMessage({river:D,i:m.bed});return}
  if(m.hide){hide=m.hide;TC=new Map;return}
  if(m.town){try{const r=await townRound(m),t=r.town;t.ball=ball(t.pos);postMessage(r,[t.pos.buffer,t.nor.buffer,t.col.buffer,t.ix.buffer,t.cells.buffer])}catch(err){postMessage({townError:String(err)})}return}
  try{const b=await gun(m.url),t0=performance.now(),dv=new DataView(b.buffer);let o=0;const sec=()=>{const n=dv.getUint32(o,true),p=o+4;o=p+n+((4-n%4)%4);return[p,n]};const out={key:m.key};
    for(const k of['ground','build','detail','signs']){const[p,n]=sec();out[k]=mesh(b,dv,p,n)}
    {const[a,c]=m.key.split('_').map(Number);strip(out.build,(a+.5)*128,(c+.5)*128)}
    {const[p]=sec(),n=dv.getUint32(p,true);if(n)out.cable={pos:planes16(b,p+4,n,3,true)}}
    let[p]=sec();const n=dv.getUint32(p,true);p+=4;const inst={n,kind:b.slice(p,p+n)};p+=n;
    {const st=n,pos=new Int16Array(n*3);for(let c=0;c<3;c++)for(let i=0;i<n;i++)pos[i*3+c]=b[p+c*2*st+i]|b[p+(c*2+1)*st+i]<<8;p+=6*n;inst.pos=pos;const y=new Uint16Array(n);for(let i=0;i<n;i++)y[i]=b[p+i]|b[p+n+i]<<8;p+=2*n;inst.yaw=y;inst.scale=b.slice(p,p+n)}
    out.inst=inst;[p]=sec();const M=129*129,H=new Uint16Array(M);{let r=0;for(let j=0;j<129;j++){let v=0;for(let i=0;i<129;i++){const q=j*129+i,d=(b[p+q]|b[p+M+q]<<8)<<16>>16;if(i==0){r=(r+d)&65535;v=r}else v=(v+d)&65535;H[q]=v}}}out.height=H;out.paved=b.slice(p+2*M,p+2*M+2048);p+=2*M+2048;if(b[p]){p+=4;const U=new Uint16Array(M);for(let j=0;j<129;j++){let v=0;for(let i=0;i<129;i++){const q=j*129+i;v=(v+(b[p+q]|b[p+M+q]<<8))&65535;U[q]=v}}out.under=U}
    {const[a,c]=m.key.split('_').map(Number),RD=await river(c);if(RD){relevel(H,out.under??=RD.decks.some(d=>Math.floor(d[1]/128)===c)?new Uint16Array(M):undefined,out.paved,RD,a,c,m.yb);if(out.ground)cutRiver(out.ground,RD,(a+.5)*128,(c+.5)*128,1e9,m.yb,H,out.under)}}
    {const[a,c]=m.key.split('_').map(Number);owned(out,H,a,c);openPit(out.ground,(a+.5)*128,(c+.5)*128)}   /* the ramp of the car park */
    [p]=sec();const np=dv.getUint32(p,true);p+=4;out.polys=[];for(let i=0;i<np;i++){const c=dv.getUint32(p,true),y=dv.getFloat32(p+4,true),h=dv.getFloat32(p+8,true);p+=12;const v=new Float32Array(c*2);for(let j=0;j<c*2;j++)v[j]=dv.getFloat32(p+j*4,true);p+=c*8;out.polys.push({y,h,v})}
    const homes=[];{let[p]=sec(),nh=dv.getUint32(p,true);p+=4;const[a,b2]=m.key.split('_').map(Number),cx=(a+.5)*128,cz=(b2+.5)*128;for(let i=0;i<nh;i++){const r=record(b,dv,p);p=r.p;const q=out.polys[r.k];q.home=1;if(hide.length&&hide.some(h=>within(q.v,h[0],h[1])))continue;{const[mx,mz]=mid(q.v);r.rec.front=paint(mx,mz,r.rec.front);r.rec.side=paint(mx,mz,r.rec.side);rebuild(q,r.rec,inst,cx,cz,m.yb)}homes.push({V:Float64Array.from(q.v,(t,i)=>t-(i&1?cz:cx)),y:q.y-m.yb,h:q.h,rec:r.rec})}}
    if(hide.length){const Q=out.polys.filter(q=>q.h>=1.5&&hide.some(h=>within(q.v,h[0],h[1])));if(Q.length){out.polys=out.polys.filter(q=>!Q.includes(q));const[a,b]=m.key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128,yb=m.yb;for(const q of Q){q.v=grown(q.v,1.1);const X=q.v.filter((_,i)=>!(i&1)),Z=q.v.filter((_,i)=>i&1);q.x0=Math.min(...X);q.x1=Math.max(...X);q.z0=Math.min(...Z);q.z1=Math.max(...Z)}for(const k of['build','detail','signs'])clear(out[k],Q,ox,oz,yb);
        const keep=[];for(let i=0;i<n;i++){const x=inst.pos[i*3]/S+ox,z=inst.pos[i*3+2]/S+oz;if(inst.kind[i]>=cfg.obj0||!Q.some(q=>within(q.v,x,z)))keep.push(i)}inst.n=keep.length;for(const k of['kind','yaw','scale'])inst[k]=inst[k].constructor.from(keep,i=>inst[k][i]);inst.pos=Int16Array.from({length:keep.length*3},(_,j)=>inst.pos[keep[j/3|0]*3+j%3])}}
    cut(out,m.key,m.yb);mouth(out,m.key,m.yb);school(out,m.key,m.yb);open(out,m.key,m.yb);ends(out,m.key,m.yb);bikes(out,m.key,m.yb);{const[a,b]=m.key.split('_').map(Number);dress(homes,(a+.5)*128,(b+.5)*128)}   // real shops from Street View
    aside(out,m.key,S,H,cfg);const ob=[];for(let i=0;i<inst.n;i++)if(inst.kind[i]>=cfg.obj0)ob.push(inst.kind[i]-cfg.obj0,inst.pos[i*3]/S,inst.pos[i*3+1]/S,inst.pos[i*3+2]/S,inst.yaw[i]/65536*6.283185,inst.scale[i]/100);out.objects=new Float32Array(ob);
    // a strip of road that a fault in the map laid across the river bed
    if(m.key==='-3_-2'||m.key==='-2_-2')for(const k of['build','detail'])clear(out[k],[{x0:-352,x1:-238,z0:-212,z1:-184,y:0,v:[-352,-212,-238,-212,-238,-184,-352,-184]}],m.key[1]==='3'?-320:-192,-192,m.yb);
    const gy=(x,z)=>{const i=Math.max(0,Math.min(128,Math.round(x+64))),j=Math.max(0,Math.min(128,Math.round(z+64)));return H[j*129+i]/50},f=facades(homes,inst,cfg.kinds,cfg.obj0,cfg.low,ears,gy,m.key,local(out.polys,m.key,m.yb),cfg.half);out.inst=f.inst;out.holds=f.holds;out.open=f.open;out.cut=f.cut;out.stain=f.stain;out.signs=join([out.signs,f.signs]);out.fine=f.fine;
    lift(out.build,H);lift(out.detail,H);lift(f.base,H);lift(out.fine,H);if(out.ground)for(let i=3;i<out.ground.nor.length;i+=4)out.ground.nor[i]=-100;
    out.solidFrom=out.ground?out.ground.ix.length:0;out.base=join([out.ground,out.build,f.base]);out.near=out.detail;delete out.ground;delete out.build;delete out.detail;
    // squares and wall directions, so that the game can leave out what cannot be seen (cells.js). Not for out.near: life.js takes pieces out of it
    for(const[k,size,g]of[['base',32,out.solidFrom],['open',32,0],['fine',16,0],['stain',16,0],['cut',16,0]])if(out[k])out[k].cells=sortCells(out[k].pos,3,out[k].ix,size*S,g,k!=='cut');door(out,m.key,m.yb);
    const tr=new Set();for(const k in out){const v=out[k];if(v&&v.pos&&k!=='inst')v.ball=ball(v.pos);if(v&&v.pos)for(const a of[v.pos,v.nor,v.col,v.uv,v.ix,v.kind,v.trim,v.cells])a&&tr.add(a.buffer)}out.ms=performance.now()-t0;postMessage(out,[...tr]);b.buffer.transfer?.(0);
  }catch(err){postMessage({key:m.key,error:String(err)})}
};
