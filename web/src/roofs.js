// What is above: a picture of the town from straight above, taken round the player while it rains. Falling drops, splashes, the wet road, the lens and the sound all ask it,
// so that no rain gets through a roof, a bridge or a floor. Height in two bytes. Drawn again only when he has moved some metres or something new was loaded.
import * as T from 'three';
const LOW=-60,HIGH=400;
// one set for everybody who asks: rain, road, river
export const RU={roofT:{value:null},roofO:{value:new T.Vector4(0,0,1,0)}};
export const ROOF=`uniform sampler2D roofT;uniform vec4 roofO;
float roofY(vec2 p){vec2 q=vec2(p.x-roofO.x,roofO.y-p.y)*roofO.z+.5;if(roofO.w<.5||max(abs(q.x-.5),abs(q.y-.5))>.49)return -999.;vec2 t=textureLod(roofT,q,0.).rg;return dot(t,vec2(65280.,255.))/65535.*${HIGH}.+${LOW}.;}
`;
export class Roofs{
  constructor(G,u){this.G=G;const low=G.q.low;this.span=low?72:96;this.n=low?192:320;this.wait=0;this.key='';this.data=null;this.reading=false;
    this.rt=new T.WebGLRenderTarget(this.n,this.n,{magFilter:T.NearestFilter,minFilter:T.NearestFilter});
    Object.assign(u,RU);this.o=RU.roofO;this.o.value.set(0,0,1/this.span,0);RU.roofT.value=this.rt.texture;
    const h=this.span/2,c=this.cam=new T.OrthographicCamera(-h,h,h,-h,1,HIGH+10);c.up.set(0,0,-1);
    // aH: a house that was taken away has a mark below -95
    this.mat=new T.ShaderMaterial({side:T.FrontSide,toneMapped:false,fog:false,vertexShader:'attribute float aH;varying float y;void main(){vec4 w=modelMatrix*vec4(position,1.);y=w.y;gl_Position=aH<-95.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*w;}',
      fragmentShader:`varying float y;void main(){float v=floor(clamp((y+${-LOW}.)/${HIGH}.,0.,1.)*65535.+.5),a=floor(v/256.);gl_FragColor=vec4(a/255.,(v-a*256.)/255.,0.,1.);}`});
    this.both=this.mat.clone();this.both.side=T.DoubleSide;   // bridges and halls: the road on a deck is ground and not drawn here, so its underside counts too
    this.scene=new T.Scene;this.scene.matrixWorldAutoUpdate=false;this.pool=[]}
  // both shaders built while the game loads, not at the first drop
  warm(){const g=new T.PlaneGeometry(1,1),L=[this.mat,this.both].map(m=>{const o=new T.Mesh(g,m);o.frustumCulled=false;this.scene.add(o);return o}),R=this.G.R,old=R.getRenderTarget();try{R.setRenderTarget(this.rt);R.render(this.scene,this.cam)}finally{R.setRenderTarget(old);for(const o of L)this.scene.remove(o);g.dispose()}}
  // everything solid that can keep rain off: the detailed tiles and the big buildings; no cables, leaves, signs, people or vehicles
  list(x,z){const W=this.G.world,L=[],R=this.span/2,H=W.w.tile/2+R+6;
    for(const t of W.tiles.values())if(Math.abs(t.g.position.x-x)<H&&Math.abs(t.g.position.z-z)<H)for(const o of t.g.children)if(o.isMesh&&(o.material===W.solid||o.material===W.fine||o.material===W.solidFar))L.push(o);   // walls, floors and roofs; no windows, stains or railings
    for(const p of this.G.landmarks?.all||[])if(p.m&&p.d<R*1.5)for(const o of p.m){const c=o.userData.c;if(c&&c.l===0&&!c.n.startsWith('leaf')&&c.n!=='wires')L.push(o)}
    L.push(...this.G.weather.overhead);return L}
  frame(dt,p){this.wait-=dt;const l=this.G.light;if(l&&this.o.value.w&&(l.due||l.drew))return;   // never in one picture with a shadow: that would be a jerk on a phone
    const o=this.o.value,moved=Math.max(Math.abs(p.x-o.x),Math.abs(p.z-o.y));if(this.wait>0&&moved<this.span/9)return;
    this.wait=.7;const L=this.list(p.x,p.z);let k=L.length+'';for(const m of L)k+=','+m.id;if(k===this.key&&moved<this.span/9&&o.w)return;this.key=k;this.draw(p,L)}
  draw(p,L){const R=this.G.R,c=this.cam,o=this.o.value,g=this.span/this.n,x=Math.round(p.x/g)*g,z=Math.round(p.z/g)*g;
    for(let i=this.pool.length;i<L.length;i++){const m=new T.Mesh(L[i].geometry,this.mat);m.matrixAutoUpdate=m.matrixWorldAutoUpdate=m.frustumCulled=false;this.pool.push(m);this.scene.add(m)}
    this.pool.forEach((m,i)=>{const s=L[i];m.visible=!!s;if(s){m.geometry=s.geometry;m.material=s.material!==this.G.world.solid&&s.material!==this.G.world.fine&&s.material!==this.G.world.solidFar?this.both:this.mat;m.matrixWorld.copy(s.matrixWorld);m.cells=s.cells;m.off=s.off}   /* cells.js then leaves out all that is outside the picture, and the walls */else m.geometry=EMPTY});
    c.position.set(x,HIGH+LOW+5,z);c.lookAt(x,0,z);c.updateMatrixWorld();const old=R.getRenderTarget(),auto=R.shadowMap.autoUpdate,col=R.getClearColor(new T.Color),al=R.getClearAlpha();R.shadowMap.autoUpdate=false;R.setClearColor(0,0);
    try{R.setRenderTarget(this.rt);R.clear();R.render(this.scene,c)}finally{R.setRenderTarget(old);R.shadowMap.autoUpdate=auto;R.setClearColor(col,al)}
    o.set(x,z,1/this.span,1);
    // the same picture for the sound and the lens, when the graphics chip has it ready
    this.read(x,z)}
  read(x,z){if(this.reading){this.late=[x,z];return}   // drawn again while the last one was still being read: once more afterwards
    this.reading=true;{const b=this.back??=new Uint8Array(this.n*this.n*4);this.G.R.readRenderTargetPixelsAsync(this.rt,0,0,this.n,this.n,b).then(()=>{this.back=this.data;this.data=b;this.dx=x;this.dz=z}).catch(()=>{}).finally(()=>{this.reading=false;const l=this.late;if(l){this.late=null;this.read(...l)}})}}
  // height of the highest thing at a place, or null when it is not known
  at(x,z){const d=this.data,n=this.n;if(!d)return null;const i=Math.floor(((x-this.dx)/this.span+.5)*n),j=Math.floor(((this.dz-z)/this.span+.5)*n);if(i<0||j<0||i>=n||j>=n)return null;const k=(j*n+i)*4;return(d[k]*256+d[k+1])/65535*HIGH+LOW}
}
const EMPTY=new T.BufferGeometry;
