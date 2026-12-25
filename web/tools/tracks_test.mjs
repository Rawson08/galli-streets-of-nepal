// PORT=8420 node tools/tracks_test.mjs. Uses the game shaders and actual GPU pixels.
import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';

const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
const errors=[],timer=setTimeout(()=>b.close(),54000);
try{
  const page=await b.newPage({viewport:{width:844,height:390},deviceScaleFactor:2,isMobile:true,hasTouch:true});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1200))});
  await page.goto('http://127.0.0.1:'+(process.env.PORT||8420)+'/?q=low&touch&check');
  await page.waitForFunction(()=>window.__ready&&window.__people);
  // Stop before Start so the first job can't swap the Swift for a scooter during loading.
  await page.evaluate(()=>{const g=__galli;g.stop();g.begin();g.player.setMode('Swift')});
  await page.waitForFunction(()=>__galli.player.veh.ready);
  // Load all four tiles around the texture seam before placing the wheels.
  await page.waitForFunction(()=>{const w=__galli.world;w.update(0,0);return [[-9,-9],[9,-9],[-9,9],[9,9]].every(q=>w.tileAt(...q))},null,{polling:100});
  const result=await page.evaluate(()=>{
    const g=__galli,{G,R,player:p}=g,t=G.tracks,s=t.size,n=t.rt.width;
    const tests={},check=(name,value)=>tests[name]=!!value;
    check('loaded Swift',p.type==='Swift'&&p.veh.type==='Swift'&&p.veh.ready);
    G.traffic.list=[];G.crowd.list=[];
    G.weather.wet=G.weather.rain=0;
    const pixel=(x,z)=>{
      const i=a=>Math.floor((a/s-Math.floor(a/s))*n),data=new Uint8Array(4);
      R.readRenderTargetPixels(t.rt,i(x),i(z),1,1,data);
      return data;
    };
    const move=(x,z,h=0,dt=1/30)=>{
      p.place(x,z,h);p.v=12;p.frame(Math.min(dt,1/30));t.frame(dt);   // springs and wheels take small steps only
    };
    check('512 square',n===512&&t.rt.height===512);
    const programs=R.info.programs.length;
    G.ctl.brake=1;
    move(.75,.9,0,30);
    for(let i=1;i<=4;i++)move(.75,.9+i*.2);
    const centres=p.veh.spin.map(q=>q.o.getWorldPosition(new G.THREE.Vector3()));
    check('front and rear contacts',centres.length===4&&centres.every(v=>pixel(v.x,v.z-.06)[1]>140));
    check('two separate lines',pixel(.75,.1)[0]===0);
    check('seams on both axes',[-.022,.022].every(x=>[-.022,.022].every(z=>pixel(x,z)[1]>100)));
    check('first stamp reused warm programs',R.info.programs.length===programs);
    const rubber=[pixel(.02,.02)[1]];
    move(.75,1.7,0,6);rubber.push(pixel(.02,.02)[1]);
    move(.75,1.7,0,21);rubber.push(pixel(.02,.02)[1]);
    check('gradual fade to zero',rubber[0]>rubber[1]&&rubber[1]>0&&rubber[2]===0);
    move(.75,.9);move(.75,1.7);
    p.air=true;
    const shift=x=>{p.vis.x=x;t.frame(.02)};
    shift(8);check('retained while nearby',pixel(.02,.02)[1]>150);
    shift(11);check('evicted strip',pixel(.02,.02)[1]===0);
    shift(20);shift(0);check('no repeated mark on return',pixel(.02,.02)[1]===0);
    p.air=false;G.ctl.brake=0;
    const spec=p.spec;
    const car={type:'Swift',spec,x:3,z:.9,h:0,y:p.pos.y,v:8,acc:0};
    G.traffic.list=[car];
    G.weather.wet=.85;G.weather.rain=.6;
    move(0,0,0,30);car.z+=.8;move(0,0);
    check('traffic displaced water',pixel(3.75,.1)[3]>160&&pixel(2.25,.1)[3]>160);
    move(0,0,0,2);
    check('water refills first',pixel(3.75,.1)[3]===0&&pixel(3.75,.1)[0]>40);
    G.weather.wet=G.weather.rain=0;
    const paved=G.world.isPaved;
    G.world.isPaved=(x,z)=>z>0;
    move(0,-3,0,30);
    for(let i=1;i<=60;i++)move(0,-3+i*.2);
    check('mud transfers then runs out',pixel(.75,.7)[2]>50&&pixel(.75,6)[2]===0);
    G.world.isPaved=paved;
    G.traffic.list=[];
    move(0,0,0,30);
    // Exercise a half turn across negative coordinates, with no pivot
    // stamp through its centre. Compare against the actual wheel bones.
    for(let i=0;i<=48;i++){
      const h=i*Math.PI/48;
      move(-3*Math.cos(h),3*Math.sin(h),h);
    }
    check('curved wheel paths',pixel(0,0)[0]===0&&p.veh.spin.every(q=>{
      const v=q.o.getWorldPosition(new G.THREE.Vector3());
      return pixel(v.x,v.z+.06)[0]>30;
    }));
    p.setMode('walk');move(0,-2,0,30);
    let prints=0;
    for(let i=0;i<90;i++){
      p.place(0,-2+i*.06,0);p.v=1.8;p.frame(1/30);t.frame(1/30);
      if(t.n)prints++;
    }
    check('separate planted steps',prints>=4&&prints<=12);
    p.setMode('Swift');
    // Repeated laps with four neighbours. Time just tracks.frame, including
    // Three.js submission, excluding player pose and all texture readbacks.
    const cars=G.traffic.list=Array.from({length:4},(_,i)=>({...car,x:i*3-4.5}));
    G.weather.wet=.82;G.weather.rain=.58;
    p.place(13,-63,.14);p.v=11;p.frame(1/60);
    let calls=0;
    window.bench=count=>{
      let ms=0;
      R.info.autoReset=false;
      for(let i=0;i<count;i++){
        const z=Math.sin(i*.045)*4;
        p.vis.z=p.root.position.z=z-63;
        for(let j=0;j<cars.length;j++){cars[j].x=13+j*3-4.5;cars[j].z=-63+z+j-2}
        R.info.reset();
        const a=performance.now();t.frame(1/60);ms+=performance.now()-a;
        calls=Math.max(calls,R.info.render.calls);
      }
      R.info.autoReset=true;
      return {calls,ms:ms/count};
    };
    const warm=bench(80);
    check('at most two draws',warm.calls>0&&warm.calls<=2);
    g.draw();check('WebGL error free',R.getContext().getError()===0);
    return {tests,rubber};
  });
  console.log(result);
  const session=await page.context().newCDPSession(page);
  // Throttling suspends the renderer thread. Report elapsed time too, but
  // measure CPU used by the script with thread ticks, excluding those sleeps.
  await session.send('Performance.enable',{timeDomain:'threadTicks'});
  const cpu=async()=>(await session.send('Performance.getMetrics')).metrics.find(m=>m.name==='ThreadTime').value;
  for(const rate of [1,6]){
    await session.send('Emulation.setCPUThrottlingRate',{rate});
    const runs=[];
    for(let i=0;i<3;i++){
      const start=await cpu(),run=await page.evaluate(()=>window.bench(256));
      run.cpu=(await cpu()-start)*1000/256;
      runs.push(run);
    }
    runs.sort((a,b)=>a.cpu-b.cpu);
    console.log(rate+'x CPU, ms/frame',runs.map(r=>r.cpu.toFixed(3)),'elapsed',runs.map(r=>r.ms.toFixed(3)),'draws',runs[1].calls);
    assert.ok(runs[1].cpu>0&&runs[1].cpu<=.4,'median batch outside CPU budget');
  }
  assert.deepEqual(errors,[]);
  for(const [name,ok] of Object.entries(result.tests))assert.ok(ok,name);
}finally{
  clearTimeout(timer);await b.close();
}
