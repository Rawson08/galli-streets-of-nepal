// The marigold garland round the windscreen of the small bus: every ball becomes a flat, ruffled flower, in place (same corners, no more triangles).
// node tools/ownveh/garland.mjs <in.glb> <out.glb>
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';import fs from 'fs';
await MeshoptEncoder.ready;await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder}),d=await io.read(process.argv[2]);let done=0;
for(const n of d.getRoot().listNodes()){const me=n.getMesh();if(!me||/^w|helm/.test(n.getName()))continue;const W=n.getWorldMatrix();
 for(const p of me.listPrimitives()){const A=p.getAttribute('POSITION'),N=p.getAttribute('NORMAL'),C=p.getAttribute('_CRM')||p.getAttribute('COLOR_0'),I=p.getIndices();if(!C||!I)continue;const cnt=A.getCount(),P=Int32Array.from({length:cnt},(_,i)=>i),f=i=>{while(P[i]!==i)i=P[i]=P[P[i]];return i},K=new Map,V=[],e=[];
  for(let i=0;i<cnt;i++){A.getElement(i,e);const w=[0,1,2].map(r=>W[r]*e[0]+W[4+r]*e[1]+W[8+r]*e[2]+W[12+r]);V.push(w);const k=w.map(q=>Math.round(q*2000)).join();if(K.has(k))P[f(i)]=f(K.get(k));else K.set(k,i)}
  for(let i=0;i<I.getCount();i+=3){const a=f(I.getScalar(i));P[f(I.getScalar(i+1))]=a;P[f(I.getScalar(i+2))]=a}
  const M=new Map;for(let i=0;i<cnt;i++){const r=f(i);if(!M.has(r))M.set(r,{v:[],t:[]});M.get(r).v.push(i)}for(let i=0;i<I.getCount();i+=3)M.get(f(I.getScalar(i))).t.push(i);
  const S=[W[0],W[5],W[10]];if(Math.abs(W[1])+Math.abs(W[2])+Math.abs(W[4])>1e-6)throw Error('turned node');const back=w=>[0,1,2].map(r=>(w[r]-W[12+r])/S[r]);
  for(const g of M.values()){const lo=[9,9,9],hi=[-9,-9,-9];for(const i of g.v)V[i].forEach((q,k)=>{lo[k]=Math.min(lo[k],q);hi[k]=Math.max(hi[k],q)});const s=hi.map((q,k)=>q-lo[k]);if(!(lo[0]>3.2&&hi[0]<3.45&&lo[1]>1.4&&hi[1]<2.1&&s.every(q=>q>.06&&q<.115)&&g.v.length>=26&&g.t.length>=36))continue;
   const c=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2],r=.056,ph=done*.7,col=[];C.getElement(g.v[0],e);const code=240/255;/* dull, no metal */let br=[0,0,0];for(const i of g.v){C.getElement(i,e);for(let k=0;k<3;k++)br[k]=Math.max(br[k],e[k])}
   const put=(j,x,rad,a,nn,k)=>{const i=g.v[j];A.setElement(i,back([c[0]+x,c[1]+rad*Math.cos(a),c[2]+rad*Math.sin(a)]));const l=Math.hypot(...nn);N.setElement(i,nn.map(q=>q/l));C.setElement(i,[...br.map(q=>Math.min(1,q*k)),code])};
   for(let j=0;j<16;j++){const a=ph+j*Math.PI/8,o=j%2;put(j,o?.010:-.006,r*(o?.86:1),a,[o?.5:.9,Math.cos(a)*.7,Math.sin(a)*.7],o?.80:1.06)}
   for(let j=0;j<8;j++){const a=ph+(j*2+.5)*Math.PI/8;put(16+j,j%2?.024:.015,r*.52,a,[.9,Math.cos(a+j)*.5,Math.sin(a+j)*.5],j%2?1.04:.72)}
   put(24,.021,0,0,[1,0,0],.80);put(25,-.018,0,0,[-1,0,0],.85);
   const T=[];for(let j=0;j<8;j++){const a=j*2,b=a+1,q=(a+2)%16,m=16+j,m2=16+(j+1)%8;T.push([a,b,m],[b,m2,m],[b,q,m2],[m,m2,24])}for(let j=0;j<16;j+=2)T.push([(j+2)%16,(j+1)%16,25],[(j+1)%16,j,25]);
   // which way round is outside
   const X=j=>[0,1,2].map(k=>{const E=[];A.getElement(g.v[j],E);return E[k]}),turn=t=>{const[a,b,q]=t.map(X),u=b.map((v,k)=>v-a[k]),w=q.map((v,k)=>v-a[k]),nx=u[1]*w[2]-u[2]*w[1],want=t.includes(25)?-1:1;return nx*want*Math.sign(S[1]*S[2])<0?[t[0],t[2],t[1]]:t};
   g.t.forEach((at,k)=>{const t=T[k]?turn(T[k]):[0,0,0];for(let j=0;j<3;j++)I.setScalar(at+j,g.v[t[j]])});done++}}}
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});await io.write(process.argv[3],d);console.log('flowers',done,'KB',fs.statSync(process.argv[3]).size>>10);
