// PORT=8420 node tools/fixes_test.mjs [boot|play|save|quality]  (one Chrome, isolated storage)
import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
const URL='http://127.0.0.1:'+Number(process.env.PORT||8420)+'/?q=low&phone=weak&touch&film=0',part=process.argv[2],errors=[];
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
const pass=(name,v=true)=>{assert.ok(v,name+' '+JSON.stringify(v));console.log('PASS',name)};
const context=()=>b.newContext({viewport:{width:844,height:390},hasTouch:true});
async function ready(c,url=URL){
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&!/Failed to load resource|photo test/.test(m.text()))errors.push(m.text().slice(0,160))});
  await p.addInitScript(()=>{localStorage.galli=JSON.stringify({toured:true,volume:0});window.polls=0;
    navigator.getGamepads=()=>{if(++polls===1)return [{axes:[0,0],buttons:[]}];throw new DOMException('Denied','SecurityError')}});
  await p.goto(url,{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.__ready);
  await p.evaluate(()=>{const g=window.__galli,{G}=g;g.stop();Object.assign(window,{g,G,P:G.player,W:G.world,J:G.jobs,T:G.traffic,U:G.ui})});
  return p}
async function boot(){
  const c=await context(),p=await c.newPage();
  await p.route('**/worker.js',r=>r.fulfill({contentType:'text/javascript',body:'throw Error("worker test")'}));
  await p.goto(URL,{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>/try again/i.test(document.querySelector('#go')?.textContent),null,{timeout:60000}).catch(()=>{});
  pass('3 worker crash offers retry',/try again/i.test(await p.textContent('#go'))&&!await p.evaluate(()=>window.__ready));
  await c.close()}
// Extra GPU round on its own so the main run stays short.
async function quality(){
  const c=await context(),p=await ready(c,URL.replace('low','high'));
  await p.evaluate(()=>{
    window.released=[];const ao=g.ao;
    for(const k of ['beautyRenderTarget','writeTargetInternal','readTargetInternal','accumulationRenderTarget','depthDownsampleTarget','bluenoise'])ao[k].addEventListener('dispose',()=>released.push(k));
    Object.assign(g.speed,{ft:2,n:30,bad:1});window.__people=1;g.run()});
  await p.waitForFunction(()=>!g.best);pass('19 adaptive downgrade disposes AO resources',await p.evaluate(()=>{g.stop();return !g.ao&&new Set(released).size===6}));
  await p.evaluate(()=>{Object.defineProperty(document,'visibilityState',{value:'hidden'});G.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}))});
  await p.reload({waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.__galli);
  pass('7 hidden loss overrides explicit High on reload',await p.evaluate(()=>sessionStorage.lost==='1'&&__galli.tier==='low'&&!__galli.q.shadow));
  await c.close()}
async function save(){
  const c=await context(),a=await ready(c),d=await ready(c);
  await a.evaluate(()=>{J.save.d.xp+=150;J.save.d.best.bridge=33;J.save.d.found.push('one');J.pay(800)});
  await d.evaluate(()=>{J.save.d.stars.bridge=2;J.pay(3)});
  await Promise.all([a,d].map(p=>p.evaluate(()=>{for(let i=0;i<10;i++)J.pay(1)})));
  for(const p of [a,d])await p.waitForFunction(()=>J.money===823&&J.save.d.xp===150&&J.save.d.best.bridge===33&&J.save.d.stars.bridge===2&&J.save.d.found.includes('one'),null,{timeout:6000});
  await a.waitForFunction(()=>JSON.parse(localStorage['galli.jobs.1']||'{}').money===823);
  pass('8 concurrent tabs keep earnings, XP, records and discoveries');
  // Close with a gain pending behind another tab's lock, before it can update the snapshot.
  await d.evaluate(()=>{navigator.locks.request('galli.jobs.1',()=>new Promise(r=>window.unlock=r))});
  await d.waitForFunction(()=>!!window.unlock);await a.evaluate(()=>{J.pay(5)});await a.close();await d.waitForFunction(()=>J.money===828);
  pass('8 closing a writer keeps its last payment',await d.evaluate(()=>new J.save.constructor().d.money===828));await d.evaluate(()=>window.unlock());
  pass('8 failed save warns and keeps earnings for retry',await d.evaluate(()=>{
    const set=Storage.prototype.setItem;Storage.prototype.setItem=()=>{throw Error('quota')};try{J.pay(6)}finally{Storage.prototype.setItem=set}
    const ok=J.money===834&&/save progress/.test(document.querySelector('#msg').textContent);J.save.put();return ok}));
  await d.waitForFunction(()=>JSON.parse(localStorage['galli.jobs.1']).money===834);
  await c.close()}
