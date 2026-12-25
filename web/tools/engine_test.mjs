// Drives every vehicle without a browser and writes what the engine room makes of it: build/listen/engine_<vehicle>.wav (with the numbers in .json for engine_check.py)
// node tools/engine_test.mjs [vehicle ...]
import fs from 'fs';import {SPECS} from '../src/specs.js';import {Drivetrain,BOX} from '../src/drivetrain.js';import {Rack,ENGINES} from '../src/engine_core.js';
const sr=44100,out='build/listen/';fs.mkdirSync(out,{recursive:true});
const wav=(f,x)=>{const b=Buffer.alloc(44+x.length*2);b.write('RIFF',0);b.writeUInt32LE(36+x.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(sr,24);b.writeUInt32LE(sr*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(x.length*2,40);for(let i=0;i<x.length;i++)b.writeInt16LE(Math.max(-32767,Math.min(32767,Math.round(x[i]*32767))),44+i*2);fs.writeFileSync(f,b)};
// what the driver does: [name, seconds, gas, brake, handbrake, slope]
const PLAN=t=>[['idle',6,0,0],['pull',BOX[t][1]?.length>4&&SPECS[t].len>6?26:18,1,0],['letgo',4,0,0],['brake',4,0,.7],['stand',2,0,0],['half',9,.5,0],['hill',7,1,0,0,.2],['stop',5,0,1],['limiter',3.5,1,0,1],['end',2,0,0]];
const only=process.argv.slice(2);
for(const type in BOX){if(type==='Heli')continue;if(only.length&&!only.includes(type))continue;const s=SPECS[type],p={type,spec:s,v:0,pitch:0,mode:type,pos:{x:0,y:0,z:0}},G={player:p,ctl:{gas:0,brake:0,hand:false},time:0,camera:{mode:'chase'}},D=new Drivetrain(G),K=new Rack(sr,1),parts=[],log=[],marks=[];let T=0,key=null,g0=0,sT=0;const own=new Float32Array(735),L=new Float32Array(735),R=new Float32Array(735);
  for(const[n,sec,gas,brake,hand,slope]of PLAN(type)){marks.push([n,T]);for(let i=0;i<sec*60;i++){const dt=1/60;G.time+=dt;G.ctl.gas=gas;G.ctl.brake=brake;G.ctl.hand=!!hand;p.pitch=-(slope||0);
      sT=D.gear>g0?s.len>6?.34:.17:sT-dt;g0=D.gear;const push=Math.min(1,gas*1.25)*(sT>0?.25:1);if(hand)p.v=0;else{p.v+=(push*s.acc*(1-(p.v/s.top)**2)-(slope||0)*5*(p.v>1?1:0)-(gas?0:.25+p.v*.05)-brake*7)*dt;p.v=Math.max(0,Math.min(s.top,p.v))}
      D.step(dt);if(D.key!==key){key=D.key;K.take({engine:key,seed:4242,rpm:D.rpm,heat:D.heat})}
      const bang=[];for(let q=0;q<D.events.length;q+=2)bang.push([D.events[q],D.events[q+1]*.6]);D.events.length=0;K.take({me:[D.rpm,D.load,D.on?(ENGINES[D.key].elec?.45:.56-.12*D.load):0,p.v,D.lug,D.cut?1:0,D.heat,D.jake],bang:bang.length?bang:undefined});
      K.render(own,L,R,735);const o=new Float32Array(735);for(let q=0;q<735;q++)o[q]=own[q]*1.1+(L[q]+R[q])*.4;parts.push(o);log.push([T,D.rpm,D.gear,D.load,p.v,D.lug]);T+=dt}}
  const y=new Float32Array(parts.length*735);parts.forEach((o,i)=>y.set(o,i*735));wav(out+'engine_'+type+'.wav',y);const E=ENGINES[key];fs.writeFileSync(`build/fit/${type}.json`,JSON.stringify({type,key,rev:E.rev||0,cyl:E.fire?.length||0,idle:E.idle,red:E.red,marks,log}));
  const gears=[];let was=-1;for(const l of log)if(l[2]!==was){gears.push(`${l[0].toFixed(1)}s:${l[2]+1}`);was=l[2]}let pk=0;for(const v of y)pk=Math.max(pk,Math.abs(v));console.log(type.padEnd(13),key.padEnd(8),'peak',pk.toFixed(2),'gears',gears.join(' '))}
