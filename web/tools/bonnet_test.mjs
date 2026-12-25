// Over the nose of every car, on the road and parked, from many starts, at 30, 60 and 120 steps a second: how often it begins. PORT=8420 node ../slot.mjs timeout 170 node tools/bonnet_test.mjs [all]
import {open,at} from './_mv.mjs';
const all=process.argv[2]==='all',{b,p,errors}=await open({q:'q=low&phone=weak&touch'});let bad=0;
try{await p.waitForFunction(()=>G.moves,null,{timeout:30000});await at(p,0,0);
const r=await p.evaluate(all=>{const M=G.moves,X=M.climb,C={x:0,y:0,cam:0,jump:false,run:false,brake:0,gas:0,up:0},q=Math.PI/2,T=G.traffic,out=[],why={};
 for(let i=0;i<30000&&!T.list.some(v=>v.spec.kind==='car');i++)T.tick(1/60);const V=T.list.find(v=>v.spec.kind==='car');for(const o of T.list)if(o!==V)o.x+=900;for(const o of G.crowd?.list||[])o.x+=900;for(const o of W.movers)if(o!==V&&!T.list.includes(o))o.x+=900;
 // a place with nothing in the way for eight metres round
 let CX,CZ;for(let i=0,f=0;i<400&&!f;i++){CX=((i*37)%90)-45;CZ=((i*53)%90)-45;f=1;const y=W.height(CX,CZ);P.near.x=1e9;P.near.at(CX,CZ,14);for(let a=-9;a<=9&&f;a+=.4)for(let b=-5;b<=5&&f;b+=.4){const h=W.height(CX+a,CZ+b);if(h===null||Math.abs(h-y)>.35||P.near.world.collide({x:CX+a,z:CZ+b},.35,(h??0)+.5)||P.support(CX+a,CZ+b,y+3)>h+.3)f=0}if(!f&&i===399)throw Error('no open place')}
 const Y=W.height(CX,CZ),types=Object.keys(P.specs).filter(t=>P.specs[t].kind==='car');
 const set=(type,how)=>{const s=P.specs[type];W.extra=W.extra.filter(o=>o!==window.PK);window.PK=null;const k=W.obj.findIndex(o=>o.name===type);
  if(how==='road'){Object.assign(V,{type,spec:s,x:CX,y:Y,z:CZ,h:0,fx:0,fz:1,v:0,hx:s.len/2,hz:s.wid/2,c:0,n:-1});}
  else{if(k<0)return false;V.x=1500;const r=-q+(s.flip?Math.PI:0);window.PK={k,id:'bonnet',type,x:CX,y:Y,z:CZ,r,s:1,c:Math.cos(r),n:Math.sin(r)};W.extra.push(window.PK)}return true};
 const go=(type,hz,dist,al,fast,ang,jump,cam)=>{const s=P.specs[type],h=q+ang,x0=CX-s.wid/2-dist,z0=CZ+al-(Math.cos(h)/Math.sin(h))*(dist-.3)/* so that he comes to the car at al */;P.setMode('walk');X.s=null;M.busy=false;X.cool=0;X.push=0;P.place(x0,z0,h);P.pos.y=W.height(x0,z0)??Y;P.lastG=P.pos.y;P.stun=P.tumble=0;P.vx=P.vz=P.vy=0;P.air=false;P.airT=0;P.wasJump=false;P.old.copy(P.pos);P.near.x=1e9;P.near.at(P.pos.x,P.pos.z,9);let seen='';const n=Math.round((jump?dist/1.1+2:1.9)*hz);for(let i=0;i<n;i++){C.x=0;C.y=jump?.5:1;C.cam=h;C.run=fast;C.jump=!!jump&&CX-s.wid/2-P.pos.x<.8;Object.assign(G.ctl,C);P.step(1/hz,C);M.tick(1/hz);if(V.x<500){V.v=0}if(X.s)seen=seen||X.s;}
  return seen==='bonnet'&&P.pos.x>CX+s.wid/2&&!M.busy?1:seen?'other '+seen:0};
 for(const how of['road','parked'])for(const type of types){if(!set(type,how)){out.push([type,how,'no such parked car']);continue}const s=P.specs[type];for(const hz of[30,60,120]){const row={ways:0,ok:0,miss:[]};for(const fast of[true,false,'jump'])for(const dist of[1.2,2,3,5])for(const f of[.24,.28,.34,.4,.46])for(const ang of[0,.35,-.35]){row.ways++;const g=go(type,hz,dist,s.len*f,fast===true,ang,fast==='jump');if(g===1)row.ok++;else row.miss.push([fast==='jump'?'walk and jump':fast?'sprint':'run',dist,f,ang,g].join('/'))}out.push([type,how,hz,row.ok,row.ways,row.miss.slice(0,all?60:4)])}}
 // the fault of the old test: the car's box kept the turn it had on the road while the car itself was set straight
 if(all)for(const type of types){set(type,'road');const L=[];for(let d=0;d<180;d+=10){V.c=Math.cos(d/57.3);V.n=-Math.sin(d/57.3);if(go(type,60,3,P.specs[type].len*.34,true,0)!==1)L.push(d)}out.push([type,'box left at another turn, 3 m, sprint: missed at',L.join(' ')||'none','degrees'])}
 return out},all);
for(const l of r){if(l.length<5){console.log(l.join(' '));continue}const[t,h,hz,ok,n,m]=l;if(ok<n)bad++;console.log(`${(t+' '+h).padEnd(34)} ${String(hz).padStart(3)} a second: ${ok} of ${n}  ${m.join('  ')}`)}
console.log(errors.length?errors:'no page errors');console.log(bad?bad+' rows FAILED':'ALL PASSED')}finally{await b.close()}
process.exitCode=bad?1:0;
