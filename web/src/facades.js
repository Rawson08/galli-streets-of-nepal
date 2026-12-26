// Builds the houses of a tile from short records (tools/export_world.py) on the worker: walls, balconies, shop fronts, windows, roofs, stains.
// A house always looks the same: every choice comes from its seed. Three levels: base (always there), open (windows, doors, shutters, boards), fine (railings, sills, pipes, stains: near only).
// Work frame of a wall, seen from the street: x to the right along the wall, y up from the ground floor, z out of the wall.
export const KIND=['win3','win2','wood2','slide','ribbon','vent','wdoor','sdoor','gdoor','shutter','shopglass','chgate','curtain','jali','gbars','gdiam','gsq','gfan','rtube','rbars','riron','rbal','rjali','clothes','dish','ac','meter','solar'];
const K=Object.fromEntries(KIND.map((n,i)=>[n,i])),S=200;
class Buf{constructor(T,n){this.a=new T(n);this.n=0}room(k){if(this.n+k>this.a.length){const b=new this.a.constructor((this.n+k)*2);b.set(this.a);this.a=b}}done(){return this.a.slice(0,this.n)}}
// uv: 0 = plain wall pieces, 1 = pictures (signs, stains), 2 = parts with depth
class Mesh{constructor(uv,n){this.uv=uv;this.p=new Buf(Int16Array,n*3);this.nr=new Buf(Int8Array,n*4);this.c=new Buf(Uint8Array,n*4);this.i=new Buf(Uint32Array,n*1.5|0);if(uv)this.t=new Buf(Uint16Array,n*2);if(uv===2){this.k=new Buf(Uint8Array,n*4);this.s=new Buf(Uint8Array,n*4)}}
  v(x,y,z,nx,ny,nz,r,g,b,l){const p=this.p,q=this.nr,c=this.c;p.room(3);q.room(4);c.room(4);p.a[p.n++]=x*S;p.a[p.n++]=y*S;p.a[p.n++]=z*S;q.a[q.n++]=nx*127;q.a[q.n++]=ny*127;q.a[q.n++]=nz*127;q.a[q.n++]=0;c.a[c.n++]=r>255?255:r;c.a[c.n++]=g>255?255:g;c.a[c.n++]=b>255?255:b;c.a[c.n++]=l;return p.n/3-1}
  tri(a,b,c){const i=this.i;i.room(3);i.a[i.n++]=a;i.a[i.n++]=b;i.a[i.n++]=c}
  out(){const n=this.p.n/3;if(!n)return null;const o={pos:this.p.done(),nor:this.nr.done(),col:this.c.done(),uv:this.uv?this.t.done():null,ix:n>65535?this.i.done():Uint16Array.from(this.i.a.subarray(0,this.i.n))};if(this.uv===2){o.kind=this.k.done();o.trim=this.s.done()}return o}}
import {bays} from './realshops.js'; import MADE from './boards_made.json';
import {Boards,look,shape} from './boards.js';
// boards of the street survey that say only what is sold (no name could be read), or that stand here a second time: a made-up shop of the same trade gets a name of its own instead. Chosen by name in tools/bake_boards_made.py
const TWICE=new Set(Object.values(MADE.made).flat()),seed0=i=>(i*.377+.21)%1;
let BD=null;   // the boards of this tile
// a made-up board: id = [name, kind], lk = style and colours (boards.js). k = chances that have nothing to do with the house, so the house stays as it was
function made(x0,x1,y0,y1,z,id,lk){const i=pic(G,x0,x1,y0,y1,z,0,0,1,1,shape((x1-x0)/(y1-y0))),c=G.c.a;for(let q=0;q<4;q++){c[(i+q)*4]=id[0];c[(i+q)*4+1]=id[1];c[(i+q)*4+2]=lk}}
let PIPES=[],BUSY=[];   // drainpipes asked for, and what hangs on the walls of the house being built: [x,z,x,z,bottom,top]
const busy=(x0,x1,y0,y1,z=0)=>BUSY.push([X(x0,z),Z(x0,z),X(x1,z),Z(x1,z),oy+y0,oy+y1]);
let B,F,O,C,G,D,inst,low;            // base, fine, openings, cut-outs, boards, stains
let ox,oz,oy,tx,tz,nx,nz,ang;         // the wall being worked on
const WE=[0,0];   // its other end
const wall=(ax,az,bx,bz,y)=>{WE[0]=ax;WE[1]=az;const l=Math.hypot(bx-ax,bz-az)||1;nx=(bz-az)/l;nz=-(bx-ax)/l;ox=bx;oz=bz;tx=nz;tz=-nx;oy=y;ang=Math.atan2(nz,nx);return l};
const X=(x,z)=>ox+tx*x+nx*z,Z=(x,z)=>oz+tz*x+nz*z;
// four corners, anticlockwise from the front; k0,k1 = shade at the lower and upper pair
function quad(m,x0,y0,z0,x1,y1,z1,x2,y2,z2,x3,y3,z3,a,b,c,col,lay,k0=1,k1=k0){const nX=tx*a+nx*c,nZ=tz*a+nz*c,r=col[0],g=col[1],h=col[2],i=m.v(X(x0,z0),oy+y0,Z(x0,z0),nX,b,nZ,r*k0,g*k0,h*k0,lay);m.v(X(x1,z1),oy+y1,Z(x1,z1),nX,b,nZ,r*k0,g*k0,h*k0,lay);m.v(X(x2,z2),oy+y2,Z(x2,z2),nX,b,nZ,r*k1,g*k1,h*k1,lay);m.v(X(x3,z3),oy+y3,Z(x3,z3),nX,b,nZ,r*k1,g*k1,h*k1,lay);m.tri(i,i+1,i+2);m.tri(i,i+2,i+3);return i}
const face=(m,x0,x1,y0,y1,z,col,lay,k0,k1)=>quad(m,x0,y0,z,x1,y0,z,x1,y1,z,x0,y1,z,0,0,1,col,lay,k0,k1);
const FR=1,BK=2,TP=4,BT=8,LT=16,RT=32,ALL=63;
function box(m,x0,x1,y0,y1,z0,z1,f,col,lay,k=1){
  if(f&FR)quad(m,x0,y0,z1,x1,y0,z1,x1,y1,z1,x0,y1,z1,0,0,1,col,lay,k);if(f&BK)quad(m,x1,y0,z0,x0,y0,z0,x0,y1,z0,x1,y1,z0,0,0,-1,col,lay,k);
  if(f&TP)quad(m,x0,y1,z1,x1,y1,z1,x1,y1,z0,x0,y1,z0,0,1,0,col,lay,k);if(f&BT)quad(m,x0,y0,z0,x1,y0,z0,x1,y0,z1,x0,y0,z1,0,-1,0,col,lay,k*.62);
  if(f&RT)quad(m,x1,y0,z1,x1,y0,z0,x1,y1,z0,x1,y1,z1,1,0,0,col,lay,k);if(f&LT)quad(m,x0,y0,z0,x0,y0,z1,x0,y1,z1,x0,y1,z0,-1,0,0,col,lay,k)}
