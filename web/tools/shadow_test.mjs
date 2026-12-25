// The town's shadow survives changes of the hour, new materials and houses taken away, and leaves the game's scene as it was. usage: node tools/shadow_test.mjs [reloads]
import{chromium}from'playwright-core';const n=+(process.argv[2]||3);let bad=0;
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{for(const q of process.argv[3]?[process.argv[3]]:['low&touch','low&touch&phone=weak','high'])for(let k=0;k<n;k++){const p=await b.newPage({viewport:{width:844,height:390}});p.on('pageerror',e=>{bad++;console.log('ERR',e.message.slice(0,200))});p.on('console',m=>{if(m.type()==='error'){bad++;console.log('LOG',m.text().slice(0,250))}});
  await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=${q}`);await p.waitForFunction('window.__ready',null,{timeout:60000});
  const r=await p.evaluate(async()=>{const g=__galli,G=g.G,T=G.THREE,L=g.light,R=g.R;g.begin();const count=()=>{let l=0,c=0;g.scene.traverse(o=>{l+=!!o.isLight;c+=o===g.world.casters});return l+'/'+c};const c0=count(),bads=[];
    // a dot of the shadow picture's depth cannot be read back cheaply: ask the picture on screen instead
    const lum=()=>{const c=document.createElement('canvas');c.width=c.height=48;const x=c.getContext('2d');g.draw();x.drawImage(R.domElement,0,0,48,48);const d=x.getImageData(0,0,48,48).data;let s=0;for(let i=0;i<d.length;i+=4)s+=d[i]+d[i+1]+d[i+2];return s/48/48/3};
    g.stop();const seen=[];let i=0;for(const h of['golden',6.5,9,12,15,17,'dusk',19,22,3,'morning','golden']){G.setTime(h);if(i%3===0)g.world.casters.traverse(o=>{if(o.isMesh)o.material=o.material.clone()});if(i===5)g.world.hide([[40,-20]]);i++;
      const rt=new T.WebGLRenderTarget(8,8);R.setRenderTarget(rt);const S=g.light.sun.shadow,a=[S.autoUpdate,R.shadowMap.autoUpdate];g.view(.016);if(R.getRenderTarget()!==rt)bads.push('target');if(S.autoUpdate!==a[0]||R.shadowMap.autoUpdate!==a[1])bads.push('auto');R.setRenderTarget(null);rt.dispose();if(!L.big.shadow.map)bads.push('no map');seen.push(Math.round(lum()));await new Promise(r=>setTimeout(r,60))}
    if(count()!==c0)bads.push('scene '+c0+' -> '+count());g.run();await new Promise(r=>setTimeout(r,500));return{bads,seen:seen.join(' ')}});
  if(r.bads.length)bad++;console.log(q,k,r.seen,r.bads.join(' '));await p.close()}}finally{await b.close()}
console.log(bad?'FAIL '+bad:'OK');process.exit(bad?1:0)
