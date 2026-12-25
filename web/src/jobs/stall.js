// The momo cart, our own: four bicycle wheels, a painted box, a steel top, a stack of steamers on a gas stove, plates, achar and a menu board. One mesh, one small picture drawn here.
// Long side along x, two metres; made to stand where the old one stood.
import * as THREE from 'three';
import {SL} from '../nightlight.js';import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const S=512,CELL={white:[2,2,28,28],steel:[40,2,120,28],board:[4,40,300,190],stripe:[312,40,192,60],panel:[4,240,400,120],end:[412,110,96,120],wok:[412,240,96,96],leaf:[312,104,92,92]};
function picture(){const c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),r=(k,f)=>{const[x,y,w,h]=CELL[k];g.save();g.beginPath();g.rect(x-2,y-2,w+4,h+4);g.clip();g.translate(x,y);f(w,h);g.restore()};g.fillStyle='#fff';g.fillRect(0,0,S,S);
  // brushed steel with the shine of the round side
  r('steel',(w,h)=>{const q=g.createLinearGradient(0,0,w,0);[[0,'#aab0b5'],[.15,'#e9edef'],[.3,'#b9bfc4'],[.5,'#f6f8f9'],[.68,'#a7adb2'],[.85,'#dfe4e7'],[1,'#aab0b5']].forEach(a=>q.addColorStop(...a));g.fillStyle=q;g.fillRect(-2,-2,w+4,h+4);g.fillStyle='rgba(40,45,50,.16)';for(let i=0;i<h;i+=3)g.fillRect(0,i,w,1)});
  const font=(s,b=700)=>g.font=`${b} ${s}px "Mukta","Noto Sans Devanagari","Nirmala UI",sans-serif`,dot=(x,y,a,f)=>{g.fillStyle=f;g.beginPath();g.arc(x,y,a,0,7);g.fill()};
  r('board',(w,h)=>{g.fillStyle='#8a5a2c';g.fillRect(-2,-2,w+4,h+4);g.fillStyle='#1f3b30';g.fillRect(8,8,w-16,h-16);g.textAlign='center';g.fillStyle='#ffd45e';font(44,800);g.fillText('मोमो  MOMO',w/2,52);g.strokeStyle='#e9efe6';g.lineWidth=2;g.beginPath();g.moveTo(26,64);g.lineTo(w-26,64);g.stroke();font(23,600);[['तरकारी  Veg','80'],['कुखुरा  Chicken','130'],['झोल  Jhol','150'],['फ्राई  Fried','140']].forEach(([a,b],i)=>{g.fillStyle='#f2f4ee';g.textAlign='left';g.fillText(a,28,92+i*28);g.textAlign='right';g.fillStyle='#ffc9a3';g.fillText('Rs '+b,w-28,92+i*28)})});
  r('stripe',(w,h)=>{for(let i=0;i<8;i++){g.fillStyle=i&1?'#fbf4e4':'#d32f2f';g.fillRect(i*w/8-1,-2,w/8+2,h+4)}});
  const flower=(x,y,s,a,b)=>{for(let i=0;i<6;i++)dot(x+Math.cos(i*1.047)*s,y+Math.sin(i*1.047)*s,s*.62,a);dot(x,y,s*.55,b)};
  const art=(w,h)=>{g.fillStyle='#1673b8';g.fillRect(-2,-2,w+4,h+4);g.strokeStyle='#ffd45e';g.lineWidth=5;g.strokeRect(7,7,w-14,h-14);g.strokeStyle='#fff';g.lineWidth=1.5;g.strokeRect(14,14,w-28,h-28)};
  r('panel',(w,h)=>{art(w,h);flower(52,h/2,15,'#f06292','#ffeb7a');flower(w-52,h/2,15,'#f06292','#ffeb7a');g.fillStyle='#3fae5a';for(const x of[82,w-82]){g.beginPath();g.ellipse(x,h/2,14,6,.5,0,7);g.fill()}g.textAlign='center';g.fillStyle='#fff';font(46,800);g.fillText('तातो मोमो',w/2,h/2+4);g.fillStyle='#ffd45e';font(21);g.fillText('मिठो  ·  Hot momo  ·  छिटो',w/2,h/2+36)});
  r('end',(w,h)=>{art(w,h);flower(w/2,h/2,17,'#ff8f3a','#fff3a0')});
  r('wok',(w,h)=>{g.fillStyle='#d9dee1';g.fillRect(-2,-2,w+4,h+4);for(const[x,y]of[[.3,.3],[.68,.28],[.5,.55],[.24,.66],[.74,.68],[.5,.84],[.5,.12]]){dot(x*w,y*h,14,'#d9cdb4');dot(x*w,y*h,12.5,'#f8f1e0');g.strokeStyle='#cbbd9f';g.lineWidth=1.4;for(let i=0;i<7;i++){g.beginPath();g.moveTo(x*w,y*h);g.lineTo(x*w+Math.cos(i*.9)*10,y*h+Math.sin(i*.9)*10);g.stroke()}}});
  r('leaf',(w,h)=>{g.fillStyle='#fff';g.fillRect(-2,-2,w+4,h+4);dot(w/2,h/2,w*.42,'#e6ebee');dot(w/2,h/2,w*.36,'#fff')});
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t}
export function stall(low){const L=[],C=new THREE.Color,add=(g,col=0xffffff,cell='white')=>{g=g.index?g.toNonIndexed():g;const u=g.attributes.uv,n=g.attributes.position.count,a=new Float32Array(n*3),[x,y,w,h]=CELL[cell];C.set(col);for(let i=0;i<n;i++){a[i*3]=C.r;a[i*3+1]=C.g;a[i*3+2]=C.b;const p=cell==='white'?.5:u.getX(i),q=cell==='white'?.5:u.getY(i);u.setXY(i,(x+w*p)/S,1-(y+h*(1-q))/S)}g.setAttribute('color',new THREE.BufferAttribute(a,3));L.push(g);return g},
    box=(w,h,d,x,y,z,col,cell)=>add(new THREE.BoxGeometry(w,h,d).translate(x,y,z),col,cell),
    cyl=(a,b,h,x,y,z,n,col,cell,open=false)=>add(new THREE.CylinderGeometry(a,b,h,n,1,open).translate(x,y+h/2,z),col,cell),
    disc=(r,x,y,z,n,col,cell)=>add(new THREE.CircleGeometry(r,n).rotateX(-Math.PI/2).translate(x,y,z),col,cell),
    sheet=(w,h,x,y,z,ry,cell,col=0xffffff,rx=0)=>add(new THREE.PlaneGeometry(w,h).rotateX(rx).rotateY(ry).translate(x,y,z),col,cell);
  const N=low?14:20,STEEL=0xe8ecee,IRON=0x3a4046,BLUE=0x1673b8;
  // wheels as of a bicycle: tyre, rim, hub, spokes; two axles
  for(const x of[-.66,.66]){box(.03,.03,1.1,x,.31,0,IRON);for(const z of[-.54,.54]){add(new THREE.TorusGeometry(.285,.024,low?4:5,N+4).translate(x,.31,z),0x222326);if(!low)add(new THREE.TorusGeometry(.256,.009,3,N).translate(x,.31,z),0xc4cacf);add(new THREE.CylinderGeometry(.03,.03,.07,8).rotateX(Math.PI/2).translate(x,.31,z),0xaab1b6);for(let i=0;i<6;i++)add(new THREE.BoxGeometry(.51,.006,.006).rotateZ(i*Math.PI/6+.2).translate(x,.31,z),0xd5dade)}
    for(const z of[-.42,.42])box(.035,.3,.035,x,.46,z,IRON)}
  // frame, shelf below with the gas cylinder and a water can, painted box, steel top with a rim
  for(const z of[-.44,.44])box(1.9,.035,.035,0,.6,z,IRON);box(1.24,.02,.8,0,.40,0,0x9a6b3c);
  cyl(.13,.13,.3,-.3,.41,.1,12,0xc4302b);cyl(.05,.13,.07,-.3,.71-.0,.1,12,0xc4302b,'white',true);cyl(.13,.12,.26,.28,.41,-.1,10,0x5fa9d6);cyl(.04,.04,.05,.28,.67,-.1,8,0x1f5fae);
  box(1.9,.28,.94,0,.76,0,BLUE);for(const s of[1,-1]){sheet(1.88,.27,0,.76,s*.472,s>0?0:Math.PI,'panel');sheet(.92,.27,s*.952,.76,0,s*Math.PI/2,'end')}
  box(2.02,.03,1.06,0,.915,0,STEEL);for(const z of[-.52,.52])box(2.02,.035,.012,0,.945,z,0xc9d0d4);for(const x of[-1.0,1.0])box(.012,.035,1.04,x,.945,0,0xc9d0d4);
  // handles to push it
  for(const z of[-.36,.36])box(.26,.03,.03,1.1,.88,z,IRON);add(new THREE.CylinderGeometry(.018,.018,.78,8).rotateX(Math.PI/2).translate(1.23,.88,0),0xb53a2f);
  // stove, burners, flame, the stack of four steamers and its lid; a flat pan with momo beside it
  box(.86,.09,.44,-.45,.985,-.08,0x5d666d,'white');for(const x of[-.66,-.22]){cyl(.1,.11,.03,x,1.03,-.08,12,0x2c3135);cyl(.085,.085,.012,x,1.06,-.08,12,0x55a8ff,'white',true)}for(const x of[-.7,-.45,-.2])add(new THREE.CylinderGeometry(.02,.02,.02,8).rotateX(Math.PI/2).translate(x,.985,.15),0x1d1f22);
  cyl(.2,.17,.13,-.66,1.065,-.08,N,STEEL,'steel');for(let i=0;i<4;i++){const y=1.197+i*.1;cyl(.197,.192,.094,-.66,y,-.08,N,i&1?0xf4f6f7:STEEL,'steel',true);cyl(.206,.206,.01,-.66,y+.092,-.08,N,0xb4bbc0);for(const s of[-1,1])box(.045,.014,.06,-.66+s*.215,y+.05,-.08,0x8d959b)}cyl(.05,.2,.075,-.66,1.6,-.08,N,0xf2f5f6,'steel');cyl(.022,.026,.035,-.66,1.675,-.08,8,0x26282b);
  cyl(.19,.16,.075,-.22,1.075,-.08,N,STEEL,'steel',true);disc(.182,-.22,1.135,-.08,N,0xffffff,'wok');
  // plates, one ready to serve, three jars of achar, spoons in a glass
  for(let i=0;i<(low?4:7);i++)cyl(.105,.075,.014,.24,.932+i*.013,-.2,14,i&1?0xffffff:0xe3e8eb);cyl(.12,.085,.018,.28,.932,.2,14,0xffffff);disc(.105,.28,.953,.2,14,0xffffff,'wok');cyl(.12,.085,.018,-.06,.932,.33,14,0xffffff);disc(.105,-.06,.953,.33,14,0xffffff,'wok');
  [[0xc8261d,.55],[0xe08a1e,.7],[0x3f8f3a,.85]].forEach(([c,x])=>{cyl(.055,.055,.11,x,.932,-.12,10,c);cyl(.057,.057,.018,x,1.042,-.12,10,0xf2f2ee)});cyl(.036,.032,.1,.72,.932,.12,10,0xcfe6ee);for(let i=0;i<4;i++)box(.007,.15,.012,.71+i*.009,1.0,.11+i*.008,0xc3cacf);
  // four posts, a striped roof with a hanging edge, the board on both long sides, a bulb
  for(const x of[-.95,.95])for(const z of[-.47,.47])cyl(.014,.014,1.12,x,.92,z,6,0xd3d9dc);const w=2.2,d=.66,up=.2,sl=Math.hypot(d,up),an=Math.atan2(up,d);
  for(const s of[1,-1]){const p=new THREE.PlaneGeometry(w,sl).rotateX(-Math.PI/2+s*0).translate(0,0,0);p.rotateX(s*an).translate(0,2.04+up/2,s*d/2);add(p,0xffffff,'stripe');const e=new THREE.PlaneGeometry(w,.13,16,1),q=e.attributes.position;for(let i=0;i<q.count;i++)if(q.getY(i)<0&&i%2)q.setY(i,-.02);e.translate(0,1.98,s*d);add(e,0xffffff,'stripe');
    const t=new THREE.BufferGeometry;t.setAttribute('position',new THREE.Float32BufferAttribute([s*w/2,2.04,-d,s*w/2,2.04,d,s*w/2,2.04+up,0],3));t.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,.5,1],2));add(t,0xf6ead2);
    sheet(.86,.52,.42,1.66,s*.485,s>0?0:Math.PI,'board');for(const x of[.05,.79])box(.008,.12,.008,x,1.97,s*.48,0x55585c)}
  box(.88,.54,.012,.42,1.66,.476,0x6a4522);box(.88,.54,.012,.42,1.66,-.476,0x6a4522);add(new THREE.SphereGeometry(.035,8,6).translate(-.3,1.93,0),0xfff6d8);box(.006,.16,.006,-.3,2.04,0,0x1d1f22);
  const g=mergeGeometries(L.map(q=>{q.deleteAttribute('normal');q.computeVertexNormals();return q}));
  // round things shine round: corners that lie on each other and point almost the same way share a normal
  {const P=g.attributes.position,M=g.attributes.normal,m=new Map,O=M.array.slice();for(let i=0;i<P.count;i++){const k=[P.getX(i),P.getY(i),P.getZ(i)].map(v=>Math.round(v*2000)).join();(m.get(k)||m.set(k,[]).get(k)).push(i)}for(const l of m.values())for(const i of l){let x=0,y=0,z=0;for(const j of l)if(O[i*3]*O[j*3]+O[i*3+1]*O[j*3+1]+O[i*3+2]*O[j*3+2]>.72){x+=O[j*3];y+=O[j*3+1];z+=O[j*3+2]}const n=Math.hypot(x,y,z)||1;M.setXYZ(i,x/n,y/n,z/n)}}
  // after dark the bulb glows and lays a warm shine on what is under and round it: part of the picture, no light source
  const m=new THREE.MeshStandardMaterial({map:picture(),vertexColors:true,roughness:.5,metalness:.12,side:THREE.DoubleSide});m.onBeforeCompile=s=>{s.uniforms.slNc=SL.slN;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vLo,vLn;').replace('#include <begin_vertex>','#include <begin_vertex>\nvLo=position;vLn=normal;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float slNc;varying vec3 vLo,vLn;').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n{vec3 b=vec3(-.3,1.93,0.)-vLo;float d=length(b),bulb=1.-smoothstep(.037,.045,d),f=.25+.75*abs(dot(normalize(vLn),b/max(d,.01)));totalEmissiveRadiance+=slNc*(bulb*vec3(2.6,1.9,1.)+(1.-bulb)*diffuseColor.rgb*vec3(1.,.72,.4)*f*.62/(.35+d*d));}')};m.customProgramCacheKey=()=>'stall';
  return[g,m]}