function attr(m,i,k,seed,w,h,trim,b,rep=1){m.k.room(16);m.s.room(16);m.t.room(8);for(let q=0;q<4;q++){const a=m.k,s=m.s;a.a[a.n++]=k;a.a[a.n++]=seed;a.a[a.n++]=w;a.a[a.n++]=h;s.a[s.n++]=trim[0];s.a[s.n++]=trim[1];s.a[s.n++]=trim[2];s.a[s.n++]=b}const t=m.t,u=rep/16*65535;t.a[t.n++]=0;t.a[t.n++]=0;t.a[t.n++]=u;t.a[t.n++]=0;t.a[t.n++]=u;t.a[t.n++]=65535;t.a[t.n++]=0;t.a[t.n++]=65535}
// a window, door or shutter: x,y = lower left of the hole, b = width of the plaster band around it
function hole(k,x,y,w,h,z,tint,seed,trim,b=0,grille=0){busy(x-.13,x+w+.13,y,y+h);const i=face(O,x-b,x+w+b,y-b,y+h+b,z,tint,255);attr(O,i,K[k]|grille<<5,seed,Math.min(255,(w+2*b)*50),Math.min(255,(h+2*b)*50),trim,b*1000,16)}
// a cut-out part between two points of the work frame
function cut(k,x0,z0,x1,z1,y,h,tint,rep=1){const l=Math.hypot(x1-x0,z1-z0)||1,a=-(z1-z0)/l,c=(x1-x0)/l,i=quad(C,x0,y,z0,x1,y,z1,x1,y+h,z1,x0,y+h,z0,a,0,c,tint,255);attr(C,i,K[k],0,0,0,tint,0,rep)}
function pic(m,x0,x1,y0,y1,z,u0,v0,u1,v1,a=255){const i=face(m,x0,x1,y0,y1,z,[255,255,255],a),t=m.t;t.room(8);for(const w of[u0,v1,u1,v1,u1,v0,u0,v0])t.a[t.n++]=w*65535;return i}
const stain=(n,x0,x1,y0,y1,z,a)=>pic(D,x0,x1,y0,y1,z+.012,(n&3)/4+.004,(n>>2)/2+.006,((n&3)+1)/4-.004,((n>>2)+1)/2-.006,a*255);
const put=(kind,x,y,z,s=1,yaw=ang)=>inst.push([kind,X(x,z),oy+y,Z(x,z),yaw,s]);
// for climbing (src/moves/holds.js): kind 0 rim of a roof, 1 balcony, 2 drainpipe, 3 shed; from a to b, n = into the house, depth of the floor behind, top, floor
let GR=[];const grip=(k,x0,x1,z,d,t,f)=>GR.push([k,X(x0,z),Z(x0,z),X(x1,z),Z(x1,z),-nx,-nz,d,t,f]);
const CON=[158,154,146],SHADE=[70,68,64],IRON=[64,74,84];
const HOME=[[214,196,160],[176,196,188],[216,178,154],[200,188,204],[222,208,150],[186,200,168]];   // homes in a long row that were painted
const DOORC=[[120,72,42],[86,124,120],[104,60,36],[70,96,130],[150,96,56],[92,116,78]];   // front doors of long houses
const RAILC=[[58,70,84],[222,222,214],[52,92,74],[104,54,42],[176,180,182],[38,40,44],[196,150,60]];

// the outline pushed out by d[e] on each wall -> pieces {ax,az,bx,bz,e}; e = -1 for the short returns at the ends
function push(V,d){const n=V.length/2,A=[],R=[];for(let i=0;i<n;i++){const p=(i+n-1)%n,q=(i+1)%n,vx=V[i*2],vz=V[i*2+1];let ex=vx-V[p*2],ez=vz-V[p*2+1],fx=V[q*2]-vx,fz=V[q*2+1]-vz;const le=Math.hypot(ex,ez)||1,lf=Math.hypot(fx,fz)||1;ex/=le;ez/=le;fx/=lf;fz/=lf;const dp=d[p],di=d[i],cr=ex*fz-ez*fx,dt=ex*fx+ez*fz,a=[vx+ez*dp,vz-ex*dp],b=[vx+fz*di,vz-fx*di];
    if(!dp&&!di||dt>.985&&Math.abs(dp-di)<.02)A.push([b,b]);else if(dt<=.985&&(dp&&di&&(cr<0||dt>-.35)||cr<0)){const det=ez*-fx+ex*fz,u=vx*ez-vz*ex+dp,w=vx*fz-vz*fx+di,m=[(u*-fx+ex*w)/det,(ez*w-fz*u)/det];if(Math.hypot(m[0]-vx,m[1]-vz)>3)A.push([a,b]);else A.push([m,m])}else A.push([a,b])}
  for(let i=0;i<n;i++){const[a,b]=A[i],c=A[(i+1)%n][0];if(a!==b&&Math.hypot(a[0]-b[0],a[1]-b[1])>.03)R.push({ax:a[0],az:a[1],bx:b[0],bz:b[1],e:-1});const q=(i+1)%n,ex=V[q*2]-V[i*2],ez=V[q*2+1]-V[i*2+1];if((c[0]-b[0])*ex+(c[1]-b[1])*ez<=0)return null;R.push({ax:b[0],az:b[1],bx:c[0],bz:c[1],e:i})}return R}
const flatV=R=>{const o=[];for(const r of R){const n=o.length;if(!n||Math.hypot(o[n-2]-r.ax,o[n-1]-r.az)>.02)o.push(r.ax,r.az)}return o};

