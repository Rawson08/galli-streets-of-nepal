// The clothes shop on Amarpath that one walks into from the street: where it is, its opening in the house, its walls and floor. Small and always there; what one sees and does is wearshop.js, fetched when he comes near.
// The house and the street are real. The shop is made up: its name, its goods and the man who sells them.
const Y0=18.15,H=2.9,T=1.5111;   // floor, height of the room, and where the front looks to (east)
// places in the shop are told in its own measures: x along the front (north is +), z out to the street, 0 = the wall of the house
// the first two of the three bays of the real house, from column to column (tools/wear_bays.mjs measures them)
export const SHOP={x:68.3467,z:-161.737,y:Y0,h:H,a:T,hw:2.9,d:6.1,open:[[-2.82,-.15],[.15,2.81]],top:2.72};
const S=Math.sin(T),C=Math.cos(T);
export const out=(x,z)=>[SHOP.x+C*x+S*z,SHOP.z-S*x+C*z],into=(x,z)=>{x-=SHOP.x;z-=SHOP.z;return[C*x-S*z,S*x+C*z]};
// is this the front of the shop? Nothing else is put before it
export const inWear=(x,z)=>{const[a,b]=into(x,z);return Math.abs(a)<SHOP.hw&&Math.abs(b)<1.2};
// the floor and a step round it: no grass comes up through the tiles
export const onFloor=(x,z)=>{if(Math.abs(x-SHOP.x)>9||Math.abs(z-SHOP.z)>9)return false;const[a,b]=into(x,z);return Math.abs(a)<SHOP.hw+1&&b<1&&b>-SHOP.d-1};
export const wear={open:false,shut:false,part:null,
  in(x,y,z){if(!this.open||y<Y0-.5||y>Y0+H)return false;const[a,b]=into(x,z);return Math.abs(a)<SHOP.hw&&b<.1&&b>-SHOP.d},
  // the floor lies a hand higher than the street, with a step before it
  height(x,z,y,h){if(y!==undefined&&y>Y0+2||Math.abs(x-SHOP.x)>8||Math.abs(z-SHOP.z)>8)return h;const[a,b]=into(x,z);if(Math.abs(a)>=SHOP.hw||b<-SHOP.d-.1||b>.5)return h;return Math.max(h,b>.12?Y0-.13:Y0)},
  // the camera stays under the ceiling
  eye(c,t){if(this.in(t.x,t.y,t.z)&&this.in(c.x,Y0+1,c.z)&&c.y>Y0+H-.18)c.y=Y0+H-.18},
  // the house keeps its outline, with a notch for the room; what is above the room stays one block. sol = things in the room nobody walks through [x0,z0,x1,z1,height]
  walls(W,sol){let t=null,old=null;for(const q of W.near(SHOP.x-3,SHOP.z)){const b=q.polys.find(b=>b&&!b.life&&b.h>5&&b.x0<SHOP.x-4&&b.x1>SHOP.x-.5&&b.x1<SHOP.x+2&&b.z0<SHOP.z&&b.z1>SHOP.z);if(b){t=q;old=b}}if(!old)return false;
    const L=[],poly=(v,lo,hi,o)=>{const X=[],Z=[];for(let i=0;i<v.length;i+=2){X.push(v[i]);Z.push(v[i+1])}L.push({slab:0,own:1,shut:1,y:lo,h:hi-lo,v:Float32Array.from(v),x0:Math.min(...X),x1:Math.max(...X),z0:Math.min(...Z),z1:Math.max(...Z),...o})},v=old.v,n=v.length/2;
    // between which two corners the front lies
    let at=0,m=1e9;for(let i=0;i<n;i++){const j=(i+1)%n,a=into(v[i*2],v[i*2+1]),b=into(v[j*2],v[j*2+1]);if(Math.min(a[0],b[0])<-SHOP.hw&&Math.max(a[0],b[0])>SHOP.hw){const d=Math.abs(a[1])+Math.abs(b[1]);if(d<m){m=d;at=i}}}if(m>1)return false;
    const A=into(v[at*2],v[at*2+1]),s=A[0]<0?-1:1,q=[],w=SHOP.hw,e=SHOP.open[1][1],P=(x,z)=>q.push(...out(x,z));for(let i=0;i<=at;i++)q.push(v[i*2],v[i*2+1]);P(s*e,0);P(s*e,-.24);P(s*w,-.24);P(s*w,-SHOP.d);P(-s*w,-SHOP.d);P(-s*w,-.24);P(-s*e,-.24);P(-s*e,0);for(let i=at+1;i<n;i++)q.push(v[i*2],v[i*2+1]);
    poly(q,old.y,Y0+H);poly([...v],Y0+H+1,old.y+old.h,{up:2,own:old.own});const box=(x0,z0,x1,z1,h,o)=>poly([...out(x0,z0),...out(x1,z0),...out(x1,z1),...out(x0,z1)],Y0,Y0+h,o);
    box(SHOP.open[0][1],-.24,SHOP.open[1][0],0,H);for(const[x0,z0,x1,z1,h]of sol)box(x0,z0,x1,z1,Math.max(h,1.65));this.door=null;if(this.shut){box(-e,-.2,e,-.05,H)}
    this.tile=t;this.old=old;this.L=L;t.polys=t.polys.filter(b=>b!==old).concat(L);return true},
  unwall(){const t=this.tile;if(t&&this.old){const S=new Set(this.L);t.polys=t.polys.filter(b=>!S.has(b));t.polys.push(this.old)}this.tile=this.old=this.L=null}};
