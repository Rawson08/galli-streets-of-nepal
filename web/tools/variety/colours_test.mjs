// Every kind of vehicle: how many colours, how common, are two alike side by side.   node tools/variety/colours_test.mjs
import {build} from 'esbuild';
const js=(await build({stdin:{contents:"export {SPECS} from './src/specs.js';export {look,apart} from './src/fleetlooks.js'",resolveDir:process.cwd()},bundle:true,format:'esm',write:false,external:['three']})).outputFiles[0].text;const{SPECS,look,apart}=await import('data:text/javascript,'+encodeURIComponent(js.replace(/from"three"|from "three"/g,'from"'+import.meta.resolve('three')+'"')));
let bad=0;const FIXED=/School|Police|Ambulance|Taxi|AutoRickshaw|Heli/,white=(h=>/^#[ef][0-9a-f][ef][0-9a-f][d-f]/.test(h));let cars=0,light=0;
for(const t in SPECS){const n=new Map,N=6000;for(let i=0;i<N;i++){const c=look(t,i*4+2,SPECS[t].kind).ci;n.set(c,(n.get(c)||0)+1)}const l=[...n].sort((a,b)=>b[1]-a[1]),k=l.length,ok=t==='AutoRickshaw'||t==='Heli'||(FIXED.test(t)?k<=2:k>=4&&k<=7);if(!ok)bad++;
  // rows of ten that stand 1.2 m apart
  let same=0,all=0;for(let r=0;r<300;r++){let last=null;for(let i=0;i<10;i++){const x=r*31+i*1.2,z=r*17,b=Math.abs(Math.round(x*7+z*13))*4+2,no=apart(t,b,SPECS[t].kind,c=>c===last),c=look(t,no,SPECS[t].kind).ci;if(i){all++;if(c===last)same++}last=c}}
  if(!FIXED.test(t)&&same/all>.02){bad++;console.log('ALIKE',t,(same/all*100).toFixed(1)+' %')}
  if(SPECS[t].kind==='car'&&!FIXED.test(t)){cars++;light+=l.filter(q=>white(String(q[0]))).reduce((a,q)=>a+q[1],0)/N}
  console.log((ok?'ok   ':'WRONG ')+t.padEnd(14),k,l.map(q=>q[0]+' '+(q[1]/N*100).toFixed(0)+'%').join('  '))}
console.log('white among private cars',(light/cars*100).toFixed(0)+' %');console.log(bad?bad+' WRONG':'COLOURS PASSED');process.exit(bad?1:0);
