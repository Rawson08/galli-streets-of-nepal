// The walls and parked things close to one place, kept until that place moves: the same questions as world.js, asked of a short list instead of nine whole tiles.
export class Nearby{
  constructor(world,R=16){this.w=world;this.R=R;this.x=this.z=1e9;this.t=0;this.list=[];this.E=new Float32Array(6*512);this.n=0;this.big=[];
    // behaves like the world, but near() gives only what is close
    const L=this.world=Object.create(world);L.near=()=>this.list;
    // the same without anything that can be pushed about (crash.js deals with those)
    this.hard=[];this.recs=[];this.props=[];const S=this.solid=Object.create(world);S.near=()=>this.hard;S.extra=[];S.movers=new Set}
  // call once per step with the place that matters
  at(x,z,dt,R=this.R){this.t-=dt;if(this.t>0&&R<=this.R+.5&&(x-this.x)**2+(z-this.z)**2<9)return this;this.R=R;this.x=x;this.z=z;this.t=.6;const r=R+3.2,w=this.w;let k=0,n=0;this.big.length=0;
    for(const t of w.near(x,z)){const L=this.list[k]||(this.list[k]={polys:[],obj:[],far:null});L.polys.length=L.obj.length=0;L.far=t.far;
      for(const b of t.polys)if(!b){if(!this.told){this.told=1;console.warn('empty wall in tile',t.key,t.polys.indexOf(b),t.polys.length)}}else if(x>b.x0-r&&x<b.x1+r&&z>b.z0-r&&z<b.z1+r){L.polys.push(b);if(b.h<1.5)continue;const v=b.v,top=b.y+b.h+.5;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2){const ax=v[j],az=v[j+1],bx=v[i],bz=v[i+1];if(Math.min(ax,bx)>x+r||Math.max(ax,bx)<x-r||Math.min(az,bz)>z+r||Math.max(az,bz)<z-r)continue;if(n*6+6>this.E.length){const e=new Float32Array(this.E.length*2);e.set(this.E);this.E=e}const o=n++*6,E=this.E;E[o]=ax;E[o+1]=az;E[o+2]=bx;E[o+3]=bz;E[o+4]=top;E[o+5]=b.up===2?b.y-1:b.y-3}}
      for(const q of t.obj){const h=w.obj[q.k].half;if(h&&Math.abs(q.x-x)<r+h[0]&&Math.abs(q.z-z)<r+h[0]){L.obj.push(q);if(h[2]>2&&h[0]>2)this.big.push(q)}}k++}
    this.list.length=k;this.n=n;const C=w.crash;if(C){this.recs.length=this.props.length=0;this.hard.length=k;for(let i=0;i<k;i++){const L=this.list[i],S=this.hard[i]||(this.hard[i]={polys:[],obj:[]});S.polys.length=S.obj.length=0;for(const b of L.polys)if(!b.it||!C.prop(b))S.polys.push(b);else this.props.push(b);for(const o of L.obj)if(!C.light(o))S.obj.push(o);else this.recs.push(o)}C.p.smash?.more(this.props,x,z,r)}return this}
  // how far from the nearest wall
  gap(x,z,y){const E=this.E;let best=9;for(let i=0;i<this.n;i++){const o=i*6;if(y>E[o+4]||y<E[o+5])continue;const ax=E[o],az=E[o+1],ex=E[o+2]-ax,ez=E[o+3]-az,u=Math.max(0,Math.min(1,((x-ax)*ex+(z-az)*ez)/(ex*ex+ez*ez||1))),d=(x-ax-ex*u)**2+(z-az-ez*u)**2;if(d<best*best)best=Math.sqrt(d)}return best}
  // how far a ball of radius r can go from (x,y,z) along a level direction (dx,dz) while climbing s metres per metre, at most H metres
  cast(x,y,z,dx,dz,s,H,r){const E=this.E;let t=H;for(let i=0;i<this.n;i++){const o=i*6,ax=E[o]-x,az=E[o+1]-z,bx=E[o+2]-x,bz=E[o+3]-z,wa=ax*dz-az*dx,wb=bx*dz-bz*dx;if(wa>r&&wb>r||wa<-r&&wb<-r)continue;let ua=ax*dx+az*dz,ub=bx*dx+bz*dz;if(ua<0&&ub<0||ua>t+r&&ub>t+r)continue;
      // the part of this wall that lies in the ball's way
      const d=wb-wa;let k0=0,k1=1;if(Math.abs(d)>1e-6){let p=(-r-wa)/d,q=(r-wa)/d;if(p>q){const h=p;p=q;q=h}k0=Math.max(0,p);k1=Math.min(1,q);if(k0>k1)continue}const u=Math.min(ua+(ub-ua)*k0,ua+(ub-ua)*k1)-r;if(u>=t||Math.max(ua+(ub-ua)*k0,ua+(ub-ua)*k1)<0)continue;const h=y+s*Math.max(u,0);if(h>E[o+4]||h<E[o+5])continue;t=Math.max(0,u)}return t}
}
