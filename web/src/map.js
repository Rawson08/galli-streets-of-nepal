// The round mini-map and the full-screen map. Both are drawn from roads, building outlines (map.bin, 38 KB, loaded after the game starts) and the river mask.
import {bits} from './slim.js';
import {unzip} from './unzip.js';
import {drawIcon,icon} from './icons.js';
import {HALL} from './hall.js';
const WORK={x:HALL.x,z:HALL.z,color:'#8e1018',icon:'wrench',name:'Rangichangi Vehicle Art',ne:'रङ्गीचङ्गी सवारी सजावट'};   /* the painters' hall */
const $=s=>document.querySelector(s),clamp=(v,a,b)=>v<a?a:v>b?b:v,TAU=Math.PI*2;
const C={land:'#d3e3bd',block:'#e8a27c',edge:'#b8704f',water:'#4aa3d8',ink:'#1a1536',road:'#fff',case:'#8b8f86',main:'#ffc02e',mainCase:'#a86400',second:'#ffe08a',route:'#1747c9',red:'#d11f2d'};
const BIG={trunk:1,primary:1,trunk_link:1},MID={secondary:1,tertiary:1};
export class GameMap{
  constructor(G,ui){this.G=G;this.ui=ui;this.B=G.world.bounds;this.pin=null;this.route=null;this.open=false;this.v={x:0,z:0,s:1};this.mt=0;this.lx=1e9;
    const r=G.world.roads,P=this.paths=[];
    // roads of the same look share one path, wide first
    const by=new Map;for(const q of r){const k=(BIG[q.c]?2:MID[q.c]?1:0)+'|'+Math.round(Math.max(3.2,q.w));if(!by.has(k))by.set(k,new Path2D);const p=by.get(k);for(let i=0;i<q.p.length;i+=2)i?p.lineTo(q.p[i],q.p[i+1]):p.moveTo(q.p[i],q.p[i+1])}
    for(const[k,p]of by){const[c,w]=k.split('|').map(Number);P.push({c,w,p})}P.sort((a,b)=>a.c-b.c);
    this.cv=$('#bigc');this.g=this.cv.getContext('2d');this.back=document.createElement('canvas');this.bg=this.back.getContext('2d');this.mini=$('#map canvas');this.mg=this.mini.getContext('2d');this.base=document.createElement('canvas');this.makeBase();this.touchy()}
  async load(){const img=await bits('data/shore.webp').catch(()=>0);if(img){const c=document.createElement('canvas'),k=this.G.q?.low?.5:1,iw=c.width=img.width*k,ih=c.height=img.height*k;/* half on phones: 14 MB less */const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(img,0,0,iw,ih);img.close?.();const d=g.getImageData(0,0,iw,ih),a=d.data;for(let i=0;i<a.length;i+=4){const t=clamp((a[i]/255-.34)/.22,0,1);a[i]=74;a[i+1]=163;a[i+2]=216;a[i+3]=t*255}g.putImageData(d,0,0);this.river=c}
    try{const r=await fetch('data/map.bin'),b=await unzip(r),dv=new DataView(b.buffer),n=dv.getUint32(0,true),N=dv.getUint32(4,true),S=new Map;let p,o=8+n,k=0,x=0,z=0;const s=(j,i)=>(b[o+j*N+i]|b[o+(j+1)*N+i]<<8)<<16>>16;for(let i=0;i<n;i++){for(let c=0;c<b[8+i];c++,k++){x+=s(0,k);z+=s(2,k);if(!c){const q=Math.floor(x/512)+'_'+Math.floor(z/512);p=S.get(q)?.p;if(!p)S.set(q,{x:Math.floor(x/512)*256,z:Math.floor(z/512)*256,p:p=new Path2D})}c?p.lineTo(x/2,z/2):p.moveTo(x/2,z/2)}p.closePath()}this.blocks=[...S.values()]}catch(e){console.warn('map',e)}
    this.makeBase();this.stale=true}
  // land, river, buildings and roads; g is already scaled to metres. win = the part that is seen
  paint(g,s,mini,win){const{x0,x1,z0,z1}=this.B,W=x1-x0,D=z1-z0;g.fillStyle=C.land;g.fillRect(x0,z0,W,D);if(this.river){g.imageSmoothingEnabled=true;g.drawImage(this.river,x0,z0,W,D)}
    g.save();g.beginPath();g.rect(x0,z0,W,D);g.clip();if(this.blocks){g.fillStyle=C.block;g.strokeStyle=C.edge;g.lineWidth=.8/s;for(const b of this.blocks){if(b.x>win[2]||b.z>win[3]||b.x+330<win[0]||b.z+330<win[1])continue;g.fill(b.p);if(s>1.1&&!mini)g.stroke(b.p)}}g.lineCap=g.lineJoin='round';
    for(const e of[1,0])for(const r of this.paths){const w=Math.max(r.w,(r.c===2?5.500:r.c?4:mini?3:2)/s);g.lineWidth=e?w+(mini?3:2.4)/s:w;g.strokeStyle=e?(r.c===2?C.mainCase:C.case):r.c===2?C.main:r.c?C.second:C.road;g.stroke(r.p)}g.restore()}
  // the mini-map's own picture: 768 m round the player, painted again when he comes near its side
  makeBase(){const s=this.bs=1.25,c=this.base,g=c.getContext('2d'),n=768*s;if(c.width!==n)c.width=c.height=n;const w=this.G.player?this.who():{x:0,z:0},x=this.bx=Math.round(w.x-384),z=this.bz=Math.round(w.z-384);g.setTransform(1,0,0,1,0,0);g.fillStyle='#8fb0a0';g.fillRect(0,0,n,n);g.setTransform(s,0,0,s,-x*s,-z*s);this.paint(g,s,true,[x,z,x+768,z+768])}
  around(x,z){if(Math.abs(x-this.bx-384)>170||Math.abs(z-this.bz-384)>170)this.makeBase()}
  // ---- where the player is, or the flying camera
  who(){const{player:p,camera:c}=this.G;return c.mode==='free'?{x:c.focus.x,z:c.focus.z,h:c.heading}:{x:p.pos.x,z:p.pos.z,h:p.h}}
  markers(){const L=this.G.jobs?.markers||[];return this.G.hall?[...L,WORK]:L}
  way(){const j=this.G.jobs;return this.route||(j?.route?.length?j.route:null)}
  target(){const k=this.G.camera.craft?.target;if(k)return k;if(this.pin)return this.pin;const j=this.G.jobs?.goal;if(j&&j.x!=null)return j;const r=this.way();if(r){const e=r[r.length-1];return{x:e[0],z:e[1]}}return null}
  guide(t){this.pin=t;this.redo=0;this.trace()}
  clear(){this.pin=this.route=null;this.dirty=true}
  trace(){const w=this.who();this.route=this.G.graph.route(w.x,w.z,this.pin.x,this.pin.z);if(this.route){this.left=this.route.metres;this.route=[...this.route];this.route.push([this.pin.x,this.pin.z])}this.dirty=true}
  line(g,r,s){if(!r||r.length<2)return;g.beginPath();r.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.lineCap=g.lineJoin='round';g.strokeStyle='#fff';g.lineWidth=9/s;g.stroke();g.strokeStyle=C.route;g.lineWidth=5.500/s;g.stroke()}
  tick(dt){if(!this.pin)return;const w=this.who();if(Math.hypot(w.x-this.pin.x,w.z-this.pin.z)<14){this.ui.say('You are here: '+this.pin.name+'.');this.clear();return}if((this.redo-=dt)<0){this.redo=1.5;this.trace()}}
  // ---- mini-map
  frame(dt){if((this.mt-=dt)>0)return;this.mt=1/20;if(this.open)this.draw();else if(!this.ui.screen.noMap&&!document.body.classList.contains('busy'))this.drawMini()}
  drawMini(){const c=this.mini,g=this.mg,W=c.width,R=W/2,w=this.who(),sp=Math.abs(this.G.player.v)||0,free=this.G.camera.mode==='free';this.ms??=1;this.ms+=((free?.62:clamp(1.25-sp*.03,.62,1.25))-this.ms)*.08;const s=this.ms*W/220,rot=w.h+Math.PI,co=Math.cos(rot),si=Math.sin(rot);
    g.setTransform(1,0,0,1,0,0);g.fillStyle='#8fb0a0';g.fillRect(0,0,W,W);g.translate(R,R);g.rotate(rot);g.scale(s,s);g.translate(-w.x,-w.z);this.around(w.x,w.z);g.drawImage(this.base,this.bx,this.bz,768,768);this.line(g,this.way(),s);g.setTransform(1,0,0,1,0,0);
    const put=(x,z,rim)=>{const dx=(x-w.x)*s,dz=(z-w.z)*s;let X=dx*co-dz*si,Y=dx*si+dz*co;const l=Math.hypot(X,Y),m=R-15*W/220;if(l>m){if(!rim)return null;X*=m/l;Y*=m/l}return[R+X,R+Y]},k=W/220;
    for(const m of this.markers()){const p=put(m.x,m.z,true);if(p)this.dot(g,p[0],p[1],13*k,m.color,m.icon)}if(this.pin){const p=put(this.pin.x,this.pin.z,true);this.dot(g,p[0],p[1],13*k,C.red,'pin')}
    const n=[R+Math.sin(rot)*(R-13*k),R-Math.cos(rot)*(R-13*k)];g.fillStyle=C.ink;g.beginPath();g.arc(n[0],n[1],11*k,0,TAU);g.fill();g.fillStyle='#fff';g.font=`${15*k}px Yatra,system-ui`;g.textAlign='center';g.textBaseline='middle';g.fillText('N',n[0],n[1]+k);this.arrow(g,R,R,0,1.15*k)}
  dot(g,x,y,r,col,ic){g.beginPath();g.arc(x,y,r,0,TAU);g.fillStyle=col||C.red;g.fill();g.lineWidth=r*.2;g.strokeStyle='#fff';g.stroke();drawIcon(g,ic||'flag',x,y,r*1.25,'#fff')}
  arrow(g,x,y,a,k){g.save();g.translate(x,y);g.rotate(a);g.scale(k,k);g.beginPath();g.moveTo(0,-16);g.lineTo(12,13);g.lineTo(0,7);g.lineTo(-12,13);g.closePath();g.lineJoin='round';g.lineWidth=7;g.strokeStyle='#fff';g.stroke();g.fillStyle=C.red;g.fill();g.restore()}
  // ---- big map
  show(){this.open=true;$('#big').hidden=false;const w=this.who();this.size();this.v.x=w.x;this.v.z=w.z;this.v.s=clamp(this.min*2.4,.75,2.2);this.pick(null);this.keep();this.stale=true;this.draw()}
  hide(){this.open=false;$('#big').hidden=true;this.ptr?.clear()}
  size(){const r=this.cv.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);this.w=r.width;this.h=r.height;this.d=d;const W=Math.round(r.width*d),H=Math.round(r.height*d);if(this.cv.width!==W||this.cv.height!==H){this.cv.width=W;this.cv.height=H}this.min=Math.min(this.w/(this.B.x1-this.B.x0),this.h/(this.B.z1-this.B.z0))*.98;this.stale=true;this.keep();this.dirty=true}
  keep(){const v=this.v,B=this.B,hx=(B.x1-B.x0)/2,hz=(B.z1-B.z0)/2,cx=B.x0+hx,cz=B.z0+hz;v.s=clamp(v.s,this.min||.3,6);const o=this.sel?.7:1,mx=Math.max(0,hx-this.w/2/v.s*(2*o-1)+30/v.s),mz=Math.max(0,hz-this.h/2/v.s*(2*o-1)+30/v.s);v.x=clamp(v.x,cx-mx,cx+mx);v.z=clamp(v.z,cz-mz,cz+mz);this.dirty=true}
  // the slow layers go to a picture half as big again as the screen; dragging only moves that picture
  bake(){const v=this.v,d=this.d,m=1.4,W=Math.round(this.w*d*m),H=Math.round(this.h*d*m);if(this.back.width!==W||this.back.height!==H){this.back.width=W;this.back.height=H}const g=this.bg;g.setTransform(1,0,0,1,0,0);g.fillStyle='#8fb0a0';g.fillRect(0,0,W,H);const s=v.s*d;g.setTransform(s,0,0,s,W/2-v.x*s,H/2-v.z*s);this.paint(g,v.s,false,[v.x-W/2/s,v.z-H/2/s,v.x+W/2/s,v.z+H/2/s]);this.bk={x:v.x,z:v.z,s:v.s};this.stale=false}
  draw(){const v=this.v,w=this.who(),d=this.d,moved=Math.hypot(w.x-this.lx,w.z-this.lz)>.5||w.h!==this.lh;if(!this.dirty&&!moved&&!this.stale)return;this.lx=w.x;this.lz=w.z;this.lh=w.h;this.dirty=false;
    let b=this.bk;const busy=this.ptr.size>0,q=b&&v.s/b.s,far=!b||Math.abs(v.x-b.x)*b.s>this.w*.2||Math.abs(v.z-b.z)*b.s>this.h*.2||q<.72||q>2;if(this.stale||far||!busy&&performance.now()-(this.last||0)>140&&(q!==1)){this.bake();b=this.bk}else if(q!==1)this.dirty=true;
    const g=this.g,S=v.s*d,k=v.s/b.s;g.setTransform(1,0,0,1,0,0);g.fillStyle='#8fb0a0';g.fillRect(0,0,this.cv.width,this.cv.height);const W=this.back.width*k,H=this.back.height*k;g.drawImage(this.back,this.cv.width/2-W/2+(b.x-v.x)*S,this.cv.height/2-H/2+(b.z-v.z)*S,W,H);
    g.setTransform(S,0,0,S,this.cv.width/2-v.x*S,this.cv.height/2-v.z*S);this.line(g,this.way(),v.s);g.setTransform(d,0,0,d,0,0);const at=(x,z)=>[(x-v.x)*v.s+this.w/2,(z-v.z)*v.s+this.h/2];
    // place names never sit on top of each other
    const used=[],free=(x,y,w,h)=>{for(const u of used)if(Math.abs(u[0]-x)<(u[2]+w)/2&&Math.abs(u[1]-y)<(u[3]+h)/2)return false;used.push([x,y,w,h]);return true};g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';const me=at(w.x,w.z);
    for(const m of this.markers()){const p=at(m.x,m.z);used.push([p[0],p[1],34,34])}
    for(const p of this.G.places){const[x,y]=at(p.x,p.z);if(x<-80||y<-40||x>this.w+80||y>this.h+40)continue;g.font='17px Yatra,"Noto Sans Devanagari",system-ui';const W=g.measureText(p.name).width+10,sel=this.sel?.id&&this.sel.id===p.id;if(!sel&&!free(x,y+18,W,46)){g.fillStyle=C.ink;g.beginPath();g.arc(x,y,3.500,0,TAU);g.fill();continue}
      g.fillStyle=sel?C.red:C.ink;g.strokeStyle='#fff';g.lineWidth=2.500;g.beginPath();g.arc(x,y,sel?8:6,0,TAU);g.fill();g.stroke();g.lineWidth=5;g.strokeText(p.name,x,y+18);g.fillText(p.name,x,y+18);if(p.ne&&v.s>.55){g.font='600 14px Yatra,Mukta,"Noto Sans Devanagari","Kohinoor Devanagari","Nirmala UI",system-ui';g.lineWidth=4;g.strokeText(p.ne,x,y+36);g.fillText(p.ne,x,y+36)}}
    for(const m of this.markers()){const p=at(m.x,m.z);this.dot(g,p[0],p[1],15,m.color,m.icon)}
    for(const t of[this.pin,this.sel&&!this.sel.id?this.sel:null])if(t){const p=at(t.x,t.z);g.save();g.shadowColor='#fff';g.shadowBlur=6;drawIcon(g,'pin',p[0],p[1]-15,36,C.red);g.restore()}
    this.arrow(g,me[0],me[1],Math.PI-w.h,1)}
  // ---- fingers, wheel and taps on the big map
  touchy(){const c=this.cv,P=this.ptr=new Map,v=this.v,world=(x,y)=>{const r=c.getBoundingClientRect();return[(x-r.left-this.w/2)/v.s+v.x,(y-r.top-this.h/2)/v.s+v.z]},zoom=(k,x,y)=>{const a=world(x,y),r=c.getBoundingClientRect();v.s=clamp(v.s*k,this.min,6);v.x=a[0]-(x-r.left-this.w/2)/v.s;v.z=a[1]-(y-r.top-this.h/2)/v.s;this.keep();this.last=performance.now()};this.zoom=k=>{const r=c.getBoundingClientRect();zoom(k,r.left+r.width/2,r.top+r.height/2)};
    c.addEventListener('pointerdown',e=>{try{c.setPointerCapture(e.pointerId)}catch(_){}P.set(e.pointerId,{x:e.clientX,y:e.clientY});if(P.size===1)this.tap={x:e.clientX,y:e.clientY,t:performance.now()};else this.tap=null});
    c.addEventListener('pointermove',e=>{const p=P.get(e.pointerId);if(!p)return;const o=[...P.values()].find(q=>q!==p);if(this.tap&&Math.hypot(e.clientX-this.tap.x,e.clientY-this.tap.y)>9)this.tap=null;if(o){const a=Math.hypot(p.x-o.x,p.y-o.y)||1,b=Math.hypot(e.clientX-o.x,e.clientY-o.y);const mx=(p.x+o.x)/2,my=(p.y+o.y)/2;v.x-=(e.clientX-p.x)/2/v.s;v.z-=(e.clientY-p.y)/2/v.s;zoom(b/a,mx,my)}else if(!this.tap){v.x-=(e.clientX-p.x)/v.s;v.z-=(e.clientY-p.y)/v.s;this.keep()}p.x=e.clientX;p.y=e.clientY});
    const up=e=>{if(!P.delete(e.pointerId))return;this.last=performance.now();this.dirty=true;const t=this.tap;this.tap=null;if(e.type!=='pointerup'||!t||performance.now()-t.t>600)return;const[x,z]=world(t.x,t.y),near=(l,r)=>{let b=r/v.s,o=null;for(const p of l||[]){const d=Math.hypot(p.x-x,p.z-z);if(d<b){b=d;o=p}}return o};
      const m=near(this.markers(),28),p=near(this.G.places,30)||this.G.places.find(p=>Math.abs((p.x-x)*v.s)<55&&(z-p.z)*v.s>0&&(z-p.z)*v.s<44);if(m)return this.pick({id:'m'+m.id,name:m.label||'Marker',x:m.x,z:m.z,ne:m.ne});if(p)return this.pick(p);if(!this.G.world.within(x,z))return this.sel?this.pick(null):this.ui.close();
      const n=this.G.graph.nearest(x,z);this.pick({name:'This spot',x,z,road:n&&n.d<60?n:null})};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);c.addEventListener('lostpointercapture',up);
    for(const t of['blur','orientationchange'])addEventListener(t,()=>{P.clear();this.tap=null});
    c.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-120,120)*.0022),e.clientX,e.clientY)},{passive:false});for(const t of['touchstart','touchmove'])c.addEventListener(t,e=>e.cancelable&&e.preventDefault(),{passive:false});
    $('#big').addEventListener('click',e=>{const b=e.target.closest('[data-do]');if(e.target.id==='big')return this.ui.close();if(!b)return;const t=this.sel;switch(b.dataset.do){case'zin':return this.zoom(1.5);case'zout':return this.zoom(1/1.5);case'me':{const w=this.who();v.x=w.x;v.z=w.z;v.s=Math.max(v.s,1.4);this.keep();return}case'close':return this.ui.close();case'hire':this.ui.close();return this.G.rides.to(t);case'unpick':return this.pick(null);case'clear':this.clear();return this.pick(null);case'guide':this.guide({x:t.x,z:t.z,name:t.name==='This spot'?'your pin':t.name});this.ui.close();return this.ui.say(this.route?`Follow the blue line: ${this.far(this.left)}.`:'No road goes there. Follow the arrow.');case'go':this.ui.close();return this.ui.travel(t);case'dive':this.ui.close();return this.ui.skydive(t.x,t.z);case'fly':this.ui.close();return this.ui.flyTo(t.x,t.z)}})}
  far(m){return m<950?Math.max(10,Math.round(m/10)*10)+' m':(m/1000).toFixed(1)+' km'}
  pick(t){this.sel=t;this.dirty=true;const b=$('#place');b.hidden=!t;$('#maphint').hidden=!!t;$('#unguide').hidden=!this.pin||!!t;if(!t)return;const w=this.who(),r=this.G.graph.route(w.x,w.z,t.x,t.z),b2=(d,i,l,c='')=>`<button data-do="${d}" class="act ${c}">${icon(i)}<span>${l}</span></button>`,esc=s=>String(s).replace(/[<&]/g,c=>c==='<'?'&lt;':'&amp;');
    b.innerHTML=`<header><h3>${esc(t.name)}${t.ne?`<small lang="ne">${esc(t.ne)}</small>`:''}</h3><p>${r?this.far(r.metres)+' by road':'No road from here'}</p><button class="x small" data-do="unpick" aria-label="Close this place">${icon('x')}</button></header><div class="acts">${this.G.rides?.on?b2('hire','car','Take me there','main'):''}${b2('guide','guide','Guide me there','main')}${b2('go','bolt','Go there now')}${b2('dive','chute','Skydive here')}${b2('fly','drone','Fly the camera there')}</div>`;
    // slide the map so the place is not under its own card
    const v=this.v,r2=b.getBoundingClientRect(),f=this.cv.getBoundingClientRect(),wide=f.width>f.height,l=wide?r2.right-f.left:0,h=wide?f.height:r2.top-f.top;v.x=t.x-((l+f.width-(wide?80:0))/2-f.width/2)/v.s;v.z=t.z-(h/2-f.height/2)/v.s;this.keep();this.last=0}
}
