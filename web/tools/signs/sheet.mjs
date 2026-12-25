// Draws the road signs of Nepal from plain shapes: 6 x 3 round, three-cornered and square signs above, names of places below.
// usage: node tools/signs/sheet.mjs   -> public/data/k/road.webp
import {chromium} from 'playwright-core';import sharp from 'sharp';import fs from 'fs';
const R='#c8141e',B='#1353a8',K='#141414',Y='#f7c516',W='#fbfaf4',P=JSON.parse(fs.readFileSync('public/data/places.json','utf8'));
const ne=n=>String(n).replace(/\d/g,d=>'०१२३४५६७८९'[d]);
const ring=(s,bar='')=>`<circle r="78" fill="${W}"/><circle r="68" fill="none" stroke="${R}" stroke-width="16"/>${s}${bar}`,tri=s=>`<path d="M0 -74L76 60H-76Z" fill="${R}" stroke="${R}" stroke-width="8" stroke-linejoin="round"/><path d="M0 -46L53 47H-53Z" fill="${W}" stroke="${W}" stroke-width="4" stroke-linejoin="round"/>${s}`,box=s=>`<rect x="-76" y="-76" width="152" height="152" rx="12" fill="${W}"/><rect x="-70" y="-70" width="140" height="140" rx="9" fill="${B}"/>${s}`;
const man=(x,y,k,c=K)=>`<g transform="translate(${x} ${y}) scale(${k})" fill="${c}" stroke="${c}" stroke-linecap="round" stroke-linejoin="round"><circle cy="-34" r="8"/><path d="M-1 -20L2 6L15 30M2 6L-12 30M-1 -18L-16 -2M-1 -18L15 -4" fill="none" stroke-width="8"/></g>`,num=n=>`<text y="26" font-size="74" font-weight="800" text-anchor="middle" font-family="Arial" fill="${K}">${n}</text>`;
const arrow=r=>`<g transform="rotate(${r})"><path d="M0 52V-12" stroke="${W}" stroke-width="22"/><path d="M0 -58L40 -6H-40Z" fill="${W}"/></g>`;
const S=[ring(num(20)),ring(num(40)),ring(num(60)),
  `<circle r="78" fill="${W}"/><circle r="70" fill="${B}"/><circle r="62" fill="none" stroke="${R}" stroke-width="16"/><path d="M-44 -44L44 44" stroke="${R}" stroke-width="16"/>`,
  `<circle r="78" fill="${W}"/><circle r="72" fill="${R}"/><rect x="-50" y="-13" width="100" height="26" fill="${W}"/>`,
  tri(man(0,18,.92)),tri(man(-15,20,.74)+man(18,26,.6)),
  tri(`<path d="M-14 42V14Q-14 0 0 0H22" fill="none" stroke="${K}" stroke-width="13"/><path d="M18 -17L42 0L18 17Z" fill="${K}"/>`),tri(`<path d="M14 42V14Q14 0 0 0H-22" fill="none" stroke="${K}" stroke-width="13"/><path d="M-18 -17L-42 0L-18 17Z" fill="${K}"/>`),
  box(`<path d="M-34 -44V44M34 -44V44M-34 0H34" stroke="${W}" stroke-width="22"/>`),box(arrow(0)),
  tri(`<path d="M-16 42V20L-24 6V-4M16 42V20L24 6V-4" fill="none" stroke="${K}" stroke-width="9"/>`),
  tri(`<g fill="none" stroke="${K}" stroke-width="8"><path d="M-20 8A24 24 0 0 1 14 -4M24 14A24 24 0 0 1 8 38M-8 40A24 24 0 0 1 -23 20"/></g>`),
  `<rect x="-60" y="-78" width="120" height="156" fill="${Y}"/><path d="M-46 -72L26 0L-46 72H-4L60 8V-8L-4 -72Z" fill="${K}"/>`,
  // plain blue squares with an arrow, for the direction boards
  ...[0,-90,90].map(r=>`<rect x="-80" y="-80" width="160" height="160" fill="${B}"/>${arrow(r).replaceAll('52V','46V')}`),`<rect x="-80" y="-80" width="160" height="160" fill="${W}"/>`];
export const NAMES=['bus_park','hospital','traffic_chowk','mahendra_chowk','golpark','tinau_bridge','jitgadhi','fulbari','city_office','hatbazar','amarpath','campus'];
const at=(x,y,w,h,s)=>`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden">${s}</div>`;
const en={hospital:'Provincial Hospital',campus:'Multiple Campus',jitgadhi:'Jitgadhi Fort'},nn={hospital:'प्रादेशिक अस्पताल',campus:'बहुमुखी क्याम्पस'};
const b=await chromium.launch({channel:'chrome',headless:true});try{const p=await b.newPage({viewport:{width:1024,height:1024}});
await p.setContent('<body style="margin:0;background:transparent">'+S.map((s,i)=>at((i%6)*170+4,(i/6|0)*160,162,160,`<svg viewBox="-81 -80 162 160" width="162" height="160">${s}</svg>`)).join('')+NAMES.map((id,i)=>{const q=P.find(v=>v.id===id);return at((i%2)*512,480+(i>>1)*90,512,90,`<div style="background:${B};color:${W};width:512px;height:90px;box-sizing:border-box;padding:5px 0 0 14px;line-height:1;white-space:nowrap"><div style="font:700 42px/47px Nirmala UI">${nn[id]||q.ne}</div><div style="font:700 28px/30px Arial">${en[id]||q.name}</div></div>`)}).join(''));
await p.waitForTimeout(300);const png=await p.screenshot({omitBackground:true});fs.writeFileSync('build/road.png',png);await sharp(png).webp({quality:84,alphaQuality:80}).toFile('public/data/k/road.webp');console.log('road.webp',(fs.statSync('public/data/k/road.webp').size>>10)+' KB')}finally{await b.close()}
