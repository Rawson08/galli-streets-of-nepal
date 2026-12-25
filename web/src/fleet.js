// The changing set of vehicle models in memory. Every quarter of the town and every time of day has its own mix (roster); models are fetched when they are
// first needed and given back when they have not been seen for a while. All of them share one shader and two pictures (suit.js).
import * as THREE from 'three';
import {SPECS} from './specs.js';
import {look,dice,apart} from './fleetlooks.js';
import {lendGeo,freeGeo} from './slim.js';
import {sitter,cabin,window_} from './sitter.js';
import {sheet,carCell,allMetres} from './suit.js';
const kindOf=n=>n==='Vino'?'scooter':n==='Bicycle'?'bike':n;
// who drives where: highway, main street, side street, narrow lane
const ELOAD=['ELoadOpen','ELoadBox','ELoadCage','ELoadTarp'];
export const MIX={Pulsar135:[14,15,17,22],TVS_Apache:[11,12,14,18],FZ16:[9,10,11,14],RX100:[6,7,9,13],scooter:[12,14,16,20],bike:[4,7,11,14],TukTuk:[4,4,3,2],ERick:[8,9,9,7],ERick2:[6,7,6,4],ERick3:[6,7,6,5],ELoadOpen:[3,4,4,3],ELoadBox:[3,3.5,3,2],ELoadCage:[2.5,3.5,4,3.5],ELoadTarp:[2.5,3,3,3],AutoRickshaw:[5,5,3,2],
  Scooter2:[9,11,13,15],Tractor:[1.5,1.2,4,5],
  Maruti800:[3,3,3,0],WagonR:[4,3,3,0],Swift:[4,3,3,0],Scorpio:[4,2,1.5,0],Innova:[3,2,1,0],Compact:[3,4,4,0],Hatch:[4,4,3,0],Hatch80:[2,2,2,0],Sedan:[4,3,2,0],Wagon:[2,2,2,0],EHatch:[2.5,3,2.5,0],ECar:[3,3,2,0],OldTaxi:[3,4,2,0],WagonTaxi:[3,3,2,0],PickupD:[4,3,2,0],Suv:[4,2.5,1.5,0],Jeep:[3,2,1.5,0],
  HiAce:[5,2.5,.6,0],VanHire:[4,3,1.5,0],EMicro:[4,4,.8,0],SchoolVan:[4,5,4,0],Ambulance:[1.6,1.6,.6,0],PoliceVan:[1.4,1.6,.6,0],IndianBus:[3.6,1,0,0],Coach:[2.4,.5,0,0],CoachA:[2.4,.3,0,0],SchoolBus:[2.5,3.2,1.2,0],Hatch2:[3.4,3.6,3,0],BusLong:[2.6,.5,0,0],TruckNose:[3,.9,.1,0],HighAmbulance:[1.2,1.2,.4,0],JeepPolice:[1.4,1.4,.6,0],JeepLong:[2.4,1.8,1.4,0],Micro2:[3,2,1,0],PickupS:[3,2.2,1.6,0],Tata2515:[3,.7,0,0],Tipper:[4,1,.25,0],MidiBus:[3.4,2,.2,0]};
