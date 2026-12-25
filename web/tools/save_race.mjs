// Two tabs, one save: a tab that still sees an old total must never wipe out the other's gain,
// and nothing may be counted twice. node tools/save_race.mjs [journal file]
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const {Journal}=await import(pathToFileURL(resolve(process.argv[2]||'src/jobs/journal.js')));
const FRESH=()=>({money:0,xp:0,best:{},stars:{},kites:[],photos:{},up:{},paint:{},paints:['plain'],done:0,fares:0,momo:0,day:0,streak:0,near:0,found:[],hi:0,first:0,gear:[],wear:{},sp:[],pads:[],rec:{},n:{},kiteReward:false});
let now=1.8e12;Date.now=()=>now;let seed=1;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
Math.random=rnd;
// every tab has its own view of the storage; writes reach the others late, in order
class View{constructor(net){this.net=net;this.q=[];Object.defineProperties(this,{net:{enumerable:false},q:{enumerable:false,writable:true}});net.views.push(this)}
  getItem(k){return Object.hasOwn(this,k)?this[k]:null}
  setItem(k,v){this[k]=String(v);this.net.send(this,k,String(v))}
  removeItem(k){delete this[k];this.net.send(this,k,null)}
  take(n){while(n-->0&&this.q.length){const[k,v]=this.q.shift();if(v===null)delete this[k];else this[k]=v}}}
const define=(k,v)=>Object.defineProperty(globalThis,k,{value:v,configurable:true,writable:true});
define('addEventListener',()=>{});
let bad=0,lost=0,twice=0,behind=0;const RUNS=400;
for(let run=0;run<RUNS;run++){
  const net={views:[],send(from,k,v){for(const w of this.views)if(w!==from)w.q.push([k,v])}},waiting=[];
  define('navigator',{locks:{request:(k,f)=>{waiting.push([tab,f]);return Promise.resolve()}}});
  let tab;const use=t=>{tab=t;define('localStorage',t.view)};
  const tabs=[0,1].map(()=>{const t={view:new View(net),d:FRESH()};use(t);t.j=new Journal('s',t.d);return t});
  let paid=0;
  const lock=()=>{const w=waiting.shift();if(w){use(w[0]);w[1]()}};
  for(let i=0;i<60;i++){const t=tabs[rnd()*2|0],r=rnd();use(t);
    if(r<.45){t.d.money+=1;paid++;t.j.put()}else if(r<.75)lock();else if(r<.95){t.view.take(1+rnd()*4|0);t.j.sync()}else now+=rnd()*20000;
    // the browser is late by far less than the time entries are kept
    if(r>=.95)for(const x of tabs){x.view.take(1e9);use(x);x.j.sync()}}
  let raw=0;for(let k=0;k<4;k++){while(waiting.length)lock();for(const x of tabs){x.view.take(1e9);use(x);x.j.sync()}now+=k>1?90000:10;if(k===1)raw=JSON.parse(tabs[0].view.getItem('s')||'{}').money||0}
  const late={view:new View(net),d:FRESH()};Object.assign(late.view,tabs[0].view);use(late);late.j=new Journal('s',late.d);while(waiting.length)lock();
  const got=late.d.money;if(got===paid&&raw!==paid){bad++;behind++}if(got!==paid){bad++;if(got<paid)lost++;else twice++}
}
console.log(`${RUNS} runs: ${bad} wrong (${lost} lost money, ${twice} counted twice, ${behind} stored total left behind)`);
if(bad)process.exit(1);console.log('ALL PASSED');
