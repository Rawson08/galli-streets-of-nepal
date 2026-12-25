// Boards of the made-up shops, billboards and painted adverts (docs/boards.json) -> what src/boards.js puts together in the game:
//   public/data/words.webp   every name, trade and line as distance fields (sharp from close by), one grey picture 2048 x 4096
//   public/data/signs.webp   small pictures for boards and billboards, 8 x 9 of 256
//   public/data/boards.bin   256 x 9 x 4 numbers (Uint16, zipped): where each word lies, which words and picture a board has, colours
//   src/boards_data.js       the few numbers the rules need
// usage: node tools/bake_boards.mjs [python with pillow]     (Chrome shapes the Devanagari)
import {chromium} from 'playwright-core';import fs from 'fs';import {execFileSync} from 'child_process';import {gzipSync} from 'zlib';
const J=JSON.parse(fs.readFileSync('docs/boards.json','utf8')),py=process.argv[2]||'python';fs.mkdirSync('build',{recursive:true});
const kinds=[...J.shops.map(k=>({...k,type:0})),...J.upper_floors.map(k=>({...k,type:0,up:1})),...J.products.map(k=>({...k,type:1})),...J.notices.map(k=>({...k,type:2}))];
const PIC=[...new Set(kinds.map(k=>k.picture))].sort();if(kinds.length>256||J.names.length!==256||PIC.length>72)throw Error('too many');
// the words: [text, class] in the order of the table. class 0 = large Devanagari, 1 = Latin and small lines, 2 = numbers of equal width
const words=[];const W=(row,i,t,c)=>words.push([row*256+i,t,c]);
J.names.forEach((n,i)=>{W(0,i,n.ne,0);W(1,i,n.en.toUpperCase(),1)});kinds.forEach((k,i)=>{W(2,i,k.ne,0);W(3,i,k.en.toUpperCase(),1);W(4,i,k.line,1)});
W(5,0,'0123456789-',2);W(5,1,J.small.phone,1);W(5,2,J.small.town,1);J.brands.forEach((n,i)=>{W(5,32+i,n.ne,0);W(5,96+i,n.en.toUpperCase(),1)});
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:2048,height:4096}});p.on('pageerror',e=>console.log(e));
const r=await p.evaluate(async words=>{
  const SW=2048,SH=4096,out=new Uint8ClampedArray(SW*SH*4),K=3,SP=5,H=[56,38,38],FS=[34,24,29],F='"Nirmala UI","Segoe UI",sans-serif';for(let i=3;i<out.length;i+=4)out[i]=255;
  const c=document.createElement('canvas'),g=c.getContext('2d',{willReadFrequently:true}),font=k=>`700 ${FS[k]*K}px ${F}`;
  const items=words.map(([id,t,k])=>{g.font=font(k);const w=k===2?t.length*20:g.measureText(t).width/K;return{id,t,k,w:Math.ceil(w)+SP*2+2,h:H[k]}});
  // rows of equal height, longest words first, each into the first row with room
  const rows=[];let y=0;const at={};for(const k of[0,1,2])for(const i of items.filter(i=>i.k===k).sort((a,b)=>b.w-a.w)){let q=rows.find(q=>q.h===i.h&&q.x+i.w<=SW);if(!q){q={x:0,y,h:i.h};y+=i.h;rows.push(q)}i.x=q.x;i.y=q.y;q.x+=i.w;at[i.id]=[i.x,i.y,i.w,i.h]}
  if(y>SH)throw Error('words need '+y+' lines');let clipped=[];
  // distance to the edge of the letters, exact, column by column and then line by line
  const edt=(f,w,h)=>{const n=Math.max(w,h),d=new Float64Array(n),v=new Int32Array(n),z=new Float64Array(n+1),s=new Float64Array(n);const one=(o,st,m)=>{for(let i=0;i<m;i++)s[i]=f[o+i*st];let k=0;v[0]=0;z[0]=-1e20;z[1]=1e20;for(let q=1;q<m;q++){let t;do{const r=v[k];t=(s[q]-s[r]+q*q-r*r)/(q-r)/2}while(t<=z[k]&&--k>-1);k++;v[k]=q;z[k]=t;z[k+1]=1e20}k=0;for(let q=0;q<m;q++){while(z[k+1]<q)k++;const r=v[k];f[o+q*st]=(q-r)*(q-r)+s[r]}};for(let x=0;x<w;x++)one(x,w,h);for(let y=0;y<h;y++)one(y*w,1,w)};
  for(const i of items){const w=i.w*K,h=i.h*K;c.width=w;c.height=h;g.font=font(i.k);g.fillStyle='#000';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.textBaseline='alphabetic';{const up=g.measureText(i.t).actualBoundingBoxAscent;if(i.k===1&&up>27*K)g.font=font(1).replace(/\d+px/,(24*27*K*K/up|0)+'px')}const base=i.k===0?39*K:i.k===1?27*K:29*K;
    if(i.k===2){g.textAlign='center';[...i.t].forEach((ch,j)=>g.fillText(ch,(SP+1+j*20+10)*K,base))}else{g.textAlign='left';g.fillText(i.t,(SP+1)*K,base)}
    const m=g.measureText(i.t);if(i.k<2&&(m.actualBoundingBoxAscent>base||m.actualBoundingBoxDescent>h-base))clipped.push(i.t+' '+(m.actualBoundingBoxAscent/K|0)+'/'+(m.actualBoundingBoxDescent/K|0));
    const d=g.getImageData(0,0,w,h).data,A=new Float64Array(w*h),B=new Float64Array(w*h);for(let j=0;j<w*h;j++){const on=d[j*4]/255;A[j]=on>=.5?0:1e12;B[j]=on>=.5?1e12:0}edt(A,w,h);edt(B,w,h);
    for(let y=0;y<i.h;y++)for(let x=0;x<i.w;x++){let s=0;for(const dy of[0,1,2])for(const dx of[0,1,2]){const j=(y*K+dy)*w+x*K+dx;s+=Math.sqrt(B[j])-Math.sqrt(A[j])}const v=.5+s/9/K/(2*SP),o=((i.y+y)*SW+i.x+x)*4;out[o]=out[o+1]=out[o+2]=v*255}}
  const e=document.createElement('canvas');e.width=SW;e.height=SH;e.getContext('2d').putImageData(new ImageData(out,SW,SH),0,0);return{at,y,clipped,png:e.toDataURL('image/png')}},words);