async function play(){
  const c=await context(),failed=new Set;let attempts=0,offline=true;
  await c.route('**/worker.js',async r=>{const response=await r.fetch();await r.fulfill({response,body:'self.DecompressionStream=undefined;\n'+await response.text()})});
  await c.addInitScript(()=>{window.DecompressionStream=undefined});
  await c.route(/\/(w\/far_s.webp|w\/near_s.bin|Swift_m.glb)$/,r=>{failed.add(r.request().url());return r.fulfill({status:404,body:''})});
  await c.route('**/t/3_3.bin',r=>{attempts++;return offline?r.fulfill({status:503,body:''}):r.continue()});
  const p=await ready(c),check=async(name,fn)=>pass(name,await p.evaluate(fn));
  await p.waitForFunction(()=>window.__people,null,{timeout:90000});
  assert.equal(failed.size,3);
  await check('5/6/10 gzip fallback, missing tree pictures, tree models and car leave game loaded',()=>{
    const D=T.draw;D.put({type:'Swift'},0);T.frame(.016);
    return U.map.blocks&&W.loaded&&G.life.ready&&J.ready&&T.on&&T.list.length>0&&!D.sets.Swift.lod.length&&T.list.every(v=>D.sets[v.type].lod.length)&&Object.values(D.sets).some(s=>s.lod.some(l=>l.m.count))});
  await p.tap('#go');
  // Ready covers the title camera. With the main loop stopped, stream the
  // starting street (including any tile boundary on the ride) before stepping.
  await p.waitForFunction(()=>{
    g.stream(false);
    const {x,z}=P.pos;
    return [-25,25].every(dx=>[-25,25].every(dz=>W.tileAt(x+dx,z+dz)))
  },null,{polling:50});
  await check('2 short axes, then a denied pad leave controls working',()=>{
    for(let i=0;i<6;i++)G.input.tick(1/60);return polls===2&&Number.isFinite(G.camera.pit+G.camera.yaw+G.ctl.x)});
  const session=await c.newCDPSession(p),touch=(type,x,y)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:x?[{x,y,id:1}]:[]});
  await p.waitForFunction(()=>{W.update(P.pos.x,P.pos.z);return W.tileAt(P.pos.x,P.pos.z)},null,{timeout:20000});   // the loop is stopped: bring the street under the player
  const gb=await p.locator('#bGo').boundingBox(),both=(type,x,y)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:[{x,y,id:1},{x:gb.x+gb.width/2,y:gb.y+gb.height/2,id:2}]});
  await touch('touchStart',155,275);await touch('touchMove',155,220);
  await check('stick alone gives no gas and no brake',()=>{const a=P.pos.clone();for(let i=0;i<120;i++){G.input.tick(1/60);P.step(1/60,G.ctl)}return P.pos.distanceTo(a)<.6&&G.ctl.gas===0&&G.ctl.brake===0});
  await touch('touchMove',155,275);await both('touchStart',155,275);
  await check('Go rides at a fixed simulation rate',()=>{const a=P.pos.clone();for(let i=0;i<180;i++){G.input.tick(1/60);P.step(1/60,G.ctl)}const d=P.pos.distanceTo(a);return d>4&&P.v>3});
  await both('touchMove',200,250);
  await check('thumb steers at a fixed simulation rate',()=>{const a=P.h;for(let i=0;i<30;i++){G.input.tick(1/60);P.step(1/60,G.ctl)}return P.h<a-.05});
  await touch('touchEnd');await p.evaluate(()=>G.spawn());
  await check('1 invalid targets are rejected before mutation',()=>!P.enter({type:'bike',x:NaN,z:0,h:0})&&Number.isFinite(P.pos.x));
  await p.tap('#bOff');await check('12 exit on a clear street parks once',()=>{window.parked=W.extra.at(-1);U.frame(.3);return P.mode==='walk'&&parked&&P.nearby()?.target===parked&&!W.inside(P.pos.x,P.pos.y+.8,P.pos.z)});
  async function drive(label){
    await p.tap('[data-act="_in"]',{timeout:3000});await p.keyboard.down('w');
    await check('1 '+label+' button takes vehicle and W drives away',()=>{
      const a=P.pos.clone();for(let i=0;i<90;i++){G.input.tick(1/60);P.step(1/60,G.ctl)}
      return P.riding&&P.v>1&&P.pos.distanceTo(a)>1&&Number.isFinite(P.h+P.pos.y)&&!W.extra.includes(parked)&&(!window.car||!T.list.includes(car)&&!W.movers.has(car))});
    await p.keyboard.up('w')}
  await drive('parked');
  await check('1 approach a stopped traffic vehicle',()=>{
    window.car=T.list.find(v=>v.two);if(!car)return false;
    P.setMode('walk');G.spawn();const {x,y,z}=P.pos,h=P.h;Object.assign(car,{x,y,z,h,v:0,c:Math.sin(h),n:-Math.cos(h)});
    P.place(x+Math.cos(h)*.85,z-Math.sin(h)*.85,h);U.frame(.3);return P.nearby()?.target===car});
  await drive('traffic');
  await p.evaluate(()=>{G.spawn();window.before=P.type;window.fit=P.fits;P.fits=()=>false;U.open('cars')});
  await p.click('[data-car=IndianBus]');await check('11 no room leaves current ride intact',()=>{P.fits=fit;return P.type===before&&/No room/.test(document.querySelector('#msg').textContent)});
  await check('12 missing ground, drops, cliffs, walls and blocked exits keep player seated',()=>{
    const n=W.extra.length,a=P.pos.clone();
    for(const [k,f] of [['height',()=>null],['height',()=>a.y-3],['cliff',()=>1],['inside',()=>true],['collide',()=>true]]){
      const old=W[k];W[k]=f;try{if(P.exit()||P.type!==before||W.extra.length!==n||!P.pos.equals(a))return false}finally{W[k]=old}}
    return true});
  await check('17 rapid touch replacement keeps joystick and map clears lost pointers',async()=>{
    const i=G.input,m=U.map,t=(k,n)=>document.dispatchEvent(new TouchEvent(k,{touches:Array.from({length:n},(_,j)=>new Touch({identifier:j,target:G.canvas}))}));
    i.stick={touch:true,t:0};i.ptr.set(1,i.stick);t('touchend',1);i.ptr.set(2,{touch:true,t:2});t('touchstart',2);
    await new Promise(r=>setTimeout(r,15));const ok=!!i.stick;i.release();
    for(const k of ['lostpointercapture','blur','orientationchange']){m.cv.dispatchEvent(new PointerEvent('pointerdown',{pointerId:3}));if(!m.ptr.size)return false;
      if(k==='lostpointercapture')m.cv.dispatchEvent(new PointerEvent(k,{pointerId:3}));else dispatchEvent(new Event(k));if(m.ptr.size||m.tap)return false}return ok});
  await check('18 failed photo restores pixel ratio and canvas dimensions',async()=>{
    const cv=G.canvas,R=G.R,pr=R.getPixelRatio(),w=cv.width,h=cv.height,proto=CanvasRenderingContext2D.prototype,draw=proto.drawImage;let raised=false;
    proto.drawImage=function(){raised=R.getPixelRatio()>pr;throw Error('photo test')};try{await U.shoot()}finally{proto.drawImage=draw}
    return raised&&R.getPixelRatio()===pr&&cv.width===w&&cv.height===h});
  await p.evaluate(()=>{window.pump=setInterval(()=>g.stream(false),30);window.target={name:'Far',road:{x:450,z:450,h:0,e:{w:0}}}});
  await check('4 failed destination keeps the old street and releases controls',async()=>{
    const a=P.pos.clone();return !await U.travel(target)&&a.equals(P.pos)&&!!W.tileAt(a.x,a.z)&&!G.input.locked});
  assert.ok(attempts>=4,'retry attempts '+attempts);offline=false;
  await check('4 tile recovers after four failures',async()=>await U.travel(target)&&!!W.tileAt(450,450)&&!W.failed.has('3_3'));
  await check('14 B.P. Chowk travel matches graph left lane',async()=>{
    const t=G.places.find(t=>t.id==='bp_chowk'),n=G.graph.nearest(t.x,t.z),q=G.graph.at(n.e,n.s,1,n.e.w*.22);
    if(!await U.travel(t))return false;const side=(P.pos.x-n.x)*Math.cos(P.h)-(P.pos.z-n.z)*Math.sin(P.h);
    return side>0&&Math.abs(P.h-q.h)<.001&&Math.hypot(P.pos.x-q.x,P.pos.z-q.z)<.6});
  await check('9 real bus jobs load opposite ends, cancellation stops a third jump',async()=>{
    const wait=ms=>new Promise(r=>setTimeout(r,ms));
    for(const id of ['bus','busback']){const j=J.start(id),start=performance.now();while(!j.ok&&performance.now()-start<12000){J.tick(.016);await wait(25)}
      if(!j.ok||P.type!=='HiAce'||(id==='bus'?P.pos.x<200:P.pos.x>-380))return false}
    const a=P.pos.clone();J.start('bus');await wait(270);J.cancel();await wait(400);return P.pos.equals(a)&&!J.active&&!J.hold&&!W.destination&&!document.querySelector('#jc').classList.contains('on')});
  await check('13 lane scan completes while moving and traffic returns',()=>{
    const L=T.L;let done=false;for(let i=0;i<150;i++){P.pos.x+=.03;T.tick(1/60);done||=T.known}
    return done&&T.seeded&&T.list.some(v=>Math.hypot(P.pos.x-v.x,P.pos.z-v.z)<T.R)});
  await check('20 same neighbour list reused, evictions and arrivals reflected',()=>{
    const {x,z}=P.pos,t=W.tileAt(x,z),a=W.near(x,z);if(a!==W.near(x,z)||!a.includes(t))return false;
    W.tiles.delete(t.key);const gone=!W.near(x,z).includes(t);W.tiles.set(t.key,t);return gone&&W.near(x,z).includes(t)});
  await p.evaluate(()=>{clearInterval(pump);window.count=W.extra.length;U.free(true);G.camera.fly.copy(P.pos);G.camera.fly.y+=100});
  await p.tap('[data-act="_drop"]');await check('16 free-camera drop parks exactly once',()=>P.mode==='fall'&&W.extra.length===count+1);
  await check('15 no premature or repeated kite completion',()=>{
    P.setMode('walk');const f=J.finds,d=J.save.d,x=d.xp,n=d.done;f.ready=false;J.start('kites');if(d.xp!==x||d.done!==n||!f.all.length)return false;
    f.ready=true;d.kites=f.all.map(k=>k.n);f.sync();J.start('kites');J.start('kites');return d.xp===x+100&&d.done===n+1&&d.kiteReward});
  await check('7 context loss records recovery',()=>{G.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));return sessionStorage.lighter==='1'&&sessionStorage.lost==='1'});
  await c.close()}
try{if(part==='quality')await quality();else{assert.ok(!part||['boot','play','save'].includes(part));for(const f of [boot,play,save])if(!part||part===f.name)await f()}assert.deepEqual(errors,[]);console.log('ALL PASSED')}finally{await b.close()}
