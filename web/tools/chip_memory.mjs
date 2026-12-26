// Memory of the graphics chip the game asks for, counted at every request and release in the page: the total by kind and the biggest things. (The counter of Windows depends on what other programs do.)
// usage: PORT=.. node tools/chip_memory.mjs high|mid|phone [x,z]
import {chromium} from 'playwright-core';
const [,,mode='high',at='236,-18']=process.argv,ph=mode==='phone',b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage(ph?{viewport:{width:932,height:430},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{const G=WebGL2RenderingContext.prototype,A=window.__mem=new Map,B={},I=new WeakMap;let n=0;const id=o=>{let k=I.get(o);if(!k)I.set(o,k=++n);return k};
 // bytes of a dot by the sized format; formats without a size count as four, blocks of compressed pictures by what was sent
 const S={0x8229:1,0x822B:2,0x8058:4,0x8C43:4,0x881A:8,0x8814:16,0x822D:2,0x822F:4,0x822E:4,0x8230:8,0x81A5:2,0x81A6:4,0x8CAC:4,0x88F0:4,0x8CAD:8,0x8051:3,0x8C41:3,0x8C3A:4,0x1903:1,0x1908:4,0x1907:3,0x8D7C:4,0x8D70:16,0x8D76:8,0x8D82:16,0x8234:2,0x8236:4,0x8231:1,0x8232:1},by=f=>S[f]||4;
 const w=(k,f)=>{const o=G[k];G[k]=function(...a){const r=o.apply(this,a);try{f(this,a)}catch(e){}return r}};let unit=0;const T={};
 w('activeTexture',(g,[u])=>unit=u);w('bindTexture',(g,[t,x])=>T[unit+'_'+t]=x);w('bindBuffer',(g,[t,x])=>B[t]=x);w('bindRenderbuffer',(g,[t,x])=>B.r=x);w('bindVertexArray',(g,[v])=>{if(v)B[34963]=v.__ix;B.vao=v});
 const set=(o,kind,bytes,what)=>{if(o)A.set(id(o),{kind,bytes,what})},cube=t=>t>=0x8515&&t<=0x851A?0x8513:t;
 w('texStorage2D',(g,[t,l,f,W,H])=>{let s=0;for(let i=0;i<l;i++)s+=Math.max(1,W>>i)*Math.max(1,H>>i);set(T[unit+'_'+t],'picture',s*by(f)*(t===0x8513?6:1),`${W}x${H}${l>1?' with smaller steps':''} f${f.toString(16)}`)});
 w('texStorage3D',(g,[t,l,f,W,H,D])=>{let s=0;for(let i=0;i<l;i++)s+=Math.max(1,W>>i)*Math.max(1,H>>i);set(T[unit+'_'+t],'picture',s*by(f)*D,`${W}x${H}x${D}${l>1?' with smaller steps':''} f${f.toString(16)}`)});
 w('texImage2D',(g,a)=>{const t=cube(a[0]),o=T[unit+'_'+t];if(!o||a[1]>0)return;const img=a.length<9?a[5]:null,W=img?img.width||img.videoWidth:a[3],H=img?img.height||img.videoHeight:a[4];set(o,'picture',W*H*by(a[2])*(t===0x8513?6:1),`${W}x${H} f${a[2].toString(16)}`)});
 w('generateMipmap',(g,[t])=>{const q=A.get(id(T[unit+'_'+t]));if(q&&!q.what.includes('steps')){q.bytes*=4/3;q.what+=' with smaller steps'}});
 w('renderbufferStorage',(g,[t,f,W,H])=>set(B.r,'drawing surface',W*H*by(f),`${W}x${H} f${f.toString(16)}`));w('renderbufferStorageMultisample',(g,[t,s,f,W,H])=>set(B.r,'drawing surface',W*H*by(f)*Math.max(1,s),`${W}x${H} f${f.toString(16)} x${s} samples`));
 w('bufferData',(g,[t,d])=>set(B[t],t===34963?'triangle lists':t===34962?'corners':'numbers',typeof d==='number'?d:d.byteLength,`${t===34963?'triangles':'corners'}`));
 for(const k of['deleteTexture','deleteBuffer','deleteRenderbuffer'])w(k,(g,[o])=>o&&A.delete(id(o)));window.__idOf=id;
 // which pictures are drawn into
 w('framebufferTexture2D',(g,[t,a,tt,o])=>{const q=o&&A.get(id(o));if(q)q.kind=a===0x8D00?'depth picture':'drawing surface'})});
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&time=golden&${ph?'q=low&touch&phone=strong':'q='+mode}`);await p.waitForFunction(()=>window.__people,null,{timeout:200000});
await p.evaluate(()=>{const g=__galli,R=g.R;g.speed.goal=9;g.G.ui.set.toured=true;g.G.jobs.events.wait=1e9;g.begin();const set=R.setAnimationLoop.bind(R);R.setAnimationLoop=f=>{if(f)window.FRAME=f;set(null)};g.run();R.setAnimationLoop=set;window.CLOCK=performance.now()});
for(const half of[false,true]){const r=await p.evaluate(async([half,x,z])=>{const g=__galli,P=g.player,R=g.R;if(!half){P.setMode('Swift');P.place(x,z,0)}g.speed.half=half;for(let i=0;i<1200&&(i<240||!half&&(g.waiting||g.world.pending.size));i++){FRAME(CLOCK+=16.67);await new Promise(r=>setTimeout(r,i%2?10:0))}
 // names: textures and corners of the game's own things
 const N=new Map,own=(o,n)=>{if(o&&!N.has(__idOf(o)))N.set(__idOf(o),n)},pr=R.properties,seen=new Set;const tex=(t,n)=>{if(t?.isTexture)own(pr.get(t).__webglTexture,t.name||n)};
 for(const root of[g.scene,g.light.own?.scene])root?.traverse(o=>{const n=o.name||o.parent?.name||o.type;for(const m of[].concat(o.material||[])){if(seen.has(m))continue;seen.add(m);for(const k in m)tex(m[k],n+'.'+k);const U={...m.uniforms,...pr.get(m).uniforms};for(const k in U){const v=U[k]?.value;tex(v,k);if(Array.isArray(v))v.forEach(q=>tex(q,k))}}});for(const[l,n]of[[g.light.sun,'near shadow'],[g.light.big,'town shadow']]){const m=l.shadow.map;if(m){own(pr.get(m.depthTexture).__webglTexture,n+' depth');own(pr.get(m.texture).__webglTexture,n+' colours')}}
 const L=[...__mem].map(([k,v])=>({...v,n:N.get(k)||''})),K={};let all=0;for(const q of L){all+=q.bytes;(K[q.kind]??=[0,0])[0]+=q.bytes;K[q.kind][1]++}const M=v=>Math.round(v/1048576*10)/10;
 const same={};for(const q of L){const k=q.kind+' '+q.what+' '+q.n;const e=same[k]??=[0,0];e[0]+=q.bytes;e[1]++}
 return{total:M(all),kinds:Object.entries(K).sort((a,b)=>b[1][0]-a[1][0]).map(([k,v])=>`${k} ${M(v[0])} MB (${v[1]})`).join(', '),tiles:g.world.tiles.size,waiting:g.waiting,top:Object.entries(same).sort((a,b)=>b[1][0]-a[1][0]).slice(0,28).map(([k,v])=>`${String(M(v[0])).padStart(7)} MB  ${v[1]} x ${k}`)}},[half,...at.split(',').map(Number)]);
 console.log(`${process.env.PORT||8420} ${mode} ${half?'saving work':'normal'}: ${r.total} MB | ${r.kinds} | tiles ${r.tiles} waiting ${r.waiting}`);if(!half||process.env.ALL)console.log(r.top.join('\n'))}}finally{await b.close()}
