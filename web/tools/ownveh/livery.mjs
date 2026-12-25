// Paints the bus: bands, eyes, landscape and lettering, all drawn here by hand-written strokes; letters in Yatra One (OFL). -> build/own/bus.png
// usage: node tools/ownveh/livery.mjs <YatraOne-Regular.ttf>
import {chromium} from 'playwright-core';import fs from 'fs';
fs.mkdirSync('build/own',{recursive:true});const font=fs.readFileSync(process.argv[2]).toString('base64'),b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage({viewport:{width:400,height:300}});p.on('pageerror',e=>console.log('ERR',e.message));await p.setContent(`<style>@font-face{font-family:Y;src:url(data:font/ttf;base64,${font})}</style><p style="font-family:Y">गल्ली</p>`);
const d=await p.evaluate(async()=>{await document.fonts.load('40px Y','गल्ली A');const c=document.createElement('canvas');c.width=c.height=2048;const g=c.getContext('2d');let sd=7;const R=(a=0,b=1)=>{sd=sd*16807%2147483647;return a+(b-a)*sd/2147483647};
 const K={red:'#c4161c',ma:'#f59a12',ye:'#ffd23c',cr:'#fbeed2',gr:'#0f8a4b',bl:'#1257a8',nv:'#10275c',pk:'#e2347e',wh:'#ffffff',bk:'#15120f',te:'#12a3a0'};
 g.fillStyle='#fff';g.fillRect(0,0,2048,2048);
 const cell=(x,y,w,h,f)=>{g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.translate(x,y);f(w,h);g.restore()};
 const txt=(t,x,y,s,col,o={})=>{g.save();g.translate(x,y);if(o.skew)g.transform(1,0,o.skew,1,0,0);g.font=`${s}px Y`;g.textAlign=o.a||'center';g.textBaseline='middle';const m=g.measureText(t).width;if(o.w&&m>o.w)g.scale(o.w/m,1);g.lineJoin='round';if(o.sh){g.fillStyle=o.sh;g.fillText(t,s*.07,s*.07);g.strokeStyle=o.sh;g.lineWidth=s*.1;g.strokeText(t,s*.07,s*.07)}if(o.st){g.strokeStyle=o.st;g.lineWidth=s*(o.lw||.13);g.strokeText(t,0,0)}g.fillStyle=col;g.fillText(t,0,0);g.restore()};
 const petal=(x,y,l,w,a,c1,c2)=>{g.save();g.translate(x,y);g.rotate(a);const q=g.createLinearGradient(0,0,l,0);q.addColorStop(0,c1);q.addColorStop(1,c2);g.fillStyle=q;g.beginPath();g.moveTo(0,0);g.bezierCurveTo(l*.3,-w,l*.75,-w*.8,l,0);g.bezierCurveTo(l*.75,w*.8,l*.3,w,0,0);g.fill();g.restore()};
 const flower=(x,y,r,n=8,c=[K.pk,K.wh],m=K.ye)=>{for(let i=0;i<n;i++)petal(x,y,r,r*.34,i/n*6.283,c[0],c[1]);for(let i=0;i<n;i++)petal(x,y,r*.62,r*.2,(i+.5)/n*6.283,K.red,c[0]);g.fillStyle=m;g.beginPath();g.arc(x,y,r*.2,0,7);g.fill()};
 const lotus=(x,y,r)=>{for(const[k,s,c]of[[1,1,K.pk],[.8,.9,'#f26ba4'],[.58,.8,'#ffc4da']])for(const a of[-1.25,-.85,-.42,0,.42,.85,1.25])petal(x,y,r*k*(1-.16*Math.abs(a)),r*.2*s,-Math.PI/2+a*k**.4,K.red,c);petal(x,y,r*.7,r*.12,-.1,K.gr,'#3cc47c');petal(x,y,r*.7,r*.12,Math.PI+.1,K.gr,'#3cc47c')};
 const scallop=(x0,x1,y,r,col,up)=>{g.fillStyle=col;for(let x=x0;x<=x1;x+=r*2){g.beginPath();g.arc(x+r,y,r,up?Math.PI:0,up?0:Math.PI);g.fill()}};
 const dia=(x,y,w,h,c)=>{g.fillStyle=c;g.beginPath();g.moveTo(x,y-h);g.lineTo(x+w,y);g.lineTo(x,y+h);g.lineTo(x-w,y);g.fill()};
 const hills=(w,y,h,c,k,snow)=>{const P=[];for(let i=0;i<=k;i++)P.push([i/k*w,y-h*(i%2?R(.75,1):R(.25,.5))]);g.fillStyle=c;g.beginPath();g.moveTo(0,y+400);for(const q of P)g.lineTo(...q);g.lineTo(w,y+400);g.fill();if(snow)for(let i=1;i<k;i+=2){const[a,b]=P[i],l=P[i-1],r=P[i+1],t=.34;g.fillStyle='#fff';g.beginPath();g.moveTo(a,b);g.lineTo(a+(r[0]-a)*t,b+(r[1]-b)*t);g.lineTo(a+(r[0]-a)*t*.55,b+(r[1]-b)*t*.62);g.lineTo(a+4,b+(r[1]-b)*t*1.15);g.lineTo(a+(l[0]-a)*t*.5,b+(l[1]-b)*t*.6);g.lineTo(a+(l[0]-a)*t,b+(l[1]-b)*t);g.fill()}};
 // the long band under the windows, in two halves
 const band=(y,f)=>cell(0,y,2048,200,(w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#fff4d6');q.addColorStop(1,'#ffe0a0');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle=K.red;g.fillRect(0,0,w,14);g.fillRect(0,h-14,w,14);g.fillStyle=K.gr;g.fillRect(0,14,w,6);g.fillRect(0,h-20,w,6);scallop(0,w,20,16,K.ma,false);scallop(0,w,h-20,16,K.ma,true);for(let x=16;x<w;x+=32)for(const Y of[27,h-27]){g.fillStyle=K.red;g.beginPath();g.arc(x,Y,3.4,0,7);g.fill()}f(w,h)});
 const swash=(x,y,l,s,c)=>{for(let i=0;i<4;i++){g.strokeStyle=c[i%c.length];g.lineWidth=11-i*2;g.lineCap='round';g.beginPath();g.moveTo(x,y+i*13-20);g.bezierCurveTo(x+s*l*.35,y-46+i*20,x+s*l*.6,y+44-i*6,x+s*l,y-10+i*4);g.stroke()}};
 band(140,(w,h)=>{txt('गल्ली एक्सप्रेस',w*.60,h/2+8,124,K.red,{st:K.wh,lw:.12,sh:K.nv});lotus(w*.285,h*.80,92);lotus(w*.925,h*.80,92);swash(w*.25,h/2,330,-1,[K.bl,K.te,K.gr,K.pk]);dia(70,h/2,44,52,K.bl);dia(70,h/2,28,34,K.ye);dia(70,h/2,12,15,K.red)});
 band(348,(w,h)=>{txt('शुभ यात्रा',w*.40,h/2+8,122,K.bl,{st:K.wh,lw:.12,sh:K.red});flower(w*.155,h/2,58);flower(w*.645,h/2,58);swash(w*.69,h/2,520,1,[K.red,K.ma,K.pk,K.bl]);dia(w-70,h/2,44,52,K.bl);dia(w-70,h/2,28,34,K.ye);dia(w-70,h/2,12,15,K.red);swash(w*.12,h/2,170,-1,[K.bl,K.te,K.gr,K.pk])});
 // over the windows
 cell(0,556,2048,120,(w,h)=>{g.fillStyle=K.nv;g.fillRect(0,0,w,h);g.fillStyle=K.ye;g.fillRect(0,0,w,8);g.fillRect(0,h-8,w,8);const T=['बुटवल','पाल्पा','पोखरा','नारायणगढ','काठमाडौँ'];T.forEach((t,i)=>{const x=w*(i+.5)/5;txt(t,x,h/2+4,66,i%2?K.ye:K.wh);flower(w*i/5,h/2,38,8,[K.pk,K.wh]);});flower(w,h/2,38,8,[K.pk,K.wh])});
 // front, 2.3 x .70 m
 cell(0,690,1024,312,(w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#ffe9b0');q.addColorStop(1,'#ffc65a');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle=K.red;g.fillRect(0,0,w,14);g.fillRect(0,h-12,w,12);scallop(0,w,14,13,K.gr,false);
   for(const s of[-1,1]){g.save();g.translate(w/2+s*300,92);g.scale(s,1);
     g.fillStyle=K.bk;g.beginPath();g.moveTo(-118,14);g.bezierCurveTo(-60,-62,60,-66,128,-26);g.bezierCurveTo(160,-8,176,-20,190,-34);g.bezierCurveTo(176,10,130,28,96,36);g.bezierCurveTo(30,62,-60,50,-118,14);g.fill();   // the outline drawn out to a point
     g.fillStyle='#fff';g.beginPath();g.moveTo(-100,13);g.bezierCurveTo(-52,-46,52,-50,112,-16);g.bezierCurveTo(60,36,-50,40,-100,13);g.fill();
     const e=g.createRadialGradient(4,-4,4,4,-2,40);e.addColorStop(0,'#1a0d05');e.addColorStop(.42,'#1a0d05');e.addColorStop(.46,'#2a6fd0');e.addColorStop(.86,'#0b2f73');e.addColorStop(1,'#050c1c');g.save();g.beginPath();g.moveTo(-100,13);g.bezierCurveTo(-52,-46,52,-50,112,-16);g.bezierCurveTo(60,36,-50,40,-100,13);g.clip();g.fillStyle=e;g.beginPath();g.arc(4,-4,38,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(-7,-17,8,0,7);g.fill();g.restore();
     g.strokeStyle=K.bk;g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(-112,-22);g.bezierCurveTo(-50,-84,60,-84,150,-52);g.stroke();g.strokeStyle=K.red;g.lineWidth=5;g.beginPath();g.moveTo(-96,30);g.bezierCurveTo(-40,60,40,62,110,38);g.stroke();g.restore()}
   txt('जय मातृभूमि',w/2,60,46,K.red,{st:K.wh,lw:.14});g.strokeStyle=K.red;g.lineWidth=5;for(const s of[-1,1])petal(w/2+s*18,h*.42+14,70,14,s>0?0:Math.PI,K.ma,K.red);
   lotus(70,h-14,64);lotus(w-70,h-14,64)});
 // back, 2.3 x .72 m: the hills, the river and the sun
 cell(1024,690,1024,322,(w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#2f7fd0');q.addColorStop(.45,'#ffd98a');q.addColorStop(1,'#ffb347');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle='#ff6a1f';g.beginPath();g.arc(w*.5,h*.42,46,0,7);g.fill();for(let i=0;i<18;i++)petal(w*.5,h*.42,92,5,i/18*6.283,'#ffb02e00','#ffcf4a');hills(w,h*.62,130,'#5e78b8',14,1);hills(w,h*.72,60,'#2c7a4a',18);hills(w,h*.84,40,'#1c9a55',22);
   g.fillStyle='#3fb6e8';g.beginPath();g.moveTo(w*.47,h*.62);g.bezierCurveTo(w*.6,h*.7,w*.38,h*.78,w*.42,h);g.lineTo(w*.64,h);g.bezierCurveTo(w*.52,h*.8,w*.62,h*.72,w*.5,h*.62);g.fill();
   txt('फेरि भेटौँला',w*.27,64,72,K.wh,{st:K.red,lw:.2,w:430});txt('HORN PLEASE',w*.76,62,54,K.ye,{st:K.nv,lw:.2,w:400});g.strokeStyle=K.red;g.lineWidth=14;g.strokeRect(7,7,w-14,h-14);flower(64,h-60,44);flower(w-64,h-60,44)});
 // the board over the windscreen, 2.1 x .27 m
 cell(0,1024,1024,136,(w,h)=>{g.fillStyle=K.red;g.fillRect(0,0,w,h);g.strokeStyle=K.ye;g.lineWidth=7;g.strokeRect(9,9,w-18,h-18);txt('बुटवल – काठमाडौँ',w/2,h/2+5,84,K.wh,{sh:'#5a0508',w:w-190});flower(62,h/2,42);flower(w-62,h/2,42)});
 // mud flap, small sign, and a flower for the skirt
 cell(1040,1024,300,240,(w,h)=>{g.fillStyle='#17120f';g.fillRect(0,0,w,h);g.strokeStyle=K.red;g.lineWidth=9;g.strokeRect(10,10,w-20,h-20);lotus(w/2,h*.62,84);txt('गल्ली',w/2,h*.82,50,K.ye)});
 cell(1360,1024,256,256,(w,h)=>{g.fillStyle='#ffe7b4';g.fillRect(0,0,w,h);g.strokeStyle=K.red;g.lineWidth=12;g.strokeRect(6,6,w-12,h-12);flower(w/2,h/2,96,10)});
 cell(1630,1024,400,240,(w,h)=>{g.fillStyle=K.ye;g.fillRect(0,0,w,h);g.strokeStyle=K.red;g.lineWidth=12;g.strokeRect(8,8,w-16,h-16);txt('ढिलो होस्,',w/2,h*.32,66,K.red);txt('सुरक्षित होस्',w/2,h*.68,62,K.nv,{w:w-50})});
 // checked cloth and tarpaulin for the roof load
 cell(0,1290,512,512,(w,h)=>{g.fillStyle='#e9e2d2';g.fillRect(0,0,w,h);for(let i=0;i<16;i++){g.fillStyle=i%2?'#b3202a90':'#2c4fa080';g.fillRect(i*32,0,18,h);g.fillRect(0,i*32,w,18)}});
 cell(520,1290,512,512,(w,h)=>{g.fillStyle='#1d5fa8';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.fillStyle=R()<.5?'#ffffff12':'#00000018';g.fillRect(R(0,w),R(0,h),R(10,90),R(1,3))}for(let i=0;i<8;i++){g.strokeStyle='#0a274d50';g.lineWidth=R(2,7);g.beginPath();g.moveTo(R(0,w),0);g.bezierCurveTo(R(0,w),h*.3,R(0,w),h*.6,R(0,w),h);g.stroke()}});
 // years on the road: dust and small scratches, not on the white corner
 g.globalCompositeOperation='multiply';for(let i=0;i<1500;i++){const x=R(0,2048),y=R(140,2048);g.fillStyle=`rgba(120,92,58,${R(.02,.09)})`;g.beginPath();g.ellipse(x,y,R(2,26),R(1,6),0,0,7);g.fill()}
 return c.toDataURL('image/png')});
fs.writeFileSync('build/own/bus.png',Buffer.from(d.split(',')[1],'base64'))}finally{await b.close()}