function house(H,V,y0,hh,ears,ground){
  BUSY=[];const pipe0=PIPES.length;
  const n=V.length/2,st=H.st,top=hh;let sd=H.seed*7919+17;const R=()=>{sd=Math.imul(sd,1103515245)+12345|0;return(sd>>>8&65535)/65536},pick=a=>a[R()*a.length|0],front=e=>H.cls[e]===1||H.cls[e]===2,com=H.fl&1,par=H.fl>>1&3,hwy=H.fl&64;
  const FIN=[[H.front,0],[H.front,1],[H.front,7],[H.front,0]],SFN=[[H.side,0],[H.side,1],[H.side,7],[H.side,0]],[fc,fl]=FIN[H.ff],[sc,sl0]=SFN[H.fs],band=fl===0&&R()<.4?1+(R()*6|0):0,fL=fl|(band|8)<<4,sL=sl0|((sl0===0?band:0)|8)<<4,sB=sl0|(sl0===0?band:0)<<4,tr=H.trim,ac=H.acc,mul=(c,k)=>[c[0]*k,c[1]*k,c[2]*k],a=H.arch;
  const WT0=pick(a===1||com?['win3','slide','ribbon','win2','win3','slide']:['win3','win2','wood2','win3','slide','win2']),WT=H.win||WT0,wood=WT!=='slide'&&WT!=='ribbon',tint=wood?pick([[120,72,42],[232,230,220],[86,124,120],[150,96,56],[70,96,130],[126,60,46],[214,206,184]]):pick([[70,72,74],[196,198,198],[96,70,50],[44,46,48]]),gr=WT==='ribbon'?0:R()<(com?.55:.85)?1+(R()*4|0):0,sur=R()<.62?.09:0,surC=R()<.6?tr:mul(fc,1.12),dtint=wood?tint:pick([[120,72,42],[104,60,36],[70,96,130]]),rail=pick(['rtube','rbars','rbars','riron','riron','rbal','rbal','rjali','rjali','solid','solid']),railC=rail==='rbal'||rail==='rjali'||rail==='solid'?(R()<.6?tr:mul(fc,1.08)):pick(RAILC);
  const DIM={win3:[1.8,1.42],win2:[1.3,1.42],wood2:[1.3,1.42],slide:[1.8,1.35],ribbon:[2.7,1.6]}[WT],seed=()=>R()*256|0,pots=R();
  // how far upper floors and balconies come out, wall by wall
  const jet=new Float32Array(n),bal=new Float32Array(n),jw=.45+R()*.45,bw=.85+R()*.35,wb=a===0||a===3&&R()<.45||a===2&&R()<.12;let anyJ=0,anyB=0;
  for(let e=0;e<n;e++)if(front(e)&&st>1){const L=H.lim[e];if((a===1||a===4&&R()<.5)&&L>=.35)anyJ=jet[e]=Math.min(jw,L);if(wb&&L>=.55)anyB=bal[e]=Math.min(bw,L)}
  let U=anyJ?push(V,jet):null;if(!U){jet.fill(0);U=push(V,jet)}let Q=anyB?push(V,bal):null;if(!Q)bal.fill(0);if(!U)return;
  const vtx=i=>[V[i*2],V[i*2+1]],E=e=>{const p=vtx(e),q=vtx((e+1)%n);return wall(p[0],p[1],q[0],q[1],y0)};
  // a long front is several homes side by side: a door for each four windows, walls painted in other years, small bathroom windows. Same choice on every floor, short houses keep theirs
  const many=(l,e)=>!com&&l>13?(i,k)=>{const s=Math.sin(H.seed*12.9898+e*7.7+i*78.233+k*37.719)*43758.5453;return s-Math.floor(s)}:null;
  const homes=(l,lg,f)=>{if(!lg)return f(0,l,fc);const nb=Math.max(1,Math.round(l/3)),m=Math.max(1,Math.round(nb/4));for(let g=0;g<m;g++)f(l*g/m,l*(g+1)/m,lg(g,6)<.45&&fl!==7?HOME[lg(g,7)*HOME.length|0]:mul(fc,.80+.30*lg(g,5)))};
  // ---- ground floor
  for(let e=0;e<n;e++){const l=E(e);if(l<.05)continue;const c=H.cls[e],F1=front(e),k1=jet[e]||bal[e]?.62:1;
    if(!F1){const up=top,bare=c===0&&sl0===0&&R()<.7;if(bare){const q=R();face(B,0,l,-1.6,up,0,q<.62?[150,146,138]:q<.85?[170,164,152]:[158,108,88],q<.85?1:7)}else if(sl0!==1||l<3||c===0){face(B,0,l,-1.6,up,0,sc,c===3?sL:sB);side(l,c,e,sl0)}
      else{ // a cement side: each floor was plastered at another time, some floors never, some only painted below
        const q=R(),open=q<.24&&st>1?1+(R()*(st-1)|0):99,paint=q>.86,k0=mul(sc,1);for(let k=0;k<st;k++){const b=k>=open,t=.88+R()*.2,w=(R()-.5)*8,p=paint&&k===0,co=b?[158,108,88]:p?mul(fc,.92):[k0[0]*t+w,k0[1]*t,k0[2]*t-w],la=b?7:p?0:1;face(B,0,l,k?k*3:-1.6,k===st-1?up:k*3+3,0,co,la|(c===3?128:0))}side(l,c,e,open<99?7:1)}
      if(bare)side(l,c,e,sl0);continue}
    const over=jet[e]||bal[e]||(a===5&&st>1&&H.lim[e]>.45?Math.min(.8,H.lim[e])+.1:0);
    if(com&&l>2.3){ // a row of shops: columns, shutters set back, a beam above, a step in front
      const R0=.2,wc=H.real&&H.real.filter(s=>Math.abs((s.x-ox)*nx+(s.z-oz)*nz)<.7).map(s=>[s,(s.x-ox)*tx+(s.z-oz)*tz]).filter(q=>q[1]>-.7&&q[1]<l+.7),real=wc&&wc.length?wc:null,deep=st>1&&l>5.4&&R()<.7&&!(real&&(l-1.2)/real.length<3)?1.2:0,left=R()<.5,x0=deep&&left?deep:0,x1=l-(deep&&!left?deep:0),nb=Math.max(1,Math.round((x1-x0)/3.25),real?Math.min(real.length,Math.floor((x1-x0)/2.1)):0),bay=(x1-x0)/nb,mine=real&&bays(real.map(q=>q[0]),real.map(q=>q[1]),x0,bay,nb),cw=.15,cc=fl===7?CON:R()<.4?tr:fc,cl=fl===7?1:fl;
      face(B,0,l,-1.6,3,-R0,mul(fc,.8),fl,.8,.5);const cols=[];for(let i=0;i<=nb;i++)cols.push(x0+i*bay);if(deep)cols.push(left?0:l);
      for(const x of cols){const p=Math.max(0,x-cw),q=Math.min(l,x+cw);quad(B,p,-1.6,0,q,-1.6,0,q,3,0,p,3,0,0,0,1,cc,cl|(band?band<<4:0),.95,k1);if(p>.01)quad(B,p,-1.6,-R0,p,-1.6,0,p,3,0,p,3,-R0,-1,0,0,cc,cl,.8,k1*.8);if(q<l-.01)quad(B,q,-1.6,0,q,-1.6,-R0,q,3,-R0,q,3,0,1,0,0,cc,cl,.8,k1*.8)}
      box(B,0,l,2.72,3,-R0,.0,FR|BT,cc,cl,k1);
      const g=ground(X(l/2,.5),Z(l/2,.5))-y0,drop=Math.min(1.2,-g);box(F,0,l,-1.6,.015,-R0,.02,FR|TP,CON,1,.9);if(drop>.16){const ns=Math.min(4,Math.ceil(drop/.19)-1);for(let i=0;i<ns;i++)box(F,.0,l,-1.6,-(i+1)*drop/(ns+1),.02,.02+(i+1)*.27,FR|TP|LT|RT,CON,1,.95)}
      if(deep){const x=left?.17:l-deep+.17,w=deep-.34;hole(R()<.5?'chgate':'sdoor',x,.02,w,2.3,-R0+.02,pick(RAILC),seed(),cc);put(3,x,.02,-R0,w);face(F,x,x+w,2.34,2.72,-R0+.015,mul(fc,.9),fl,.6)}
      const zS=over+(bal[e]?.21:.14)/* in front of the beam of the floor above */,sy=over?2.80:2.76,same=R()<.3;let skip=0;
      for(let i=0;i<nb;i++){const x=x0+i*bay+cw,w=bay-2*cw,me=mine&&mine[i],gl=me?(R(),!!me.s.gl):R()<.17,ti=same||R()<.6?ac:pick([[62,104,150],[52,118,88],[168,172,170],[186,190,188],[128,52,42],[54,84,120],[150,110,60],[96,130,150]]);hole(gl?'shopglass':'shutter',x,.02,w,2.7,-R0+.02,gl?[196,198,198]:me&&me.s.sc||ti,seed(),cc);put(gl?6:4,x,.02,-R0,w/3);
        if(me){if(me.n){const sw=me.n*bay-.12,h=Math.min(.78,Math.max(.46,sw/6.5)),X0=x0+i*bay+.06,al=me.s.k+21,b=TWICE.has(me.s.b)&&me.s.g>=0||me.s.b>=0&&BD.real.has(me.s.b)?-2:me.s.b,own=b===-2&&BD.shop(.5,hwy,undefined,me.s.k>=0?me.s.k:undefined);if(own){box(F,X0-.03,X0+sw+.03,sy-.03,sy+h+.03,over,zS-.005,ALL&~BK,[44,44,46],1);made(X0,X0+sw,sy,sy+h,zS-.04,own,look(.1,seed0(i),.4))}else if(BD.real.add(b),b<0)pic(G,X0+sw/2,X0+sw/2+.01,sy,sy+.01,-.1,0,0,.0001,.0001,al);else{box(F,X0-.03,X0+sw+.03,sy-.03,sy+h+.03,over,zS-.005,ALL&~BK,[44,44,46],1);pic(G,X0,X0+sw,sy,sy+h,zS-.04,(b%5+.005)/5,(b/5|0)/84+.0003,(b%5+.995)/5,((b/5|0)+1)/84-.0003,al)}}skip=0;continue}
        if(skip-->0)continue;const r=R();if(r<.13)continue;const two=r>.86&&i<nb-1&&!(mine&&mine[i+1]),sw=(two?2:1)*bay-.12,h=Math.min(.78,Math.max(.46,sw/6)),s=R();skip=two?1:0;const X0=x0+i*bay+.06,u1=R(),u2=R(),id=BD.shop(s,hwy);if(!id)continue;box(F,X0-.03,X0+sw+.03,sy-.03,sy+h+.03,over,zS-.005,ALL&~BK,[44,44,46],1);made(X0,X0+sw,sy,sy+h,zS-.04,id,look(u1,u2,(u1*97+u2*31)%1))}
      if(!over&&R()<.4){const c=pick([[60,104,170],[186,58,48],[70,128,88],[176,180,182],[206,196,170],[208,120,50]]),d=.9+R()*.4,la=R()<.55?9:0,x=x0+.05,w=(R()<.5?x1-x0:Math.min(x1-x0,bay))-.1;busy(x,x+w,2.2,2.8);for(const s of[1,-1])s>0?quad(F,x,2.36,d,x+w,2.36,d,x+w,2.74,.02,x,2.74,.02,0,.94,.33,c,la):quad(F,x+w,2.36,d,x,2.36,d,x,2.74,.02,x+w,2.74,.02,0,-.94,-.33,mul(c,.6),la);quad(F,x,2.22,d,x+w,2.22,d,x+w,2.36,d,x,2.36,d,0,0,1,c,la);for(const q of[x+.05,x+w-.05])box(F,q-.02,q+.02,2.3,2.72,.02,.05,FR|LT|RT,IRON,1)}
      if(R()<.5)hang('meter',R()<.5?.0:l-.3,1.5,.3,.42,.02,[210,210,205]);
    }else{ // somebody's front door, windows beside it
      const nb=Math.max(1,Math.round(l/3)),bay=l/nb,dr=nb>1?R()*nb|0:0,lg=many(l,e);homes(l,lg,(p,q,c)=>face(B,p,q,-1.6,3,0,c,fL&~(bal[e]||jet[e]?128:0),1,k1));let done=0;
      for(let i=0;i<nb;i++){const c=(i+.5)*bay,b1=lg?lg(i,1):1;if((lg?i%4===(lg(0,9)*4|0):i===dr)&&l>1.2){const g=ground(X(c,.4),Z(c,.4))-y0,w=Math.min(1.05,l-.2),kd=R()<.5?'sdoor':R()<.6?'wdoor':'gdoor',xd=l>3&&nb===1?.4:c-w/2;hole(kd,xd,.03,w,2.15,.01,kd==='sdoor'?pick(RAILC):lg?DOORC[lg(i,3)*DOORC.length|0]:dtint,seed(),surC,sur);put(kd==='sdoor'?2:3,xd,.03,0,w);if(g<-.12){const ns=Math.min(5,Math.ceil(-g/.19));for(let q=0;q<ns;q++)box(F,xd-.25,xd+w+.25,-1.6,-q*-g/ns,0,.3+q*.26,FR|TP|LT|RT,CON,1);/* a place to sit, one step up: see people.js (climbing passes over rows below 0) */if(ns>1){const x=xd+w*.3,z=.16+(ns-2)*.26;GR.push([-2,X(x,z),Z(x,z),X(x,z),Z(x,z),nx,nz,0,oy-(ns-2)*-g/ns,oy+g])}}if(!k1||k1===1)box(F,xd-.3,xd+w+.3,2.42,2.5,0,.6,ALL&~BK,tr,1);if(l>3&&nb===1&&l-xd-w>1.7)win(xd+w+.35,.9,Math.min(DIM[0],l-xd-w-.7),0,1,3);if(R()<.4)hang('meter',xd+w+.12,1.5,.5,.5,.01,[200,200,196]);done=1}else if(b1<.06);else if(b1<.24)hole('vent',c-.33,1.75,.66,.55,.01,[205,205,200],seed(),surC,0);else if(bay>1.5){const w=Math.min(DIM[0]*(b1<.6?.74:1),bay-.7);win(c-w/2,.9,w,0,1,3)}}
      foot(l)}}
  // ---- upper floors
  if(st>1){for(const u of U){const l=wall(u.ax,u.az,u.bx,u.bz,y0),e=u.e;if(l<.05)continue;if(e<0){face(B,0,l,3,top,0,fc,fl,.92);continue}if(!front(e))continue;
      const nb=Math.max(1,Math.round(l/(WT==='ribbon'?3.2:3.05))),bay=l/nb,b=bal[e],dj=jet[e];if(a===4&&l>4){glass(l,nb,bay);continue}
      const boxed=a===5&&H.lim[e]>.45?Math.min(.8,H.lim[e]):0,odd=R()*2|0,vary=R(),lg=many(l,e);
      for(let k=1;k<st;k++){const y=k*3;homes(l,lg,(p,q,c)=>face(B,p,q,y,y+3,0,c,fL,b?.86:1,b||k<st-1&&b?.6:.97));
        if(!b)box(B,0,l,y-.11,y+.13,0,.055,FR|TP|BT,H.ff===2?CON:tr,1);
        for(let i=0;i<nb;i++){const c=(i+.5)*bay,x0=i*bay;
          if(b){ // the door onto the balcony, a window next to it
            const w=.95,ww=Math.min(DIM[0],bay-w-.75),two=ww>.95,lf=(i+odd)&1,xd=two?(lf?x0+.25:x0+bay-.25-w):c-w/2;
            if(two||(i+odd)&1||nb===1){hole(vary<.5?'gdoor':'wdoor',xd,y+.08,w,2.15,.01,dtint,seed(),surC,sur);if(two)win(lf?xd+w+.3:x0+.22,y+.85,ww,k,0,0)}else{const w2=Math.min(DIM[0],bay-.7);win(c-w2/2,y+.85,w2,k,0,0)}continue}
          if(boxed&&bay>2.3){if((i+odd)&1){if(k===1)built(x0+.15,x0+bay-.15,boxed)}else balcony(x0+.12,x0+bay-.12,y,Math.min(boxed+.1,H.lim[e]));
            if((i+odd)&1){oy=y0;const w=Math.min(DIM[0],bay-.8);shift(boxed,()=>win(c-w/2,y+.85,w,k,0,2))}else hole(vary<.5?'gdoor':'wdoor',c-.5,y+.08,.95,2.15,.01,dtint,seed(),surC,sur);continue}
          if(a===2&&(k>1||!com)&&vary<.6&&bay>2.6&&H.lim[e]>.6&&(i+odd)%3===0){balcony(x0+.2,x0+bay-.2,y,Math.min(.95,H.lim[e]));hole('gdoor',c-.48,y+.08,.95,2.15,.01,dtint,seed(),surC,sur);continue}
          if(bay<1.35)continue;const b2=lg?lg(i,2):1;if(b2<.05)continue;if(b2<.20){hole('vent',c-.33,y+1.7,.66,.55,.01,[205,205,200],seed(),surC,0);continue}const w=Math.min(DIM[0]*(b2<.48?.74:1),bay-(WT==='ribbon'?.35:.75));win(c-w/2,y+.85,w,k,!dj,1);if(com&&k>1&&R()<.25)acu(x0+.05,y+.3)}}
      // columns that show: brick frames, or painted piers on built-out fronts
      if(H.ff===2||a===3||a===1&&vary<.65||a===0&&vary<.25){const pc=H.ff===2||a===3?CON:tr,z=.07;for(let i=0;i<=nb;i++){const x=Math.min(l-.15,Math.max(.15,i*bay));box(B,x-.15,x+.15,3.12,top,0,z,FR|LT|RT,pc,1)}}
      if(a===1&&vary<.28&&!low)for(let k=1;k<st;k++)for(let i=0;i<nb;i++){const c=(i+.5)*bay,y=k*3+2.62,q=Math.min(1.1,bay*.36);quad(F,c-q,y-.24,.03,c,y+.06,.03,c,y+.17,.03,c-q,y-.13,.03,0,0,1,mul(tr,.8),1);quad(F,c,y+.06,.03,c+q,y-.24,.03,c+q,y-.13,.03,c,y+.17,.03,0,0,1,mul(tr,.8),1)}
      if(!b&&R()<.7){const w=Math.min(l,4+R()*3),x=R()*(l-w);stain(R()*3|0,x,x+w,top-2-R()*2,top+.02,.0,.75)}
      pipe(R()<.5?.12:l-.12,b||dj,com&&l>2.3?Math.max(1,Math.round(l/3.25)):0)}
    // built-out floors: what you see from below
    if(anyJ)for(const u of U){const e=u.e;if(e<0||!jet[e])continue;const p=vtx(e),q=vtx((e+1)%n);wall(p[0],p[1],q[0],q[1],y0);slab(p,q,[u.ax,u.az],[u.bx,u.bz],3,-1,mul(fc,.55),1)}
    if(Q){const roofed=R()<.75;for(let k=1;k<=st;k++){if(k===st&&!roofed)break;const y=k*3-(k===st?.14:0);for(const u of Q){const e=u.e,l=wall(u.ax,u.az,u.bx,u.bz,y0);if(e>=0&&!bal[e])continue;const len=l;grip(1,0,l,0,e<0?0:bal[e],y0+y+(k===st?.14:rail==='solid'?.86:rail==='rbal'||rail==='rjali'?.95:.99),y0+y+(k===st?.14:.02));face(B,0,l,y-.14,y+(k===st?.14:.02),0,rail==='solid'?railC:tr,1);
          if(k<st){if(rail==='solid'){box(B,0,l,y,y+.86,-.1,0,FR|BK|TP,railC,H.ff===2&&R()<.4?7:0);if(k===1||R()<.5)stain(R()*3|0,0,Math.min(l,5),y-.1,y+.8,0,.6)}else{const h=rail==='rbal'||rail==='rjali'?.88:.95,z=-.06;cut(rail,.02,z,l-.02,z,y+.02,h,railC,Math.max(1,Math.round(l/2.5)));if(rail==='rbal'||rail==='rjali')box(F,0,l,y+.86,y+.95,-.14,.02,FR|BK|TP|BT,railC,0);else box(F,0,l,y+.94,y+.99,-.085,-.035,FR|BK|TP,railC,1)}
            if(e>=0&&l>2.4){const c=Math.max(1,Math.floor(l/2.6));for(let i=0;i<c;i++)put(7,(i+.5)*l/c-1.25,y,-.88)}
            if(H.lim[e]!==undefined&&l>3&&R()<.5)for(let x=.0;x<=l;x+=l/Math.max(1,Math.round(l/3.1)))box(F,Math.min(l-.18,Math.max(.02,x-.08)),Math.min(l-.02,Math.max(.18,x+.08)),y+.02,y+2.86,-.2,-.04,FR|BK|LT|RT,fc,fl===7?1:fl,.95)}}
        for(let i=0;i<n;i++){const u=Q.find(q=>q.e===i);if(!u||!bal[i])continue;const p=vtx(i),q=vtx((i+1)%n);wall(p[0],p[1],q[0],q[1],y0);slab(p,q,[u.ax,u.az],[u.bx,u.bz],y+.02,1,CON,1);slab(p,q,[u.ax,u.az],[u.bx,u.bz],y-.14,-1,mul(CON,.55),1)}}}}
  // ---- roof
  const top0=flatV(U),rf=H.roof,T=ears(top0),yT=y0+top;{const base=B.p.n/3;for(let i=0;i<top0.length;i+=2)B.v(top0[i],yT,top0[i+1],0,1,0,rf[0],rf[1],rf[2],1);for(let k=0;k<T.length;k+=3)B.tri(base+T[k],base+T[k+2],base+T[k+1])}
  const unf=H.fl&16,ps=par===0?0:unf?0:R()<.62?1:R()<.5?2:3,ph=par===0||unf?.14:ps===1?.75+R()*.2:.22,pc=R()<.5?sc:R()<.5?tr:fc;
  for(const u of U){const l=wall(u.ax,u.az,u.bx,u.bz,yT),e=u.e,f=e<0||front(e);if(l<.1)continue;const h=par===1&&!f?.14:ph,c=f?(e<0?fc:R()<.75?fc:pc):sc,la=f?fl:sl0;if(f&&e>=0&&a!==4&&!bal[e])box(B,-.04,l+.04,-.16,.05,0,.16,FR|TP|BT|LT|RT,H.ff===2?CON:tr,1);box(B,0,l,0,h,-.13,0,FR|BK|TP|LT|RT,c,la);u.g=GR.length;grip(0,0,l,0,e<0?0:jet[e],yT+Math.max(h,a===4&&f&&l>4&&st>1?.95:0,!(par===1&&!f)?ps===2?.9:ps===3?1:0:0),yT);
    if(!(par===1&&!f)&&ps===2)cut('rjali',.02,-.065,l-.02,-.065,.2,.7,tr,Math.max(1,Math.round(l/2.5)));if(!(par===1&&!f)&&ps===3)cut(R()<.5?'rtube':'rbars',.02,-.065,l-.02,-.065,.2,.8,railC[0]>150?IRON:railC,Math.max(1,Math.round(l/2.5)))}
  if(unf&&hh>3)frame();else if(!H.can&&R()<.1&&T.length>5)shed();
  // a pipe that has no place on a front with balconies may go down a side of the house instead
  {const L=PIPES.slice(pipe0),q=L.find(p=>p.off);if(q&&!L.some(p=>!p.off)){let b=0;for(let e=0;e<n;e++){if(jet[e]||bal[e]||H.cls[e]===0)continue;const l=E(e);if(l>1.2&&l>b){b=l;Object.assign(q,{off:0,x:.3,nb:front(e)&&com?Math.max(1,Math.round(l/3.25)):0,l,w:[ox,oz,tx,tz,nx,nz,ang]})}}}}

  // ---- pieces
  function shift(d,f){ox+=nx*d;oz+=nz*d;f();ox-=nx*d;oz-=nz*d}
  function win(x,y,w,k,life,shade){const t=WT==='win3'&&w<1.45?'win2':WT==='ribbon'&&w<1.9?'slide':WT,h=DIM[1];hole(t,x,y,w,h,.01,tint,seed(),surC,sur,k<1?gr||1:gr);if(life)put(t==='wood2'?1:0,x,y,0,w/1.6);
    if(shade&&(a!==1||WT!=='ribbon'))box(F,x-.16,x+w+.16,y+h+.10,y+h+.17,0,shade===1?.45:.38,ALL&~BK,H.ff===2?CON:tr,1);box(F,x-.1,x+w+.1,y-.09,y-.02,0,.09,ALL&~BK,H.ff===2?CON:tr,1);
    if(R()<.55)stain(R()*3|0,x-.15,x+w+.15,y-.12-.7-R()*.7,y-.08,0,.5+R()*.45)}
  function side(l,c,e,sl){const s=R();let ad=null;const bm=Math.max(1,Math.floor(l/(3.2+s*1.6))),gap=()=>Math.max(.15,Math.min(l-.4,Math.round(R()*bm)*l/bm));   // gap = a place between two columns of windows
    // an advert painted straight on the wall, above the reach of hands
    if(c===3&&l>5&&st>1&&R()<(com||hwy?.32:.12)){const w=Math.min(l-1,3.8+R()*1.6,(top-3.9)*1.23),h=w*.8125;if(w>2.6){const x=.5+R()*(l-1-w),y=3.45,i=R(),id=BD.ad();if(id){ad=[x,x+w,y,y+h];busy(x,x+w,y,y+h);made(x,x+w,y,y+h,.002,id,look(i<.6?.5:.6,i*7%1,i*13%1))}stain(R()*3|0,x,x+w,y+h*(.2+R()*.4),y+h,.05,.35+R()*.35);if(R()<.6){const q=.8+R()*1.2,X=x+R()*(w-q),Y=y+R()*Math.max(0,h-q);stain(R()<.6?4:7,X,X+q,Y,Y+q*.9,.05,.3+R()*.3)}}}
    const hid=(x,y)=>ad&&x>ad[0]-.9&&x<ad[1]+.9&&y+2.5>ad[2]&&y+.6<ad[3];if(c===3&&l>2.2){const m=Math.max(1,Math.floor(l/(3.2+s*1.6))),bay=l/m,small=s>.72;for(let i=0;i<m;i++){if(R()<.3)continue;const x=(i+.5)*bay,g=R()<.22;for(let k=0;k<st;k++){if(R()<.1||k===0&&R()<.35)continue;const y=k*3;if(hid(x,y))continue;if(g||small&&i%2){hole('vent',x-.33,y+1.75,.66,.55,.01,[205,205,200],seed(),sc,0);if(R()<.5)stain(R()*3|0,x-.35,x+.4,y+.6,y+1.72,0,.8)}else{const w=Math.min(1.25,bay-.6);if(w>.6){hole(wood?'win2':'slide',x-w/2,y+.9,w,1.35,.01,tint,seed(),surC,0,k===0?gr||1:gr);if(k===0)put(0,x-w/2,y+.9,0,w/1.6);box(F,x-w/2-.12,x+w/2+.12,y+2.34,y+2.41,0,.36,ALL&~BK,CON,1);if(R()<.5)stain(R()*3|0,x-w/2-.1,x+w/2+.1,y-.2,y+.88,0,.7)}}}}}
      else if(c===4&&l>3&&s<.5)for(let k=0;k<st;k++)hole('vent',l*(.3+s*.8),k*3+1.8,.62,.5,.01,[205,205,200],seed(),sc,0);
    if(c===0)return;if(H.fs!==0||H.ff===2)for(let k=1;k<st;k++)box(F,0,l,k*3-.14,k*3+.1,0,.03,FR|TP,CON,1);if(sl===7)for(const x of[.13,l-.13])box(F,x-.13,x+.13,-1.6,top,0,.03,FR|LT|RT,CON,1);
    if(l>2){const w=Math.min(l,3+R()*4),x=R()*(l-w);stain(R()*3|0,x,x+w,top-1.5-R()*Math.min(5,top-1.6),top,0,.6+R()*.4);if(R()<.35){const q=1+R()*1.4,z=R()*Math.max(0,l-q),y=.3+R()*Math.max(0,top-3);stain(sl0?7:4,z,z+q,y,y+q*.9,0,.9)}if(l>5)for(let i=0;i<2;i++)if(R()<.6){const w=1.6+R()*2.2,x=R()*(l-w),y=Math.max(3,3*(1+(R()*st|0)))-.1;if(y<top)stain(R()*3|0,x,x+w,y-1.2-R()*1.6,y,0,.45+R()*.4)}if(l>4.6&&R()<.2){const z=Math.max(0,Math.min(l-1.2,gap()-.6));stain(5,z,z+1.2,1.4,3.2,0,.7)}}if(R()<.5){let x=gap();if(ad&&x>ad[0]-.1&&x<ad[1]+.1)x=ad[1]+.2;const p=pipe(x,0);if(c===3&&l>7&&R()<.6&&x+.24<l&&!(ad&&x<ad[0]&&x+.24>ad[0]))pipe(x+.17,0,0,p)}foot(l)}
  function foot(l){for(let x=0;x<l-.8;x+=3.2){const q=Math.min(l,x+3.2),g=Math.max(-1.5,Math.min(.6,ground(X((x+q)/2,.3),Z((x+q)/2,.3))-y0));stain(3,x,q,Math.min(-.4,g-.35),g+.95+R()*.6,0,.55)}}
  // a drainpipe is only asked for here; it gets its place in pipes(), where somebody can also climb it. off = a wall whose upper floors stand out, nb = shop columns, twin = the one it stands beside
  function pipe(x,off,nb,twin){if(low&&R()<.5)return;const c=pick([[176,176,170],[88,90,92],[150,96,70]]);const q={x,off,c,nb,twin,l:Math.hypot(ox-WE[0],oz-WE[1]),y0,top,busy:BUSY,w:[ox,oz,tx,tz,nx,nz,ang]};PIPES.push(q);return q}
  function hang(k,x,y,w,h,z,t){busy(x,x+w,y,y+h);cut(k,x,z+.1,x+w,z+.1,y,h,t);box(F,x+.02,x+w-.02,y+.04,y+h-.06,z,z+.09,TP|LT|RT|BT,[120,122,120],1)}
  function acu(x,y){busy(x,x+.82,y,y+.56);box(F,x,x+.82,y,y+.56,.06,.36,ALL&~BK,[206,206,200],1);cut('ac',x,.365,x+.82,.365,y,.56,[235,235,230]);box(F,x+.05,x+.1,y-.12,y,0,.4,FR|LT|RT,IRON,1);box(F,x+.7,x+.75,y-.12,y,0,.4,FR|LT|RT,IRON,1);stain(2,x+.1,x+.7,y-1.5,y-.02,0,.8)}
  function slab(p,q,r,s,y,up,col,lay){const m=B,i=m.v(p[0],oy+y,p[1],0,up,0,...col,lay);m.v(q[0],oy+y,q[1],0,up,0,...col,lay);m.v(s[0],oy+y,s[1],0,up,0,...col,lay);m.v(r[0],oy+y,r[1],0,up,0,...col,lay);if(up>0){m.tri(i,i+1,i+2);m.tri(i,i+2,i+3)}else{m.tri(i,i+2,i+1);m.tri(i,i+3,i+2)}}
  function built(x0,x1,d){busy(x0,x1,2.8,top);box(B,x0,x1,2.86,top,0,d,FR|LT|RT|BT,mul(fc,1.05),fl);for(let k=1;k<st;k++)box(B,x0-.02,x1+.02,k*3-.12,k*3+.1,0,d+.04,FR|LT|RT|TP|BT,tr,1);box(B,x0-.05,x1+.05,top-.1,top+.02,0,d+.1,ALL&~BK,tr,1)}
  function balcony(x0,x1,y,d){busy(x0,x1,y,y+1);grip(1,x0,x1,d,d,oy+y+(rail==='solid'?.85:.98),oy+y+.02);box(B,x0,x1,y-.14,y+.02,0,d,ALL&~BK,rail==='solid'?railC:tr,1);if(rail==='solid'){box(B,x0,x1,y,y+.85,d-.1,d,FR|BK|TP,railC,0);box(B,x0,x0+.1,y,y+.85,0,d,LT|RT|TP,railC,0);box(B,x1-.1,x1,y,y+.85,0,d,LT|RT|TP,railC,0)}else{const r=Math.max(1,Math.round((x1-x0)/2.5));cut(rail,x0+.03,d-.05,x1-.03,d-.05,y+.02,.93,railC,r);cut(rail,x0+.04,0,x0+.04,d-.05,y+.02,.93,railC,.4);cut(rail,x1-.04,d-.05,x1-.04,0,y+.02,.93,railC,.4);box(F,x0,x1,y+.92,y+.98,d-.09,d-.02,FR|BK|TP,railC,1)}if(d>.7)put(7,(x0+x1)/2-1.25,y,d-.9)}
  function glass(l,nb,bay){const g=pick([[60,120,170],[70,140,130],[90,100,110],[130,96,60],[40,90,150]]),pan=R()<.6?ac:pick([[226,102,40],[196,54,44],[240,240,236],[60,64,70],[236,180,50]]);for(let k=1;k<st;k++){const y=k*3;face(B,0,l,y,y+3,0,mul(g,.4),0);box(B,0,l,y-.3,y+.32,0,.09,FR|TP|BT,pan,0);const m=Math.max(1,Math.round(l/2));for(let i=0;i<m;i++)hole('curtain',i*l/m,y+.32,l/m,2.38,.03,g,seed(),pan,0)}for(const x of[0,l-.4])box(B,x,x+.4,2.9,top,0,.13,FR|LT|RT,pan,0);box(B,0,l,top-.3,top+.95,0,.13,FR|TP|BT|LT|RT,pan,0);if(com){const w=Math.min(l-1,6.5),q=R(),id=BD.upper(q);if(id)made((l-w)/2,(l+w)/2,top-.1,top-.1+w/8.2,.12,id,look(.7+(q*77%1)*.21,q*13%1,q*29%1))}}
  // the next floor, begun and waiting for money: columns, beams, iron, some brickwork
  function frame(){const P=[];for(const u of U){const l=wall(u.ax,u.az,u.bx,u.bz,yT);if(l<1.2)continue;const m=Math.max(1,Math.round(l/3.3)),full=R()<.7,bh=R()<.35?.6+R()*1.9:0,gr=GR[u.g];if(bh&&gr){gr[8]=yT+bh;if(bh>1.3)gr[0]=-1}for(let i=0;i<m;i++){const x=Math.min(l-.3,i*l/m);box(B,x,x+.28,0,2.75,-.3,-.02,FR|BK|LT|RT|TP,CON,1);if(!low)for(const a of[.04,.21])for(const b of[-.26,-.08])box(F,x+a,x+a+.022,2.75,3.3+R()*.5,b,b+.022,FR|LT|BK|RT,[112,70,46],1)}if(full)box(B,0,l,2.45,2.75,-.27,-.05,FR|BK|TP|BT,CON,1);if(bh)box(B,.28,l-.02,0,bh,-.2,-.06,FR|BK|TP,[178,106,80],7)}}
  function shed(){let b=null;for(const u of U){const l=Math.hypot(u.bx-u.ax,u.bz-u.az);if(u.e>=0&&!front(u.e)&&l>4&&(!b||l>b[1]))b=[u,l]}if(!b)return;const[u,l]=b;wall(u.ax,u.az,u.bx,u.bz,yT);const w=Math.min(l-1,3.6),d=2.6,x=.6;for(const[p,q]of[[x-.3,-d-.4],[x+w+.3,-d-.4],[x+w+.3,-.2],[x-.3,-.2]])if(!inside(top0,X(p,q),Z(p,q)))return;grip(3,x,x+w,-.05,d+.3,yT+2.6,yT);const wc=R()<.5?[178,106,80]:CON,wl=wc===CON?1:7;box(B,x,x+w,0,2.2,-d,-.25,FR|BK|LT|RT,wc,wl);const c=pick([[150,156,162],[128,92,74],[80,120,160],[84,128,104]]);quad(B,x-.25,2.2,-.05,x+w+.25,2.2,-.05,x+w+.25,2.65,-d-.35,x-.25,2.65,-d-.35,0,.98,.17,c,9);quad(B,x+w+.25,2.2,-.05,x-.25,2.2,-.05,x-.25,2.65,-d-.35,x+w+.25,2.65,-d-.35,0,-.98,-.17,mul(c,.5),9);wall(X(x,-d),Z(x,-d),X(x+w,-d),Z(x+w,-d),yT);hole('sdoor',.4,.02,.85,1.95,.01,pick(RAILC),seed(),wc)}
}
export const inside=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c};
// ---- things on roofs that the map places itself
const RT_=9;
function barrel(m,cx,cz,y,r,h,col){const N=low?8:11;const p=(t,k)=>[cx+Math.cos(t)*r*k,cz-Math.sin(t)*r*k];const ring=(y0,k0,y1,k1,ny,s)=>{for(let i=0;i<N;i++){const a=i/N*6.2832,b=(i+1)/N*6.2832,c=(a+b)/2,q=[p(a,k0),p(b,k0),p(b,k1),p(a,k1)],w=Math.sqrt(1-ny*ny),A=m.v(q[0][0],y+y0,q[0][1],Math.cos(a)*w,ny,-Math.sin(a)*w,col[0]*s,col[1]*s,col[2]*s,1);m.v(q[1][0],y+y0,q[1][1],Math.cos(b)*w,ny,-Math.sin(b)*w,col[0]*s,col[1]*s,col[2]*s,1);m.v(q[2][0],y+y1,q[2][1],Math.cos(b)*w,ny,-Math.sin(b)*w,col[0]*s,col[1]*s,col[2]*s,1);m.v(q[3][0],y+y1,q[3][1],Math.cos(a)*w,ny,-Math.sin(a)*w,col[0]*s,col[1]*s,col[2]*s,1);m.tri(A,A+1,A+2);m.tri(A,A+2,A+3)}};
  if(low){ring(0,1,h*.8,1,0,1);ring(h*.8,1,h,.36,.75,1.1)}else{ring(0,1,h*.26,1,0,.95);ring(h*.26,1.035,h*.33,1.035,.2,1.15);ring(h*.33,1,h*.53,1,0,.95);ring(h*.53,1.035,h*.6,1.035,.2,1.15);ring(h*.6,1,h*.8,.97,0,.95);ring(h*.8,.97,h*.93,.42,.78,1.1)}ring(h*.93,.34,h,.34,0,.8);ring(h,.34,h+.01,.01,1,.9)}
