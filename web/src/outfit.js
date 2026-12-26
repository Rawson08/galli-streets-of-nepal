// What the player wears besides his clothes: a helmet on motorbikes and scooters, a Dhaka-weave scarf and a small backpack. Hung on the bones, painted on one small canvas.
import * as THREE from 'three';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),v=new THREE.Vector3;
function paint(){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),R=(x,y,w,h,f)=>{g.fillStyle=f;g.fillRect(x,y,w,h)};let s=7;const rnd=()=>(s=s*16807%2147483647)/2147483647;
  // Dhaka weave, top left
  R(0,0,256,256,'#7d1522');const col=['#e9dfc8','#e0912a','#1d1c22','#2f6b52','#c8324a'];for(let y=0;y<8;y++)for(let x=0;x<8;x++){const X=x*32,Y=y*32,k=col[(x*3+y*5)%5];g.fillStyle=k;for(let i=0;i<4;i++){const w=4+i*7;g.fillRect(X+16-w/2,Y+i*4,w,3);g.fillRect(X+16-w/2,Y+28-i*4,w,3)}g.fillStyle=col[(x+y*2+2)%5];g.fillRect(X+13,Y+13,6,6)}for(let i=0;i<256;i+=2)R(0,i,256,1,'rgba(0,0,0,.13)');
  // canvas cloth of the bag, top right
  R(256,0,256,256,'#4c5a3c');for(let i=0;i<9000;i++){const k=rnd();R(256+rnd()*255,rnd()*255,k<.5?3:1,k<.5?1:3,rnd()<.5?'rgba(20,25,12,.22)':'rgba(190,200,150,.12)')}g.strokeStyle='#c9b27a';g.lineWidth=1.5;g.setLineDash([5,4]);for(const y of[40,150,214]){g.beginPath();g.moveTo(256,y);g.lineTo(512,y);g.stroke()}g.setLineDash([]);
  // helmet shell, bottom left: v runs from the crown to the rim
  R(0,256,256,256,'#e8e4da');R(96,256,64,256,'#a81f25');R(88,256,5,256,'#23262b');R(163,256,5,256,'#23262b');R(0,470,256,42,'#1a1c20');g.fillStyle='rgba(60,50,40,.12)';for(let i=0;i<160;i++)g.fillRect(rnd()*256,256+rnd()*250,1+rnd()*5,1);
  R(256,256,128,128,'#6b4427');R(384,256,128,128,'#17181b');R(256,384,128,128,'#b9bcc0');R(384,384,128,128,'#0c1116');
  for(let i=0;i<1200;i++)R(256+rnd()*128,256+rnd()*128,1.5,1.5,rnd()<.5?'rgba(0,0,0,.2)':'rgba(255,220,180,.1)');
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.flipY=false;return t}
// a grid of points, joined into a skin; f(i,j) gives [x,y,z,u,v]
class Geo{constructor(){this.p=[];this.t=[];this.i=[]}
  grid(n,m,f){const b=this.p.length/3;for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){const a=f(i/n,j/m);this.p.push(a[0],a[1],a[2]);this.t.push(a[3],a[4])}for(let j=0;j<m;j++)for(let i=0;i<n;i++){const a=b+j*(n+1)+i;this.i.push(a,a+n+1,a+1,a+1,a+n+1,a+n+2)}return this}
  tube(P,r,u,vv,n=8){const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(...p))),N=14,F=c.computeFrenetFrames(N);return this.grid(n,N,(a,b)=>{const k=Math.round(b*N),o=c.getPointAt(b),w=-a*Math.PI*2,R=typeof r==='function'?r(b):r,x=Math.cos(w)*(R[0]??R),y=Math.sin(w)*(R[1]??R);o.addScaledVector(F.normals[k],x).addScaledVector(F.binormals[k],y);return[o.x,o.y,o.z,u+a*.2,vv+b*.2]})}
  end(){const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(this.t,2));g.setIndex(this.i);g.computeVertexNormals();return g}}
