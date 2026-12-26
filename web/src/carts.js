// The street carts made as models (tools/ownveh/carts.mjs): pani puri, sugar cane juice, fruit, chatpate on a bicycle. Same form as a prop of life_props.js, so they join the meshes of the street.
import {get} from './pause.js';
// white = corner of the plain cell in the picture sheet [u,v] 0..1        -> {panipuri,sugarcane,fruit,chatpate}, each {pos,nor,uv,col,ap,ix,n,ni,big,half}
export async function carts(white,url='data/l/carts.bin'){const b=await(await get(url)).arrayBuffer(),n=new Uint32Array(b,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),o=4+n,r={};
  for(const k in H){const h=H[k],c=new Uint8Array(b,o+h.c,h.n*3),a=new Uint8Array(b,o+h.a,h.n*2),col=new Uint8Array(h.n*4),ap=new Uint8Array(h.n*4),uv=new Uint16Array(h.n*2);for(let i=0;i<h.n;i++){for(let j=0;j<3;j++)col[i*4+j]=c[i*3+j];ap[i*4+2]=a[i*2];ap[i*4+3]=a[i*2+1];uv[i*2]=white[0]*65535;uv[i*2+1]=white[1]*65535}
    r[k]={pos:Float32Array.from(new Int16Array(b,o+h.p,h.n*3),v=>v/4096),nor:Float32Array.from(new Int8Array(b,o+h.q,h.n*3),v=>v/127),uv,col,ap,ix:new Uint16Array(b,o+h.i,h.ni).slice(),n:h.n,ni:h.ni,big:1,half:[(h.hi[0]-h.lo[0])/2,(h.hi[2]-h.lo[2])/2]}}return r}
