// shared by the moves tools: opens the game and stops its clock, so that a tool decides when time passes
import {chromium} from 'playwright-core';
export async function open({q='q=low&phone=weak&touch',w=844,h=390,extra='',wait=true}={}){const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:w,height:h},hasTouch:/touch/.test(q)}),errors=[];
 p.on('pageerror',e=>{errors.push(e.message);console.log('ERR',e.message.slice(0,500))});p.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.log('PAGE',m.text().slice(0,500))}});
 await p.addInitScript(()=>{localStorage.galli=JSON.stringify({toured:true,volume:0})});
 await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?${q}&film=0${extra}`);await p.waitForFunction(()=>window.__ready,null,{timeout:90000});await p.evaluate(()=>__galli.begin());if(wait)await p.waitForFunction(()=>window.__people,null,{timeout:90000});
 await p.evaluate(()=>{const g=__galli;g.stop();g.R.debug.checkShaderErrors=true;/* the game leaves this off: a broken shader would only be missing from the picture */Object.assign(window,{g,G:g.G,P:g.player,W:g.world})});
 // DRESS='{"head":"f3","top":"sari:0"}' = the same pictures and tests in other clothes (names in src/wardrobe.js)
 if(process.env.DRESS)await p.evaluate(d=>G.wardrobe.set(d),JSON.parse(process.env.DRESS));return{b,p,errors}}
// make sure the streets round a place are loaded
export const at=(p,x,z)=>p.evaluate(async([x,z])=>{for(let i=0;i<200;i++){W.update(x,z,true,0,0);await new Promise(r=>setTimeout(r,40));if(i>5&&!W.pending.size&&[[0,0],[50,0],[-50,0],[0,50],[0,-50]].every(([a,b])=>Math.abs(x+a)>500||Math.abs(z+b)>500||W.tileAt(x+a,z+b)))return true}return false},[x,z]);
