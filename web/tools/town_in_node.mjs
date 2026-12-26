// The town exactly as the game builds it, square by square, without a browser: runs public/worker.js here. For checks of the whole map.
import fs from 'fs';import vm from 'vm';
export const world=JSON.parse(fs.readFileSync('public/data/world.json','utf8'));
const J=JSON.parse(fs.readFileSync('src/landmarks_data.json','utf8')),N=JSON.parse(fs.readFileSync('src/lanes_data.json','utf8'));
export function town(low=true){const wait=[];let take;const box={console,atob,performance,setTimeout,clearTimeout,AbortController,TextDecoder,Response,DecompressionStream,URL,Error,Promise,
    fetch:async u=>{const f='public/'+u;return fs.existsSync(f)?new Response(fs.readFileSync(f)):new Response('',{status:404})},postMessage:m=>{take?.(m)}};box.self=box.globalThis=box;vm.createContext(box);vm.runInContext(fs.readFileSync('public/worker.js','utf8'),box);
  const send=m=>box.onmessage({data:m});send({cfg:{kinds:world.kinds,obj0:world.obj0,low},river:'data/river/'});send({hide:Object.values({...J.hide,...N.hide}).flat()});
  return key=>new Promise((ok,no)=>{take=m=>m.key===key&&(m.error?no(Error(m.error)):ok(m));send({key,url:'data/t/'+key+'.bin',yb:world.tiles[key][1]})})}
