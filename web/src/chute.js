// The parachute: a nine-cell ram-air canopy in the crimson and blue of the flag, with its lines and a little pilot chute.
import * as THREE from 'three';
const S=8.6,CH=3,CELLS=9,ARC=.6,UP=6.1;
export class Chute{
  constructor(){const g=this.o=new THREE.Group;g.visible=false;this.k=0;this.bL=this.bR=0;
    const nx=CELLS*4,nz=9,R=S/2/ARC,pt=(u,v,top,out)=>{const a=(u-.5)*2*ARC,cell=Math.abs(Math.sin(u*CELLS*Math.PI)),th=.36*Math.sqrt(v+.02)*(1-v)*1.9+.02,y=top?th+cell*.1*(1-v*.6):-cell*.05,r=R+y,x=-(v-.32)*CH*(1-.14*(2*u-1)**4);return out.set(Math.sin(a)*r,UP+Math.cos(a)*r-R,x)};
    const P=[],U=[],Cc=[],I=[],v=new THREE.Vector3;const sheet=top=>{const o=P.length/3;for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++){pt(i/nx,(j/nz)**1.35,top,v);P.push(v.x,v.y,v.z);U.push(1-i/nx,1-(j/nz)**1.35);const c=top?1:.72;Cc.push(c,c,c)}for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){const a=o+i*(nz+1)+j,b=a+nz+1;top?I.push(a,b,a+1,b,b+1,a+1):I.push(a,a+1,b,b,a+1,b+1)}return o};
    const t=sheet(true),b=sheet(false);// open noses, dark inside, and the ribs seen in them
    const o=P.length/3;for(let i=0;i<=nx;i++)for(const top of[1,0]){pt(i/nx,0,top,v);P.push(v.x,v.y-(top?.0:-.0),v.z-.03);U.push(.01,.01);const c=i%4?.05:.5;Cc.push(c,c,c)}for(let i=0;i<nx;i++){const a=o+i*2;I.push(a,a+1,a+2,a+1,a+3,a+2)}
    // side ends
    for(const e of[0,nx])for(let j=0;j<nz;j++){const a=t+e*(nz+1)+j,c=b+e*(nz+1)+j;I.push(a,a+1,c,a+1,c+1,c)}
    const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));G.setAttribute('color',new THREE.Float32BufferAttribute(Cc,3));G.setIndex(I);G.computeVertexNormals();
    const cv=document.createElement('canvas');cv.width=1024;cv.height=384;const c=cv.getContext('2d');c.fillStyle='#c8102e';c.fillRect(0,0,1024,384);c.fillStyle='#0b3d91';c.fillRect(0,0,1024,46);c.fillRect(0,330,1024,54);for(const x of[0,8])c.fillRect(x*1024/9,0,1024/9,384);c.fillStyle='#fff';c.fillRect(0,46,1024,7);c.fillRect(0,323,1024,7);c.fillRect(1024/9-4,46,7,284);c.fillRect(1024*8/9-4,46,7,284);
    // moon and sun
    const star=(x,y,n,r1,r2)=>{c.beginPath();for(let i=0;i<n*2;i++){const a=i*Math.PI/n,r=i%2?r2:r1;c.lineTo(x+Math.sin(a)*r,y-Math.cos(a)*r)}c.closePath();c.fill()};star(652,190,12,84,50);c.beginPath();c.arc(372,168,80,.12,Math.PI-.12);c.arc(372,128,86,Math.PI-.62,.62,true);c.closePath();c.fill();star(372,164,8,44,26);
    const x=c.getImageData(0,0,1024,384);c.strokeStyle='rgba(0,0,0,.22)';c.lineWidth=2;for(let i=1;i<9;i++){c.beginPath();c.moveTo(i*1024/9,0);c.lineTo(i*1024/9,384);c.stroke()}
    const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=4;this.u={br:{value:new THREE.Vector2},t:{value:0}};
    const m=new THREE.MeshStandardMaterial({map:tx,vertexColors:true,side:THREE.DoubleSide,roughness:.75,emissive:0xffffff,emissiveMap:tx,emissiveIntensity:.16});m.onBeforeCompile=s=>{Object.assign(s.uniforms,this.u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec2 br;uniform float t;').replace('#include <begin_vertex>','#include <begin_vertex>\nfloat bk=smoothstep(-.5,-2.,transformed.z);transformed.y-=bk*.75*mix(br.y,br.x,smoothstep(-2.6,2.6,transformed.x));transformed.y+=.03*sin(t*9.+transformed.x*2.+transformed.z*3.)*(.35+bk);')};
    this.can=new THREE.Mesh(G,m);this.can.castShadow=true;this.can.frustumCulled=false;g.add(this.can);
    const L=[],riser=[];for(let i=0;i<=CELLS;i++)for(const[k,vv]of[.05,.3,.56,.8,.99].entries()){if(k===4&&i>1&&i<8&&i!==3&&i!==6)continue;pt(i/CELLS,vv,false,v);const s=i<CELLS/2?-1:1,q=k===4?[s*.42,.62,-.02]:[s*(.2+.02*k),.5,.1-.07*k],my=[v.x*.42+q[0]*.58,q[1]+(v.y-q[1])*.46,v.z*.4+q[2]*.6];L.push(v.x,v.y,v.z,...my,...my,...q);riser.push(s)}
    for(const s of[-1,1])for(const z of[.1,-.1])L.push(s*.22,.5,z,s*.15,.02,z*.4);
    const lg=new THREE.BufferGeometry;lg.setAttribute('position',new THREE.Float32BufferAttribute(L,3));this.lines=new THREE.LineSegments(lg,new THREE.LineBasicMaterial({color:0xd9dce0,transparent:true,opacity:.55}));this.lines.frustumCulled=false;g.add(this.lines);
    const pl=this.pilot=new THREE.Group;const pm=new THREE.Mesh(new THREE.SphereGeometry(.24,12,6,0,6.3,0,1.6),new THREE.MeshStandardMaterial({color:0x0b3d91,side:THREE.DoubleSide,roughness:.8}));pm.rotation.x=-1.4;pm.position.set(0,.12,-1.5);pl.add(pm);const pg=new THREE.BufferGeometry;pg.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,0,.12,-1.5],3));pl.add(new THREE.Line(pg,this.lines.material));pl.position.set(0,UP+.35,-.4);g.add(pl);this.sag=0}
  open(){this.o.visible=true;this.k=0;this.down=0}
  // k: 0 packed .. 1 flying; bl, br = brakes 0..1
  frame(dt,bl,br){if(!this.o.visible)return;this.u.t.value+=dt;if(!this.down){this.k=Math.min(1,this.k+dt/1.15);const k=this.k,e=k<1?1-Math.pow(1-k,2.6)*Math.cos(k*7):1;this.can.scale.set(.12+.88*e,.55+.45*e,.3+.7*e);this.lines.scale.copy(this.can.scale);this.pilot.position.y=UP*(.55+.45*e)+.35;this.pilot.visible=k<.8;   /* the little one that pulled it out folds away once the big one flies */
    this.bL+=(bl-this.bL)*Math.min(1,7*dt);this.bR+=(br-this.bR)*Math.min(1,7*dt);this.u.br.value.set(this.bL,this.bR);return}
    // on the ground: it sinks behind, folds up and is gone
    this.down+=dt;const f=Math.min(1,this.down/1.7),s=f*f*(3-2*f);this.o.rotation.x=1.5*s;this.can.scale.set(1-.45*s,1-.7*s,1-.3*s);this.can.position.y=-UP*(1-.7*s)*0;this.lines.visible=this.down<.7;this.lines.scale.copy(this.can.scale);if(this.down>4.5){this.o.visible=false;this.o.removeFromParent();this.reset()}}
  reset(){this.down=0;this.lines.visible=true;this.can.position.set(0,0,0);this.o.rotation.set(0,0,0);this.o.position.set(0,0,0)}
}