const CARS=['Maruti800','WagonR','Swift','Scorpio','Innova','Compact','Hatch','Hatch80','Sedan','Wagon','EHatch','ECar','OldTaxi','WagonTaxi','PickupD','Suv','Jeep','Hatch2','JeepLong','PickupS'],TWO=['Pulsar135','TVS_Apache','FZ16','RX100','scooter','Scooter2','bike'];
// what stands at the roadside instead of the few models the map was made with: about the same size
const PARK={Maruti800:['Hatch80','Compact','EHatch'],WagonR:['Compact','EHatch','Hatch80'],Swift:['Hatch','ECar','Compact','Hatch2'],Scorpio:['Suv','Jeep','JeepLong'],Innova:['Innova','Sedan','Wagon','OldTaxi','WagonTaxi','Suv'],HiAce:['HiAce','VanHire','SchoolVan','EMicro','Micro2']};
const ALL=new THREE.Sphere(new THREE.Vector3,1e5);   // never left out, and nobody works it out from corners that are gone
const cell=(x,z,s,k=0)=>dice(Math.floor(x/s)*7919+Math.floor(z/s)*104729+k*31);
export const instead=(name,x,z)=>{const l=PARK[name];if(!l)return null;const r=dice(Math.round(x*7)*31+Math.round(z*13));r();if(r()>.68&&!SPECS[name]?.car)return null;const q=cell(x,z,220,name.length);q();const a=q()*l.length|0,b=q()*l.length|0;return l[r()<.6?a:b]};
export const NEW=Object.keys(SPECS).filter(t=>SPECS[t].car);
// the number a parked vehicle has for good
const baseNo=p=>Math.abs(Math.round(p.x*7+p.z*13))*4+2;let town=null;
// (one of its kind that stands beside it does not have the same colour: the one further east gives way)
export const parkNo=p=>{if(p.no!==undefined)return p.no;let n=baseNo(p);if(town&&p.k!==undefined){const t=kindOf(town.obj[p.k].name),K=SPECS[t]?.kind,L=[];if(K&&t!=='AutoRickshaw'){for(const T of town.near(p.x,p.z))for(const q of T.obj)if(q.k===p.k&&q!==p&&Math.abs(q.z-p.z)<7&&Math.abs(q.x-p.x)<7&&(q.x<p.x||q.x===p.x&&q.z<p.z))L.push(look(t,q.no??baseNo(q),K).ci);if(L.length)n=apart(t,n,K,c=>L.includes(c))}}return p.no=n};
export class Fleet{
  constructor(draw){this.D=draw;this.G=draw.G;this.w=this.G.world;this.low=this.G.q.low;this.top=this.low?8:14;this.got=new Map;this.queue=[];this.now=0;this.list=new Set(Object.keys(MIX).filter(t=>!SPECS[t].car));this.w.fleet=this;town=this.w;this.w.obj.forEach(o=>{if(o.fleet)o.half??=[SPECS[o.name].len/2,SPECS[o.name].wid/2,SPECS[o.name].hgt]})}
  // the two pictures, once
  async pictures(n){await this.words();await carCell(this.G.R,n,this.low)}
  words(){return this.pics??=(async()=>{const s=this.low?'_s':'',b=await createImageBitmap(await(await fetch(`data/car/sheet${s}.webp`)).blob());await sheet(this.low,b)})().catch(e=>{this.pics=null;throw e})}
  // ---- which kinds are about in this quarter at this hour
  roster(){const f=this.G.camera.focus,h=this.G.light?.time??12,key=Math.floor(f.x/380)+','+Math.floor(f.z/380)+','+Math.floor(h/1.5);if(key===this.key)return this.list;if(this.key)this.calm=this.now+4;this.key=key;const r=cell(f.x,f.z,380,Math.floor(h/1.5)+5),low=this.low,L=new Set;for(let i=0;i<4;i++)r();
    const take=(from,n)=>{const l=from.filter(t=>!L.has(t));while(n-->0&&l.length){let s=0;for(const t of l)s+=MIX[t][1]+MIX[t][0]*.5;let x=r()*s,i=0;while(i<l.length-1&&(x-=MIX[l[i]][1]+MIX[l[i]][0]*.5)>0)i++;L.add(l.splice(i,1)[0])}};
    take(TWO,low?5:6);{const E=['ERick','ERick2','ERick3'];if(low){L.add(E.splice(r()*3|0,1)[0]);L.add(ELOAD[r()*4|0]);if(r()<.3)L.add('TukTuk')}else{for(const t of E)L.add(t);for(const t of ELOAD)L.add(t);L.add('TukTuk')}}L.add('AutoRickshaw');take(CARS.filter(t=>SPECS[t].car),low?4:8);take(CARS,low?2:3);const night=h<5.5||h>20.5,school=h>=8.2&&h<10.6||h>=15.2&&h<17.4;
    L.add(['HiAce','VanHire','EMicro','Micro2'][r()*4|0]);if(!low){L.add('HiAce');L.add('VanHire');L.add('EMicro');L.add('Micro2')}if(school){const b=r()<.5;if(!low||b)L.add('SchoolBus');if(!low||!b)L.add('SchoolVan')}if(r()<(night?.5:.22))L.add(r()<.5?'PoliceVan':'JeepPolice');if(r()<.2)L.add(r()<.5?'Ambulance':'HighAmbulance');
    L.add('Tractor');const big=['IndianBus','Coach','CoachA','BusLong','Tata2515','TruckNose','Tipper','MidiBus'];if(low)for(let i=0;i<5;i++)big.splice(r()*big.length|0,1);for(const t of big)L.add(t);this.list=L;if(this.G.started)for(const t of L)if(SPECS[t].car)this.need(t);return L}
  // ---- models
  need(t){const n=SPECS[t]?.car;if(!n)return true;const e=this.got.get(n);if(e){e.used=this.now;return!!e.set}if(this.now<this.calm)return false;/* only passing through */if(this.got.size>=this.top&&!this.room())return false;const q={n,used:this.now,set:null};this.got.set(n,q);this.queue.push(q);this.pump();return false}
  // the one that was not seen for the longest time goes
  room(){let b=null;const want=new Set([...this.list].map(t=>SPECS[t].car)),on=new Set((this.G.traffic?.list||[]).map(v=>SPECS[v.type].car));for(const e of this.got.values())if(e.set&&!on.has(e.n)&&this.now-e.used>(want.has(e.n)?60:15)&&(!b||e.used<b.used))b=e;if(!b)return false;this.drop(b);return true}
  drop(e){this.got.delete(e.n);for(const l of e.set.lod)for(const m of[l.m,l.gl])if(m){m.removeFromParent();freeGeo(m.geometry);m.dispose?.()}for(const o of this.w.obj)if(o.fleet&&SPECS[o.name].car===e.n){for(const m of o.own||[]){m.removeFromParent();m.geometry.dispose();m.dispose?.()}o.near=o.mid=o.low=o.own=null}for(const t of NEW)if(SPECS[t].car===e.n)delete this.D.sets[t];this.w.dirty=true}
  async pump(){if(this.busy)return;this.busy=true;try{while(this.queue.length){const e=this.queue.shift();try{await this.pictures(e.n);await this.load(e)}catch(x){console.warn('vehicle',e.n,x);this.got.delete(e.n);await new Promise(r=>setTimeout(r,3000))}}}finally{this.busy=false}}
  async load(e){const D=this.D,w=this.w,low=this.low,I=SPECS[NEW.find(t=>SPECS[t].car===e.n)],a=(await w.gl.loadAsync(`data/car/${e.n}_m.glb`)).scene,b=low?null:(await w.gl.loadAsync(`data/car/${e.n}.glb`)).scene,X=a.userData;for(const r of[a,b])if(r){allMetres(r,e.n);r.updateMatrixWorld(true)}
    const part=(r,f)=>{const L=[];r.traverse(o=>{if(o.isMesh&&f(o))L.push(o)});return L},lev=n=>part(a,o=>(o.name+o.parent.name).includes(n)),G=[];
    if(low)G.push([this.geo(lev('mid'),X,I)],[this.geo(lev('low'),X,I)]);else G.push([this.geo(part(b,o=>!o.material.transparent),X,I),this.geo(part(b,o=>o.material.transparent),X,I)],[this.geo(lev('mid'),X,I)]);
    const cab=cabin(I);if(!low&&cab&&G[0][0])sitter(G[0][0],I.seat.h,I);const set={lod:[],n:e.n},cap=low?[6,12]:[14,24],to=low?[14,1e9]:[this.G.q.objNear*1.5,1e9];G.forEach(([g,p],i)=>D.level(set,g,p,cap[i],to[i],e.n+i));D.lampsOf(set,I,X.R||X.wr||.3,G[1][0]);await w.warm(set.lod.flatMap(l=>l.gl?[l.m,l.gl]:[l.m]));e.set=set;e.used=this.now;for(const t of NEW)if(SPECS[t].car===e.n)D.sets[t]=set;
    for(const o of w.obj)if(o.fleet&&SPECS[o.name].car===e.n)D.parked(o,set);
    /* the corners are now with the graphics card or in our own arrays: nothing is kept twice */for(const r of[a,b])r?.traverse(o=>{if(o.isMesh){for(const k in o.geometry.attributes)(o.geometry.attributes[k].data||o.geometry.attributes[k]).lent=true;if(o.geometry.index)o.geometry.index.lent=true;freeGeo(o.geometry)}});for(const l of set.lod)for(const m of[l.m,l.gl])if(m)m.geometry.boundingSphere=m.boundingSphere=ALL;for(const o of w.obj)if(o.fleet&&SPECS[o.name].car===e.n)for(const m of o.own||[])m.geometry.boundingSphere=m.boundingSphere=ALL;for(const[g,p]of G)for(const q of[g,p])if(q)lendGeo({attributes:Object.fromEntries(['position','normal','uv','vcol','vt','wh'].map(k=>[k,q.attributes[k]])),index:q.index});w.dirty=true}
  // one or more pieces -> a single geometry with the corners the shared shader wants
  geo(L,X,I){let nv=0,ni=0;for(const o of L){nv+=o.geometry.attributes.position.count;ni+=o.geometry.index.count}if(!nv)return null;const P=new Float32Array(nv*3),N=new Int8Array(nv*4),U=new Float32Array(nv*2),C=new Uint8Array(nv*4),T=new Uint8Array(nv*4),H=new Float32Array(nv*2),J=nv>65535?new Uint32Array(ni):new Uint16Array(ni),v=new THREE.Vector3,nm=new THREE.Matrix3,W=Object.values(X.wheels||{}),cab=cabin(I);let o=0,q=0;
    for(const m of L){const A=m.geometry.attributes,E=m.matrixWorld,n=A.position.count,x=m.geometry.index;nm.getNormalMatrix(E);for(let i=0;i<n;i++){const k=o+i;v.fromBufferAttribute(A.position,i).applyMatrix4(E).toArray(P,k*3);const px=v.x,py=v.y,pz=v.z;v.fromBufferAttribute(A.normal,i).applyMatrix3(nm).normalize();N[k*4]=v.x*127;N[k*4+1]=v.y*127;N[k*4+2]=v.z*127;if(A.uv){U[k*2]=A.uv.getX(i);U[k*2+1]=A.uv.getY(i)}
        const code=A._vt.getY(i),rm=Math.round(A._crm.getW(i)*255);for(let c=0;c<3;c++)C[k*4+c]=A._crm.getComponent(i,c)*255;C[k*4+3]=code;T[k*4]=A._vt.getX(i);T[k*4+1]=(rm>>4)*17;T[k*4+2]=(rm&15)*17;T[k*4+3]=A._vt.getZ(i);
        let w=null;for(const c of W)if(X.wr?Math.hypot(px-c[0],py-c[1])<X.wr*1.03&&Math.abs(Math.abs(pz)-Math.abs(c[2]))<X.ww[c[0]>0?0:1]*.75:code===246&&Math.abs(px-c[0])<(X.R||.3)*1.25)w=c;if(w){H[k*2]=w[0];H[k*2+1]=w[1]}else{H[k*2]=px/I.len+.5;H[k*2+1]=-Math.max(0,py/I.hgt)}if(cab&&!m.material.transparent&&A._vt.getW(i)>0&&!A._vt.getZ(i)&&py>cab.from)window_(cab,k,U,C,T)}
      for(let i=0;i<x.count;i++)J[q++]=o+x.getX(i);o+=n}
    const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,4,true));g.setAttribute('uv',new THREE.BufferAttribute(U,2));g.setAttribute('vcol',new THREE.BufferAttribute(C,4,true));g.setAttribute('vt',new THREE.BufferAttribute(T,4));g.setAttribute('wh',new THREE.BufferAttribute(H,2));g.setIndex(new THREE.BufferAttribute(J,1));return g}
  // once a frame
  tick(dt){this.now+=dt;if((this.t=(this.t||0)-dt)<0){this.t=1;this.roster();if(this.G.started&&(this.go=(this.go||0)+1)>2)for(const t of this.list)if(SPECS[t].car)this.need(t)}}
}
// how a parked or left vehicle looks: the same as in traffic with the same number
export const parkLook=(name,p)=>{const t=kindOf(name);return p.lk?.t===t&&p.lk.no===p.no?p.lk:(parkNo(p),p.lk=Object.assign(look(t,p.no,SPECS[t]?.kind),{t,no:p.no}))};
