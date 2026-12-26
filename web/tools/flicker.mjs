// What flickers while driving fast? The camera stands still and only the place the game thinks the player is at moves on, 25 m/s at 60 pictures a second: every dot that changes from one picture to the next is flicker.
// One suspect at a time. usage: PORT=.. node tools/flicker.mjs high|mid|phone [out folder]    a dot counts when a colour changes by more than 16 of 255
import {chromium} from 'playwright-core';
const [,,mode='high',out]=process.argv,ph=mode==='phone',b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage(ph?{viewport:{width:932,height:430},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&time=golden&${ph?'q=low&touch&phone=strong':'q='+mode}`);await p.waitForFunction(()=>window.__people,null,{timeout:200000});
await p.evaluate(()=>{const g=__galli,R=g.R;g.speed.goal=9;g.G.ui.set.toured=true;g.G.jobs.save.d.first=1;g.begin();const set=R.setAnimationLoop.bind(R);R.setAnimationLoop=f=>{if(f)window.FRAME=f;set(null)};g.run();R.setAnimationLoop=set;window.CLOCK=performance.now()});
for(const[n,x,z,h]of[['highway, Traffic Chowk',236,-60,3.2],['highway south',146,250,3.14],['Amarpath',72.8,-54,3.05]])for(const time of[16.75,10]){const r=await p.evaluate(async([x,z,h,time])=>{const g=__galli,G=g.G,R=g.R,W=g.world,L=g.light,gl=R.getContext(),P=g.player;G.setTime(time);P.place(x,z,h);G.camera.first=true;for(let i=0;i<420;i++){FRAME(CLOCK+=16.67);if(i%2)await new Promise(r=>setTimeout(r,8))}
 const w=gl.drawingBufferWidth,H=gl.drawingBufferHeight,cam=g.cam,sx=Math.sin(h),sz=Math.cos(h),px=a=>{gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.readPixels(0,0,w,H,gl.RGBA,gl.UNSIGNED_BYTE,a);return a};let A=new Uint8Array(w*H*4),B=new Uint8Array(w*H*4);
 const cmp=()=>{let n=0;for(let i=0;i<A.length;i+=4)if(Math.abs(A[i]-B[i])>16||Math.abs(A[i+1]-B[i+1])>16||Math.abs(A[i+2]-B[i+2])>16)n++;return n};
 const run=(f,N=40)=>{const o=[];f(0);g.draw();px(A);for(let i=1;i<=N;i++){f(i);g.draw();px(B);o.push(cmp());[A,B]=[B,A]}f(0);g.draw();const s=[...o].sort((a,b)=>a-b);return{mean:Math.round(o.reduce((a,b)=>a+b,0)/N),middle:s[N>>1],most:s[N-1]}};
 const step=25/60,at=i=>({x:x+sx*step*i,y:P.pos.y,z:z+sz*step*i}),head=Math.atan2(-cam.matrixWorld.elements[8],-cam.matrixWorld.elements[10]),o={dots:w*H};
 o.nothing=run(()=>{},4);
 const real=L.townShadow;L.townShadow=()=>{};const near=i=>L.frame(R,cam,at(i),head);
 o['near shadow, area moves']=run(near);
 // the same, snapped along the axes of the shadow picture itself
 const S=L.sun,snap=()=>{const d=L.dir,q=2*L.half/G.q.shadow,h=Math.hypot(d.x,d.z),r=[d.z/h,0,-d.x/h],u=[d.y*r[2]-d.z*r[1],d.z*r[0]-d.x*r[2],d.x*r[1]-d.y*r[0]],T=S.target.position;for(const a of[r,u]){const v=T.x*a[0]+T.y*a[1]+T.z*a[2],k=Math.round(v/q)*q-v;T.x+=a[0]*k;T.y+=a[1]*k;T.z+=a[2]*k}S.position.copy(T).addScaledVector(d,170)};
 if(G.q.shadow)o['near shadow, snapped in its own axes']=run(i=>{near(i);const H=L.half,f=H*.55,p=at(i);S.target.position.set(p.x+Math.sin(head)*f,p.y,p.z+Math.cos(head)*f);snap()});
 near(0);L.townShadow=real;
 {const c=[L.cx,L.cz];const k=2*740/L.big.shadow.mapSize.x;L.townShadow(R);g.draw();px(A);const t=[];for(const m of[200,410,630]){L.cx=Math.round((x+sx*m)/k)*k;L.cz=Math.round((z+sz*m)/k)*k;L.townShadow(R);g.draw();px(B);t.push(cmp());[A,B]=[B,A]}[L.cx,L.cz]=c;L.townShadow(R);o['town shadow drawn anew every 200 m']=t}
 // trees, parked things, stalls, houses changing detail: the map is told the new place
 const alt=0,tr=W.trees.update.bind(W.trees);o['trees change detail']=run(i=>{const f=at(i);W.at0=0;const u=W.update;W.trees.update=tr;const c=G.camera.focus;c.set?.(f.x,f.y,f.z);W.trees.update()});
 o['parked things']=run(i=>{const f=at(i);W.place(f.x,f.z,head)});
 o['houses and tiles']=run(i=>{const f=at(i);W.trees.update=()=>{};const pl=W.place;W.place=()=>{};W.update(f.x,f.z,false,0,head);W.place=pl;W.trees.update=tr});delete W.trees.update;
 o['lamps, stalls']=run(i=>{const f=at(i);G.camera.focus.set?.(f.x,f.y,f.z);G.life.vt=-1;G.life.vis?.()});
 // surfaces fighting for the same place: the same picture with a depth eight times finer. What differs is not decided by which surface lies in front, but by rounding
 {const n0=cam.near;g.draw();px(A);cam.near=n0*8;cam.updateProjectionMatrix();g.draw();px(B);o['surfaces fighting (fine depth against ours)']=cmp();cam.near=n0;cam.updateProjectionMatrix()}
 // the own vehicle's shadow when shadows are drawn every second picture only: once in its place, once 25/60 m behind
 if(G.q.shadow){P.setMode('Swift');for(let i=0;i<200;i++){FRAME(CLOCK+=16.67);if(i%2)await new Promise(r=>setTimeout(r,8))}const r=P.root.position,k=S.shadow,auto=k.autoUpdate,D=()=>{R.setRenderTarget(null);};k.autoUpdate=false;g.draw();px(A);const c=[r.x,r.z];r.x-=sx*step;r.z-=sz*step;const only=new Set;g.draw();r.x=c[0];r.z=c[1];
  // draw() asks for new shadows itself: hold that back for this one picture
  const d=Object.getOwnPropertyDescriptor(k,'needsUpdate');let v=false;Object.defineProperty(k,'needsUpdate',{configurable:true,get:()=>false,set(){}});g.draw();px(B);Object.defineProperty(k,'needsUpdate',{configurable:true,writable:true,value:false});o['own shadow one picture late']=cmp();k.autoUpdate=auto;P.setMode('walk')}
 return o},[x,z,h,time]);console.log(`${mode} ${n} ${time} h, ${r.dots} dots`);for(const[k,v]of Object.entries(r))if(k!=='dots')console.log('   ',k.padEnd(40),Array.isArray(v)?v.join(' '):`${v.mean===undefined?v:`mean ${v.mean}, middle ${v.middle}, most ${v.most}`}`);if(out)await p.screenshot({path:`${out}/flicker_${mode}_${n.split(',')[0].replace(/ /g,'_')}_${time}.jpg`,type:'jpeg'})}}finally{await b.close()}