// the main character's colours, for sleeves and hands drawn elsewhere (no gloves: bare hands)
export const LOOK={jacket:0x1f2227,body:0x8f1612,stripe:0xcc8f26,cuff:0x1f2227,glove:0xdf9f67,skin:0xdf9f67,jeans:0x35507f};
// first = true hides everything that would be in the way of a view from the driver's place
export class Outfit{
  constructor(rider){this.r=rider;this.hair=[];rider.o.traverse(o=>{if(o.isMesh&&/opacity/.test(o.material.name))this.hair.push(o)});const j=rider.j,root=rider.o;root.updateWorldMatrix(true,true);const map=paint();
    this.cloth=new THREE.MeshStandardMaterial({map,roughness:.95,side:THREE.DoubleSide});this.hard=new THREE.MeshStandardMaterial({map,roughness:.28,metalness:.05,side:THREE.DoubleSide});this.glass=new THREE.MeshStandardMaterial({color:0x0a0e14,roughness:.08,metalness:.6,transparent:true,opacity:.86,side:THREE.DoubleSide,forceSinglePass:true});
    // everything is modelled in the character's own space (metres, +z ahead, +x left), then hung on a bone
    const inv=new THREE.Matrix4().copy(root.parent.matrixWorld).invert(),at=b=>v.setFromMatrixPosition(b.matrixWorld).applyMatrix4(inv).clone(),H=at(j.head),N=at(j.neck),S=at(j.s2);this.at={H,N,S};
    const hang=(geo,mat,bone)=>{const m=new THREE.Mesh(geo,mat);m.matrixAutoUpdate=false;m.matrix.copy(bone.matrixWorld).invert().multiply(root.parent.matrixWorld);m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;bone.add(m);return m};
    {// helmet: a shell with an opening for the face, a peak, a visor and a chin strap
      const c=[H.x,H.y+.1,H.z+.012],P=Math.PI,rx=.133,ry=.152,rz=.172,g=new Geo,el=(a,e,k=1)=>[c[0]+Math.sin(a)*Math.cos(e)*rx*k,c[1]+Math.sin(e)*ry*k,c[2]+Math.cos(a)*Math.cos(e)*rz*k];
      const rim=a=>{const f=Math.abs(a)/P,s=clamp((f-.32)/.16,0,1),t=s*s*(3-2*s);return .22-t*1.12};   // how low the shell comes: brow in front, jaw at the sides and behind
      g.grid(36,10,(u,w)=>{const a=(u*2-1)*P,e=P/2+(rim(a)-P/2)*w;let[x,y,z]=el(a,e);if(e<-.35){const k=(-.35-e)*.16;x*=1;y-=k*.25}const U=.25+(x-c[0])/rx*.235;return[x,y,z,U,.505+w*.485]});
      g.grid(36,1,(u,w)=>{const a=(u*2-1)*P,e=rim(a),k=1-.1*w,[x,y,z]=el(a,e,k);return[x,y,z,.8+u*.1,.6]});
      g.grid(12,2,(u,w)=>{const a=(u*2-1)*.95,k=1+.36*w*Math.cos(a*1.1),[x,y,z]=el(a,.27,k);return[x,y-.012*w+.012,z,.25+(u-.5)*.36,.93+w*.05]});
      g.tube([[c[0]+.108,c[1]-.09,c[2]-.0],[c[0]+.075,c[1]-.165,c[2]+.02],[c[0],c[1]-.195,c[2]+.035],[c[0]-.075,c[1]-.165,c[2]+.02],[c[0]-.108,c[1]-.09,c[2]]],[.009,.003],.78,.55,5);   /* the strap, on the shell's own mesh */this.helmet=hang(g.end(),this.hard,j.head);const s=new Geo;s.grid(20,6,(u,w)=>{const a=(u*2-1)*1.18,e=.24-w*.78,[x,y,z]=el(a,e,1.035);return[x,y,z,0,0]});this.visor=new THREE.Mesh(s.end(),this.glass);this.visor.frustumCulled=false;this.helmet.add(this.visor);
      this.helmet.visible=false}
    {// scarf: two loose turns around the neck, one end on the chest, one behind that lifts in the wind
      /* twice: dry, and wet as it lies in the river: thin, low, close to neck and chest */const C=[N.x,N.y+.012,N.z+.022],form=m=>{const g=new Geo,q=1-.45*m;for(const[dy,r,k,tilt]of[[0,.098-.010*m,.034*q,.16+.12*m],[.03-.022*m,.088-.008*m,.028*q,-.1+.3*m]])g.grid(22,8,(u,w)=>{const a=u*Math.PI*2,b=-w*Math.PI*2,f=1+.16*Math.sin(a*5+dy*60)+.08*Math.sin(a*11),R=r+Math.cos(b)*k*f;return[C[0]+Math.sin(a)*R*1.06,C[1]+dy-.016*m+Math.sin(b)*k*1.15*f-Math.cos(a)*tilt*.22,C[2]+Math.cos(a)*R,(u*4%1)*.48+.01,w*.24+.01]});
      g.grid(4,8,(u,w)=>[C[0]+.035+(u-.5)*(.085+.03*w)+w*.02,C[1]-.035-.012*m-w*(.3+.03*m),C[2]+.112-.016*m+.028*(1-.5*m)*Math.sin(w*2.6)+.008*Math.sin(u*9),.02+u*.22,.02+w*.46]);return g},g=form(0);this.dry=Float32Array.from(g.p);this.damp=Float32Array.from(form(1).p);this.wet=this.lay=0;this.scarf=hang(g.end(),this.cloth,j.s2);this.scarf.castShadow=false;
      const t=new Geo;t.grid(3,8,(u,w)=>[0,0,0,.26+u*.2,.02+w*.46]);this.tail=hang(t.end(),this.cloth,j.s2);this.tail.castShadow=false;this.C=C;this.wave=0;this.wind=0;this.tailShape(0,0)}
    {// a small sling bag, worn low across the back so that jacket and scarf stay in sight: soft body, flap, pocket, one strap over the right shoulder
      const g=new Geo,x=S.x+.015,y=S.y-.135,z=S.z-.155,sg=(q,p)=>Math.sign(q)*Math.abs(q)**p,tilt=(X,Y,c=Math.cos(.32),n=Math.sin(.32))=>[x+X*c-Y*n,y+X*n+Y*c],box=(cx,cy,cz,w,h,d,k,U,Vv,W=.44)=>g.grid(20,10,(u,t)=>{const a=-u*Math.PI*2,e=(t-.5)*Math.PI,ce=Math.max(0,Math.cos(e))**k,[X,Y]=tilt(cx+sg(Math.sin(a),k)*ce*w,cy+sg(Math.sin(e),k)*h);return[X,Y,cz+sg(Math.cos(a),k)*ce*d,U+Math.abs((u*2+.5)%2-1)*W,Vv+(1-t)*W]});
      box(0,0,z,.135,.085,.052,.42,.53,.03);box(0,-.022,z-.046,.09,.05,.022,.45,.53,.26,.2);box(0,.05,z-.012,.14,.045,.056,.4,.53,.52,.2);
      g.tube([[x+.115,y+.055,z+.02],[x+.17,y+.13,z+.12],[x+.13,y+.16,S.z+.12],[x+.0,y+.235,S.z+.15],[x-.105,y+.36,S.z+.085],[x-.125,y+.405,S.z-.0],[x-.13,y+.3,S.z-.105],[x-.115,y+.0,z+.02]],[.021,.006],.78,.52,6);
      this.bag=hang(g.end(),this.cloth,j.s2)}
    // the parachute pack hangs on the same bone, so it stays on his back however he turns in the air
    this.pack=hang(new THREE.CapsuleGeometry(.13,.2,3,10).scale(1.15,1,.62).translate(S.x,S.y-.02,S.z-.19),new THREE.MeshStandardMaterial({color:0x7d1020,roughness:.8}),j.s2);this.pack.visible=false}
  // the loose end of the scarf: hangs at rest; at speed the wind lifts it more towards the tip, and waves run down it. wet = heavy, on the back
  tailShape(k,t,wet=0){const a=this.tail.geometry.attributes.position,C=this.C;let x=C[0]-.05,y=C[1]+.012-.014*wet,z=C[2]-.108+.012*wet;for(let w=0;w<=8;w++){const l=.047,s=w/8,up=k*(.62+.62*s+(.10+.62*s)*Math.sin(t*10-s*5.2)),dx=k*(.12+.34*s)*Math.sin(t*6.3-s*4.1),tw=.022*k*s*Math.sin(t*8.1-s*3.4);for(let u=0;u<4;u++)a.setXYZ(w*4+u,x+(u/3-.5)*(.085+.03*s)*(1-.25*wet),y+.006*Math.sin(u*2+w)+tw*(u-1.5),z-.004*u*(1-wet));x+=dx*l;y-=Math.cos(up)*l;z-=(Math.sin(up)+(w<3?.42:.12)*(1-k)*(1-.55*wet))*l}a.needsUpdate=true;this.tail.geometry.computeVertexNormals()}
  // out of the water it dries within a quarter of a minute. The shape of the loops is worked out only while that changes
  soak(dt,P){const on=P.swim>.5;this.wet=clamp(this.wet+dt*(on?2.5:-.07),0,1);const m=on||this.wet>.5?Math.min(1,this.wet*2):this.wet*2;if(Math.abs(m-this.lay)<.04&&(m===this.lay||m>0&&m<1))return;this.lay=m;const p=this.scarf.geometry.attributes.position,a=p.array;for(let i=0;i<a.length;i++)a[i]=this.dry[i]+(this.damp[i]-this.dry[i])*m;p.needsUpdate=true;this.scarf.geometry.computeVertexNormals();this.last=1}
  frame(dt,P){const s=P.spec,air=P.mode==='fall'||P.mode==='chute',h=!this.first&&P.G.settings?.helmet!==false&&(!!s&&!!s.two||!!this.always&&!(s&&!s.two));   // always: a helmet won or bought in the garage (jobs/gear.js)
    {const c=!this.first&&!this.noScarf;if(this.scarf.visible!==c)this.scarf.visible=this.tail.visible=c}if(this.helmet.visible!==h){this.helmet.visible=h;for(const o of this.hair)o.visible=!h}const sky=air&&(P.mode==='chute'||P.high>30),b=!this.first&&!sky&&!(s&&!s.two)&&!this.noBag;/* a jump from a bridge or a roof needs no parachute: he keeps his bag */if(this.pack.visible!==sky)this.pack.visible=sky;if(this.bag.visible!==b)this.bag.visible=b;
    {const i=this.r.act.idle,g=P.mode==='walk'&&!P.air&&!P.tumble&&i?-.09*i.getEffectiveWeight():0,o=this.r.o.position;o.y=g?o.y+(g-o.y)*Math.min(1,10*dt):0}   // the standing clip was made for higher shoes
    const w=P.mode==='fall'?1:clamp((Math.abs(P.v)-1.5)/11,0,1)*(s&&!s.two?.2:1);this.wind+=(w-this.wind)*Math.min(1,4*dt);this.wave+=dt*(.5+this.wind);if(!this.noScarf&&!this.first){this.soak(dt,P);if(this.wind>.02||this.last>.02){this.last=this.wind;this.tailShape(Math.min(1,this.wind)*(1-.75*this.lay),this.wave,this.lay)}}}}
