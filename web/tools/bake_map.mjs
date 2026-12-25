// Building outlines for the big map: read from the city tiles -> public/data/map.bin (gzip: per building [n corners, first x z, then steps] in 0.5 m)
import fs from 'fs';import {gunzipSync,gzipSync} from 'zlib';
const W=JSON.parse(fs.readFileSync('public/data/world.json')),out=[];let n=0;const seen=new Set;
for(const k in W.tiles){const b=gunzipSync(fs.readFileSync(`public/data/t/${k}.bin`)),dv=new DataView(b.buffer,b.byteOffset,b.length);let o=0;const sec=()=>{const n=dv.getUint32(o,true),p=o+4;o=p+n+((4-n%4)%4);return p};let p;for(let i=0;i<8;i++)p=sec();
  const np=dv.getUint32(p,true);p+=4;for(let i=0;i<np;i++){const c=dv.getUint32(p,true),h=dv.getFloat32(p+8,true);p+=12;const v=[];for(let j=0;j<c*2;j++)v.push(dv.getFloat32(p+j*4,true));p+=c*8;if(h<2.2)continue;
    let q=[];for(let j=0;j<c;j++){const x=Math.round(v[j*2]*2),z=Math.round(v[j*2+1]*2),l=q[q.length-1];if(!l||Math.hypot(l[0]-x,l[1]-z)>1.5)q.push([x,z])}
    for(let j=0;q.length>4&&j<q.length;j++){const a=q[(j+q.length-1)%q.length],m=q[j],e=q[(j+1)%q.length],A=Math.abs((m[0]-a[0])*(e[1]-a[1])-(m[1]-a[1])*(e[0]-a[0]))/(Math.hypot(e[0]-a[0],e[1]-a[1])||1);if(A<1.2){q.splice(j,1);j--}}
    if(q.length<3||q.length>250)continue;const key=q[0]+'|'+q[1]+'|'+q.length;if(seen.has(key))continue;seen.add(key);let ar=0;for(let j=0;j<q.length;j++){const e=q[(j+1)%q.length];ar+=q[j][0]*e[1]-e[0]*q[j][1]}if(Math.abs(ar)/8<9)continue;
    n++;out.push(q)}}
out.sort((a,b)=>a[0][0]-b[0][0]);const N=out.reduce((s,q)=>s+q.length,0),cnt=Buffer.from(out.map(q=>q.length)),X=new Int16Array(N),Z=new Int16Array(N);let i=0,lx=0,lz=0;for(const q of out)for(const[x,z]of q){X[i]=x-lx;Z[i++]=z-lz;lx=x;lz=z}
const pl=a=>{const b=Buffer.from(a.buffer),lo=Buffer.alloc(N),hi=Buffer.alloc(N);for(let i=0;i<N;i++){lo[i]=b[i*2];hi[i]=b[i*2+1]}return[lo,hi]},hd=Buffer.alloc(8);hd.writeUInt32LE(n);hd.writeUInt32LE(N,4);
const z=gzipSync(Buffer.concat([hd,cnt,...pl(X),...pl(Z)]),{level:9});fs.writeFileSync('public/data/map.bin',z);console.log(n,'buildings',N,'corners',z.length,'bytes');
