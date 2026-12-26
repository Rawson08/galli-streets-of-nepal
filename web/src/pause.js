// Work in steps: await pause(cost) lets the page answer a finger and show a picture before the next piece of work. cost = how long that piece takes on a quick computer, in ms.
// Two speeds. Slow, while the title's film plays and nobody has pressed the button yet: one small piece at a time, only after a picture that came in time and only while the page is seen;
// a piece that would hold this device up for longer than LIMIT waits for the button (the film itself runs on beside a busy page, but the button must answer). Fast, after the button (or without the title): one piece after the other.
const LIMIT=220,L=[],c=new MessageChannel,W=[];c.port1.onmessage=()=>L.shift()?.();
const now=()=>new Promise(r=>{L.push(r);c.port2.postMessage(0)});
export const slow=()=>!!globalThis.__title&&!globalThis.__load;
let open;export const tapped=new Promise(r=>open=r);
// how many times slower than the computer the costs were measured on
let k=0;const speed=()=>{if(k)return k;let best=1e9,s=0;for(let i=0;i<8;i++){const t=performance.now();for(let j=0;j<60000;j++)s+=Math.sqrt(j*1.7+s%3);best=Math.min(best,performance.now()-t)}globalThis.__bench=[best,s];return k=Math.max(1,Math.min(12,best/1.7))};
let on=false,last=0,mid=16.7;const tick=t=>{if(!slow()){on=false;return go()}const d=t-last;last=t;if(d<400)mid+=(Math.min(d,50)-mid)*.05;
  if(d<mid*1.5&&!document.hidden){const i=W.findIndex(w=>w[1]*speed()<=LIMIT);if(i>=0){const[r]=W.splice(i,1)[0];setTimeout(()=>globalThis.requestIdleCallback?requestIdleCallback(r,{timeout:300}):r(),0)}}
  if(W.length)requestAnimationFrame(tick);else on=false};
const go=()=>{for(const[r]of W.splice(0))r();if(globalThis.__load)open()};
globalThis.__faster=go;
// The film is drawn by the same graphics chip: big pictures on their way to it and first drawings hold the film up. While a film plays they wait for the button
export const chipwork=()=>{const g=new URLSearchParams(location.search).get('gate');return g!=='no'&&slow()&&globalThis.__film?.runs?.()?tapped:null};
export const pause=(cost=4)=>slow()?new Promise(r=>{W.push([r,cost]);if(!on){on=true;requestAnimationFrame(tick)}}):now();
// between small pieces: behind the film like pause; later only when 30 ms have gone by, because every rest then costs a whole picture
let rested=0;export const breathe=async cost=>{if(slow())return pause(cost);if(performance.now()-rested>30){await now();rested=performance.now()}};
// A file that index.html already asked for while the game's own code was still on its way; anything else is asked for now
export const get=async u=>{const E=globalThis.__early,p=E?.[u];if(p){delete E[u];try{const r=await p;if(r.ok)return r}catch{}}return fetch(u)};
