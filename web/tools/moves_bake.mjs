// Clips of the Universal Animation Library 1 and 2 (Quaternius, CC0) -> poses of our own puppet: 60 numbers a picture (src/moves/puppet.js), kept small in one file.
// usage: node tools/moves_bake.mjs <UAL1_Standard.glb> <UAL2_Standard.glb> <out .bin> [all]     all = every clip that may be used, for comparing
import fs from 'fs';import {gzipSync} from 'zlib';import * as T from 'three';import {Src} from './moves_src.mjs';
const [f1,f2,out,all]=process.argv.slice(2),V=T.Vector3,Q=T.Quaternion,HIP=0,BODY=3,SPINE=6,HEAD=9,HAND=12,ELB=18,FING=24,PALM=30,GRIP=36,CLAV=38,FOOT=40,KNEE=46,FP=52,FY=54,TOE=56,CHEST=58,N=60;
// name in the game: [file, clip, pictures a second, loop, hands: 1 = from the chest, 0 = where they are in the world (floor, knees), from, to]
import {CLIPS,TRY} from './moves_clips.mjs';
const S=[null,new Src(f1),new Src(f2)],LEG=.796/.828,ARM=.5567/.547,ax=new V(1,0,0),ay=new V(0,1,0),az=new V(0,0,1),mapY=y=>y<.1?y:.1+(y-.1)*LEG,map=p=>new V(p.x*LEG,mapY(p.y),p.z*LEG),qi=q=>q.clone().invert(),rot=(p,q)=>p.clone().applyQuaternion(q),dir=(a,b)=>b.clone().sub(a).normalize();
const eul=(x,y,z)=>new Q().setFromAxisAngle(ay,y).multiply(new Q().setFromAxisAngle(ax,x)).multiply(new Q().setFromAxisAngle(az,z));
// the three (or two) angles that make this turn, as near as can be to the ones a picture before: straight up and lying down have many answers
function angles(q,prev,dims=3){let best=null;const cost=a=>{const e=2*Math.acos(Math.min(1,Math.abs(q.dot(eul(a[0],a[1],dims>2?a[2]:0)))));let d=0;for(let i=0;i<dims;i++)d+=(a[i]-prev[i])**2;return e*e+.0015*d};const e=new T.Euler().setFromQuaternion(q,'YXZ'),W=2*Math.PI,near=(a,b)=>a+Math.round((b-a)/W)*W;
  for(const s of[[e.x,e.y,e.z],[Math.PI-e.x,e.y+Math.PI,e.z+Math.PI],prev]){let a=s.map((v,i)=>near(v,prev[i])),c=cost(a);for(let h=.4;h>.0005;){let moved=false;for(let i=0;i<dims;i++)for(const d of[h,-h]){const b=[...a];b[i]+=d;const k=cost(b);if(k<c){a=b;c=k;moved=true}}if(!moved)h*=.5}if(!best||c<best.c)best={a,c}}if(dims<3)best.a[2]=0;return best.a}