// the front of the house, open or closed: every mesh of that tile has both
export const front=(W,on)=>{const t=W.tileAt(SHOP.x,SHOP.z);if(!t)return 0;let n=0;for(const L of[t.far,t.mid,t.near])for(const o of L)if(o.door){n++;o.off[o.door[0]]=on?2:0;o.off[o.door[1]]=on?0:2}return n};
// fetches the shop when he comes near and lets it go when he has left
export class Wear{
  constructor(G){this.G=G;this.t=0;this.st=0;this.board().catch(e=>console.warn('clothes board',e))}
  // the board over both openings: always there, near and far, open or closed
  async board(){const G=this.G,T=G.THREE,w=G.q.low?1024:2048,s=w/2048,F='"Yatra One","Mukta",sans-serif';await Promise.all(['नयाँ','NAYA'].map(t=>document.fonts.load('80px '+F,t).catch(()=>0)));const c=document.createElement('canvas');c.width=w;c.height=w/8;const x=c.getContext('2d'),H=200*s;x.fillStyle='#8c1d2a';x.fillRect(0,0,w,w/8);x.strokeStyle='#fff3d6';x.lineWidth=5*s;x.strokeRect(9*s,9*s,w-18*s,H-18*s);x.textAlign='center';x.textBaseline='middle';
    for(const[t,X,Y,z,f]of[['नयाँ लुगा पसल',560,106,138,'#fff3d6'],['NAYA LUGA PASAL',1450,74,84,'#ffd166'],['Clothes  ·  Topi  ·  Shoes',1450,146,58,'#fff3d6']]){x.font=`${z*s}px ${F}`;x.fillStyle=f;x.fillText(t,X*s,Y*s)}
    const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=G.q.low?2:8;const g=new T.BoxGeometry(5.86,.6,.2),u=g.attributes.uv;for(let i=0;i<u.count;i++)i>>2===4?u.setY(i,1-(1-u.getY(i))*H/(w/8)):u.setXY(i,.5,.01);const m=this.bd=new T.Mesh(g,new T.MeshStandardMaterial({map:t,roughness:.75,emissive:0xffffff,emissiveMap:t,emissiveIntensity:.1}));m.material.userData.now=true;const[a,b]=out(0,1.12);m.position.set(a,SHOP.y+3.05,b);m.rotation.y=SHOP.a;m.updateMatrixWorld(true);m.matrixAutoUpdate=false;m.receiveShadow=true;m.visible=false;G.scene.add(m)}
  tick(dt){wear.part?.tick(dt);if((this.t-=dt)>0)return;this.t=.3;if(this.bd){this.bd.visible=!!this.G.world.tileAt(SHOP.x,SHOP.z)?.far?.length;this.bd.material.emissiveIntensity=.10+.55*(this.G.light?.night||0)}if(!window.__people)return;const p=this.G.player,W=this.G.world,d=Math.hypot(p.pos.x-SHOP.x,p.pos.z-SHOP.z);const ins=this.st===2&&p.mode==='walk'&&this.in(p.pos);if(ins!==this.inside){this.inside=ins;this.G.ui?.fits?.()}/* inside, the boards of the street are not shown (ui.js) */
    if(!this.st&&d<130&&p.v<25&&W.tileAt(SHOP.x,SHOP.z)?.near?.length&&!(this.wait>performance.now())){this.st=1;import('./wearshop.js').then(async m=>{const s=new m.Shop(this.G,wear);await s.build();if(this.st!==1){s.drop();return}if(!wear.walls(W,s.sol)){s.drop();throw Error('no house')}wear.part=s;wear.open=true;this.st=2;s.start()}).catch(e=>{console.warn('clothes shop',e);this.st=0;this.wait=performance.now()+20000})}
    else if(this.st===2&&(d>170||!W.near(SHOP.x-3,SHOP.z).includes(wear.tile)))this.leave()}
  in(q){return wear.in(q.x,q.y+.2,q.z)}
  leave(){wear.open=false;wear.unwall();wear.part?.drop();wear.part=null;this.st=0}
  frame(dt){wear.part?.frame(dt)}
}
