// steady engine sound for tools/fit_engine.py: node tools/engine_dump.mjs <engine> <rpm> <load> <seconds> <out.f32>
import {Engine} from '../src/engine_core.js';import fs from 'fs';
for(const j of process.argv.slice(2)){const[k,rpm,load,sec,out]=j.split(',');const sr=44100,e=new Engine(sr,k,3),N=Math.round(sec*sr/128)*128,y=new Float32Array(N);e.to=e.rpm=+rpm;e.toLoad=e.load=+load;e.toGain=e.gain=1;e.wheel=8;for(let i=0;i<172;i++)e.render(new Float32Array(128),128);for(let i=0;i<N;i+=128)e.render(y.subarray(i,i+128),128);fs.writeFileSync(out,Buffer.from(y.buffer))}
