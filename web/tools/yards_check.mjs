// Does anything of the yards (stalls, parked vehicles, people waiting: src/yards.js) stand in the lane of a road? The build stops if it does.
// Without a browser. A parked vehicle may stand at the edge as long as the road keeps the free width that lanes.js wants; a stall may not reach into the road at all.
import {build} from 'esbuild';import fs from 'fs';
const r=await build({stdin:{contents:"export {CARS,STUFF,FOLK,YARDS} from './src/yards.js';export {Graph} from './src/graph.js';export {inBays,halfRoad} from './src/bays.js';export {SPECS} from './src/specs.js'",resolveDir:'.'},bundle:true,format:'esm',write:false,platform:'node',target:'es2022',logLevel:'error'});
globalThis.self=globalThis;globalThis.location={search:''};const f='build/yards_check_tmp.mjs';fs.mkdirSync('build',{recursive:true});fs.writeFileSync(f,r.outputFiles[0].text);const {CARS,STUFF,FOLK,Graph,inBays,halfRoad:half,SPECS}=await import(new URL('../'+f,import.meta.url));
export function check(){const J=JSON.parse(fs.readFileSync('public/data/roads.json','utf8')),bad=[],g=new Graph(roads(J));
  const across=(x,z,hx,hz,fx,fz)=>{let m=null;for(const e of g.edges){if(e.main===false)continue;for(let i=1;i<e.pts.length;i++){const[ax,az]=e.pts[i-1],[bx,bz]=e.pts[i],l=Math.hypot(bx-ax,bz-az)||1,tx=(bx-ax)/l,tz=(bz-az)/l,u=(x-ax)*tx+(z-az)*tz;if(u<-1||u>l+1)continue;const o=(x-ax)*tz-(z-az)*tx,q=hx*Math.abs(fx*tz-fz*tx)+hz*Math.abs(fx*tx+fz*tz),into=half(e)-(Math.abs(o)-q);if(!m||into>m.into)m={into,e,o,nx:tz*Math.sign(o||1),nz:-tx*Math.sign(o||1),free:Math.max(Math.abs(o)-q,0)+half(e)}}}return m};
  const to=(x,z,m)=>[x+m.nx*(m.into+.1),z+m.nz*(m.into+.1)].map(v=>v.toFixed(1));
  for(const[n,x,z,h]of CARS){if(inBays(x,z))continue;const s=SPECS[n]||{len:2,wid:.8},m=across(x,z,s.len/2,s.wid/2,Math.sin(h),Math.cos(h)),w=m?.e.w,need=w<4?1.7:w<9?3.1:6;if(m&&(m.into>.2&&m.free<need||w>=9&&m.into>1.8))bad.push(`${n} ${x},${z} stands ${m.into.toFixed(1)} m in ${m.e.c}${w}, leaves ${m.free.toFixed(1)} m; free at ${to(x,z,m)}`)}
  for(const[n,x,z]of STUFF){if(inBays(x,z)||/litter|oil|puddle/.test(n))continue;const m=across(x,z,.7,.7,0,1);if(m&&m.into>.35)bad.push(`${n} ${x},${z} stands ${m.into.toFixed(1)} m in ${m.e.c}${m.e.w}, ${m.o.toFixed(1)} from its middle; free at ${to(x,z,m)}`)}
  return bad}
// first point of each road, then steps, in decimetres (world.js)
const roads=J=>J.d.map(r=>{const p=[];let x=0,z=0;for(let i=0;i<r.p.length;i+=2){x+=r.p[i];z+=r.p[i+1];p.push(x/10,z/10)}return{...r,p}});
if(process.argv[1]?.endsWith('yards_check.mjs')){const b=check();console.log(b.join('\n')||'nothing of the yards stands in a lane');process.exit(b.length?1:0)}
