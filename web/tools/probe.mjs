// usage: node tools/probe.mjs '<js expression run in the page>'  (page fully loaded, game started)
import {chromium} from 'playwright-core';
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()==='error'&&console.log('PAGE',m.text().slice(0,300)));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?`+(process.argv[3]||''));await p.waitForFunction(()=>window.__people,null,{timeout:40000}).catch(()=>console.log('no people'));await p.evaluate(()=>__galli.begin());await p.waitForTimeout(2500);console.log(JSON.stringify(await p.evaluate(process.argv[2]),null,1));await b.close();