const rest=S.map(s=>s?.at('A_TPose',0));
function pose(s,clip,t,chest,prev){const R=S[s].at(clip,t),R0=rest[s],p=new Float64Array(N),D=n=>R[n].q.clone().multiply(qi(R0[n].q)),set=(o,v)=>{p[o]=v.x;p[o+1]=v.y;p[o+2]=v.z},P=o=>prev?[prev[o],prev[o+1],prev[o+2]]:[0,0,0];
  const mid=R.thigh_l.p.clone().add(R.thigh_r.p).multiplyScalar(.5);set(HIP,map(mid));p[HIP+1]=Math.max(p[HIP+1],.1);const h=D('pelvis'),c=D('spine_03');angles(h,P(BODY)).forEach((v,i)=>p[BODY+i]=v);angles(qi(h).multiply(c),P(SPINE)).forEach((v,i)=>p[SPINE+i]=v);angles(D('Head'),prev?P(HEAD):[p[BODY],0,0]).forEach((v,i)=>p[HEAD+i]=v);
  ['l','r'].forEach((k,i)=>{const m=i?-1:1,o=i*3,ua=R['upperarm_'+k].p,el=R['lowerarm_'+k].p,ha=R['hand_'+k].p,mi=R['middle_01_'+k].p,ix=R['index_01_'+k].p,pi=R['pinky_01_'+k].p,cq=qi(c),loc=v=>chest?rot(v,cq):v;
    if(chest)set(HAND+o,new V(m*.2104,.1069,-.0057).add(rot(ha.clone().sub(ua),cq).multiplyScalar(ARM)));else{const w=map(ha);w.y=Math.max(w.y,.05);set(HAND+o,w)}
    const e=el.clone().sub(ua.clone().lerp(ha,.5));set(ELB+o,loc(e.lengthSq()>4e-4?e.normalize():rot(new V(m*.5,-.3,-1),c)));const f=dir(ha,mi),n=new V().crossVectors(f,ix.clone().sub(pi)).multiplyScalar(m).normalize();set(FING+o,loc(f));set(PALM+o,loc(n));
    const g=['middle','ring','index'].map(q=>{const a=dir(R[q+'_01_'+k].p,R[q+'_02_'+k].p),b=dir(R[q+'_02_'+k].p,R[q+'_03_'+k].p);return f.angleTo(a)*.5+a.angleTo(b)*.5});p[GRIP+i]=Math.min(1,(g[0]+g[1]+g[2])/3/1.25);
    const cl=R['clavicle_'+k].p,r=rot(ua.clone().sub(cl),cq),r0=R0['upperarm_'+k].p.clone().sub(R0['clavicle_'+k].p);p[CLAV+i]=Math.atan2(r.y,m*r.x)-Math.atan2(r0.y,m*r0.x);p[CHEST+i]=chest?1:0;
    const th=R['thigh_'+k].p,ca=R['calf_'+k].p,ft=R['foot_'+k].p;const fm=map(ft);set(FOOT+o,fm);const kn=ca.clone().sub(th.clone().lerp(ft,.5));set(KNEE+o,kn.lengthSq()>4e-4?kn.normalize():rot(az.clone(),h));
    const a=angles(D('foot_'+k),prev?[prev[FP+i],prev[FY+i],0]:[0,0,0],2);p[FP+i]=a[0];p[FY+i]=a[1];const b=angles(D('ball_'+k),[a[0],a[1],0],2);p[TOE+i]=a[0]>.08?Math.max(0,Math.min(1,1-b[0]/a[0])):1});return p}
const L=all?{...CLIPS,...TRY}:CLIPS,tab={},rows=[];
for(const[n,[s,clip,fps,loop,chest,from=0,to]]of Object.entries(L)){const T1=to??S[s].clips[clip].T,d=T1-from,m=loop?Math.max(2,Math.round(d*fps)):Math.round(d*fps)+1;tab[n]=[rows.length,m,+(loop?m/d:(m-1)/d).toFixed(4),loop?1:0];let prev=null;for(let i=0;i<m;i++){prev=pose(s,clip,from+d*i/(loop?m:m-1),chest,prev);rows.push(prev)}}
// column after column, each as the change from the picture before: that packs well
const q=new Int16Array(rows.length*N);for(let j=0,k=0;j<N;j++){let o=0;for(const r of rows){const v=Math.max(-32768,Math.min(32767,Math.round(r[j]*2048)));q[k++]=v-o;o=v}}
const lo=new Uint8Array(q.length*2);q.forEach((v,i)=>{lo[i]=v&255;lo[q.length+i]=v>>8&255});const head=Buffer.from(JSON.stringify(tab)),z=gzipSync(Buffer.concat([Buffer.from(Uint32Array.from([head.length,rows.length]).buffer),head,lo]),{level:9});fs.writeFileSync(out,z);console.log(Object.keys(tab).length,'clips',rows.length,'pictures',(z.length/1024).toFixed(1),'KB');
