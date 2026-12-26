// The four signs of the school row (white school sign, blue gate sign, workshop, tattoo) as one picture 784 x 80 for the free strip at the foot of the landmarks' sheet.  node tools/school_signs.mjs out.png
import {chromium} from 'playwright-core';
const b=await chromium.launch({channel:'chrome',headless:true}),p=await b.newPage({viewport:{width:784,height:80}});
const d=(x,y,w,h,bg,c,s,t,e='')=>`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${bg};color:${c};font:700 ${s}px 'Nirmala UI';display:flex;align-items:center;justify-content:center;white-space:nowrap;${e}">${t}</div>`;
const S=['श्री','उजिर','सिंह','माध्यमिक','विद्यालय'],arc=S.map((w,i)=>`<span style="display:inline-block;margin:0 4px;transform:translateY(${[9,2,-1,2,9][i]}px) rotate(${[-9,-4,0,4,9][i]}deg)">${w}</span>`).join('');
await p.setContent('<body style="margin:0;background:transparent">'+d(0,0,396,64,'#eeece4','#1f2f4f',24,arc)+d(400,0,384,26,'#1f5284','#f2f0e8',18,S.join(' '))+d(400,30,256,30,'#ece9e0','#a81f1f',20,'मोटरसाइकल वर्कशप')+d(660,30,124,30,'#121417','#eeece6',21,'TATTOO',"font-family:'Segoe UI'")+'</body>');
await p.screenshot({path:process.argv[2],omitBackground:true});await b.close();
