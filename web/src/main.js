import {pit} from './pit.js';
import {mall,Mall} from './mall_plan.js';import {Wear} from './wear_plan.js';
import {SEE} from './see.js';
import {Signs} from './signs.js';
import {lend} from './slim.js';
import * as THREE from 'three';

import {Light} from './light.js';   // first: it changes shader pieces that everything else uses
import {Weather} from './weather.js';
import {Lamps} from './lamps.js';
import {OwnLamps} from './lampglass.js';
import {Dress} from './dressup.js';import {Workshop} from './workshop.js';import {Hall} from './hall.js';
import {Ready} from './ready.js';
import {disposePost} from './disposePost.js';
import {World} from './world.js';
import {Graph} from './graph.js';
import {Player} from './player.js';
import {People} from './people.js';
import {Traffic} from './traffic.js';
import {Life} from './life.js';
import {Landmarks} from './landmarks.js';
import {Drains} from './drains.js';import {Gates} from './gates.js';
import {Tracks} from './tracks.js';
import {Jobs} from './jobs.js';import {Wardrobe} from './wardrobe.js';import * as closet from './wardrobe.js';
import {Sound} from './sound.js';
import {Camera} from './camera.js';
import {START} from './film.js';
import {Cockpit} from './cockpit.js';
import {Input} from './input.js';
import {Heli} from './heli.js';import {Rides} from './ride.js';
import {UI} from './ui.js';
import {get,pause,slow,tapped,chipwork} from './pause.js';
import {install} from './cells.js';import {Moving,slim} from './moving.js';
const $=s=>document.querySelector(s),P=new URLSearchParams(location.search),touch=matchMedia('(pointer:coarse)').matches||P.has('touch');
// how good is the graphics chip? strong ones get everything, laptops a middle setting, phones one of two: ?phone=strong or ?phone=weak forces it
// index.html works it out, so that the title can open the canvas before its film runs
const store={get:k=>{try{return sessionStorage[k]}catch(e){}},set:(k,v)=>{try{sessionStorage[k]=v}catch(e){}}},{tier,low,fast,smooth}=globalThis.__chip;
// far/mid/near = metres to which a tile is shown at all / with windows and signs / with railings, crates and cables. grass = metres of grass round the player. pr = dots per CSS pixel
const q={weak:{low,far:190,mid:130,near:46,objNear:0,objMid:12,objFar:70,shadow:0,shadowR:0,pr:1.5,min:1,part:0,grass:0,people:5},fast:{low,far:230,mid:170,near:66,objNear:0,objMid:24,objFar:95,shadow:1024,shadowR:32,pr:2,min:1.25,part:20,grass:13,people:5},mid:{low,far:520,mid:300,near:110,objNear:12,objMid:40,objFar:170,shadow:2048,shadowR:60,pr:1,min:.6,part:34,grass:22,people:10},high:{low,deep:1,far:900,mid:420,near:170,objNear:26,objMid:75,objFar:260,shadow:4096,shadowR:75,pr:1.5,min:.6,part:62,grass:30,people:22}}[low?fast?'fast':'weak':tier];
const cv=$('#c'),
  R=new THREE.WebGLRenderer({canvas:cv,context:globalThis.__canvas()||undefined,antialias:smooth});let pr=Math.min(devicePixelRatio,q.pr);R.setPixelRatio(pr);R.toneMapping=THREE.CustomToneMapping;R.debug.checkShaderErrors=P.has('check');   // asking for shader errors makes the start wait for every shader
