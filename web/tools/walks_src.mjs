// Motion capture for tools/walks_bake.mjs. Both kinds of file give the same thing: for a moment, the places of the joints (metres, y up) and how far each bone has turned from standing with arms out, looking along +z.
import fs from 'fs';import * as T from 'three';import {Src} from './moves_src.mjs';
const V=T.Vector3,Q=T.Quaternion;
// joints: pelvis s0 s1 s2 neck head, then for l and r: cl ua fa hand fin fin2 th sh foot toe
const BV={pelvis:'Hips',s0:'Chest',s1:'Chest2',s2:'Chest4',neck:'Neck',head:'Head'},SIDE={cl:'Collar',ua:'Shoulder',fa:'Elbow',hand:'Wrist',th:'Hip',sh:'Knee',foot:'Ankle',toe:'Toe'};
export class Bvh{
  constructor(file){const L=fs.readFileSync(file,'utf8').split(/\r?\n/),J=this.J=[],st=[];let i=0,end=false;for(;!/^MOTION/.test(L[i]);i++){const w=L[i].trim().split(/\s+/);if(w[0]==='ROOT'||w[0]==='JOINT'){J.push({n:w[1],par:st.length?st.at(-1):-1,o:null,ch:0,end:null});st.push(J.length-1);end=false}else if(w[0]==='End'){end=true;st.push(st.at(-1))}else if(w[0]==='OFFSET'){const o=new V(+w[1],+w[2],+w[3]).multiplyScalar(.01);if(end)J[st.at(-1)].end=o;else J[st.at(-1)].o=o}else if(w[0]==='CHANNELS'){J[st.at(-1)].ch=+w[1];J[st.at(-1)].ord=w.slice(2)}else if(w[0]==='}'){st.pop();end=false}}
    this.n=+L[i+1].split(/\s+/).at(-1);this.dt=+L[i+2].split(/\s+/).at(-1);this.F=L.slice(i+3,i+3+this.n);this.id=Object.fromEntries(J.map((j,k)=>[j.n,k]));this.C=new Map;this.zero=this.pose(null)}
  frame(f){f=Math.max(0,Math.min(this.n-1,f));let r=this.C.get(f);if(!r){r=this.pose(this.F[f].trim().split(/\s+/).map(Number));this.C.set(f,r)}return r}
  pose(v){const W=[],q=new Q,ax={X:new V(1,0,0),Y:new V(0,1,0),Z:new V(0,0,1)};let k=0;for(const j of this.J){const l=new Q,p=j.o.clone();for(const c of j.ord){const a=v?v[k]:0;k++;if(c.endsWith('position')){if(v)p[c[0].toLowerCase()]=a*.01}else l.multiply(q.setFromAxisAngle(ax[c[0]],a*Math.PI/180))}
      if(j.par<0)W.push({p,q:l});else{const w=W[j.par];W.push({p:p.applyQuaternion(w.q).add(w.p),q:w.q.clone().multiply(l)})}}
    const R={},put=(k,n)=>{const w=W[this.id[n]];R[k]={p:w.p,q:w.q}};for(const k in BV)put(k,BV[k]);for(const[s,S]of[['l','Left'],['r','Right']]){for(const k in SIDE)put(k+'_'+s,S+SIDE[k]);const h=W[this.id[S+'Wrist']],e=this.J[this.id[S+'Wrist']].end;R['fin_'+s]={p:e.clone().multiplyScalar(.5).applyQuaternion(h.q).add(h.p),q:h.q};R['fin2_'+s]=null;R['palm_'+s]=new V(0,-1,0).applyQuaternion(h.q);R['hinge_'+s]=new V(0,s==='l'?-1:1,0).applyQuaternion(W[this.id[S+'Shoulder']].q)}return R}
}
// a clip of the Quaternius rig (mesh2motion, Universal Animation Library), as if it were recorded at 60 a second
export class Glb{
  constructor(file){this.s=new Src(file);this.name=Object.keys(this.s.clips)[0];this.T=this.s.clips[this.name].T;this.dt=1/60;this.n=Math.round(this.T*60);this.C=new Map;const r=file.replace(/[^/\\]+$/,'rest-pose.glb'),R=new Src(r);this.R0=R.at(Object.keys(R.clips)[0],0);this.zero=this.conv(this.R0);this.loop=true}
  frame(f){f=((f%this.n)+this.n)%this.n;let r=this.C.get(f);if(!r)this.C.set(f,r=this.conv(this.s.at(this.name,f/this.n*this.T)));return r}
  conv(P){const Z=this.R0,R={},dq=k=>P[k].q.clone().multiply(Z[k].q.clone().invert()),put=(a,b)=>{R[a]={p:P[b].p,q:dq(b)}};put('pelvis','pelvis');put('s0','spine_01');put('s1','spine_02');put('s2','spine_03');put('neck','neck_01');put('head','head');
    for(const s of'lr'){for(const[a,b]of[['cl','clavicle'],['ua','upperarm'],['fa','lowerarm'],['hand','hand'],['th','thigh'],['sh','calf'],['foot','foot'],['toe','ball'],['fin','middle_01'],['fin2','middle_02']])put(a+'_'+s,b+'_'+s);const zu=Z['middle_01_'+s].p.clone().sub(Z['hand_'+s].p),ac=Z['index_01_'+s].p.clone().sub(Z['pinky_01_'+s].p);R['palm_'+s]=new V().crossVectors(zu,ac).multiplyScalar(s==='l'?1:-1).applyQuaternion(dq('hand_'+s)).normalize();R['hinge_'+s]=new V(0,s==='l'?-1:1,0).applyQuaternion(dq('upperarm_'+s))}return R}
}
