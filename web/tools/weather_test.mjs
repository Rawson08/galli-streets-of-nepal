// PORT=8420 node tools/weather_test.mjs [low|mid|high] [screenshot directory]
import {chromium} from 'playwright-core';
import {mkdirSync} from 'node:fs';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';

const tier=process.argv[2]||'low',phone=tier==='low',dir=process.argv[3];
const browser=await chromium.launch({channel:'chrome',headless:true,
  args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
const timer=setTimeout(()=>browser.close(),55000);
try{
  const page=await browser.newPage(phone?{viewport:{width:844,height:390},deviceScaleFactor:2,
    hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{
    if(m.type()==='error'||/GL_INVALID|GL ERROR|WebGL: INVALID/.test(m.text())){
      errors.push(m.text());console.error(m.text().slice(0,1800));
    }
  });
  await page.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=${tier}${phone?'&touch':''}`);
  await page.waitForFunction(()=>window.__ready);
  await page.evaluate(()=>__galli.begin());
  await page.waitForFunction(()=>window.__people);
  await page.waitForTimeout(950);
  await page.addStyleTag({content:'#msg,#tip{display:none!important}'});
  console.log(tier,await page.evaluate(()=>{
    const g=__galli,{G,R,light:l}=g,w=G.weather,events=[];
    g.stop();G.settings.weather=false;
    G.on('weather',m=>events.push(m));
    const check=(v,msg)=>{if(!v)throw Error(msg)};
    check(w.ready&&w.mode==='clear'&&!w.wet&&!w.rain,'initial clear');
    const step=n=>{for(let i=0;i<n;i++)w.tick(1/60);w.frame(1/60)};
    const state=()=>JSON.stringify([l.haze,l.sun.intensity,l.sun.shadow.intensity,l.town.shadow.intensity,
      l.hemi.color,l.hemi.intensity,l.hemi.groundColor,l.glow,l.u.sc.value,G.scene.fog.color,G.scene.fog.far,G.scene.environmentIntensity]);
    const saved={};
    for(const h of [22,'dusk','golden']){G.setTime(h);saved[h]=state()}
    step(30000);check(!events.length,'automatic shower disabled');
    let lightning,thunder;
    G.on('lightning',d=>lightning=[d,w.clock]);G.on('thunder',d=>thunder=[d,w.clock]);
    g.render();g.render();
    const draw=()=>{
      R.info.autoReset=false;R.info.reset();w.frame(1/60);g.draw();R.info.autoReset=true;
      return R.info.render.calls;
    };
    const pixels=()=>{
      const gl=R.getContext(),img=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4);
      gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,img);
      return img;
    };
    const dry=draw(),programs=R.info.programs.length,before=pixels();
    w.set('rain');w.set('rain');step(240);
    check(w.wet>0&&w.rain>0&&w.rain<.56,'rain fades in');
    step(241);check(w.wet>.6&&w.wet<1,'wet roads');
    w.set('storm');step(481);check(w.wet===1&&w.rain===1&&l.sun.shadow.intensity<.25,'full storm');
    const extra=draw()-dry,newShaders=R.info.programs.length-programs;
    if(G.q.low)check(extra<=5&&newShaders===0,'phone draw/compile budget '+extra+'/'+newShaders);
    step(Math.ceil(w.strike*60)+1);
    check(w.u.bolt.value>0&&l.hemi.intensity>1,'lightning');
    step(300);check(thunder&&lightning[0]===thunder[0]&&
      Math.abs(thunder[1]-lightning[1]-thunder[0]/343)<.018,'thunder delay');
    for(const h of ['golden','dusk',22]){
      G.setTime(h);step(1);check(state()!==saved[h],'light changes '+h);
      w.set('clear');step(481);check(!w.group.visible&&w.rain===0&&w.wet===0&&state()===saved[h],'clear '+h);
      if(h!==22){w.set('storm');step(481)}
    }
    check(events.join()==='rain,storm,clear,storm,clear,storm,clear','weather events '+events);
    G.setTime('golden');draw();
    // stall sheets stay for half a minute after the rain: let that time pass, then nothing may be left
    for(let i=0;i<70;i++)w.frame(.5);check(!w.covers.mesh.visible&&!w.covers.k.size,'stall sheets folded up');draw();
    const after=pixels();
    const different=before.reduce((n,v,i)=>n+(v!==after[i]),0);
    const most=before.reduce((n,v,i)=>Math.max(n,Math.abs(v-after[i])),0);
    // a graphics chip may round a few pixels differently: at most 60 channels, each by one step of 255
    if(G.q.low)check(different<=60&&most<=1,'clear frame differs in '+different+' channels by up to '+most);
    G.settings.weather=true;w.choose(true);w.cells.t=1e3;{const c=w.cells.born(G.player.pos.x,G.player.pos.z,12,true);Object.assign(c,{x:G.player.pos.x,z:G.player.pos.z,k:.7,r:300,storm:false,c:1,e:1})}
    step(900);check(w.mode==='rain'&&w.rain>.5,'a shower of its own');
    G.settings.weather=false;
    step(481);check(w.mode==='clear'&&!w.rain,'shower clears');
    return {ready:window.__ready,different,extra,newShaders,events,delay:thunder[1]-lightning[1],mem:R.info.memory};
  }));
  if(dir){
    mkdirSync(resolve(dir),{recursive:true});
    const shots=[['rain','golden','rain',0,.18,1],['street','golden','storm',0,.15,1],
      ['sky','golden','storm',1.7,-.13,1],['dusk','dusk','storm',.12,.13,.86],
      ['night',22,'storm',0,.21,1],['flash',22,'storm',0,.12,1],['high','golden','storm',.6,.87,3],
      ['market','dusk','storm',0,.14,1,[-120,40,1]],['clear','golden','clear',0,.14,1]];
    for(const [name,...args] of shots){
      await page.evaluate(([h,mode,y,p,z,at,flash])=>{
        const g=__galli,{G}=g,w=G.weather;
        if(at){const loc=G.graph.nearest(...at);g.player.place(loc.x,loc.z,loc.h)}
        G.setTime(h);g.look(y,p,z);g.tick(1/60);g.render();
        w.set(mode);for(let i=0;i<481;i++)w.tick(1/60);
        w.flashAge=flash?.04:5;
        for(let i=0;i<4;i++)w.frame(.06);
        g.render();g.render();
      },[...args.slice(0,5),args[5],name==='flash']);
      await page.screenshot({path:resolve(dir,tier+'-'+name+'.jpg'),type:'jpeg',quality:92,scale:'css'});
    }
  }
  if(phone){
    const cdp=await page.context().newCDPSession(page);
    await cdp.send('Emulation.setCPUThrottlingRate',{rate:6});
    const perf=await page.evaluate(()=>{
      const {G,R}=__galli,w=G.weather;
      G.setTime(22);__galli.render();w.set('storm');for(let i=0;i<481;i++)w.tick(1/60);
      const test=()=>{for(let i=0;i<120;i++){w.tick(1/60);w.frame(1/60)}};
      test();const before=JSON.stringify(R.info.memory),start=performance.now();
      test();test();test();
      return {ms:(performance.now()-start)/360,memoryStable:before===JSON.stringify(R.info.memory)};
    });
    console.log('6x CPU',perf);
    assert.ok(perf.memoryStable,'GPU resource count grew');
  }
  assert.deepEqual(errors,[]);
  console.log('PASS');
}finally{clearTimeout(timer);await browser.close()}
