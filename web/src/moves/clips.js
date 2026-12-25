// Recorded moves: clips of the Universal Animation Library (Quaternius, CC0), worked out beforehand as poses of our puppet by tools/moves_bake.mjs. The file comes after the start; until then the moves written by hand are used.
import {N} from './puppet.js';
export class Clips{
  constructor(url){this.on=false;this.t={};this.load(url)}
  async load(url){try{const r=await fetch(url);if(!r.ok)throw Error(r.status);const b=new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),d=new DataView(b.buffer),h=d.getUint32(0,true),m=d.getUint32(4,true),n=m*N,lo=8+h,P=new Float32Array(n);for(let j=0,k=0;j<N;j++){let v=0;for(let i=0;i<m;i++,k++){v=v+(b[lo+k]|b[lo+n+k]<<8)<<16>>16;P[i*N+j]=v/2048}}this.P=P;const T=JSON.parse(new TextDecoder().decode(b.subarray(8,8+h)));for(const k in T){const[a,c,f,l]=T[k];this.t[k]={a,n:c,f,loop:l,T:l?c/f:(c-1)/f}}this.on=true}catch(e){console.warn('clips',e.message)}}
  has(n){return this.on&&!!this.t[n]}
  // the pose at sec seconds into p
  at(n,sec,p){const c=this.t[n],P=this.P;let x=sec*c.f,i,j;if(c.loop){x=(x%c.n+c.n)%c.n;i=x|0;j=(i+1)%c.n}else{x=Math.max(0,Math.min(c.n-1,x));i=x|0;j=Math.min(c.n-1,i+1)}const k=x-i,a=(c.a+i)*N,b=(c.a+j)*N;for(let q=0;q<N;q++)p[q]=P[a+q]+(P[b+q]-P[a+q])*k;return p}
}
