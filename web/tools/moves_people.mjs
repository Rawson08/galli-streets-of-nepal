// Three clips of the Universal Animation Library (Quaternius, CC0) for the people in the street, added to the file crowd_3_clips.py wrote. Run it again after that one.
// usage: node tools/moves_people.mjs <UAL1_Standard.glb> <UAL2_Standard.glb>
import fs from 'fs';import {gzipSync,gunzipSync} from 'zlib';import * as T from 'three';import {Src} from './moves_src.mjs';
const [f1,f2]=process.argv.slice(2),D='public/data/c/',J=JSON.parse(fs.readFileSync(D+'people.json','utf8')),V=T.Vector3,Q=T.Quaternion,NB=24;
const ADD={fold:[2,'Idle_FoldArms_Loop',6],talk3:[1,'Idle_Talking_Loop',8],sitTalk:[1,'Sitting_Talking_Loop',8]},S=[null,new Src(f1),new Src(f2)],R0=S.map(s=>s?.at('A_TPose',0));
const raw=fs.readFileSync(D+'clips.bin'),zip=raw[0]===31&&raw[1]===139,b=zip?gunzipSync(raw):raw,I=new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
const B={pelvis:0,s0:1,s1:2,s2:3,neck:4,head:5},qi=q=>q.clone().invert(),m=new T.Matrix4;
// a turn whose x is the way of the limb and whose y is as near to h as it can be
const basis=(d,h)=>{const x=d.clone().normalize(),y=h.clone().addScaledVector(x,-h.dot(x)).normalize();return new Q().setFromRotationMatrix(m.makeBasis(x,y,new V().crossVectors(x,y)))};
let at=0;const out=[];for(const g of'mf'){const C=J.clips[g];let row=0,own={};/* clip after clip: its turns, then its hips. These three always come last */for(const k in C){const n=C[k][1],L=n*(NB*4+3);if(k in ADD)delete C[k];else{out.push(I.slice(at,at+L));if(k==='idle'||k==='sit')own[k]=[I.slice(at,at+L),n];row+=n}at+=L}
  const rest=J.rest[g].map(a=>({p:new V(a[0],a[1],a[2]),q:new Q().setFromRotationMatrix(new T.Matrix4().set(a[3],a[4],a[5],0,a[6],a[7],a[8],0,a[9],a[10],a[11],0,0,0,0,1))}));
  for(const[name,[s,clip,fps]]of Object.entries(ADD)){const L=S[s].clips[clip].T,n=Math.round(L*fps);C[name]=[row,n,+(n/L).toFixed(3)];row+=n;const last=[],q=[],p=[];
    for(let i=0;i<n;i++){const P=S[s].at(clip,L*i/n),Z=R0[s],o=Array(NB),dl=k=>P[k].q.clone().multiply(qi(Z[k].q));const set=(j,k)=>{o[j]=dl(k).multiply(rest[j].q)};set(0,'pelvis');set(1,'spine_01');set(2,'spine_02');set(3,'spine_03');set(4,'neck_01');set(5,'Head');
      for(const[k,a,l]of[['l',6,11],['r',15,20]]){const pos=x=>P[x+'_'+k].p,r=j=>rest[j].p,turn=(j,d,h,d0,h0)=>{o[j]=basis(d,h).multiply(qi(basis(d0,h0))).multiply(rest[j].q)},sub=(x,y)=>x.clone().sub(y);
        // the shoulder follows the chest, with its own lift on top
        o[a]=dl('clavicle_'+k).multiply(rest[a].q);
        const ua=sub(pos('lowerarm'),pos('upperarm')),fa=sub(pos('hand'),pos('lowerarm')),ha=sub(pos('middle_01'),pos('hand')),h=new V().crossVectors(ua,fa).normalize(),ua0=sub(r(a+2),r(a+1)),fa0=sub(r(a+3),r(a+2)),ha0=sub(r(a+4),r(a+3)),h0=new V().crossVectors(ua0,fa0).normalize();turn(a+1,ua,h,ua0,h0);turn(a+2,fa,h,fa0,h0);
        const dh=dl('hand_'+k);const zu=sub(Z['middle_01_'+k].p,Z['hand_'+k].p),ac=sub(Z['index_01_'+k].p,Z['pinky_01_'+k].p),n=new V().crossVectors(zu,ac).applyQuaternion(dh).normalize();
        // in the Biped the second axis of the hand is the way the palm looks
        const back0=new V(0,1,0).applyQuaternion(rest[a+3].q),back=n.multiplyScalar(k==='l'?1:-1);turn(a+3,ha,back,ha0,back0);const f=sub(pos('middle_02'),pos('middle_01')),f0=ha0;turn(a+4,f,back,f0,back0);
        const th=sub(pos('calf'),pos('thigh')),sh=sub(pos('foot'),pos('calf')),x=new V(1,0,0),lat=x.clone().applyQuaternion(dl('thigh_'+k));let kn=new V().crossVectors(sh,th);kn=kn.length()>.02?kn.normalize():lat;if(kn.dot(lat)<0)kn.negate();turn(l,th,kn,sub(r(l+1),r(l)),x);turn(l+1,sh,kn,sub(r(l+2),r(l+1)),x);o[l+2]=dl('foot_'+k).multiply(rest[l+2].q);o[l+3]=dl('ball_'+k).multiply(rest[l+3].q)}
      // the pack stands with its legs far apart, like a hero: hips and legs come from the quiet standing and sitting these people had already, so they also fit their stools
      const Y=own[name==='sitTalk'?'sit':'idle'],id=Math.round(4*(1-Math.cos(2*Math.PI*i/n)));for(const j of[0,11,12,13,14,20,21,22,23])o[j]=new Q().fromArray(Y[0],(id*NB+j)*4).normalize();
      for(let j=0;j<NB;j++){const e=o[j].normalize();if(last[j]&&last[j].dot(e)<0)e.set(-e.x,-e.y,-e.z,-e.w);last[j]=e;for(const v of[e.x,e.y,e.z,e.w])q.push(Math.round(Math.max(-1,Math.min(1,v))*32767))}
      for(let v=0;v<3;v++)p.push(Y[0][Y[1]*NB*4+id*3+v])}
    out.push(Int16Array.from(q),Int16Array.from(p))}}
const all=Buffer.concat(out.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)));fs.writeFileSync(D+'clips.bin',zip?gzipSync(all,{level:9}):all);fs.writeFileSync(D+'people.json',JSON.stringify(J));console.log('clips.bin',raw.length,'->',fs.statSync(D+'clips.bin').size);
