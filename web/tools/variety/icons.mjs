// Small pictures of our vehicles for the list in the menu -> public/data/ui/cars2.webp (4 in a row). Order = CARS2 in src/ui.js, ids chosen for a good mix of paints.
import fs from 'fs';import {execFileSync} from 'child_process';import {SPECS} from '../../src/specs.js';
const L=/CARS2=\[(.*?)\]/.exec(fs.readFileSync('src/ui.js','utf8'))[1].split(',').map(s=>s.replace(/'/g,'')),ID={Compact:9,Hatch:4,Hatch80:3,Sedan:7,Wagon:5,PickupD:8,Suv:6,Jeep:2,Coach:4};
const q=L.map(t=>{const s=SPECS[t],r=Math.max(s.len*.62+s.wid*.35,s.hgt*1.25)*2.55+1.2,a=.62;return{t,id:ID[t]??3,lod:'near',v:[[Math.sin(a)*r,s.hgt*.5+r*.24,Math.cos(a)*r],[0,s.hgt*.47,0],22]}});
execFileSync('node',['tools/variety/look.mjs','public/data/ui/cars2.webp','4','480x300',JSON.stringify(q),'{"icon":1,"exp":1.15}'],{stdio:'inherit'});console.log(L.length,fs.statSync('public/data/ui/cars2.webp').size,'bytes');
