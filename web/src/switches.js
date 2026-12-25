// The switches of the player's vehicle: indicators, hazard lights, head lamp and high beam, wipers, side window, hand brake; and what shows them: the lamps outside, a small strip of signs in the driver's place.
// Lamps go into the lamp picture of the traffic (traffic_draw.js), so they cost no draw of their own.
import * as THREE from 'three';
import SPOTS from './lampspots.json';
import {controls,KITS} from './controls.js';
import {piece} from './hands.js';
const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),V=()=>new THREE.Vector3,v1=V(),v2=V(),F=V(),U=V(),R=V(),LAMP=['Lights: by themselves at dusk','Lights on','High beam','Lights off'];
export class Switches{
  constructor(H){this.H=H;this.p=H.p;this.G=H.G;const G=this.G;this.t=0;this.lamp=0;this.blink=0;this.auto=false;this.hazard=false;this.wipe=0;this.open=false;this.win=0;this.turnT=0;this.offT=0;this.lit=false;this.wa=0;this.wd=1;this.hb=0;this.back=0;this.me={x:0,y:0,z:0,bob:0};
    G.on('mode',()=>{this.blink=0;this.auto=this.hazard=false;if(this.lamp===2)this.lamp=1;this.turnT=0;this.used=false;this.seen=null});G.on('enter',()=>{this.open=false;this.win=0})}
  get can(){const s=this.p.spec;return s&&s.kind!=='cycle'&&s.kind!=='heli'}
  say(t){this.G.emit('say',t,1.6)}
  click(r=1){this.G.sound?.shot?.('tap',this.G.camera?.view==='first'?.5:.25,r)}
  // what: left, right, hazard, lamp, wiper, window, helmet
  flip(what){const s=this.p.spec,G=this.G;if(!s||s.kind==='heli')return;if(what==='left'||what==='right'){const d=what==='left'?1:-1;this.blink=this.blink===d&&!this.auto?0:d;this.auto=false;this.hazard=false;this.at=this.t;return this.click(.9)}
    if(what==='helmet'){const on=G.settings.helmet===false;G.ui?.save('helmet',on);return this.say(on?'Helmet on':'Helmet off')}
    if(!this.can)return;this.click();if(what==='hazard'){this.hazard=!this.hazard;this.blink=0;this.at=this.t;return}if(what==='lamp'){this.lamp=(this.lamp+1)%4;return this.say(LAMP[this.lamp])}
    if(s.two)return;if(what==='wiper'){this.wipe=(this.wipe+1)%3;return this.say(['Wipers: by themselves in rain','Wipers on','Wipers off'][this.wipe])}if(what==='window'){if(!this.pane()&&s.kind!=='auto')return this.say('This window does not open.');this.open=!this.open}}
  // the head lamp: 0 = off, 1 = low, more = high beam or a flash
  get beam(){const n=this.G.light?.night||0,on=this.lamp===1||this.lamp===2||this.lamp===0&&n>.12;return this.H.flash>0&&((this.H.flash*7|0)%2===0)?1.9:on?this.lamp===2?1.7:1:0}
  get wiping(){return this.can&&!this.p.spec.two&&(this.wipe===1||this.wipe===0&&(this.G.weather?.rain||0)>.12)}
  tick(dt){this.t+=dt;const p=this.p,s=p.spec,c=this.G.ctl;if(!s||s.kind==='heli')return;const V=Math.abs(p.v),x=c.x||0;
    // by itself when he turns, and off again when the road is straight
    if(!this.hazard&&s.kind!=='cycle'){if(!this.blink&&Math.abs(x)>.5&&V>1.2&&V<11&&p.v>0){if((this.turnT+=dt)>.28){this.blink=x<0?1:-1;this.auto=true;this.at=this.t}}else if(!this.blink)this.turnT=0;if(this.blink&&this.auto){this.offT=Math.abs(x)<.2||V<.3&&Math.abs(x)<.3?this.offT+dt:0;if(this.offT>.7){this.blink=0;this.turnT=0;this.offT=0}}else if(this.blink&&!this.auto){/* set by hand: off after the bend */if(Math.abs(x)>.5&&V>1)this.used=true;this.offT=this.used&&Math.abs(x)<.15?this.offT+dt:0;if(this.offT>1){this.blink=0;this.used=false;this.offT=0}}}
    const lit=(this.blink||this.hazard)&&(this.t-this.at)%.72<.38;if(lit!==this.lit){this.lit=lit;if(s.kind!=='cycle'&&!s.two||this.G.camera?.view==='first')this.click(lit?1.5:1.25)}
    this.win=damp(this.win,this.open?1:0,3.2,dt);this.hb=damp(this.hb,c.hand&&!s.two&&s.kind!=='auto'?1:0,12,dt);this.back=damp(this.back,p.v<-.2?1:0,14,dt);
    if(this.wiping||this.wa>.02){this.wa+=this.wd*dt*(1+(this.G.weather?.rain||0)*.5)*1.5;if(this.wa>1){this.wa=1;this.wd=-1}else if(this.wa<0){this.wa=0;this.wd=1}if(!this.wiping&&this.wd>0)this.wa=Math.max(0,this.wa-dt*3)}
    // the glass is looked for while he is getting in, the doors need its outline
    if(this.seen!==p.veh&&p.veh?.ready){this.seen=p.veh;if(!s.two){p.veh.toS??=new THREE.Matrix4().copy(p.susp.matrixWorld).invert().multiply(p.veh.body.matrixWorld);this.pane()}}
    const w=p.veh?.sideGlass;if(w){w.position.y=-w.userData.h*this.win;w.visible=this.win<.97}}
  // the driver's window: a loose piece of the glass of the model, looked for once
  pane(){const v=this.p.veh,s=this.p.spec;if(!v?.ready||s.two||!s.seat?.h||s.seat.hide)return null;if(v.sideGlass!==undefined)return v.sideGlass;v.sideGlass=null;const h=s.seat.h;v.body.updateWorldMatrix(true,true);const inv=this.p.susp.matrixWorld.clone().invert(),L=[];v.body.traverse(o=>{if(o.isMesh&&o.geometry.index&&[].concat(o.material).some(m=>m.transparent))L.push(o)});
    for(const o of L){const m=inv.clone().multiply(o.matrixWorld);const g=piece(o,(a,b)=>/* a, b = [ahead, up, right] of the loose piece */a[2]>s.wid*.27&&b[0]-a[0]>.45&&b[0]-a[0]<1.4&&b[1]-a[1]>.25&&b[0]>h[0]+.35&&a[0]<h[0]+.35,m);if(!g)continue;const q=new THREE.Mesh(g,o.material),w=new THREE.Group;q.applyMatrix4(m);q.renderOrder=o.renderOrder;w.add(q);const b=new THREE.Box3;/* only the points it uses: it shares them with the body */for(const i of g.index.array)b.expandByPoint(v1.fromBufferAttribute(g.attributes.position,i).applyMatrix4(m));w.userData.h=b.max.y-b.min.y;{const A=g.attributes.position,I=g.index.array,t=v1;let top=-9;for(const i of I){t.fromBufferAttribute(A,i).applyMatrix4(m);if(t.y>b.max.y-.07)top=Math.max(top,t.z)}v.sideBox={x0:b.min.z,x1:b.max.z,y0:b.min.y,y1:b.max.y,top}}v.body.add(w);const k=new THREE.Matrix4().copy(v.body.matrixWorld).invert().multiply(this.p.susp.matrixWorld);if(!k.equals(new THREE.Matrix4))q.matrix.premultiply(k).decompose(q.position,q.quaternion,q.scale);v.sideGlass=w;break}return v.sideGlass}
  // called by the traffic when it collects its lamps
  lamps(D){const p=this.p,s=p.spec,G=this.G,me=this.me;if(!s||s.kind==='cycle'||s.kind==='heli'||G.replay?.on||p.mode==='walk'||G.cockpit?.on)return;const M=p.susp.matrixWorld.elements;me.x=M[12];me.y=M[13];me.z=M[14];F.set(M[8],M[9],M[10]);U.set(M[4],M[5],M[6]);R.set(-M[0],-M[1],-M[2]);
    const S=SPOTS[p.type],f=S?.f||[s.two?0:s.wid*.36,.8,s.len/2],r=S?.r||f,two=s.two,g=(a,b,c,z,x,y,w)=>D.glow(me,a,b,c,z,x,y,w,F.x,F.y,F.z,R.x,R.y,R.z,U.x,U.y,U.z),pair=q=>q[0]?[-q[0],q[0]]:[0],rx=-r[2]-.02,fx=f[2]+.02;
    if(G.ctl.brake>.05&&p.v>-.2||G.ctl.hand&&!two||Math.abs(p.v)<.05&&!(G.ctl.gas>.05))for(const c of pair(r))g(rx,r[1],c,two?.16:.25,1,.03,.01);
    if(this.back>.3&&!two)for(const c of pair(r))g(rx-.005,r[1]-.10,c*.86,.16,.9,.9,.82);
    if(this.lit)for(const d of this.hazard?[1,-1]:[this.blink]){const q=-d,c=two?.17:r[0]||s.wid*.4,e=two?.17:Math.max(f[0],s.wid*.3)+.08;g(rx,r[1]+(two?0:.12),q*c,two?.13:.2,1,.42,0);g(fx+.02,f[1],q*e,two?-.13:-.2,1,.42,0)}
    const b=this.beam;if(b)for(const c of pair(f))g(fx,f[1],c,-(two?.16:.22)*(b>1.2?1.5:1),.85,.82,.7)}
  // ---- the strip of signs in the driver's place, and wipers on the glass of a car
  fit(k,scene){const D=KITS[k.name]||{};if(D.sign){this.cv??=document.createElement('canvas');this.cv.width=256;this.cv.height=40;const t=this.tex??=new THREE.CanvasTexture(this.cv);t.colorSpace=THREE.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;const[par,at,n,w]=D.sign,o=new THREE.Mesh(new THREE.PlaneGeometry(w,w*40/256),this.mat??=near(new THREE.MeshBasicMaterial({map:t,toneMapped:false}))),y=v1.fromArray(n).normalize(),x=v2.set(0,0,1);o.position.fromArray(at);const m=new THREE.Matrix4,z=y.clone(),X=x.clone(),Y=new THREE.Vector3().crossVectors(z,X);m.makeBasis(X,Y,z);o.quaternion.setFromRotationMatrix(m);o.frustumCulled=false;o.renderOrder=-2;(scene.getObjectByName(par)||scene).add(o);k.sign=o}
    if(D.wipers){const g=new THREE.BoxGeometry(.004,.42,.010).translate(0,.21,0),mat=this.wmat??=near(new THREE.MeshBasicMaterial({color:0x08090a}));k.wipers=D.wipers.at.map(p=>{const h=new THREE.Group,o=new THREE.Mesh(g,mat);h.position.fromArray(p);h.rotation.order='ZXY';h.rotation.z=D.wipers.lean;o.frustumCulled=false;h.add(o);scene.add(h);return o})}}
  inside(k){const P=k.parts||{};if(P.wiper)P.wiper.quaternion.setFromAxisAngle(v1.fromArray(KITS[k.name].wipeAxis).normalize(),this.wa*KITS[k.name].wipeBy);if(k.wipers)for(const o of k.wipers){o.visible=this.wa>.01||this.wiping;o.rotation.x=1.45-this.wa*1.75}
    if(!k.sign)return;const n=(this.lit?this.hazard?3:this.blink>0?1:2:0)+(this.beam>1.2?4:this.beam?8:0)+this.H.sign+(this.G.sound?.dt.on?'':'e');if(n===this.now)return;this.now=n;const g=this.cv.getContext('2d'),arrow=(x,d,on)=>{g.fillStyle=on?'#2dff57':'#15301b';g.beginPath();g.moveTo(x+d*20,20);g.lineTo(x,5);g.lineTo(x,14);g.lineTo(x-d*16,14);g.lineTo(x-d*16,26);g.lineTo(x,26);g.lineTo(x,35);g.fill()};g.fillStyle='#07090a';g.fillRect(0,0,256,40);const l=this.lit&&(this.hazard||this.blink>0),r=this.lit&&(this.hazard||this.blink<0);arrow(26,-1,l);arrow(230,1,r);
    const lamp=(x,on,col,hi)=>{g.strokeStyle=g.fillStyle=on?col:'#16202c';g.lineWidth=3;g.beginPath();g.arc(x,20,9,-1.57,1.57);g.fill();for(let i=0;i<3;i++){g.beginPath();g.moveTo(x-6,12+i*8);g.lineTo(x-17,12+i*8+(hi?0:4));g.stroke()}};lamp(82,this.beam>0&&this.beam<1.2,'#2dff57');lamp(188,this.beam>1.2,'#4a9dff',1);g.fillStyle='#ffb52e';g.font='700 30px system-ui';g.textAlign='center';g.textBaseline='middle';g.fillText(this.H.sign,128,22);this.tex.needsUpdate=true}
}
// drawn right in front of the eyes like the rest of the driver's place (see cockpit.js)
const near=m=>{m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{float n=.018,f=5.,z=-(f+n)/(f-n)*mvPosition.z-2.*f*n/(f-n);gl_Position.z=z*.3-.7*gl_Position.w;}')};m.customProgramCacheKey=()=>'kitnear';return m};