fs.writeFileSync('build/words.png',Buffer.from(r.png.split(',')[1],'base64'));console.log(words.length,'words,',r.y,'lines of 4096',r.clipped.length?'CUT: '+r.clipped.join(' | '):'none cut');
const pics=fs.readFileSync('tools/board_pics.js','utf8');
const s=await p.evaluate(([src,PIC])=>{const c=document.createElement('canvas');c.width=2048;c.height=2304;const g=c.getContext('2d');const P=new Function('g',src+';return P')(g),miss=[];PIC.forEach((n,i)=>{if(!P[n]){miss.push(n);return}g.save();g.beginPath();g.rect(i%8*256,(i>>3)*256,256,256);g.clip();g.translate(i%8*256+128,(i>>3)*256+128);g.scale(1.14,1.14);g.lineJoin=g.lineCap='round';P[n]();g.restore()});return{miss,png:c.toDataURL('image/png')}},[pics,PIC]);
fs.writeFileSync('build/pics.png',Buffer.from(s.png.split(',')[1],'base64'));if(s.miss.length)console.log('no picture:',s.miss.join(' '));await b.close();
const T=new Uint16Array(256*9*4);for(const[id,q]of Object.entries(r.at))T.set(q,id*4);
kinds.forEach((k,i)=>{T.set([PIC.indexOf(k.picture),k.type,k.colours,0],(6*256+i)*4)});
const C=J.colours.flatMap(g=>g.sets);C.forEach((q,i)=>q.forEach((h,j)=>T.set([1,3,5].map(k=>parseInt(('#'+h).slice(k,k+2),16)),(8*256+i*4+j)*4)));
fs.writeFileSync('public/data/boards.bin',gzipSync(Buffer.from(T.buffer),{level:9}));
const R=k=>k.type?0:k.up?0:k.bazaar,Q=k=>k.type?0:k.up?0:k.highway;
fs.writeFileSync('src/boards_data.js',`// Made by tools/bake_boards.mjs from docs/boards.json. K: [goods behind the board, colours, weight in the bazaar, weight on the highway] for each kind of board
export const COUNT=${JSON.stringify({names:J.names.length,shops:J.shops.length,upper:J.upper_floors.length,products:J.products.length,notices:J.notices.length,brands:J.brands.length})};
export const K=${JSON.stringify(kinds.map(k=>[k.goods??-1,k.colours,R(k),Q(k)]))};
export const COL=${JSON.stringify(C.map(q=>[parseInt(q[0],16),parseInt(q[2],16)]))};
`);
execFileSync(py,['-c',`from PIL import Image,ImageFilter
i=Image.open('build/words.png').convert('L');i.save('public/data/words.webp',quality=82,method=6)
p=Image.open('build/pics.png').convert('RGBA');a=p.split()[3];q=p
# the colour runs on under the cut-out edge, so that no dark rim shows from far away
for r in (24,8,3):
    b=p.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA');b.putalpha(255) if r==24 else None
    base=b if r==24 else Image.alpha_composite(base,b)
o=Image.alpha_composite(base,p).convert('RGB');o.putalpha(a);o.save('public/data/signs.webp',quality=80,method=6,exact=True)`]);
console.log('words',fs.statSync('public/data/words.webp').size,'pictures',fs.statSync('public/data/signs.webp').size,'kinds',kinds.length);
