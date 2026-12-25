// Black lines left on the road by sliding wheels. One draw; the oldest are used again.
import * as THREE from 'three';
export class Marks{
  constructor(scene,low){const n=this.n=low?160:360,g=this.g=new THREE.BufferGeometry;this.p=new Float32Array(n*12);this.c=new Float32Array(n*16);const ix=[];for(let i=0;i<n;i++){const o=i*4;ix.push(o,o+1,o+2,o+2,o+1,o+3);for(let k=0;k<4;k++)this.c[i*16+k*4+3]=0}g.setAttribute('position',this.pa=new THREE.BufferAttribute(this.p,3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('color',this.ca=new THREE.BufferAttribute(this.c,4).setUsage(THREE.DynamicDrawUsage));g.setIndex(ix);
    this.m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:0x0c0c0d,vertexColors:true,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3,side:THREE.DoubleSide}));this.m.frustumCulled=false;this.m.visible=false;this.m.renderOrder=1;scene.add(this.m);this.i=0;this.last=[null,null,null,null]}
  // wheel k is sliding at (x,y,z); the line is w wide, a = 0..1 strong, s,c = direction of travel
  add(k,x,y,z,s,c,w,a){const L=this.last[k];if(!L){this.last[k]=[x,y,z,s,c,a];return}const d=Math.hypot(x-L[0],z-L[2]);if(d<.22)return;if(d<3){const o=this.i*12,q=this.i*16,p=this.p;const f=(j,X,Y,Z,S,C,e,A)=>{p[o+j*3]=X+C*w*e;p[o+j*3+1]=Y+.022;p[o+j*3+2]=Z-S*w*e;this.c[q+j*4+3]=A;this.c[q+j*4]=this.c[q+j*4+1]=this.c[q+j*4+2]=1};f(0,L[0],L[1],L[2],L[3],L[4],-.5,L[5]);f(1,L[0],L[1],L[2],L[3],L[4],.5,L[5]);f(2,x,y,z,s,c,-.5,a);f(3,x,y,z,s,c,.5,a);this.i=(this.i+1)%this.n;this.pa.needsUpdate=this.ca.needsUpdate=true;this.m.visible=true}L[0]=x;L[1]=y;L[2]=z;L[3]=s;L[4]=c;L[5]=a}
  lift(k){this.last[k]=null}
}
