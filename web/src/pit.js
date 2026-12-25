// The underground car park of the supermarket at Sukkhanagar: a ramp down from the forecourt and a hall below the building (its walls, bays and lamps are the pack r3).
// pit_data.json (made with the pack): ramp and hall = [x0,x1,z0,z1], g = ground at the top of the ramp, f = floor of the hall, x = where the building begins, c = height of the hall's ceiling, s = underside of the slab over the ramp, h = height bar.
// world.height asks here: above the ramp there is no ground, in the hall the height one is at decides, as under a bridge.
import D from './pit_data.json';
const[RA,RB,RC,RD]=D.ramp,[HA,HB,HC,HD]=D.hall,E=.14,ease=t=>t<=0?0:t>=1?1:t<E?t*t/(2*E*(1-E)):t>1-E?1-(1-t)*(1-t)/(2*E*(1-E)):(t-E/2)/(1-E);
const onRamp=(x,z)=>x>RA&&x<RB&&z>RC&&z<RD,inHall=(x,z)=>x>HA&&x<HB&&z>HC&&z<HD,slope=x=>D.g-(D.g-D.f)*ease((RB-x)/(RB-RA));
export const pit={D,
  // top = the ground of the map there
  height(x,z,y,top){if(x<HA||x>RB||z<HC||z>HD)return top;if(onRamp(x,z))return x>D.x||y!==undefined&&y<top-1.2?slope(x):top;return inHall(x,z)&&y!==undefined&&y<top-1.5?D.f:top},
  // is this point down there (or under the slab of the ramp)?
  in(x,y,z){return onRamp(x,z)&&y<(x>D.x?D.s:D.c+.3)||inHall(x,z)&&y<D.c+.4},
  // 0 outside .. 1 in the hall: daylight that does not get in
  deep(x,y,z){return!this.in(x,y,z)?0:onRamp(x,z)?Math.max(0,Math.min(1,(RB-2-x)/(RB-RA-3))):1},
  near(x,z){return Math.hypot(Math.max(HA-x,0,x-RB),Math.max(HC-z,0,z-HD))},
  // the camera behind someone down there stays below the ceiling, and looks in under the slab when it is still outside
  eye(c,t){if(!this.in(t.x,t.y,t.z))return;if(this.in(c.x,Math.min(c.y,D.c),c.z)&&(c.x<RB)){const m=(c.x>D.x?D.s:D.c)-.28;if(c.y>m)c.y=m}else if(c.x>=RB&&t.x<RB){const m=t.y+(D.s-.25-t.y)*(c.x-t.x)/(RB-t.x);if(c.y>m)c.y=m}},
  // what is higher than the bar at the mouth stops there; returns true when it did
  bar(p,ox,oz){const s=p.spec;if(!s||s.hgt<=D.h||p.pos.y>D.s+1)return false;const k=s.len/2,a=Math.sin(p.h)*k,b=Math.cos(p.h)*k;for(const q of[1,-1])if(onRamp(p.pos.x+a*q,p.pos.z+b*q)){p.pos.x=ox;p.pos.z=oz;p.v*=-.15;p.u=p.r=0;return true}return false}};
// Runs in the worker: opens the drawn ground over the ramp. m = mesh of a piece of the map (metres * 200 round ox, oz)
export function open(m,ox,oz){const[x0,x1,z0,z1]=D.cut;if(!m||x1<ox-64||HA>ox+64||HD<oz-64||HC>oz+64)return m;const S=200,A=(x0-ox)*S,B=(x1-ox)*S,C=(z0-oz)*S,F=(z1-oz)*S,P=m.pos,I=m.ix,out=[],ip=[],ino=[],ic=[],base=P.length/3;
  const V=k=>[P[k*3],P[k*3+2],P[k*3+1]],clip=(q,ax,v,g)=>{const o=[];for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length],da=(a[ax]-v)*g,db=(b[ax]-v)*g;if(da>=0)o.push(a);if(da*db<0){const t=da/(da-db);o.push(a.map((w,j)=>w+(b[j]-w)*t))}}return o};
  const emit=(q,k)=>{if(q.length<3)return;const s=base+ip.length/3;for(const v of q){ip.push(Math.round(v[0]),Math.round(v[2]),Math.round(v[1]));for(let i=0;i<4;i++){ino.push(m.nor[k*4+i]);ic.push(m.col[k*4+i])}}for(let i=1;i+1<q.length;i++)out.push(s,s+i,s+i+1)};
  for(let t=0;t<I.length;t+=3){const q=[V(I[t]),V(I[t+1]),V(I[t+2])],X=q.map(v=>v[0]),Z=q.map(v=>v[1]);
    // the edge of a piece of the map hangs down like a curtain: not through the hall
    if(Math.max(...Z)-Math.min(...Z)<3&&Math.min(...Z)>(HC-oz)*S&&Math.max(...Z)<(HD-oz)*S&&Math.max(...X)>(HA-ox)*S&&Math.min(...X)<B){emit(clip(q,0,(HA-ox)*S,-1),I[t]);emit(clip(q,0,B,1),I[t]);continue}
    if(Math.max(...X)<=A||Math.min(...X)>=B||Math.max(...Z)<=C||Math.min(...Z)>=F){out.push(I[t],I[t+1],I[t+2]);continue}
    emit(clip(q,0,A,-1),I[t]);emit(clip(q,0,B,1),I[t]);const r=clip(clip(q,0,A,1),0,B,-1);emit(clip(r,1,C,-1),I[t]);emit(clip(r,1,F,1),I[t])}
  if(!ip.length&&out.length===I.length)return m;const cat=(a,b,T)=>{const o=new T(a.length+b.length);o.set(a);o.set(b,a.length);return o};m.pos=cat(P,ip,P.constructor);m.nor=cat(m.nor,ino,m.nor.constructor);m.col=cat(m.col,ic,m.col.constructor);m.ix=new(base+ip.length/3>65535?Uint32Array:Uint16Array)(out);return m}