R.toneMappingExposure=1.18;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const scene=new THREE.Scene;const cam=new THREE.PerspectiveCamera(62,1,.15,7000);
// the phone took the graphics memory away (another app, or too little of it): start again, lighter
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();R.setAnimationLoop(null);const n=+(store.get('lost')||0)+1;store.set('lost',n);store.set('lighter',1);if(n<3&&document.visibilityState!=='visible'){document.addEventListener('visibilitychange',()=>location.reload(),{once:true});return}const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:99;display:grid;place-items:center;text-align:center;padding:24px;background:#15201c;color:#fff;font:600 18px/1.5 system-ui';d.textContent=n<3?'Your phone needs a breather. Loading Butwal again, a little lighter…':'This phone is short of memory. Close other apps, then tap to try again.';d.onclick=()=>location.reload();document.body.append(d);if(n<3)setTimeout(()=>location.reload(),1800)});
let comp=null,ao=null,bl=null;async function post(){if(tier!=='high')return;globalThis.__three=THREE;const{EffectComposer,UnrealBloomPass,OutputPass,SMAAPass,N8AOPass,sparing}=await import('./post.js');comp=new EffectComposer(R,new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType}));ao=new N8AOPass(scene,cam,4,4);ao.configuration.aoRadius=1.6;ao.configuration.distanceFalloff=1;ao.configuration.intensity=3.4;ao.configuration.halfRes=true;ao.configuration.gammaCorrection=false;ao.setQualityMode('Medium');ao.beautyRenderTarget.samples=4;sparing(ao,R,scene,cam);comp.addPass(ao);bl=new UnrealBloomPass(new THREE.Vector2(256,256),.22,.55,1.6);
  // the sun is thousands of times brighter than a lamp: without a limit its glow lies over the whole street like milk
  {const m=bl.materialHighPassFilter;m.uniforms.top={value:3};m.fragmentShader='uniform float top;\n'+m.fragmentShader.replace('0.0, 65504.0 )','0.0, 65504.0 );texel.rgb*=min(1.,top/max(max(texel.r,texel.g),max(texel.b,1e-4)))')}
  comp.addPass(bl);comp.addPass(new OutputPass);comp.addPass(new SMAAPass)}
