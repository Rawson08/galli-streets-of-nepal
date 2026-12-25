// Paints the boards of the real shops in plain letters, no logos (Chrome shapes the Devanagari).
// usage: python -X utf8 tools/bake_shop_signs.py; node tools/bake_shop_signs.mjs [python with pillow] -> public/data/h/shopsigns.webp, shopsigns_s.webp : 5 x 84 boards, drawn at 512x64 and pressed to 410x48.8
import {chromium} from 'playwright-core';import fs from 'fs';import {execFileSync} from 'child_process';
const B=JSON.parse(fs.readFileSync('build/boards.json','utf8')),py=process.argv[2]||'python',b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:2048,height:4096}});
await p.evaluate(B=>{document.body.style.margin=0;const c=document.createElement('canvas');c.width=2048;c.height=4096;document.body.append(c);const g=c.getContext('2d'),F='"Nirmala UI","Segoe UI",sans-serif';let sd=11;const R=(a=0,b=1)=>{sd=sd*16807%2147483647;return a+(b-a)*sd/2147483647};
g.fillStyle='#c4baa8';g.fillRect(0,0,2048,4096);
const line=(t,x,y,w,s,col,wt)=>{g.font=`${wt} ${s}px ${F}`;const m=g.measureText(t).width;g.save();g.translate(x,y);if(m>w)g.scale(Math.max(.62,w/m),1);if(m*.62>w)g.scale(w/m/.62,w/m/.62);g.textAlign='center';g.textBaseline='middle';g.fillStyle=col;g.fillText(t,0,0);g.restore()};
g.scale(.8,64/84);B.forEach(([ne,en,bg,fg,b2,f2],i)=>{const x=i%5*512,y=(i/5|0)*64;g.save();g.beginPath();g.rect(x,y,512,64);g.clip();const q=g.createLinearGradient(0,y,0,y+64);q.addColorStop(0,bg);q.addColorStop(1,`color-mix(in srgb,${bg} 84%,black)`);g.fillStyle=q;g.fillRect(x,y,512,64);
 const side=i%7%5,two=ne&&en;let l=x+14,w=484;if(b2){g.fillStyle=b2;if(side<2){g.fillRect(x,y,74,64);l+=66;w-=66}else if(side<4){g.fillRect(x+438,y,74,64);w-=66}else g.fillRect(x,y+54,512,10)}
 if(i%3===0){g.strokeStyle=f2||fg;g.lineWidth=2.5;g.globalAlpha=.8;g.strokeRect(x+4,y+4,504,56);g.globalAlpha=1}
 const m=l+w/2;if(two){line(ne,m,y+28,w,33,fg,800);line(en.toUpperCase(),m,y+52,w*.86,14,f2||fg,700)}else line(ne||(i%2?en.toUpperCase():en),m,y+(ne?35:33),w,ne?40:38,fg,800);
 for(let k=0;k<9;k++){const X=x+R(0,512),h=R(8,64),z=g.createLinearGradient(0,y,0,y+h);z.addColorStop(0,`rgba(50,40,28,${R(.05,.22)})`);z.addColorStop(1,'rgba(50,40,28,0)');g.fillStyle=z;g.fillRect(X,y,R(2,14),h)}for(let k=0;k<14;k++){g.fillStyle=`rgba(${R()<.5?'255,255,255':'40,32,22'},${R(.02,.1)})`;g.beginPath();g.arc(x+R(0,512),y+R(0,64),R(1,9),0,7);g.fill()}
 g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=2;g.strokeRect(x+1,y+1,510,62);g.restore()})},B);
await p.screenshot({path:'build/boards.png'});await b.close();
execFileSync(py,['-c',`from PIL import Image
i=Image.open('build/boards.png').convert('RGB');i.save('public/data/h/shopsigns.webp',quality=74,method=6);i.resize((1024,2048),Image.LANCZOS).save('public/data/h/shopsigns_s.webp',quality=76,method=6);i.crop((0,0,2048,1100)).save('build/boards_top.png')`]);console.log(fs.statSync('public/data/h/shopsigns.webp').size,fs.statSync('public/data/h/shopsigns_s.webp').size);
