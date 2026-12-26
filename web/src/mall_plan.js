// The department store at Sukkhanagar from the inside: where its floors, stairs, escalators and lift are, how high one stands, what carries one along, and when it is open.
// Small and always there; what one sees is made by mall.js, fetched when he comes near the doors. The plan is ours: nobody has published one. That the escalators and the lift
// are on the left (south) side as one faces the building is known from people in town.
import {pit} from './pit.js';
const D=pit.D,T30=Math.tan(Math.PI/6);
export const F=[4.8,11.3,16.05,20.8,25.55],LEVELS=[D.f,...F],ROOF=32.1,X0=397.2,X1=426.9,Z0=869.6,Z1=907.2,SLAB=.45;
export const DOOR={x:427.2,z0:894.2,z1:897.6,h:3},OUT={x0:393,x1:427.2,z0:869,z1:908,y:4.25,top:32.15};
// one lift shaft from the car park to the top, its door to the north
export const LIFT={x0:398.4,x1:401,z0:904.2,z1:906.6,door:[399.1,400.3],h:2.3};
// stairs: two flights beside each other, up on the east side going south, back on the west side
export const ST={x0:397.2,xm:398.65,x1:400.1,z0:895.2,z1:900.4,end:901.6,front:894};
// escalators: on every storey one up and one down, in two lanes along the south wall. s storey, r rise, x low end, X high end, up, z lane
export const ESC=[];for(let s=0;s<4;s++){const r=F[s+1]-F[s],e=406.2+r/T30;for(const a of[0,1])ESC.push({s,a,r,b:F[s],z:a?904.7:906,x:a?406.2:e,X:a?e:406.2,up:(s%2===0)===(a===0),d:a?1:-1,run:r/T30})}
// the top floor: a wall across at HZ, behind it two halls with ten rows that rise to the back. d door, p way in beside the rows, a stepped aisle, r seats, w h the screen, s side of the way in
export const HZ=889.6,ROWS={z0:876.4,p:1.2,n:10,r:.3},HALLS=[{x0:X0,x1:411.93,d0:410,d1:411.4,p0:409.62,p1:411.93,a0:408.2,a1:409.5,r0:397.7,r1:408.2,r1f:409.5,w:12.4,h:5.1,s:1},{x0:412.07,x1:X1,d0:412.6,d1:414,p0:412.07,p1:414.38,a0:414.5,a1:415.8,r0:415.8,r1:426.4,r0f:414.5,w:12.4,h:5.1,s:-1}];
const tier=(x,z)=>{if(z<ROWS.z0||z>HZ-.1)return 0;const t=(z-ROWS.z0)/ROWS.p,i=Math.min(ROWS.n-1,t|0),f=t-i;for(const h of HALLS){if(x>h.a0&&x<h.a1)return Math.max(0,i-1+Math.min(1,f/.4))*ROWS.r;if(x>Math.min(h.x0,h.r0)&&x<h.a0&&h.s>0||x>=h.a1&&x<h.x1&&h.s<0)return i*ROWS.r}return 0};
export const HALF=.5,FLAT=.7,SPEED=.75;
// openings in the floor of level i (1..4): over the escalators; the stairs have one in every floor
export const HOLES=F.map((_,i)=>[[ST.x0,ST.x1,ST.z0,ST.end],...(i?ESC.filter(e=>e.s===i-1).map(e=>[406.2,i===1&&!e.a?406.2+(F[2]-F[1])/T30:Math.max(e.x,e.X),e.a?904.05:905.35,e.a?905.35:906.65]):[])]);
// the ground the store stands on. Its solid block is away while it is open, so all that puts trees and street things down asks this as well
export const indoors=(x,z)=>x>X0-.1&&x<X1+.1&&z>Z0-.1&&z<Z1+.1;
const inn=(x,z)=>x>X0-.3&&x<X1+.35&&z>Z0-.3&&z<Z1+.3,hole=(i,x,z)=>{for(const h of HOLES[i])if(x>h[0]&&x<h[1]&&z>h[2]&&z<h[3])return true;return false};
const shaft=(x,z)=>x>LIFT.x0&&x<LIFT.x1&&z>LIFT.z0&&z<LIFT.z1+.3,onStairs=(x,z)=>x<ST.x1&&z>ST.z0&&z<ST.end;
const belt=(e,x)=>{const t=(x-e.x)*e.d;return t<-FLAT||t>e.run+FLAT?null:e.b+Math.max(0,Math.min(1,t/e.run))*e.r};
export const mall={open:false,part:null,cabin:D.f,F,
  // is this point inside the building, above the car park?
  in(x,y,z){return this.open&&inn(x,z)&&y>F[0]-.35&&y<ROOF-.2},
  // which floor: 0..4, -1 = car park
  level(y){let i=-1;while(i<4&&y>F[i+1]-.35)i++;return i},
  // the highest place to stand that is not above y; top = what the map and the car park say. All floors, stairs, moving steps and the cabin of the lift are asked the same way
  height(x,z,y,top){if(!this.open||!inn(x,z))return top;if(y===undefined)return x>X1&&(z<DOOR.z0||z>DOOR.z1)?top:F[0];const Y=y+.35;let best=top<Y&&top<F[0]-1?top:-1e3,low=1e3;const at=h=>{if(h<=Y){if(h>best)best=h}else if(h<low)low=h};
    if(shaft(x,z)){at(this.cabin);return best>-900?Math.max(best,this.cabin<=Y?this.cabin:best):this.cabin}
    for(let i=0;i<4;i++)if(!hole(i,x,z))at(F[i]);if(!hole(4,x,z))at(F[4]+(z<HZ?tier(x,z):0));
    if(onStairs(x,z)&&z>ST.z0)for(let i=0;i<5;i++){const a=LEVELS[i],h=(LEVELS[i+1]-a)/2,t=Math.min(1,(z-ST.z0)/(ST.z1-ST.z0));at(x>ST.xm?a+h*t:a+h+h*(1-t))}
    if(z>903.9)for(const e of ESC)if(Math.abs(z-e.z)<.62){const h=belt(e,x);if(h!==null)at(h)}
    return best>-900?best:low<900?low:top},
  // the moving steps under someone's feet: metres a second along x, or 0
  belt(x,y,z){if(!this.open||z<903.9||!inn(x,z))return 0;for(const e of ESC)if(Math.abs(z-e.z)<HALF+.08){const h=belt(e,x);if(h!==null&&Math.abs(h-y)<.3)return(e.up?1:-1)*e.d*SPEED}return 0},
  // stops the camera under ceilings and above floors: it comes as far as the first slab in the way
  eye(c,t){if(!this.open||!this.in(t.x,t.y,t.z)&&!(pit.in(t.x,t.y,t.z)&&onStairs(t.x,t.z)))return;const n=14;let k=1;for(let i=1;i<=n;i++){const u=i/n,x=t.x+(c.x-t.x)*u,y=t.y+(c.y-t.y)*u,z=t.z+(c.z-t.z)*u;let bad=y>ROOF-SLAB-.3;for(let j=0;j<5&&!bad;j++)bad=y>F[j]-SLAB-.2&&y<F[j]+.2+(j===4&&z<HZ?tier(x,z):0)&&!hole(j,x,z);if(bad){k=Math.max(.12,(i-1)/n);break}}if(k<1){c.x=t.x+(c.x-t.x)*k;c.y=t.y+(c.y-t.y)*k;c.z=t.z+(c.z-t.z)*k}},
  // how near: metres from the building, 0 in the car park
  near(x,z){return Math.hypot(Math.max(OUT.x0-x,0,x-OUT.x1),Math.max(OUT.z0-z,0,z-OUT.z1))},
  // ---- walls. While it is open the one solid block of the map gives way to thin walls, floor by floor. A wall stands between the heights lo and hi (hi = top of what blocks him)
  walls(W,sol=[]){let t=null,old=null;for(const q of W.near(410,888)){const b=q.polys.find(b=>b&&b.own&&b.h>20&&Math.abs(b.x0-393)<.6&&Math.abs(b.z1-908)<.6);if(b){t=q;old=b}}if(!old)return false;const L=[],w=(x0,z0,x1,z1,lo,hi,o)=>{const b={own:1,up:2,shut:1,slab:0,it:undefined,y:lo+1,h:hi-lo-1,v:Float32Array.of(x0,z0,x1,z0,x1,z1,x0,z1),x0,x1,z0,z1,...o};L.push(b);return b},A=OUT.y-1,T=OUT.top;
    w(OUT.x0,OUT.z0,X0,OUT.z1,A,T);w(X0,OUT.z0,OUT.x1,Z0,A,T);w(X0,Z1,OUT.x1,OUT.z1,A,T);w(X1,Z0,OUT.x1,DOOR.z0,A,T);w(X1,DOOR.z1,OUT.x1,Z1,A,T);w(X1,DOOR.z0,OUT.x1,DOOR.z1,F[0]+DOOR.h+.2,T);
    L.push({own:1,up:2,slab:0,y:T-.55,h:.55,v:Float32Array.from(old.v),x0:old.x0,x1:old.x1,z0:old.z0,z1:old.z1});
    // posts before the door: people pass, vehicles do not
    for(const z of[894.35,895.45,896.35,897.45])w(428.1,z-.07,428.24,z+.07,OUT.y,OUT.y+1.7);
    w(405.4,906.66,418.3,Z1,F[0],ROOF);   // the strip behind the escalators
    // lift: walls all the way up, a door on every floor
    const q=LIFT;w(X0-.4,q.z0-.12,q.x0,Z1+.3,D.f,ROOF);w(q.x1,q.z0-.12,q.x1+.3,Z1+.3,D.f,ROOF);w(q.x0-.3,q.z1,q.x1+.3,Z1+.3,D.f-.3,ROOF);w(q.x0,q.z0-.12,q.door[0],q.z0+.04,D.f,ROOF);w(q.door[1],q.z0-.12,q.x1,q.z0+.04,D.f,ROOF);
    this.gates=LEVELS.map((y,i)=>{w(q.door[0],q.z0-.12,q.door[1],q.z0+.04,y+q.h,(LEVELS[i+1]??ROOF)-.1);const b=w(q.door[0],q.z0-.12,q.door[1],q.z0+.04,y-.2,y+q.h);b.y0=b.y;return b});
    // stairs: walls round them, one between the flights
    w(ST.x1,ST.z0,ST.x1+.3,ST.end+.3,D.f,ROOF);w(ST.x0-.4,ST.end,ST.x1+.3,ST.end+.3,D.f,ROOF);w(ST.xm-.05,ST.z0,ST.xm+.05,ST.z1,D.f,ROOF);w(ST.x0,ST.z0-.05,ST.xm,ST.z0+.05,D.f-.2,F[0]-1.2);w(ST.xm,ST.z0-.05,ST.x1,ST.z0+.05,F[4]-.2,ROOF);
    // escalators: a side wall each, stepping up with them, closed below where one could not walk under; the edges of the openings
    for(const e of ESC){const n=Math.ceil(e.run/1.1);for(let i=0;i<n;i++){const a=e.run*i/n,b=e.run*(i+1)/n,h0=e.b+e.r*a/e.run,h1=e.b+e.r*b/e.run,x0=Math.min(e.x+e.d*a,e.x+e.d*b),x1=Math.max(e.x+e.d*a,e.x+e.d*b),lo=h0-.9<e.b+2.1?e.b-.2:h0-.9;for(const s of[-1,1]){const z=e.z+s*(HALF+.1);w(x0,z-.06,x1,z+.06,lo,h1+3)}if(h0-.9>=e.b+2.1&&h0-.9-e.r/n<e.b+2.1)w(Math.min(x0,x1)+(e.d>0?0:x1-x0-.1),e.z-HALF,Math.min(x0,x1)+(e.d>0?.1:x1-x0),e.z+HALF,e.b-.2,h0-.9)}
      for(const s of[-1,1]){const z=e.z+s*(HALF+.1);for(const[x,y]of[[e.x-e.d*FLAT,e.b],[e.X,e.b+e.r]])w(Math.min(x,x+e.d*FLAT),z-.06,Math.max(x,x+e.d*FLAT),z+.06,y-.2,y+2.6)}}
    for(const[x0,z0,x1,z1,y,h,o]of sol)w(x0,z0,x1,z1,y-.2,y+h,o);
    for(const[x0,z0,x1,z1,y]of this.rails_())w(x0,z0,x1,z1,y-.2,y+2.2);
    this.tile=t;this.old=old;this.L=L;t.polys=t.polys.filter(b=>b!==old).concat(L);return true},
  // railings round the openings of the floors [x0,z0,x1,z1,floor]; only = of this floor
  rails_(only){const R=[];HOLES.forEach((H,i)=>{for(const h of H.slice(1)){const y=F[i],r=(x0,z0,x1,z1)=>{if(x1-x0>.02&&z1-z0>.02){if(only===undefined||only===i)R.push([x0,z0,x1,z1,y])}};
      // along the outer long side, and across the end where nobody gets on or off
      const north=h[2]<905,e=ESC.find(q=>q.s===i-1&&q.a===(north?1:0)),on=ESC.find(q=>q.s===i&&q.a===e.a);if(north)r(h[0],h[2]-.08,h[1],h[2]);if(e.d>0?!on||Math.abs(on.x-h[0])>.1:!on||Math.abs(on.x-h[1])>.1){const x=e.d>0?h[0]:h[1];r(x-(e.d>0?.08:0),h[2],x+(e.d>0?0:.08),h[3])}}});return R},
  unwall(){const t=this.tile;if(t&&this.old){const S=new Set(this.L);t.polys=t.polys.filter(b=>!S.has(b));t.polys.push(this.old)}this.tile=this.old=this.L=null}};

