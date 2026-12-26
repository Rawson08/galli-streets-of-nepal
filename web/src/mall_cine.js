// The top floor: the foyer with tickets and popcorn, and two halls with rising rows. The film on the screen is made of clips from this game, nothing else.
import {F,X0,X1,Z0,Z1,ST,HZ,HALLS,ROWS} from './mall_plan.js';
import {surface,Kit,O} from './mall_build.js';
import {tube,ball} from './mall_goods.js';
const Y=F[4],TOP=31.6,hex=h=>[(h>>16&255)/255,(h>>8&255)/255,(h&255)/255].map(v=>v**2.2),mul=(c,v)=>c.map(q=>q*v),DARK=[.05,.055,.065],STEEL=[.66,.68,.70],RED=hex(0xa01826),CLOTHS=[hex(0x5e1420),hex(0x3b1019)],BEAM=[.10,.10,.12],SEATW=.58;
const {z0:TZ,p:P,n:N,r:R}=ROWS;
export class Cine{
  constructor(inside,map,THREE){this.I=inside;this.T=THREE;this.map=map;this.h=0;this.t=0;this.seats=[]}
  // the foyer goes into the mesh of its floor
  foyer(k,S){const y=Y,z=HZ+.1,wall=[.135,.028,.045];
    // the wall to the halls, with two dark doorways
    const cut=[X0,HALLS[0].d0,HALLS[0].d1,HALLS[1].d0,HALLS[1].d1,X1];for(let i=0;i<6;i+=2){const a=cut[i],b=cut[i+1],n=Math.max(1,Math.round((b-a)/2.6));S(a,HZ-.1,b,HZ+.1,6);for(let j=0;j<n;j++){const p=a+(b-a)*j/n,q=a+(b-a)*(j+1)/n;k.q([p,y,z],[q,y,z],[q,y+1.1,z],[p,y+1.1,z],'white',mul(wall,.8),0,[.75,.75,1,1]);k.q([p,y+1.1,z],[q,y+1.1,z],[q,TOP,z],[p,TOP,z],'white',mul(wall,1.25),0,[1,1,.85,.85]);k.box(p,y+1.08,z,q,y+1.13,z+.02,hex(0xe0b040),'white','st',1)}}
    HALLS.forEach((H,i)=>{const a=H.d0,b=H.d1;S(a,HZ-.1,b,HZ+.1,6,{y:Y+3.4,h:3});k.q([a,y+2.4,z],[b,y+2.4,z],[b,TOP,z],[a,TOP,z],'white',mul(wall,1.2));for(const x of[a,b])k.box(x-.05,y,HZ-.12,x+.05,y+2.45,z+.05,hex(0xe0b040),'steel','nsew',1);k.box(a-.05,y+2.4,HZ-.12,b+.05,y+2.5,z+.05,hex(0xe0b040),'steel','nsewtb',1);k.plate('s_hall'+(i+1),(a+b)/2,y+2.62,z+.03,1.9,.53,'s',[1.9,1.9,1.9]);
      // a rope beside the way in
      const s=i?1:-1,x=i?b+.35:a-.35;for(const q of[.5,2]){tube(k,x,y,z+q,.14,.14,.02,10,STEEL);tube(k,x,y,z+q,.022,.022,.95,6,hex(0xe0b040),false);ball(k,x,y+.98,z+q,.045,hex(0xe0b040),6,4)}for(let j=0;j<6;j++){const u=j/6,v=(j+1)/6,h=t=>y+.88-.9*t*(1-t),za=z+.5+1.5*u,zb=z+.5+1.5*v;for(const o of[-.02,.02]){const V=[[x+o,h(u)-.03,za],[x+o,h(v)-.03,zb],[x+o,h(v)+.03,zb],[x+o,h(u)+.03,za]];k.q(...(o<0?V:[V[1],V[0],V[3],V[2]]),'white',RED)}}S(x-.08,z+.4,x+.08,z+2.1,1.6);void s});
    // the red carpet to the doors, posters in lit frames
    k.gl=0;k.q([409.4,y+.012,900.6],[414.7,y+.012,900.6],[414.7,y+.012,z],[409.4,y+.012,z],'carpet',[1.5,1.3,1.3]);
    const frame=(n,x,zz,d)=>{const s=d==='s'?1:-1;k.box(x-.68,y+.78,Math.min(zz,zz+s*.06),x+.68,y+2.74,Math.max(zz,zz+s*.06),hex(0xe0b040),'steel','nsewtb',1);k.plate('film'+n,x,y+.84,zz+s*.065,1.24,1.84,d,[1.55,1.55,1.55])};
    [[399.2,2],[401.6,0],[404,3],[406.4,1]].forEach(([x,n])=>frame(n,x,z,'s'));[[417.2,4],[419.6,5],[422,0],[424.4,2]].forEach(([x,n])=>frame(n,x,Z1,'n'));k.plate('board',408.35,y+1.15,z+.02,1.7,1.25,'s',[1.6,1.6,1.6]);
    // popcorn: a counter against the wall to hall 2, with the machine
    const box=(x0,y0,z0,x1,y1,z1,c,f='nsewt',t='white')=>k.box(x0,y+y0,z0,x1,y+y1,z1,c,t,f);box(417.6,.08,891.7,424.4,1.02,892.4,hex(0xc4281d));for(let i=0;i<7;i++)box(417.75+i*.95,.2,892.4,418.2+i*.95,.95,892.41,[.9,.88,.82],'s');box(417.55,1.02,891.65,424.45,1.07,892.45,[.82,.81,.78],'nsewtb');S(417.6,891.7,424.4,892.4,1.8);S(424.3,HZ,424.4,892.4,1.8);
    {const x=419,zz=892;box(x-.45,1.07,zz-.3,x+.45,1.25,zz+.3,RED);box(x-.45,1.95,zz-.3,x+.45,2.2,zz+.3,RED,'nsewtb');k.q([x-.42,y+1.25,zz-.27],[x+.42,y+1.25,zz-.27],[x+.42,y+1.95,zz-.27],[x-.42,y+1.95,zz-.27],'white',[1.8,1.6,1.1]);for(const a of[-.44,.42])for(const b of[-.29,.27])box(x+a,1.25,zz+b,x+a+.02,1.95,zz+b+.02,STEEL,'nsew');for(let i=0;i<46;i++)ball(k,x-.36+(i*.137)%.72,y+1.28+((i*.071)%.2)*(1-Math.abs((i*.137)%.72-.36)),zz-.2+(i*.093)%.44,.04,[1.5,1.38,1.0],5,3);k.plate('s_pop',x,y+2.0,zz+.31,.62,.17,'s',[1.6,1.6,1.6])}
    for(let i=0;i<9;i++){const x=420.2+(i%5)*.2,zz=891.95+(i/5|0)*.2;tube(k,x,y+1.07,zz,.05,.075,.17,8,i%2?[.9,.88,.84]:RED,false);ball(k,x,y+1.24,zz,.07,[1.3,1.2,.9],6,4)}for(let i=0;i<8;i++)tube(k,422+(i%4)*.14,y+1.07,891.95+(i>>2)*.16,.032,.045,.16,7,[hex(0xb3131d),hex(0xff8b1f)][i>>2],true);
    k.sign('pop',421,y+3.0,892.3,3.0,0,2.5);for(let i=0;i<4;i++)k.plate('p'+[1,27,28,13][i],418.6+i*1.5,y+1.6,z+.02,.9,1.2,'s',[1.4,1.4,1.4]);
    // tickets
    box(423.9,.08,896.8,424.6,1.05,901.8,hex(0x1b1d24),'nsew');box(423.85,1.05,896.75,424.65,1.1,901.85,hex(0xe0b040),'nsewtb','steel');S(423.9,896.8,424.6,901.8,1.8);for(const zz of[898,900.4]){box(424.2,1.1,zz-.16,424.5,1.18,zz+.16,DARK);k.q([424.5,y+1.18,zz-.2],[424.5,y+1.18,zz+.2],[424.54,y+1.5,zz+.2],[424.54,y+1.5,zz-.2],'white',DARK);k.q([424.55,y+1.18,zz+.2],[424.55,y+1.18,zz-.2],[424.55,y+1.5,zz-.2],[424.55,y+1.5,zz+.2],'white',[.5,.75,.95])}k.sign('ticket',424.2,y+3.0,899.3,3,1,2.5);
    // benches, a door to the toilets, plants
    for(const x of[418.4,421]){box(x-.9,.36,896.4,x+.9,.46,896.95,RED,'nsewtb');for(const a of[-.8,.7])box(x+a,0,896.5,x+a+.1,.36,896.85,STEEL,'nsew');for(const a of[-.45,.45])this.seats.push([x+a,896.95,y+.46,Math.PI],[x+a,896.4,y+.46,0])}
    k.plate('doors',X0+.02,y,891.8,1.5,2.2,'e',[1.1,1.1,1.1]);k.plate('s_wc',X0+.03,y+2.3,891.8,1.5,.42,'e',[1.5,1.5,1.5]);k.sign('f5',412,y+3.6,900.8,3,0,1.9)}
  *hall(k,H,S){const y=Y,top=TOP,w=(x,z)=>Math.max(.5,1-(z-Z0)/34);let g=k;const a=H.x0,b=H.x1,s=H.s;
    // floor: the front and the way in; then the rows
    const flat=(x0,x1,z0,z1,h,c='carpet',m=1)=>{const n=Math.max(1,Math.round((x1-x0)/2)),o=Math.max(1,Math.round((z1-z0)/2));for(let i=0;i<n;i++)for(let j=0;j<o;j++){const p=x0+(x1-x0)*i/n,q=x0+(x1-x0)*(i+1)/n,u=z0+(z1-z0)*j/o,v=z0+(z1-z0)*(j+1)/o,e=w(p,(u+v)/2)*m;g.q([p,h,v],[q,h,v],[q,h,u],[p,h,u],c,[e,e,e])}};
    flat(a,b,Z0,TZ,y);flat(H.p0,H.p1,TZ,HZ+.1,y);
    for(let i=0;i<N;i++){yield;const z=TZ+i*P,h=y+i*R,e=i===N-1?HZ-.1:z+P;flat(H.r0,H.r1,z,e,h);if(i)g.q([H.r0,h-R,z],[H.r1,h-R,z],[H.r1,h,z],[H.r0,h,z],'carpet',mul([1,1,1],.6));flat(H.a0,H.a1,z+(i?P*.4:0),e,h);if(i){flat(H.a0,H.a1,z,z+P*.4,h-R/2);g.q([H.a0,h-R,z],[H.a1,h-R,z],[H.a1,h-R/2,z],[H.a0,h-R/2,z],'carpet',[.6,.6,.6]);g.q([H.a0,h-R/2,z+P*.4],[H.a1,h-R/2,z+P*.4],[H.a1,h,z+P*.4],[H.a0,h,z+P*.4],'carpet',[.6,.6,.6]);
        // small lamps in the steps
        const x=s>0?H.a1-.35:H.a0+.35;g.q([x-.12,h-R/2+.05,z+P*.4+.004],[x+.12,h-R/2+.05,z+P*.4+.004],[x+.12,h-.04,z+P*.4+.004],[x-.12,h-.04,z+P*.4+.004],'white',[4,3.1,1.6])}
      // seats of this row; the backs keep one from walking through
      const fz=z+P-.62;S(s>0?H.x0:H.r0,z+P-.12,s>0?H.r1:H.x1,z+P,0,{y:h+.8,h:1.2});for(let x=H.r0+.04;x+SEATW<=H.r1+.001;x+=SEATW){const c=mul(RED,(.9+.1*Math.sin(x*7+i)))
        ;g.box(x+.05,h+.3,fz,x+SEATW-.05,h+.46,fz+.5,c,'white','nset',.7);g.box(x+.03,h+.12,fz+.5,x+SEATW-.03,h+1.02,fz+.62,c,'white','nsewt',.6);g.box(x-.03,h,fz+.1,x+.03,h+.64,fz+.52,DARK,'white','nt',.8);this.seats.push([x+SEATW/2,fz,h+.46,0])}}
    // the wall between the rows and the way in
    const wx=s>0?H.r1f:H.r0f;for(let i=0;i<N;i++){const z=TZ+i*P,e=i===N-1?HZ-.1:z+P,h=y+i*R+1.0,x0=Math.min(wx,wx+s*.12),x1=Math.max(wx,wx+s*.12);g.box(x0,y,z,x1,h,e,CLOTHS[0],'white','ewt',.7);g.q([x0,y,z],[x0,h,z],[x1,h,z],[x1,y,z],'white',CLOTHS[1]);g.box(x0-.01,h,z,x1+.01,h+.05,e,DARK,'white','ewt')}S(Math.min(wx,wx+s*.12),TZ,Math.max(wx,wx+s*.12),HZ,6);
    // side walls: panels of cloth, a warm lamp on every second one
    const side=(x,e)=>{for(let j=0;j<8;j++){const z=Z0+.0+(HZ-.1-Z0)*j/8,z2=Z0+(HZ-.1-Z0)*(j+1)/8,c=mul(CLOTHS[j%2],w(0,z)*1.3),V=[[x,y,z],[x,y,z2],[x,top,z2],[x,top,z]];g.q(...(e<0?V:[V[1],V[0],V[3],V[2]]),'white',c,0,[.6,.6,.9,.9]);if(j%2&&j<7){const m=(z+z2)/2,X=x+e*.1;g.box(Math.min(x,X),y+3.4,m-.12,Math.max(x,X),y+3.75,m+.12,[3.2,2.0,.9],'white','nsewtb',1);for(const[dy,hh]of[[3.75,1],[3.4,-1]]){const q=x+e*.012,A=[q,y+dy,m-.1],B=[q,y+dy,m+.1],C=[q,y+dy+hh,m+.55],D=[q,y+dy+hh,m-.55],W=(e<0)===(hh>0)?[A,B,C,D]:[B,A,D,C];g.q(...W,'white',[1.3,.72,.30],0,[1,1,.12,.12])}}}};
    side(H.x0+.02,1);side(H.x1-.02,-1);
    // ceiling, back wall with the window of the projector, the screen's surround
    for(let i=0;i<4;i++)for(let j=0;j<5;j++){const p=a+(b-a)*i/4,q=a+(b-a)*(i+1)/4,u=Z0+(HZ-Z0)*j/5,v=Z0+(HZ-Z0)*(j+1)/5;g.q([p,top,u],[q,top,u],[q,top,v],[p,top,v],'white',mul(BEAM,(i+j)%2?.75:.95))}for(let i=0;i<3;i++)for(let j=0;j<4;j++){const x=a+2.5+i*4.9,z=Z0+4+j*4;g.q([x-.09,top-.01,z-.09],[x+.09,top-.01,z-.09],[x+.09,top-.01,z+.09],[x-.09,top-.01,z+.09],'white',[2.6,1.9,1.1])}
    const back=(p,q,u,v)=>g.q([q,u,HZ-.1],[p,u,HZ-.1],[p,v,HZ-.1],[q,v,HZ-.1],'white',mul(CLOTHS[1],.9));back(a,H.d0,y,top);back(H.d1,b,y,top);back(H.d0,H.d1,y+2.4,top);const mx=(H.r0+H.r1)/2;g.q([mx+.4,top-1.1,HZ-.11],[mx-.4,top-1.1,HZ-.11],[mx-.4,top-.7,HZ-.11],[mx+.4,top-.7,HZ-.11],'white',[3.4,3.5,4]);g.plate('s_exit',(H.d0+H.d1)/2,y+2.5,HZ-.115,1.5,.42,'n',[3.5,3.5,3.5]);
    const c=(a+b)/2,L=c-H.w/2,M=c+H.w/2,B=y+.62,T=B+H.h;g.q([a,y,Z0+.02],[b,y,Z0+.02],[b,B,Z0+.02],[a,B,Z0+.02],'white',mul(DARK,1.2));g.q([a,T,Z0+.02],[b,T,Z0+.02],[b,top,Z0+.02],[a,top,Z0+.02],'white',mul(DARK,.8));g.q([a,B,Z0+.02],[L,B,Z0+.02],[L,T,Z0+.02],[a,T,Z0+.02],'white',mul(DARK,.8));g.q([M,B,Z0+.02],[b,B,Z0+.02],[b,T,Z0+.02],[M,T,Z0+.02],'white',mul(DARK,.8));g.box(L-.2,y,Z0+.05,M+.2,y+.34,Z0+1.0,hex(0x3a2418),'wood','set',.7)}
  async build(S,g,rest){const T=this.T;this.mat=surface(this.map);this.mat.customProgramCacheKey=()=>'mall';this.dim=[];for(const H of HALLS){const k=new Kit(8192);for(const _ of this.hall(k,H,S))await rest();const m=k.mesh(this.mat);this.dim.push(m);g.add(m)}S(411.9,Z0,412.1,HZ,6);
    // the screens: one film for both. Until it runs they show a soft light
    this.scr=new T.MeshBasicMaterial({color:0x222a33,fog:false,toneMapped:false});for(const H of HALLS){const p=new T.PlaneGeometry(H.w,H.h),u=p.attributes.uv,c=16/9/(H.w/H.h);for(let i=0;i<4;i++)u.setY(i,.5+(u.getY(i)-.5)*c);const m=new T.Mesh(p,this.scr);m.position.set((H.x0+H.x1)/2,Y+.62+H.h/2,Z0+.04);m.updateMatrixWorld();m.matrixAutoUpdate=false;this.dim.push(m);g.add(m)}}
  // 0 outside, 1 between the rows: how dark it is where someone is
  at(x,y,z){return y>Y-.3&&z<HZ+.4&&z>Z0-.2?Math.min(1,Math.max(0,(HZ+.4-z)/2)):0}
  film(on){let v=this.v;if(!on){if(v&&!v.paused)v.pause();return}
    if(!v){v=this.v=document.createElement('video');v.muted=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='auto';this.n=Math.random()*4|0;this.bad=0;const next=()=>{this.n=this.n%4+1;v.src=`data/title/t${this.n}_wide.mp4`;v.play().catch(()=>{})};v.onended=next;v.onerror=()=>{if(++this.bad<4)next()};v.onplaying=()=>{if(!this.tex){const t=this.tex=new this.T.VideoTexture(v);t.colorSpace=this.T.SRGBColorSpace;this.scr.map=t;this.scr.color.set(0xffffff);this.scr.needsUpdate=true}};next();return}
    if(v.paused&&!v.ended&&v.readyState>1)v.play().catch(()=>{})}
  frame(c,dt,show){const h=this.h=show?this.at(c.x,c.y,c.z):0;this.t+=dt||.016;for(const m of this.dim)m.visible=show;this.film(show&&c.z<893);
    // the light in the hall follows the film a little
    const t=this.t,f=.5+.28*Math.sin(t*1.7)+.22*Math.sin(t*4.1+1),k=1.15+.45*f;this.mat.color.setRGB(k,k*1.02,k*1.1)}
  drop(){const v=this.v;if(v){v.onended=v.onerror=v.onplaying=null;v.pause();v.removeAttribute('src');v.load();this.v=null}this.tex?.dispose();this.scr?.dispose();this.mat?.dispose()}
}
