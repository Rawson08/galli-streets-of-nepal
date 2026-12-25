// Leaf sheet, tree models and the pictures of far trees. usage: node tools/bake_trees.mjs <leaves folder> <work folder> [sprays|trees|all] [kinds]; then python tools/trees_pack.py <work folder> public/data/w
import {chromium} from 'playwright-core';import {build} from 'esbuild';import http from 'http';import fs from 'fs';import path from 'path';import {KINDS,SMALL} from '../src/trees_kinds.js';
const[,,L,O,what='all',only='']=process.argv,want=k=>!only||only.split(',').includes(k);   // only = these kinds alone, the rest stays as it was drawn before
fs.mkdirSync(O,{recursive:true});const js=(await build({entryPoints:['tools/trees_page.js'],bundle:true,format:'iife',write:false})).outputFiles[0].text,names=fs.readdirSync(L).filter(f=>f.endsWith('.png')).map(f=>f.slice(0,-4));
const sv=http.createServer((q,r)=>{if(q.url==='/')return r.end('<!doctype html><script>'+js.replaceAll('</script','<\\/script')+'</script>');const f=q.url==='/sheet.png'?O+'/sheet.png':L+'/'+path.basename(q.url);fs.readFile(f,(e,b)=>e?r.writeHead(404).end():r.end(b))}).listen(0,'127.0.0.1');await new Promise(r=>sv.once('listening',r));
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),raw=(n,s)=>fs.writeFileSync(O+'/'+n+'.raw',Buffer.from(s,'base64'));
try{const p=await b.newPage();p.on('console',m=>console.log('PAGE',m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,500)));await p.goto('http://127.0.0.1:'+sv.address().port+'/');await p.waitForFunction('window.ok');await p.evaluate(n=>setup(n),names);
if(what!=='trees'){raw('sheet',await p.evaluate(()=>sprays(2048,2)));console.log('sprays');if(what==='sprays')process.exitCode=0}
if(what==='trees'){await p.evaluate(()=>useSheet());await p.evaluate(h=>{window.hull=h},JSON.parse(fs.readFileSync(O+'/hull.json')));const meta=only?JSON.parse(fs.readFileSync(O+'/meta.json')):{};
  for(const k of KINDS){if(!want(k))continue;const r=await p.evaluate(k=>impostors(192,2,[k],1),k);raw('imp_'+k+'0',r.out[k+0]);raw('imp_'+k+'1',r.out[k+1]);Object.assign(meta,r.meta);console.log(k,JSON.stringify(r.meta[k]))}
  const Q={mango:[.75,.14],peepal:[.75,.14],sal:[.7,.13],neem:[.75,.15],ashoka:[.55,.13],royal:[1,.1],sissoo:[.75,.16],banana:[1,.1],boug:[.8,.2],hedge:[.75,.34],shrub:[.6,.36],kans:[1,.1],ball:[.8,.34],thuja:[.8,.34],creeper:[1,.45],weed:[.8,.3]};
  for(const k of[...KINDS,...SMALL])if(Q[k]&&want(k))for(const i of[0,1]){const m=await p.evaluate(([k,q])=>grow(k,q),[k,Q[k][i]]);fs.writeFileSync(`${O}/m_${k}${i}.json`,JSON.stringify(m));console.log(k,i,'triangles',m.tris,'sprays',m.cards)}
  fs.writeFileSync(O+'/meta.json',JSON.stringify(meta))}
}finally{await b.close();sv.close()}