function roofPart(kind,x,y,z,yaw,s,h){ox=x;oz=z;oy=y;nx=Math.cos(yaw);nz=Math.sin(yaw);tx=nz;tz=-nx;ang=yaw;const st=[120,124,128];
  if(kind==='stairhead'){const c=[[205,201,190],[198,192,178],[176,172,164],[214,200,176]][h*4|0];box(B,0,2.4,0,2.55,-2.9,0,FR|BK|LT|RT,c,0);box(B,-.18,2.58,2.55,2.7,-3.08,.3,ALL,CON,1);hole(h<.5?'sdoor':'wdoor',.7,.03,1,2.1,.01,RAILC[h*97%7|0],h*255|0,c,.06);if(h>.4){hole('vent',.35,2.5-.75,.01,.01,.0,c,0,c)}stain(h*3|0,-.0,2.4,.6,2.5,0,.8)}
  else if(kind==='tank'||kind==='tank_blue'||kind==='tank_white'){barrel(B,X(.58,-.58),Z(.58,-.58),y,.56*s,1.4*s,kind==='tank'?[40,40,44]:kind==='tank_blue'?[42,112,178]:[214,216,210]);box(F,.0,.05,-.2,1.0,-.1,-.05,FR|LT|RT|BK,[150,150,146],1)}
  else if(kind==='tank_stand'){for(const a of[0,1.27])for(const b of[-1.35,-.08])box(B,a,a+.08,0,.6,b,b+.08,FR|BK|LT|RT,st,1);box(B,0,1.35,.58,.65,-1.35,0,ALL,st,1)}
  else if(kind==='roof_canopy'){for(const[a,b,t]of[[0,-.1,0],[3.9,-.1,0],[0,-3,.6],[3.9,-3,.6]])box(B,a,a+.08,-2.26,t,b,b+.08,FR|BK|LT|RT,IRON,1);const c=h<.55?[150,156,162]:h<.75?[70,112,156]:h<.9?[140,72,56]:[80,126,100];quad(B,-.2,-.03,.2,4.2,-.03,.2,4.2,.64,-3.2,-.2,.64,-3.2,0,.98,.2,c,9);quad(B,4.2,-.03,.2,-.2,-.03,.2,-.2,.64,-3.2,4.2,.64,-3.2,0,-.98,-.2,[c[0]*.55,c[1]*.55,c[2]*.55],9)}
  else if(kind.startsWith('stub')){box(B,0,.3,0,+kind.slice(4)/100,-.3,0,FR|BK|LT|RT|TP,CON,1)}
  else if(kind.startsWith('rebar')){if(!low)for(const a of[.05,.23])for(const b of[-.25,-.07])box(F,a,a+.022,0,+kind.slice(5)/100+h*.3,b,b+.022,FR|LT|BK|RT,[112,70,46],1)}
  else if(kind==='col_cap')box(F,-.02,.32,0,.06,-.32,.02,ALL&~BT,CON,1);
  else if(kind==='solar'){for(const a of[.1,1.85])for(const[b,t]of[[-.05,.25],[-1.05,1.1]])box(F,a,a+.05,0,t,b,b+.05,FR|BK|LT|RT,st,1);const i=quad(C,0,.15,0,2,.15,0,2,1.25,-1.1,0,1.25,-1.1,0,.7,.71,[255,255,255],255);attr(C,i,K.solar,0,0,0,CON,0,1);box(F,-.05,2.05,1.15,1.5,-1.32,-.95,FR|BK|TP|LT|RT,[222,224,226],1)}
  else if(kind==='dish')cut('dish',-.25,0,.7,0,0,1.1,[235,235,235]);
  else if(kind==='clothes_line')cut('clothes',0,0,3,0,0,1.8,[255,255,255])}