const draw=()=>{G.cockpit?.before(R);mall.part?.hide();G.hall?.hide();try{comp?comp.render():R.render(scene,cam)}finally{mall.part?.show();G.hall?.back()}};
const blob=new THREE.Mesh(new THREE.PlaneGeometry(1.1,2.1).rotateX(-Math.PI/2),new THREE.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;void main(){gl_FragColor=vec4(0.,0.,0.,.5*smoothstep(1.,.1,length(u)));}'}));scene.add(blob);blob.visible=!q.shadow;
const cells=install(R);
let ownLamps=null;
const mine={},own=()=>{const s=player.spec,a=player.visH;if(player.mode!=='drive'||!s||s.kind==='cycle'||s.kind==='heli')return null;const v=player.vis;mine.x=v.x;mine.y=v.y;mine.z=v.z;mine.fx=Math.sin(a);mine.fz=Math.cos(a);mine.hl=s.len/2;mine.hw=s.wid/2;mine.two=s.two;mine.st=ownLamps.st;mine.roll=s.two?player.lean:player.roll;mine.pitch=-player.pitch;mine.type=player.type||player.veh?.type;const b=player.susp;b.updateWorldMatrix(true,false);mine.m=b.matrixWorld.elements;/* the body on its springs: the glow goes with it */return mine};   // the player's own lamps at night
const world=new World(scene,q,R),light=new Light(scene,q,world),lamps=new Lamps(scene,world,q),ready=new Ready(R,scene,cam,()=>comp?ao.beautyRenderTarget:null);
// ---- G is shared by every part of the game (see docs/ARCHITECTURE.md)
const ears={},G={THREE,scene,cam,R,q,tier,touch,canvas:cv,world,lamps,started:false,time:0,ctl:{x:0,y:0,gas:0,brake:0,run:false,cam:0},on(n,f){(ears[n]??=[]).push(f)},emit(n,...a){for(const f of ears[n]||[])f(...a)},spawn:()=>spawn(),begin:()=>begin(),light,setTime(h){h={dawn:5.9,late:23}[h]??h;light.set(h==='golden'&&TAP&&!G.started?START.hour:h);G.emit('time',light.time,light.night)},get night(){return light.night}};
let player,parts=[],tm=0,bot=null;
// ---- start
function spawn(){let best=[1e9];for(const r of world.roads)for(let i=0;i+3<r.p.length;i+=2){const x=r.p[i],z=r.p[i+1],d=Math.abs(Math.hypot(x,z)-34)+(r.w<6?60:0);if(d<best[0])best=[d,x,z,r.p[i+2]-x,r.p[i+3]-z,r.w]}let[,x,z,dx,dz,w]=best;if(dx*-x+dz*-z<0){dx=-dx;dz=-dz}const l=Math.hypot(dx,dz)||1;x+=dz/l*w*.3;z-=dx/l*w*.3;   /* keep left, as in Nepal */const p={x,z};world.collide(p,.6,world.height(x,z)+.5);player.place(p.x,p.z,Math.atan2(dx,dz));G.camera?.reset()}
const go=$('#go');let done=0,want=false;
// how far the loading is: every finished step counts once. The start button answers from the first moment: a tap while loading is remembered, the button says how far it is, and the ride begins by itself
const bar=v=>{done=Math.max(done,v);$('#bar i').style.transform=`scaleX(${done.toFixed(3)})`;if(TAP){const L=$('#load');if(L){L.querySelector('h2 i').textContent=Math.floor(done*100)+' %';L.querySelector('s i').style.transform=`scaleX(${done.toFixed(3)})`}return}if(globalThis.__tapped)want=true;if(want&&!player_ok)go.textContent='Starting: '+Math.round(done*100)+' %'};let player_ok=false;globalThis.__bar=()=>bar(0);
// the first picture: the start waits for the tiles within 100 m of this place
const TAP=!!globalThis.__title,FIRST=TAP?[START.x,START.z]:[-130,-380];
// when each part of the start was done, for tools/start_where.mjs
const mark=n=>(window.__steps??=[]).push([n,Math.round(performance.now())]);
async function boot(){try{const t0=performance.now(),places=get('data/places.json').then(r=>r.json());places.catch(()=>{});let n=0,N=TAP?30:27;const step=()=>bar(++n/N);world.at=FIRST;await world.open();step();await pause(12);mark('open');world.prime();mark('prime');await pause();
    light.photoAz=world.photoAz;world.skyIn=i=>{const t=new THREE.Texture(i);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=THREE.RepeatWrapping;t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;R.initTexture(t);light.u.m.value=lend(t)};G.setTime(P.get('time')||store.get('time')||'golden');await pause(6);G.weather=new Weather(G,lamps);await post();step();mark('sky');
    // things that come into the picture later all at once (a load on the seat, broken pieces): made ready beside the game before they are first shown, not left out then
    world.soon=l=>{if(chipwork()){setTimeout(()=>world.soon(l),1000);return}for(const r of[].concat(l))r?.traverse(o=>{if(o.isMesh)for(const m of[].concat(o.material))ready.ok(m,o)})};
    world.warm=l=>{if(chipwork()){(world.cold??=[]).push(...[].concat(l));return Promise.resolve([])}/* shaders wait for the button as well */const t=R.getRenderTarget();if(comp)R.setRenderTarget(ao.beautyRenderTarget);const w=Promise.all([].concat(l).map(m=>R.compileAsync(m,cam,scene)));R.setRenderTarget(t);return w};
    await pause(10);world.prelude(world.warm).catch(e=>console.warn('prelude',e));
    // pictures, hills, models and tiles come beside the rest
    const filled=world.fill(step);filled.catch(()=>{});
    const tiles=new Promise((ok,no)=>{let end=performance.now()+45000;const all=Object.keys(world.w.tiles).filter(k=>world.tileDist(...k.split('_').map(Number),...FIRST)<100);let was=0;const t=setInterval(()=>{if(world.workerError||performance.now()>end){clearInterval(t);return no(world.workerError||Error('Map timed out'))}if(slow())end=performance.now()+45000;world.update(...FIRST);const k=all.filter(k=>world.tiles.has(k)).length;while(was<Math.floor(k/all.length*6)){was++;step()}if(k>=all.length){clearInterval(t);ok()}},40)});tiles.catch(()=>{});
    // the shaders of the town are made while the rest is still on its way
    const hot=(async()=>{while(!scene.environment||!world.town||!world.tiles.size){if(world.workerError)return;await new Promise(r=>setTimeout(r,30))}await pause(14);mark('hot');const w=world.warm(scene);mark('asked');await w;mark('hot done')})();hot.catch(()=>{});
    // with the title's film the whole look of the town (sharp pictures, signs, trees) belongs to the start
    let town;if(TAP){town=(async()=>{await tiles;await pause(20);await world.after();step();mark('town');light.dirty=true})();town.catch(()=>{})}
    G.places=await places;mark('numbers');await pause(10);G.graph=new Graph(world.roads);step();mark('roads');await world.folk;await pause(46);
    player=G.player=new Player(world,scene,G);ownLamps=new OwnLamps(G);G.dress=new Dress(G);G.workshop=new Workshop(G);G.hall=new Hall(G);step();
    let np=0;mark('player');for(const f of[()=>{G.camera=new Camera(G);G.cockpit=new Cockpit(G);world.river.attach(G)},()=>{G.input=new Input(G);G.sound=new Sound(G)},()=>G.crowd=new People(G),()=>G.traffic=new Traffic(G),()=>G.life=new Life(G),()=>{G.landmarks=new Landmarks(G);G.heli=new Heli(G)},()=>{G.wardrobe=new Wardrobe(G);G.jobs=new Jobs(G)},()=>G.ui=new UI(G)]){await pause([5,6,5,5,5,10,36,15][np]);f();step();mark('part '+ ++np)}
    ready.priority=player.root;G.ready=ready;parts=[G.weather,G.traffic,G.crowd,G.tracks=new Tracks(G),G.life,G.landmarks,G.drains=new Drains(G),G.gates=new Gates(G),G.rides=new Rides(G),G.heli,G.jobs,G.sound,G.ui,G.mall=new Mall(G),G.wearshop=new Wear(G)];resize();world.prepare=l=>Promise.all(l.map(o=>ready.prepare(o.material,o,ready.kind(o))));world.playing=()=>alive;world.hero=()=>G.camera?.mode!=='free'&&G.camera?.view!=='first'?player.pos:null;world.shown=o=>ready.ok(o.material,o);   /* for the trees: make ready past the queue; is it drawn or still left out? */
    // the river of the title's view: in small pieces while the rest is still on its way
    (async()=>{while(!player_ok){const p=[...world.river.pieces.values()].find(p=>p.job);if(p&&TAP&&!slow())await new Promise(r=>setTimeout(r,60));/* there is no river at the start: after the button it waits */else if(p){await pause(4);if(player_ok)break;if(p.job)try{world.river.work(p,slow()?4:8)}catch(e){return failed('river',e)}}else await new Promise(r=>setTimeout(r,40))}})();
    mark('parts');await tiles;mark('tiles');spawn();G.film.place();/* the start is always the same place, the one the film code names */if(slow())(async()=>{while(slow()){world.update(...FIRST);await new Promise(r=>setTimeout(r,250))}})();let near;if(TAP){G.film.end();near=round()}await filled;mark('filled');await hot;await pause(10);const w2=world.warm(scene);mark('asked again');await w2;mark('shaders');step();G.cockpit.shaders();await chipwork();if(world.cold){const l=world.cold;world.cold=null;const w=world.warm(l);await pause(10);await w}mark('compiled');await world.soil;{const l=ready.late;ready.late=null;for(const t of l||[]){await pause(6);R.initTexture(t)}}mark('sent');await pause(12);view(.016);stream(true);mark('view');/* the houses of this street that were built by hand belong to the first picture */if(TAP)await Promise.race([built,new Promise(r=>setTimeout(r,2500))]);await firstPictures();mark('pictures');
    // the first frame of every part makes its small pictures (map signs, dials): one part at a time, while the title still shows
    for(const p of parts){await pause(8);try{p.frame?.(.016)}catch(e){failed(p.constructor.name+' frame',e)}}
    mark('frames');drawn();if(TAP)return await behind(t0,step,town,near);
    // the street under the player may still be on its way: he was put down at a guessed height, so set him on it as soon as it is there
    if(!world.tileAt(player.pos.x,player.pos.z)||Math.abs((world.height(player.pos.x,player.pos.z,player.pos.y)??player.pos.y)-player.pos.y)>.05){const x=player.pos.x,z=player.pos.z,t=setInterval(()=>{if(Math.hypot(player.pos.x-x,player.pos.z-z)>.5)return clearInterval(t);if(!world.tileAt(x,z))return;clearInterval(t);if(player.mode==='bike'||player.spec)player.place(x,z,player.h)},50)}
    bar(1);window.__ready=performance.now()-t0;player_ok=true;document.body.classList.add('ready');G.emit('ready');go.textContent=G.ui.saved()?'Carry on':'Start riding';G.button=true;G.emit('button');$('#bar').hidden=true;R.setAnimationLoop(frame);if(want||globalThis.__tapped)begin();
    // the rest of the town comes while the player already rides
    const wait=ms=>new Promise(r=>setTimeout(r,ms));await wait(60);{const s=G.signs=new Signs(G);parts.push(s)}
    world.after().catch(e=>failed('after',e)).then(()=>{light.dirty=true;return world.later()}).catch(e=>failed('scenery',e)).then(()=>{window.__loaded=performance.now()-t0;const go=p=>p.load?.().catch(e=>console.error('load',p.constructor.name,e));return low?[G.ui,G.landmarks,G.drains,G.gates,G.sound,G.traffic,G.crowd,G.life,G.jobs,G.weather].reduce((w,p)=>w.then(()=>go(p)),Promise.resolve()):Promise.all([G.weather,G.landmarks,G.drains,G.gates,G.crowd,G.traffic,G.life,G.jobs,G.sound,G.ui].map(go))/* phones: one after another, so that riding stays smooth meanwhile */}).then(()=>{window.__people=1;G.emit('loaded');import('./moves.js').then(m=>{G.moves=new m.default(G);parts.push(G.moves);G.emit('moves')}).catch(e=>failed('moves',e))})
  }catch(e){console.error(e);player_ok=true;if(TAP){globalThis.__broken=1;R.setAnimationLoop(null);__fail()}else{go.textContent='Could not load. Tap to try again';go.onclick=()=>location.reload()}}}
// With the title's film: everything near the player is brought in and made ready behind it, slowly until "Load Butwal" is pressed and then as fast as it goes. The game is shown when its pictures come evenly
// what stands and moves round the first place: shops, stalls, traffic, people. While the film plays if there is time; after the button the loading screen waits a little for it
let built,drawn;const seen=new Promise(r=>drawn=r);
async function round(){const load=async(p,n)=>{await pause(20);try{await p.load?.()}catch(e){console.error('load',n,e)}mark(n)};
  const houses=load(G.landmarks,'landmarks');built=houses;await Promise.all([slow()?houses:0,load(G.ui,'ui')]);const stalls=async()=>{await load(G.life,'life');for(let i=0;i<4000&&G.life.ready;i++){await pause(2);if(G.life.near(8))break}mark('stalls')};
  // one after the other behind the film. After the button the first view comes first, then what is still missing, the nearest and biggest first
  for(const f of[()=>houses,stalls,()=>load(G.crowd,'people'),()=>world.later().catch(e=>failed('scenery',e)).then(()=>{mark('models');return load(G.traffic,'traffic')}).then(()=>G.traffic.greet?.(player,3))]){if(!slow())await seen;await f()}}
async function behind(t0,step,town,near){let gate=null;const load=async(p,n)=>{await pause(20);await gate;try{await p.load?.()}catch(e){console.error('load',n,e)}mark(n)};
  await pause(10);parts.push(G.signs=new Signs(G));step();const all=town.catch(e=>failed('after',e)).then(()=>{window.__loaded=performance.now()-t0});
  // trees, signs and sharp pictures: worth a short wait, but on a slow line the ride begins without them, and they come while the player is already on the way
  if(slow())await Promise.race([all,tapped]);await Promise.race([all,new Promise(r=>setTimeout(r,500))]);
  // everything else that comes by itself, while the player already rides
  const rest=(async()=>{await near;await all;await gate;for(const n of['drains','gates','jobs','weather','sound'])await load(G[n],n);window.__people=1;G.emit('loaded');await pause(10);try{const m=await import('./moves.js');G.moves=new m.default(G);parts.push(G.moves);G.emit('moves')}catch(e){failed('moves',e)}mark('all')})();
  // some pictures ahead of time while the film still plays
  const ahead=async n=>{for(let i=0;i<n&&slow();i++){await pause(12);if(slow())frame(performance.now())}};await ahead(12);mark('ahead');
  if(slow())await Promise.race([rest,tapped]);await ahead(30);
  if(slow()){globalThis.__warm=1;mark('waiting');await tapped}
  const quick=globalThis.__warm;mark('pressed');let open;gate=new Promise(r=>open=r);player_ok=true;document.body.classList.add('ready');G.emit('ready');$('#bar').hidden=true;R.setAnimationLoop(frame);{const w=performance.now();/* never open on an empty street: six people, two stalls and one vehicle round the rider, or everything there is; four seconds at most */{let all=false;near.then(()=>all=true,()=>all=true);const P=player.pos,by=(l,r)=>(l||[]).filter(o=>Math.hypot(o.x-P.x,o.z-P.z)<r).length;while(!all&&performance.now()-w<4000&&!(by(G.crowd.list,40)>5&&by(G.life?.stalls,40)>1&&by(G.traffic.list,60)>0))await new Promise(r=>setTimeout(r,60))}window.__held=Math.round(performance.now()-w)}begin();G.input.lock(true);await G.ui.home;
  // calm: nothing waits for a shader or a tile, and some pictures in a row come without a jump
  let last=performance.now(),even=0,pics=[];const end=last+(900),need=quick?4:8;while(performance.now()<end&&even<need){await new Promise(requestAnimationFrame);const t=performance.now(),d=t-last;last=t;pics.push(d);if(pics.length>15)pics.shift();const m=[...pics].sort((a,b)=>a-b)[pics.length>>1];const no=ready.busy||ready.queue.length?'r':[...world.pending].some(k=>world.tileDist(...k.split('_').map(Number),player.pos.x,player.pos.z)<90)?'t':d<Math.max(120,m*2.2)?'':'d';(window.__calm??=[]).push(no+Math.round(d));even=no?0:even+1}
  G.traffic.greet?.(player,3);G.crowd.pass?.(player,G.q.low?1:3);mark('calm');open();bar(1);G.button=true;G.emit('button');window.__ready=performance.now()-t0;G.input.lock(false);window.__shown=performance.now();clearInterval(globalThis.__facts);if(!G.ui.saved())G.camera.come();document.body.classList.add('shown');const L=$('#load');L.classList.add('off');setTimeout(()=>{L.remove();globalThis.__film?.stop()},900)}
// The first drawing of every shader is slow in the driver, and so is a picture's way to the graphics chip: a few things at a time on the canvas, which the title still hides
async function firstPictures(){if(comp){draw();draw()}else{const seen=new WeakMap,M=R.shadowMap;M.autoUpdate=false;try{for(let i=0;i<60;i++){if(!ready.under(seen,slow()?5:25))break;await pause()}}finally{M.autoUpdate=true}mark('surfaces');await pause();draw()}scene.traverseVisible(o=>o.material&&ready.mark(o))}
const begin=()=>{if(G.started)return;if(!player_ok){want=true;globalThis.__sound?.();bar(0);return}G.started=true;document.body.classList.add('play');{const on=()=>{try{G.sound.start()}catch(e){console.warn(e)}};if(globalThis.__chromium&&!TAP)setTimeout(on,400);else on()}   /* opening the sound can hold a busy phone for long: the ride begins first. Only Chrome and its relatives allow that; an iPhone wants it inside the touch */G.ui.say(touch?'Hold Go to ride. Steer with your left thumb. Drag on the right to look around.':'W A S D to ride. Move the mouse to look, Esc frees it. E to get off, V for more vehicles.',7);G.emit('begin')};if(!TAP)go.onclick=begin;
function resize(w=innerWidth,h=innerHeight,r=pr){R.setPixelRatio(r);R.setSize(w,h,false);if(comp){comp.setPixelRatio(r);comp.setSize(w,h)}cam.aspect=w/h;cam.fov=w<h?74:60;cam.updateProjectionMatrix()}
// a new size wipes the picture: it waits for the next frame and is made just before that is drawn, else the empty page flashes up
let fit=false,alive=false;const refit=()=>{if(alive)fit=true;else resize()};addEventListener('resize',refit);
// ---- loop
let last=0,acc=0,odd=0;
// one part that fails must not stop the others or the picture: say so (a few times) and go on
let oops=0;const failed=(w,e)=>{if(oops<3)globalThis.reportError?.(e);if(oops++<12)console.error(w,e)},each=(f,dt)=>{for(const p of parts)try{p[f](dt)}catch(e){failed(p.constructor.name+' '+f,e)}};
function tick(dt){G.input.tick(dt);if(bot){bot(G.ctl,player,dt);G.ctl.gas=Math.max(0,G.ctl.y);G.ctl.brake=Math.max(+G.ctl.brake,-G.ctl.y,0)}player.step(dt,G.ctl);each('tick',dt);world.river.tick(dt)}
const vd=new THREE.Vector3;let alt=0,look=0;
function view(dt){G.camera.frame(dt);const p=G.camera.focus;cam.getWorldDirection(vd);look=Math.atan2(vd.x,vd.z);alt=Math.max(0,cam.position.y-(world.ground(cam.position.x,cam.position.z)??p.y));
  const n=alt>70?1.2:alt>30?.5:.15;if(cam.near!==n){cam.near=n;cam.updateProjectionMatrix()}
  light.frame(R,cam,p,look,alt);if(bl)bl.threshold=2.9-1.3*(light.dark||0);   /* by day only lamps and glints glow, not a white wall in the sun */{const k=pit.deep(cam.position.x,cam.position.y,cam.position.z);if(k){light.hemi.intensity=light.hi1*=1-.32*k;scene.environmentIntensity=light.env1*=1-.45*k}}const inMall=mall.part?mall.part.light(cam.position):0;const L=world.U.lampP.value;const beam=player.hands.sw.beam;if(light.night>.15&&beam&&player.mode!=='walk'&&player.mode!=='fall'&&player.mode!=='chute'){const n0=(player.spec?.len||2)*.45;L.set(player.pos.x+Math.sin(player.h)*n0,player.pos.y+.85,player.pos.z+Math.cos(player.h)*n0,light.night*(player.spec?.kind==='cycle'?.5:1.1*beam)*player.dmg.lamp);world.U.lampD.value.set(Math.sin(player.h),player.aloft?-.75:beam>1.2?-.05:-.13,Math.cos(player.h)).normalize();if(player.aloft){L.y-=.5;L.w*=2.2}}else L.w=0;
  ownLamps?.frame(dt,light.night);G.dress?.frame(dt);G.hall?.tick(dt);blob.visible=!q.shadow||inMall>.5;if(blob.visible){blob.userData.inside=true;player.shadow(blob)}}
// the lights of vehicles, after the traffic has been put in its place: else they are one picture behind, and shine on for a moment where a vehicle has just gone
const shine=()=>{lamps.eye=cam.position;lamps.life=G.life;lamps.frame(light.night,G.camera.focus,alt,G.traffic?.list||[],own(),G.camera?.view==='first')};
const stream=force=>{const f=G.camera.focus;world.update(f.x,f.z,force,alt,look)};
// Speed keeps the picture as good as the device can: every two seconds a small step down or up. A step up that failed is not tried again for a while.
const speed={ft:0,n:0,bad:0,good:0,top:Math.min(devicePixelRatio,q.pr),cut:0,wait:0,goal:1/60,downs:0,first:0,half:false,base:{...q}};
function step(k){const S=speed;S.cut=Math.max(0,Math.min(5,S.cut+k));const v=S.cut;q.far=S.base.far*(1-.07*v);q.mid=S.base.mid*(1-.09*v);q.near=S.base.near*(1-.10*v);q.objFar=S.base.objFar*(1-.08*v);q.part=S.base.part*(v>3?.6:1);S.half=v>1;world.dirty=true}
function setPr(v){pr=v;refit()}
// Without the picture effects everything is drawn straight to the canvas and needs other shaders: make them beside the game first, then switch.
let dropping=false,under=null;
const plain=()=>dropping||(comp?dropping=toCanvas():null);
async function toCanvas(){const had=new WeakMap,rest=()=>new Promise(r=>setTimeout(r,0));try{for(let round=0;round<4;round++){const L=[],W=[];scene.traverse(o=>{for(const m of o.material?[].concat(o.material):[]){const k=ready.kind(o),h=had.get(m)||0;if(!(h&k)){had.set(m,h|k);L.push(o)}}});if(!L.length)break;
    for(const o of new Set(L)){const t=R.getRenderTarget();try{R.setRenderTarget(null);W.push(R.compileAsync(o,cam,scene))}finally{R.setRenderTarget(t)}await rest()}
    await Promise.race([Promise.all(W),new Promise(r=>setTimeout(r,15000))])}}catch(e){failed('plain',e)}
  under=new WeakMap;for(let i=0;under&&i<100;i++)await new Promise(r=>setTimeout(r,50));under=null;
  ready.done=had;ready.asked=new WeakMap;   // only these are ready for the canvas; a thing that joins the scene later is made ready first
  const c=comp,a=ao;comp=null;ao=null;disposePost(c,a);refit();dropping=false;speed.bad=speed.good=0}
function pace(dt){const S=speed;S.ft+=dt;S.n++;if(S.ft<2)return;const f=S.ft/S.n;window.__fps=1/f;S.ft=S.n=0;S.wait-=2;const slow=f>S.goal*1.22,ok=f<S.goal*1.06;S.bad=slow?S.bad+1:0;S.good=ok?S.good+1:0;
  if(S.bad>1){S.bad=0;if(!S.downs)S.first=f;S.downs++;
    // a phone in power saving shows exactly 30 pictures a second whatever we do: give the quality back and aim for 30
    if(low&&S.downs>=3&&f>1/32&&f<1/28.5&&Math.abs(f-S.first)<.0015){S.goal=1/30;S.downs=0;step(-9);setPr(S.top);return}
    if(S.raised&&S.wait>0){S.top=Math.max(q.min,pr*.92);S.wait=90}
    if(dropping)return;if(comp&&pr<=1)plain();else if(pr>q.min*1.02&&(S.downs%3||S.cut>4))setPr(Math.max(q.min,pr*(f>S.goal*1.7?.82:.91)));else if(S.cut<5)step(1);else if(pr>q.min*.75)setPr(pr*.92);S.raised=false}
  else if(S.good>3&&(!S.raised||S.wait<=0)){S.good=0;S.downs=0;if(S.wait<=0)S.top=Math.min(devicePixelRatio,q.pr);if(S.cut&&(pr>=S.top*.8||pr>=1.5)){step(-1);S.raised=true;S.wait=12}else if(pr<S.top*.99){setPr(Math.min(S.top,pr*1.07));S.raised=true;S.wait=12}}}
let fi=0;for(const l of[light.sun,light.big])if(l.castShadow)slim(R,l.shadow);if(q.shadow)new Moving(R,scene,light.sun,()=>(speed.half||low)&&!speed.late,()=>scene.children.filter(o=>o.visible&&(o===player?.root||o.castShadow&&o.count&&/^(traffic|people) /.test(o.name))));
function frame(t){try{step1(t)}catch(e){failed('frame',e)}}
function step1(t){const real=(t-last)/1000||.016;let dt=Math.min(.1,real)*(G.extras&&G.started?G.extras.time(Math.min(.1,real)):1);last=t;if(!G.replay?.on)acc+=dt;let n=0;while(acc>=1/60&&n++<6){tick(1/60);acc-=1/60}if(n>=6)acc=0;
  // a picture that took long (loading, right after the start) must not cost the player his way: he alone catches up, half a second at most
  if(real>.1&&real<3&&G.started&&player.spec&&!G.replay?.on&&G.camera.mode!=='free')for(let i=Math.min(30,(real-.1)*60|0);i>0;i--)player.step(1/60,G.ctl);
  alive=true;if(fit){fit=false;resize()}
  light.due=!!q.shadow&&(speed.half||low)&&!!(fi&1);   // the near shadow comes in this picture: the town's shadow and the picture of the roofs wait for the next one
  view(dt);world.t.value=G.time=tm+=dt;stream();each('frame',dt);shine();try{world.river.frame(dt)}catch(e){failed('river',e)}
  if(q.shadow){const s=light.sun.shadow;s.autoUpdate=!(speed.half||low);if(!s.autoUpdate&&(fi++&1))s.needsUpdate=true}
  if(under)try{if(!ready.under(under))under=null}catch(e){under=null;failed('plain',e)}ready.on=true;try{draw()}finally{ready.on=false}
  if(!window.__people||dt>.09||document.visibilityState!=='visible'){if(!window.__people||document.visibilityState!=='visible'||++odd<8)return}else odd=0;pace(Math.min(.1,real))}
window.__galli={closet,plain,lamps,see:SEE,mine:own,get waiting(){return ready.queue.length+ready.busy},size:resize,get best(){return!!comp},G,tier,chip:globalThis.__chip.name,draw(){light.sun.shadow.needsUpdate=!!q.shadow;draw()},light,speed,world,stream,get crowd(){return G.crowd},get ao(){return ao},get glow(){return bl},get passes(){return comp?.passes},R,cam,scene,q,get player(){return player},tick,view(dt){view(dt);shine()},shine,ctl:G.ctl,setBot:f=>bot=f,begin,look:(y,p,z=1)=>{Object.assign(G.camera,{yaw:y,pit:p,zoom:z,idle:0})},render:()=>{G.camera.first=true;view(.016);stream(true);for(const p of parts)p.frame(.016);shine();world.river.frame(.016);draw()},stop:()=>{R.setAnimationLoop(null);alive=false;if(fit){fit=false;resize()}},run:()=>R.setAnimationLoop(frame)};
boot();
