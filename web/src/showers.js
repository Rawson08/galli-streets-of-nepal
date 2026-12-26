// Showers and thunderstorms as they come at the foot of the hills: a few soft cells of rain are born over the hills in the north, drift over the town with the wind, rain and die.
// Only numbers, no pictures: weather.js asks how it is at a place. A coarse map keeps what is wet. x east, z south, metres, seconds.
export const N=64;const clamp=(x,a,b)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
const FIRST=180;   // nobody gets wet in the first three minutes
export class Showers{
  constructor(b,rnd=Math.random){this.b=b;this.rnd=rnd;this.r_=(a,c)=>a+rnd()*(c-a);this.cells=[];this.map=new Float32Array(N*N);this.back=0;this.damp=false;this.t=0;this.next=this.r_(70,130);this.far=this.r_(5,40);this.a=this.r_(-.45,.45);this.sx=(b.x1-b.x0)/N;this.sz=(b.z1-b.z0)/N;this.version=0}
  // how far from the middle of a cell, 1 = its edge. The same bent circle is drawn by weather.js
  d(c,x,z){let u=(x-c.x)/c.r,v=(z-c.z)/c.r;u+=.13*Math.sin(v*3.1+c.seed);v+=.13*Math.sin(u*2.7+c.seed*1.7);return Math.sqrt(u*u+v*v)}
  rain(x,z){let m=0;for(const c of this.cells){if(c.e<=0)continue;m=Math.max(m,c.k*c.e*(1-sm(.45,1.05,this.d(c,x,z))))}return m*sm(FIRST-15,FIRST+15,this.t)}
  cover(x,z){let m=0;for(const c of this.cells)m=Math.max(m,(c.storm?c.c*(1-sm(.95,2.05,this.d(c,x,z))):.86*c.c*(1-sm(.75,1.6,this.d(c,x,z)))));return m}
  storm(x,z){let m=0;for(const c of this.cells)if(c.storm)m=Math.max(m,c.e*(1-sm(.7,1.35,this.d(c,x,z))));return m}
  // the wind that runs ahead of a storm, weaker inside and behind
  gale(x,z){let m=0;for(const c of this.cells){if(!c.storm)continue;const d=this.d(c,x,z),l=((x-c.x)*c.vx+(z-c.z)*c.vz)/(c.v*c.r);m=Math.max(m,c.c*(1-sm(1.15,2.1,d))*(.35+.65*sm(-.2,.9,l)))}return m}
  // px,pz: about where the player is. near: this one is meant to pass over him, or else well beside him
  born(px,pz,hour,near){const r_=this.r_,b=this.b,late=hour>=14&&hour<21.5,storm=near&&this.rnd()<(late?.45:.14),r=storm?r_(340,450):r_(170,360),v=storm?r_(5,7):r_(4.5,8.5);this.a=clamp(this.a+r_(-.25,.25),-.55,.55);
    const vx=Math.sin(this.a)*v,vz=Math.cos(this.a)*v,off=near?r_(-.5,.5)*r:(this.rnd()<.5?-1:1)*r_(1.7*r+300,1.7*r+900),z=Math.min(b.z0+r_(-150,150),pz-2.2*r-250),T=(pz-z)/vz;
    const c={x:px+off-vx*T,z,vx,vz,v,r,k:storm?1:r_(.38,.72),storm,near,seed:r_(0,6.28),bow:this.rnd()<.35,t:0,e:0,c:0,end:storm?r_(250,600):r_(80,450),die:0};this.cells.push(c);return c}
  step(dt,px,pz,hour=16){this.t+=dt;const C=this.cells;
    if((this.next-=dt)<=0){if(C.length<4){this.next=this.r_(255,425);this.born(px,pz,hour,true)}else this.next=5}
    if((this.far-=dt)<=0){this.far=this.r_(130,330);if(C.length<3)this.born(px,pz,hour,false)}
    for(let i=C.length;i--;){const c=C[i];c.t+=dt;c.x+=c.vx*dt;c.z+=c.vz*dt;const dx=px-c.x,dz=pz-c.z,l=(dx*c.vx+dz*c.vz)/c.v;
      // on its way it bends a little towards somebody who has moved on
      if(c.near&&l>1.6*c.r){const s=(dx*c.vz-dz*c.vx)/c.v,w=clamp((Math.abs(s)-.5*c.r)/200,0,1)*Math.sign(s)*1.3*dt;c.x+=w*c.vz/c.v;c.z-=w*c.vx/c.v}
      if(!c.die&&(c.near?l<-c.r-c.end:c.t>240+c.end)||c.z>this.b.z1+c.r*1.5)c.die=1;
      // first the cloud, then the rain out of it; at the end the other way round
      if(c.die){c.e=Math.max(0,c.e-dt/45);if(c.e<.5)c.c=Math.max(0,c.c-dt/50);if(c.c<=0)C.splice(i,1)}else{c.c=Math.min(1,c.c+dt/40);if(c.c>.6)c.e=Math.min(1,c.e+dt/40)}}
    // the wet map: all of it twice a second, some rows each time
    this.back+=dt*2*N;let row=this.row|0;while(this.back>=1){this.back--;if(row===0){if(!C.length&&!this.damp){this.back=0;break}this.new=false}this.soak(row,.5);row=(row+1)%N;if(row===0){this.damp=this.new;this.version++}}this.row=row}
  soak(j,dt){const M=this.map,z=this.b.z0+(j+.5)*this.sz,o=j*N;for(let i=0;i<N;i++){const r=this.cells.length?this.rain(this.b.x0+(i+.5)*this.sx,z):0,w=M[o+i];if(!r&&!w)continue;const to=r>.03?Math.min(1,.22+1.05*r):0;M[o+i]=to>w?Math.min(to,w+dt*(.012+r*.11)):Math.max(to,w-dt/210);this.new=true}}
  wet(x,z){if(!this.damp&&!this.new)return 0;const u=clamp((x-this.b.x0)/this.sx-.5,0,N-1.001),v=clamp((z-this.b.z0)/this.sz-.5,0,N-1.001),i=u|0,j=v|0,f=u-i,g=v-j,M=this.map,o=j*N+i;return(M[o]*(1-f)+M[o+1]*f)*(1-g)+(M[o+N]*(1-f)+M[o+N+1]*f)*g}
}