// houses: [{V (outline, tile frame, metres), y, h, rec}], parts: inst arrays of the map; ground(x,z) = height
// Where the drainpipes go, once all houses of the tile stand: the nearest place to the wished one with nothing on the wall there, where a person can climb it from the ground to the roof
// (the same questions as Holds.route in moves/holds.js). No such place: no pipe. polys = outlines, metres, tile frame; half = [half length, half width] of each kind of thing that stands in the street
function pipes(polys,I,kinds,obj0,half,ground){
  // sorted into squares of 16 m: get(x0,x1,z0,z1) = what lies there
  const grid=(L,at)=>{const M=new Map;for(const o of L){const[x0,x1,z0,z1]=at(o);for(let a=Math.floor(x0/16);a<=x1/16;a++)for(let b=Math.floor(z0/16);b<=z1/16;b++){const k=a*1e3+b,q=M.get(k);if(q)q.push(o);else M.set(k,[o])}}return(x0,x1,z0,z1)=>{const s=new Set;for(let a=Math.floor(x0/16);a<=x1/16;a++)for(let b=Math.floor(z0/16);b<=z1/16;b++){const q=M.get(a*1e3+b);if(q)for(const o of q)s.add(o)}return[...s]}},spot=r=>o=>[o.x-r,o.x+r,o.z-r,o.z+r];
  const box9=[],things=[],hit=(b,x,z)=>x>=b.x0&&x<=b.x1&&z>=b.z0&&z<=b.z1&&inside(b.v,x,z),tall=(b,y)=>b.h>=1.5&&!(b.up&&y<b.y-1)&&y<=b.y+b.h+.9&&y>=b.y-3;
  const solid=kinds.map((n,i)=>i>=obj0?0:n==='stairhead'?1:n==='tank'||n==='tank_blue'||n==='tank_white'?2:0);for(let i=0;i<I.n;i++){const kd=I.kind[i];if(kd>=obj0?!half?.[kd-obj0]:!solid[kd])continue;const n=kinds[kd],s=I.scale[i]/100,a=I.yaw[i]/65536*6.283185,o={x:I.pos[i*3]/S,y:I.pos[i*3+1]/S,z:I.pos[i*3+2]/S,c:Math.cos(a),s:Math.sin(a),k:s};if(kd>=obj0){const h=half[kd-obj0];o.a=h[0]*s;o.b=h[1]*s;things.push(o)}else{o.B=n==='stairhead'?[-.08,2.48,-2.9,0]:[.02,1.14,-1.14,-.02];o.top=n==='stairhead'?2.5:1.3;box9.push(o)}}
  const gP=grid(polys,b=>[b.x0,b.x1,b.z0,b.z1]),gT=grid(things,spot(3)),gK=grid(box9,spot(3)),gR=grid(GR.filter(r=>r[0]>=0&&r[0]!==2),r=>[Math.min(r[1],r[3]),Math.max(r[1],r[3]),Math.min(r[2],r[4]),Math.max(r[2],r[4])]);
  for(const q of PIPES){if(q.off||q.twin&&q.twin.at===undefined)continue;[ox,oz,tx,tz,nx,nz,ang]=q.w;oy=q.y0;const l=q.l,top=q.y0+q.top,mx=X(l/2,0),mz=Z(l/2,0),rx_=Math.abs(tx)*l/2+3,rz_=Math.abs(tz)*l/2+3,Q=[mx-rx_,mx+rx_,mz-rz_,mz+rz_],near=gP(...Q),T=gT(...Q),K=gK(...Q),G2=gR(...Q),
      taken=q.busy.filter(b=>Math.abs((b[0]-ox)*nx+(b[1]-oz)*nz)<1.2&&Math.abs((b[2]-b[0])*nx+(b[3]-b[1])*nz)<.2).map(b=>{const u=(b[0]-ox)*tx+(b[1]-oz)*tz,v=(b[2]-ox)*tx+(b[3]-oz)*tz;return[Math.min(u,v)-.05,Math.max(u,v)+.05]});
    const bare=x=>!taken.some(b=>x>b[0]&&x<b[1]);
    if(q.twin){if(bare(q.twin.at+.17)&&q.twin.at+.24<l)draw(q,q.twin.at+.17);continue}
    const ok=x=>{const px=X(x,0),pz=Z(x,0),fx=X(x,.4),fz=Z(x,.4),g=ground(fx,fz);if(top-g<2.4||g>q.y0+1.2)return false;
      // the rim above, and nothing that sticks out beside it
      let r=false;for(const o of G2){if(o[0]>1)continue;const ex=o[3]-o[1],ez=o[4]-o[2],L=Math.hypot(ex,ez)||1,dx=px-o[1],dz=pz-o[2],u=(dx*ex+dz*ez)/L,v=dx*o[5]+dz*o[6],same=o[5]*-nx+o[6]*-nz;if(o[0]===0&&u>.05&&u<L-.05&&Math.abs(v)<.12&&same>.98)r=true;else if(u>-.6&&u<L+.6&&v>(o[0]===1?-.05:.12)&&v<Math.max(.2,o[7])+.2&&(o[0]===1||same>.9))return false}
      if(!r)return false;
      // a free spot on the roof
      const rx=X(x,-.6),rz=Z(x,-.6),y=top+.7,m=.36;for(const o of K){if(y<o.y-.6||y>o.y+o.top*o.k)continue;const dx=rx-o.x,dz=rz-o.z,u=(dx*o.s-dz*o.c)/o.k,v=(dx*o.c+dz*o.s)/o.k,k=m/o.k;if(u>o.B[0]-k&&u<o.B[1]+k&&v>o.B[2]-k&&v<o.B[3]+k)return false}
      for(const o of G2)if(o[0]===3&&y>o[9]-.6&&y<o[8]){const ex=o[3]-o[1],ez=o[4]-o[2],L=Math.hypot(ex,ez)||1,dx=rx-o[1],dz=rz-o[2],u=(dx*ex+dz*ez)/L,v=dx*o[5]+dz*o[6];if(u>-m&&u<L+m&&v>-m&&v<o[7]+m)return false}
      // his feet, his body all the way up, a little room behind his back
      for(const b of near){if(fx>b.x0-.3&&fx<b.x1+.3&&fz>b.z0-.3&&fz<b.z1+.3&&g+.5<=b.y+b.h&&!((b.h<1.6||b.up)&&g+.5<b.y-1)){if(inside(b.v,fx,fz))return false;for(let i=0,j=b.v.length-2;i<b.v.length;j=i,i+=2){const ex=b.v[i]-b.v[j],ez=b.v[i+1]-b.v[j+1],u=Math.max(0,Math.min(1,((fx-b.v[j])*ex+(fz-b.v[j+1])*ez)/(ex*ex+ez*ez||1)));if(Math.hypot(fx-b.v[j]-ex*u,fz-b.v[j+1]-ez*u)<.29)return false}}
        for(const d of[.5,.78])if(hit(b,X(x,d),Z(x,d)))for(let y=g+1;y<top+1;y+=1.4)if(tall(b,y))return false;
        if(hit(b,X(x,-.5),Z(x,-.5))&&tall(b,top+1.3))return false}
      for(const o of T){const dx=fx-o.x,dz=fz-o.z;if(Math.abs(o.y-g)<3&&Math.abs(dx*o.c-dz*o.s)<o.a+.3&&Math.abs(dx*o.s+dz*o.c)<o.b+.3)return false}
      return true};
    const C=[];if(q.nb)for(let i=0;i<=q.nb;i++)C.push(Math.max(.12,Math.min(l-.12,i*l/q.nb)));else for(let x=.25;x<=l-.25;x+=.16)C.push(x);
    C.sort((a,b)=>Math.abs(a-q.x)-Math.abs(b-q.x));for(const x of C)if((q.nb||bare(x))&&ok(x)){q.at=x;draw(q,x);GR.push([2,X(x,0),Z(x,0),X(x,0),Z(x,0),-nx,-nz,0,top,q.y0]);break}}
  function draw(q,x){const g=Math.min(0,ground(X(x,.2),Z(x,.2))-q.y0);box(F,x-.045,x+.045,g-.6,q.top-.1,0,.09,FR|LT|RT,q.c,1)}
  PIPES=[]}