// fetches the inside when he comes near and lets it go when he has left
export class Mall{
  constructor(G){this.G=G;mall.G=G;this.t=0;this.st=0}
  tick(dt){const p=this.G.player;if(mall.part)mall.part.tick(dt);if((this.t-=dt)>0)return;this.t=.25;if(!window.__people||p.spec?.kind==='heli'&&p.pos.y>60)return;const d=mall.near(p.pos.x,p.pos.z);
    if(!this.st&&d<42&&!(this.wait>performance.now())){this.st=1;import('./mall.js').then(async m=>{const i=new m.Inside(this.G,mall);await i.build();if(this.st!==1){i.drop();return}if(!mall.walls(this.G.world,i.sol)){i.drop();throw Error('no block')}mall.part=i;mall.open=true;i.start();this.st=2;this.G.emit('mall',true)}).catch(e=>{console.warn('mall',e);this.st=0;this.wait=performance.now()+15000})}
    else if(this.st===2&&(d>75||!this.G.world.near(410,888).includes(mall.tile))&&!mall.in(p.pos.x,p.pos.y,p.pos.z)){mall.open=false;mall.unwall();mall.part.drop();mall.part=null;this.st=0;this.G.emit('mall',false)}}
  // a seat or bench close to him: the row in the cinema, a chair in the food court
  seat(P){const L=mall.part?.cine?.seats,p=P.pos;if(!L||!mall.in(p.x,p.y+.3,p.z))return null;let b=null,d=.95;for(const s of L){if(Math.abs(s[2]-p.y-.46)>.25)continue;const n=[Math.sin(s[3]),Math.cos(s[3])],e=Math.hypot(s[0]-n[0]*.3-p.x,s[1]-n[1]*.3-p.z);if(e<d){d=e;b=s}}return b&&{x:b[0],z:b[1],y:b[2],nx:Math.sin(b[3]),nz:Math.cos(b[3]),h:b[3],out:false,g:p.y}}
  get in(){return mall.part}
  get plan(){return mall}
  frame(dt){mall.part?.frame(dt)}
}
