// The player's own body: walking clips, and poses built with simple inverse kinematics for riding, driving, falling and gliding.
import * as THREE from 'three';
import {World} from './world.js';
const V=()=>new THREE.Vector3,Q=()=>new THREE.Quaternion,inv=new THREE.Matrix4,a1=V(),a2=V(),q1=Q(),q2=Q(),q3=Q(),A=V(),B=V(),C=V(),T=V(),H=V(),K=V(),E=V(),right=V(),up=V(),dir=V(),W=V(),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
export class Rider{
  constructor(M,parent){const r=this.o=M.scene;World.tidy(r);r.traverse(o=>{if(o.isMesh){o.castShadow=!o.material.transparent;o.receiveShadow=true;o.frustumCulled=false}});parent.add(r);this.par=parent;
    const N=n=>r.getObjectByName('Bip01_'+n),j=this.j={hips:N('Pelvis'),s0:N('Spine'),s1:N('Spine1'),s2:N('Spine2'),neck:N('Neck'),head:N('Head')};for(const s of'LR')for(const[k,n]of[['ua','UpperArm'],['fa','Forearm'],['hand','Hand'],['th','Thigh'],['sh','Calf'],['foot','Foot']])j[k+s]=N(s+'_'+n);
    for(const k in j)if(!j[k])console.warn('rider bone missing',k);
    this.fing={L:[],R:[]};r.traverse(o=>{const m=/^Bip01_([LR])_Finger([1-4])(\d?)$/.exec(o.name);if(m)this.fing[m[1]].push([o,m[3]?1:.8])});this.mid={};for(const s of'LR')this.mid[s]=(this.fing[s].find(f=>/Finger2$/.test(f[0].name))||this.fing[s][0]||[])[0];
    this.tb=[N('L_Finger0'),N('L_Finger01')].filter(Boolean);const named=new Set([...this.tb,...Object.values(j),...Object.values(this.mid),...this.fing.L.map(f=>f[0]),...this.fing.R.map(f=>f[0])]);for(const o of named){const P=[o];for(let q=o.parent;q&&q!==r&&!named.has(q);q=q.parent)P.unshift(q);o.userData.path=P}
    this.rest=[];r.updateWorldMatrix(true,true);r.traverse(o=>{if(o.isBone)this.rest.push([o,o.position.clone(),o.quaternion.clone(),o.position.clone(),o.quaternion.clone()])});this.footQ={};for(const s of'LR')this.footQ[s]=j['foot'+s].getWorldQuaternion(Q());
    this.mix=new THREE.AnimationMixer(r);this.act={};for(const c of M.animations){const a=this.act[c.name]=this.mix.clipAction(c);a.play();a.setEffectiveWeight(0)}
    // where hands and feet go, in the frame of the parent (+x = left, +y = up, +z = ahead); world = true when already in the world
    this.hand={L:V(),R:V()};this.foot={L:V(),R:V()};this.elbow=V().set(.55,-1,-.35);this.knee=V().set(.1,.15,1);this.lean=[0,0,0,0,0,0];this.hip=V();this.fade=0;this.look=0;this.grip=1;this.worldTargets=false;this.wrist=V().set(-.05,-.18,1);this.toe=0;
    // one hand on its own (hands.js): grip and wrist of L or R, or null; how far the left thumb reaches in; how far the left elbow lifts
    this.grips={L:null,R:null};this.wrists={L:null,R:null};this.thumb=this.elbowL=this.elbowR=this.elbowU=0;
    // how the rider sits on two wheels, each 0..1, may be set by anyone at any time (player.js reads it in sit()): stand = up on the pegs, back = weight behind the saddle (wheelie),
    // fwd = weight over the bars (stoppie), tumble = has lost hold: hands and feet leave the bike and the body curls up. The rider glides to these numbers by himself (shown = where he is now)
    this.ride={stand:0,back:0,fwd:0,tumble:0};this.shown={stand:0,back:0,fwd:0,tumble:0}}
  // called for two-wheelers after the plain pose is known and before pose(): S = the frame the hips are in
  riding(dt,S){const w=this.ride,n=this.shown,k=1-Math.exp(-11*dt);for(const q in n)n[q]+=(clamp(w[q]||0,0,1)-n[q])*(q==='tumble'?1-Math.exp(-18*dt):k);const u=n.stand,b=n.back,f=n.fwd,t=n.tumble;if(u+b+f+t<.004)return;const L=this.lean,h=this.hip;
    h.y+=.2*u+.05*b+.07*f;h.z+=.1*u-.17*b+.13*f;L[0]+=.2*u-.1*b+.16*f;L[1]+=.12*u-.03*b+.1*f;L[2]+=.08*u+.06*f;L[4]-=.2*u-.12*b+.16*f;L[5]-=.16*u-.1*b+.12*f;this.knee.x+=.22*u+.12*b+.1*f;this.elbow.x+=.25*u+.2*f;
    if(t>.004){h.y+=.16*t;h.z+=.12*t;for(let i=0;i<4;i++)L[i]+=(.38-L[i])*t;L[4]+=(.35-L[4])*t;L[5]+=(.3-L[5])*t;this.grip+=(.3-this.grip)*t;for(const s of'LR'){const m=s==='L'?1:-1;S.localToWorld(W.set(h.x+m*.34,h.y+.3,h.z+.42));this.hand[s].lerp(W,t);S.localToWorld(W.set(h.x+m*.2,h.y-.38,h.z+(m>0?.36:.2)));this.foot[s].lerp(W,t)}}}
  // glow: a little light on him at night (player.js), else he is a black shape before his own lamp.
  // dim 1..0: he and all he wears dissolve in fine dots. In every shader from the start, so that nothing has to be compiled for it later
  fading(){const u=this.dim={value:1},g=this.glow={value:0},seen=new Set,fade=s=>{s.uniforms.dim=u;s.uniforms.selfLit=g;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float dim,selfLit;').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.9,.74)*selfLit;').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(dim<.99&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=dim)discard;')};this.o.traverse(o=>{for(const m of[].concat(o.material||[]))if(!seen.has(m)){seen.add(m);const b=m.onBeforeCompile,k=m.customProgramCacheKey();m.onBeforeCompile=(s,r)=>{b?.call(m,s,r);fade(s)};m.customProgramCacheKey=()=>k+'dim'}})}
  // blend from the pose shown now to whatever comes next
  blend(sec=.25){for(const b of this.rest){b[3].copy(b[0].position);b[4].copy(b[0].quaternion)}this.fade=this.fade0=sec}
  attach(p){if(this.par!==p){p.add(this.o);this.par=p}}
  mixIn(dt){if(this.fade<=0)return;this.fade-=dt;const k=clamp(this.fade/this.fade0,0,1),s=k*k*(3-2*k);for(const b of this.rest){b[0].position.lerp(b[3],s);b[0].quaternion.slerp(b[4],s)}}
  walk(v,dt){const r=clamp((v-2.4)/1.4,0,1),k=clamp(v/.7,0,1),A=this.act,set=(n,w,s)=>{const a=A[n];if(a){a.setEffectiveWeight(w);a.timeScale=s}};set('idle',1-k,1);set('walk',k*(1-r),clamp(v/1.35,.6,1.9));set('run',k*r,clamp(v/3.7,.75,1.7));this.mix.update(dt);this.mixIn(dt)}
  // world matrices are refreshed one bone at a time, only where the next step needs them
  up(b){b.updateMatrix();b.matrixWorld.multiplyMatrices(b.parent.matrixWorld,b.matrix)}
  fresh(b){for(const o of b.userData.path)this.up(o)}
  aim(bone,child,d){a1.setFromMatrixPosition(bone.matrixWorld);a2.setFromMatrixPosition(child.matrixWorld);q1.setFromUnitVectors(a2.sub(a1).normalize(),d);this.turn(bone,q1)}
  // turn a bone in world space
  turn(bone,q){bone.matrixWorld.decompose(a1,q2,a2);q2.premultiply(q);bone.parent.matrixWorld.decompose(a1,q3,a2);bone.quaternion.copy(q3.invert().multiply(q2));this.up(bone)}
  bend(bone,a,ax=right){if(bone){this.fresh(bone);if(a)this.turn(bone,q1.setFromAxisAngle(ax,a))}}
  limb(a,b,c,target,hint){this.fresh(a);this.fresh(b);this.fresh(c);A.setFromMatrixPosition(a.matrixWorld);B.setFromMatrixPosition(b.matrixWorld);C.setFromMatrixPosition(c.matrixWorld);const l1=A.distanceTo(B),l2=B.distanceTo(C);T.copy(target).sub(A);const d=clamp(T.length(),.05,l1+l2-.004);T.normalize();H.copy(hint).addScaledVector(T,-hint.dot(T)).normalize();const ca=clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1);K.copy(T).multiplyScalar(ca*l1).addScaledVector(H,Math.sqrt(1-ca*ca)*l1);E.copy(T).multiplyScalar(d).sub(K).normalize();this.aim(a,b,K.normalize());this.fresh(b);this.fresh(c);this.aim(b,c,E);this.fresh(c)}
  // build the pose from hip, lean, hand, foot
  pose(dt){for(const b of this.rest){b[0].position.copy(b[1]);b[0].quaternion.copy(b[2])}const j=this.j,M=this.par.matrixWorld,L=this.lean;this.par.updateWorldMatrix(true,false);this.up(this.o);this.fresh(j.hips);
    right.set(1,0,0).transformDirection(M);up.set(0,1,0).transformDirection(M);j.hips.position.copy(W.copy(this.hip).applyMatrix4(M)).applyMatrix4(inv.copy(j.hips.parent.matrixWorld).invert());this.fresh(j.hips);
    this.bend(j.hips,L[0]);this.bend(j.s0,L[1]);this.bend(j.s1,L[2]);this.bend(j.s2,L[3]);this.bend(j.neck,L[4]);this.bend(j.head,L[5]);if(this.look)this.turn(j.head,q1.setFromAxisAngle(up,this.look));
    for(const s of'LR'){const m=s==='L'?1:-1;W.copy(this.foot[s]);if(!this.worldTargets)W.applyMatrix4(M);dir.set(m*this.knee.x,this.knee.y,this.knee.z).transformDirection(M);this.limb(j['th'+s],j['sh'+s],j['foot'+s],W,dir);
      M.decompose(a1,q1,a2);if(this.toe)q1.multiply(q2.setFromAxisAngle(dir.set(1,0,0),this.toe));q1.multiply(this.footQ[s]);const f=j['foot'+s];f.parent.matrixWorld.decompose(a1,q3,a2);f.quaternion.copy(q3.invert().multiply(q1));
      W.copy(this.hand[s]);if(!this.worldTargets)W.applyMatrix4(M);dir.set(m*this.elbow.x+(m>0?this.elbowL:this.elbowR),this.elbow.y+(m>0?0:this.elbowU),this.elbow.z).transformDirection(M);this.limb(j['ua'+s],j['fa'+s],j['hand'+s],W,dir);
      if(this.mid[s]){const w=this.wrists[s]||this.wrist;dir.set(m*w.x,w.y,w.z).transformDirection(M);this.fresh(this.mid[s]);this.aim(j['hand'+s],this.mid[s],dir);for(const[o,k]of this.fing[s])this.bend(o,k*(this.grips[s]??this.grip));if(m>0&&this.thumb)for(const o of this.tb)this.bend(o,-.5*this.thumb,up)}}
    this.mixIn(dt)}
}
