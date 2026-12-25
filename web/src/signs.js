// Road signs as Nepal has them: speed limits, no parking, crossings, school, hospital, sharp bends, blue direction boards, arrows where the middle strip ends.
// Where they stand follows from the road network; a free place beside the road is looked for when that piece of the town is there. All of them are one draw call.
import * as THREE from 'three';
import {oneway,wide} from './jobs/nav.js';
import {RETRO,lamps,others} from './retro.js';
import {lend} from './slim.js';
import PLACES from './sign_places.js';
const S={v20:0,v40:1,v60:2,park:3,enter:4,cross:5,school:6,right:7,left:8,hosp:9,one:10,narrow:11,ring:12,nose:13,up:14,toL:15,toR:16,plain:17};
const NAMES=['bus_park','hospital','traffic_chowk','mahendra_chowk','golpark','tinau_bridge','jitgadhi','fulbari','city_office','hatbazar','amarpath','campus'];
const uv=i=>[((i%6)*170+4)/1024,1-((i/6|0)*160+160)/1024,162/1024,160/1024],name=i=>[(i%2)*.5,1-(480+(i>>1)*90+90)/1024,.5,90/1024];
const wrap=a=>a-Math.PI*2*Math.round(a/(Math.PI*2)),CAP=260;
// what is on a sign: a number of S for one plate, a list of [arrow, name] rows for a board
const plates=c=>{if(!Array.isArray(c))return c===S.nose?[[uv(c),0,1.05,.5,.64]]:[[uv(c),0,2.25,.72,.72]];const P=[],top=2.25+c.length*.5;c.forEach(([a,k],i)=>{const y=top-.25-i*.5;P.push([name(k),.27,y,2.66,.49],[uv(a),-1.31,y,.5,.49])});return P};
const key=s=>Math.round(s.x)+'_'+Math.round(s.z)+'_'+Math.round((s.h<-3.1?s.h+Math.PI*2:s.h)*10);   // -180 and +180 degrees are the same
export class Signs{
  constructor(G){this.G=G;this.w=G.world;this.at=[1e9,0];this.n=0;this.seen=0;// the plan and the places are worked out beforehand (tools/signs_clear.mjs bake): [x, z, way it is read, half the road, what is on it, place]
    this.table=PLACES;this.spots=[];if(!globalThis.noSigns)for(const k in PLACES){const[x,z,h,half,c,at]=PLACES[k],s={key:k,x,z,h,half,c,at,P:plates(c)};if(Array.isArray(c))s.board=true;if(c===S.nose)s.mid=true;this.spots.push(s)}this.sort();
    // front, back and post: 0 1 2 in position.z
    const p=[],ix=[],quad=(k,f)=>{const o=p.length/3;for(const[x,y]of[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])p.push(x,y,k);ix.push(...(f?[0,2,1,0,3,2]:[0,1,2,0,2,3]).map(i=>i+o))};quad(0);quad(1,true);
    for(let s=0;s<4;s++){const o=p.length/3,a=s*Math.PI/2+Math.PI/4,b=a+Math.PI/2;for(const[t,y]of[[a,0],[b,0],[b,1],[a,1]])p.push(t,y,2);ix.push(o,o+2,o+1,o,o+3,o+2)}
    const g=new THREE.InstancedBufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(new Float32Array(p.length),3));g.setIndex(ix);
    this.A={};for(const k of['sp','sq','su','sr']){const a=this.A[k]=new THREE.InstancedBufferAttribute(new Float32Array(CAP*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a)}g.instanceCount=0;
    const m=this.mat=new THREE.MeshStandardMaterial({roughness:.5,metalness:0,visible:false}),U={...lamps(this.w.U)};
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
      // sp: foot x y z and the way it faces; sq: middle and size of the plate; sr: post at, height of the post, lean
      s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 sp,sq,su,sr;varying vec2 vQ;varying float vK;varying vec3 vPw,vNo;')
       .replace('#include <beginnormal_vertex>','float sn=sin(sp.w),cs=cos(sp.w);vec3 ln=position.z<.5?vec3(0.,0.,1.):position.z<1.5?vec3(0.,0.,-1.):vec3(cos(position.x),0.,sin(position.x));vec3 objectNormal=vec3(ln.x*cs+ln.z*sn,ln.y,ln.z*cs-ln.x*sn);')
       .replace('#include <begin_vertex>','vec3 q=position.z<1.5?vec3(sq.x+position.x*sq.z,sq.y+position.y*sq.w,position.z<.5?.035:.03):vec3(sr.x+cos(position.x)*.045,position.y*sr.y,sin(position.x)*.045-.02);vec3 transformed=sp.xyz+vec3(q.x*cs+q.z*sn,q.y,q.z*cs-q.x*sn);vQ=su.xy+(position.xy+.5)*su.zw;vK=position.z;vPw=transformed;vNo=objectNormal;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vQ;varying float vK;varying vec3 vPw,vNo;'+RETRO)
       .replace('#include <map_fragment>','vec3 shine=vec3(0.);if(vK<1.5){vec4 c=texture2D(map,vQ);if(c.a<.5)discard;if(vK<.5){diffuseColor.rgb=c.rgb;shine=c.rgb*retro(vPw,vNo)*mix(2.6,2.,smoothstep(.1,.3,c.b-c.r));/* blue gives back less than white */}else diffuseColor.rgb=vec3(.33,.34,.35);}else diffuseColor.rgb=vec3(.36,.37,.38);')
       .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=shine;')};
    m.customProgramCacheKey=()=>'signs';m.map=new THREE.Texture;m.map.colorSpace=THREE.SRGBColorSpace;const lo=G.q.low;new THREE.TextureLoader().load('data/k/road.webp',t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=lo?4:8;m.map=lend(t);m.visible=true;m.needsUpdate=true});
    this.m=new THREE.Mesh(g,m);this.m.frustumCulled=false;this.m.receiveShadow=true;this.m.name='signs';this.m.visible=false;G.scene.add(this.m)}
  // every sign of the town: {x,z,h: the way traffic goes that reads it, half: half the road, P:[[cell,x,y,w,h]], mid: stands in the middle}
  plan(){const G=this.G,g=G.graph,o=[],PL=G.places||[],place=id=>PL.find(p=>p.id===id),q={};
    const one=k=>S[k],put=(e,s,d,c,x={})=>{if(!e||!this.w.within(e.pts[0][0],e.pts[0][1],4))return;g.at(e,s,d,0,q);const r={x:q.x,z:q.z,h:q.h,half:wide(e)/2,c,P:plates(c),e,s,d,...x};if(!o.some(a=>Math.hypot(a.x-r.x,a.z-r.z)<(x.gap??16)&&Math.abs(wrap(a.h-r.h))<1))o.push(r)};
    const E=g.edges.filter(e=>e.main&&e.w>=4&&!/service|track|rest/.test(e.c)),ways=e=>oneway(e)?[1]:[1,-1],ringy=e=>oneway(e)&&e.len<60&&e.ring;
    // blue boards on the main roads, three places at most, the arrow from the way there
    for(const[x,z,h,l]of[[151,900,Math.PI,['hospital','mahendra_chowk','golpark']],[138,760,0,['bus_park']],[160,480,Math.PI,['mahendra_chowk','traffic_chowk','golpark']],[143,480,0,['hospital','bus_park']],[205,150,Math.PI,['traffic_chowk','golpark']],[222,60,0,['mahendra_chowk','hospital','bus_park']],[268,-190,0,['traffic_chowk','mahendra_chowk','bus_park']],[262,-170,Math.PI,['golpark','campus']],[340,-650,Math.PI,['campus','golpark']],[350,-700,0,['traffic_chowk','hospital','bus_park']],[330,-1030,0,['traffic_chowk','bus_park']],[-180,-236,1.5,['amarpath','traffic_chowk','bus_park']],[-150,-233,-1.5,['tinau_bridge','jitgadhi','fulbari']],[-420,-262,1.5,['tinau_bridge','amarpath']],[-520,-272,-1.5,['fulbari']],[60,-90,1.2,['traffic_chowk','bus_park']],[30,120,0,['mahendra_chowk','bus_park']],[-560,-276,1.5,['jitgadhi','tinau_bridge','traffic_chowk']]]){
      let e=null,b=60,s=0,d=1;for(const f of E){if(f.w<7)continue;for(let i=0;i<=f.len;i+=4)for(const k of ways(f)){g.at(f,i,k,0,q);const D=Math.hypot(q.x-x,q.z-z)+Math.abs(wrap(q.h-h))*22;if(D<b){b=D;e=f;s=i;d=k}}}if(!e)continue;
      g.at(e,s,d,0,q);const hx=q.h,X=q.x,Z=q.z,rows=[];for(const id of l){const p=place(id),r=p&&g.route(X,Z,p.x,p.z);if(!r||r.length<2)continue;let L=0,a=null,first=null;for(let i=1;i<r.length&&L<130;i++){const u=r[i][0]-r[i-1][0],v=r[i][1]-r[i-1][1],n=Math.hypot(u,v);if(n<.1)continue;a=Math.atan2(u,v);first??=a;L+=n}if(a===null)continue;const t=wrap(a-hx);if(Math.abs(wrap(first-hx))>1.4)continue;rows.push([t>.75?S.toL:t<-.75?S.toR:S.up,NAMES.indexOf(id)])}
      if(!rows.length)continue;put(e,s,d,rows,{board:true,gap:30})}
    // the arrows where the middle strip begins, seen by those who come towards it
    const T=E.filter(e=>oneway(e)&&!ringy(e)),side=(e,s)=>{g.at(e,s,1,0,q);const x=q.x,z=q.z,h=q.h;let b=null;for(const f of T){if(f===e)continue;for(let i=1;i<f.pts.length;i++){const A=f.pts[i-1],B=f.pts[i],dx=B[0]-A[0],dz=B[1]-A[1],t=((x-A[0])*dx+(z-A[1])*dz)/(dx*dx+dz*dz||1);if(t<0||t>1)continue;if(Math.cos(Math.atan2(dx,dz)-h)>-.9)continue;const X=A[0]+dx*t,Z=A[1]+dz*t,d=Math.hypot(X-x,Z-z);if(d>8&&d<30&&(X-x)*-Math.cos(h)+(Z-z)*Math.sin(h)>0&&(!b||d<b[2]))b=[X,Z,d]}}return b&&{x:(x+b[0])/2,z:(z+b[1])/2,h}};
    for(const e of T){let was=null;const prev=g.nodes[e.a].e.some(f=>f.b===e.a&&T.includes(f));for(let s=0;s<=e.len;s+=3){const m=side(e,s);if(m&&!was&&(s>0||!prev))o.push({...m,half:0,mid:true,c:S.nose,P:plates(S.nose)});was=m}}
    // speed limits; no entry for those who would go the wrong way up a divided road
    for(const e of E){if(ringy(e))continue;const big=/trunk/.test(e.c),mid=/secondary|tertiary/.test(e.c);if((big||mid)&&e.len>60)for(const d of ways(e))for(let s=30;s<e.len;s+=420)put(e,s,d,one(big?'v40':'v20'),{gap:200});
      if(oneway(e)&&e.len>60&&!T.some(f=>f.b===e.a&&f.len>40)){put(e,12,1,one('one'));put(e,8,-1,one('enter'),{gap:1})}}
    // near a place: [place, sign, how far before it]
    for(const[id,k,r]of[['kanti','school',85],['campus','school',85],['hospital','hosp',95],['lions_eye','hosp',80],['traffic_chowk','cross',70],['mahendra_chowk','ring',85],['golpark','ring',85],['bus_park','cross',80],['hatbazar','cross',60],['tinau_bridge','narrow',125],['traffic_chowk','park',38],['bus_park','park',45],['mahendra_chowk','park',55],['ram_mandir','park',30],['hospital','park',50]]){const p=place(id);if(!p)continue;let n=0;for(const e of E)if(e.w>=5&&!ringy(e))for(const d of ways(e))for(let s=2,was=null;s<e.len&&n<6;s+=3){g.at(e,s,d,0,q);const D=Math.hypot(q.x-p.x,q.z-p.z);if(was!==null&&(k==='park'?was<r&&D>=r:was>=r&&D<r)){n++;put(e,s,d,one(k),{gap:14})}was=D}}
    // sharp bends
    for(const e of E)if(e.w>=5&&!oneway(e))for(const d of[1,-1])for(let s=45;s<e.len-12;s+=5){g.at(e,s-12,d,0,q);const a=q.h;g.at(e,s+12,d,0,q);const t=wrap(q.h-a);if(Math.abs(t)>1.05){put(e,s-38,d,one(t>0?'left':'right'),{gap:90});s+=60}}
    return o}
  // only for tools/signs_clear.mjs, and only when the lanes of the traffic are there: they know which roads are roundabouts
  replan(){this.spots=this.plan().map(s=>({key:key(s),...s}));this.sort()}
  // which square of the map each one stands in: where it really stands, not where it was planned. The square next to it may not be there yet
  sort(){const T0=this.w.w.tile;this.by=new Map;for(const s of this.spots){const c=s.at||[s.x,s.z],k=Math.floor(c[0]/T0)+'_'+Math.floor(c[1]/T0);if(!this.by.has(k))this.by.set(k,[]);this.by.get(k).push(s)}}
  // does the sign s have ground to stand on at x z? Each post on something that is not asphalt, or with its edge, a kerb, a wall or a fence at most 60 cm away. Parked things, stands and other posts do not count
  firm(s,x,z){const W=this.w;for(const k of s.board?[-1,1]:[0]){const X=x+Math.cos(s.h)*k,Z=z-Math.sin(s.h)*k;let ok=!W.isPaved(X,Z);for(let a=0;a<12&&!ok;a++)ok=!W.isPaved(X+Math.sin(a*.5236)*.6,Z+Math.cos(a*.5236)*.6);
    if(!ok)for(const t of W.tiles.values()){for(const q of t.polys||[]){if(ok)break;if(q.life||q.sign||q.x0>X+.6||q.x1<X-.6||q.z0>Z+.6||q.z1<Z-.6||q.x1-q.x0<.5&&q.z1-q.z0<.5)continue;const v=q.v;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2){const ax=v[j],az=v[j+1],dx=v[i]-ax,dz=v[i+1]-az,u=Math.max(0,Math.min(1,((X-ax)*dx+(Z-az)*dz)/(dx*dx+dz*dz||1)));if(Math.hypot(X-ax-dx*u,Z-az-dz*u)<.6){ok=true;break}}}if(ok)break}
    if(!ok)return false}return true}
  // every free place for one sign on the left of the road (or on the middle strip), the best first. tools/signs_clear.mjs takes the first that can be seen from the lane all the way
  places(s){const W=this.w,g=this.G.graph,nx=Math.cos(s.h),nz=-Math.sin(s.h),y0=W.height(s.x,s.z);if(y0===null)return[];const free=(x,z)=>{const y=W.height(x,z);if(y===null||Math.abs(y-y0)>1.3)return null;const w=s.board?1.35:.35;for(const k of s.board?[-w,0,w]:[0]){const q={x:x+nx*k,z:z+nz*k};if(W.collide(q,.3,y+.5)||W.collide(q,.3,y+2.4)||W.inside(q.x,y+2.4,q.z)||W.parked(q.x,q.z,1.3).length)return null;const n=g.nearest(q.x,q.z,false);if(!s.mid&&n&&n.d<Math.min(wide(n.e),n.e.w)/2+.15)return null}return y};
    const edge=(x,z)=>this.firm(s,x,z);   // bare ground, or a kerb, fence or wall right beside it: never out on the tarmac
    const o=[],sn=Math.sin(s.h),cs=Math.cos(s.h);
    if(s.mid){for(const k of[0,1,2,3,4,6,8,10,12,15,18,22]){const x=s.x+sn*k,z=s.z+cs*k,y=free(x,z);if(y!==null&&edge(x,z))o.push({x,y,z,c:k})}return o}
    for(const a of[0,-5,5,-10,10,-15,15,-20,20,-28,28])for(let k=s.half+.5+(s.board?1.35:0);k<s.half+(s.board?8.5:8);k+=.4){const x=s.x+nx*k+sn*a,z=s.z+nz*k+cs*a,y=free(x,z);if(y===null)continue;if(!edge(x,z))continue;const soft=!W.isPaved(x,z);o.push({x,y,z,c:(soft?0:1e4)+Math.abs(a)*20+k+(a>0?1:0)})}return o.sort((a,b)=>a.c-b.c)}
  stand(s){if(globalThis.noSigns)return null;/* tools/signs_clear.mjs looks for places in a town without signs */const p=s.at;if(p===0)return null;if(p){const y=this.w.height(p[0],p[1]);return y===null?null:{x:p[0],y,z:p[1],from:p[2]}}return this.places(s)[0]||null}
  settle(t,key){const l=t.signs=[];for(const s of this.by.get(key)||[]){const p=this.stand(s);if(!p)continue;l.push({...s,...p});for(const k of s.board?[-1,1]:[0]){const x=p.x-Math.cos(s.h)*k,z=p.z+Math.sin(s.h)*k,r=.06;t.polys.push({v:[x-r,z-r,x+r,z-r,x+r,z+r,x-r,z+r],x0:x-r,x1:x+r,z0:z-r,z1:z+r,y:p.y,h:s.mid?1.5:2.6,sign:1})}}}
  tick(){}
  frame(){const G=this.G,W=this.w,c=G.cam.position;others(W.U,G.traffic?.list||[],c,W.U.night.value);let ch=W.tiles.size!==this.seen;for(const[k,t]of W.tiles)if(!t.signs&&t.height&&t.polys){this.settle(t,k);ch=true;break}
    if(!ch&&Math.hypot(c.x-this.at[0],c.z-this.at[1])<15)return;this.seen=W.tiles.size;this.at=[c.x,c.z];const R=G.q.low?150:260,A=this.A;let n=0;
    for(const t of W.tiles.values())for(const s of t.signs||[]){if(Math.hypot(s.x-c.x,s.z-c.z)>R)continue;s.P.forEach((p,i)=>{if(n>=CAP)return;const o=n++*4,post=s.board?i<2:i===0;A.sp.array.set([s.x,s.y,s.z,s.h+Math.PI],o);A.sq.array.set([p[1],p[2],p[3],p[4]],o);A.su.array.set(p[0],o);A.sr.array.set([s.board?(i?-1:1):0,post?(s.mid?1.3:s.board?s.P[0][2]+.2:2.55):0,0,0],o)})}
    this.n=n;this.m.geometry.instanceCount=n;this.m.visible=n>0;for(const k in A)A[k].needsUpdate=true}
}