export function facades(list,I,kinds,obj0,isLow,ears,ground,key,polys=[],half){low=isLow;BD=new Boards(...key.split('_').map(Number));const k=low?1:1.6;B=new Mesh(0,24e3*k|0);F=new Mesh(0,30e3*k|0);O=new Mesh(2,12e3);C=new Mesh(2,4e3);G=new Mesh(1,2e3);D=new Mesh(1,6e3);inst=[];GR=[];PIPES=[];
  for(const h of list){let V=h.V,H=h.rec;let a2=0;const n=V.length/2;for(let i=0;i<n;i++){const j=(i+1)%n;a2+=V[i*2]*V[j*2+1]-V[j*2]*V[i*2+1]}if(a2<0){const W=new Float64Array(n*2),c=[],l=[];for(let i=0;i<n;i++){W[i*2]=V[(n-1-i)*2];W[i*2+1]=V[(n-1-i)*2+1];c.push(H.cls[(2*n-2-i)%n]);l.push(H.lim[(2*n-2-i)%n])}V=W;H={...H,cls:c,lim:l}}house(H,V,h.y,h.h,ears,ground)}
  for(let i=0;i<I.n;i++){const q=I.kind[i];if(q<RT_||q>=obj0)continue;roofPart(kinds[q],I.pos[i*3]/S,I.pos[i*3+1]/S,I.pos[i*3+2]/S,I.yaw[i]/65536*6.283185,I.scale[i]/100,((i*2654435761+I.pos[i*3]*7919)>>>0)%1000/1000)}
  pipes(polys,I,kinds,obj0,half,ground);
  // the parts other code asks for (open shops, goods, boards), in the same form as those of the map
  const m=inst.length,N=I.n+m,o={n:N,kind:new Uint8Array(N),pos:new Int16Array(N*3),yaw:new Uint16Array(N),scale:new Uint8Array(N)};o.kind.set(I.kind);o.pos.set(I.pos);o.yaw.set(I.yaw);o.scale.set(I.scale);inst.forEach((p,j)=>{const i=I.n+j;o.kind[i]=p[0];o.pos[i*3]=p[1]*S;o.pos[i*3+1]=p[2]*S;o.pos[i*3+2]=p[3]*S;o.yaw[i]=((p[4]/6.283185*65536)%65536+65536)%65536;o.scale[i]=Math.min(255,p[5]*100)});
  return{base:B.out(),fine:F.out(),open:O.out(),cut:C.out(),signs:G.out(),stain:D.out(),inst:o,holds:new Float32Array(GR.flat())}}
// one house record -> {k: number of its outline, rec, p: where the next one starts}
export function record(b,dv,p){const c=q=>[b[q],b[q+1],b[q+2]],n=b[p+8],q=p+10,r={st:b[p+2],arch:b[p+3],fl:b[p+4],ff:b[p+5]&15,fs:b[p+5]>>4,seed:dv.getUint16(p+6,true),front:c(q),side:c(q+3),trim:c(q+6),roof:c(q+9),acc:c(q+12),cls:Array.from(b.subarray(q+15,q+15+n),v=>v&15),lim:Array.from(b.subarray(q+15+n,q+15+2*n),v=>v/100)};r.can=r.fl&8;return{k:dv.getUint16(p,true),rec:r,p:q+15+2*n}}
