// which Nepali letters of the game's own text does its lettering font lack? node tools/letters.mjs <font.woff2>...
import {chromium} from 'playwright-core';import fs from 'fs';
const T={};const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(d+'/'+e.name):[d+'/'+e.name]);
for(const f of[...walk('src').filter(f=>/\.js$/.test(f)),'public/index.html','public/data/places.json'])for(const c of fs.readFileSync(f,'utf8').match(/[\u0900-\u097f]/g)||[])((T[c]??={})[f.split('/').pop()]??=0,T[c][f.split('/').pop()]++);
const b=await chromium.launch({channel:'chrome',headless:true}),p=await b.newPage();
for(const f of process.argv.slice(2)){const miss=await p.evaluate(async([d,L])=>{const n='F'+Math.random().toString(36).slice(2),F=new FontFace(n,`url(data:font/woff2;base64,${d})`);await F.load();document.fonts.add(F);const c=document.createElement('canvas');c.width=c.height=120;const x=c.getContext('2d',{willReadFrequently:true});
  const pic=(ch,fb)=>{x.clearRect(0,0,120,120);x.font=`60px ${n},${fb}`;x.fillText(ch,40,80);return x.getImageData(0,0,120,120).data.join()};
  // a letter the font has looks the same whatever stands behind it; one it lacks changes with the font behind
  return L.filter(l=>pic(l,'"Nirmala UI"')!==pic(l,'"Mangal","Kokila","Adobe Blank",monospace')||pic(l,'"Nirmala UI"')===(()=>{x.clearRect(0,0,120,120);x.font='60px "Nirmala UI"';x.fillText(l,40,80);return x.getImageData(0,0,120,120).data.join()})())},[fs.readFileSync(f).toString('base64'),Object.keys(T)]);
 console.log(f,'letters used',Object.keys(T).length,'missing',miss.length);for(const l of miss)console.log('  ',l,l.codePointAt(0).toString(16),Object.entries(T[l]).sort((a,b)=>b[1]-a[1]).slice(0,4).map(e=>e.join(':')).join(' '))}
await b.close()
