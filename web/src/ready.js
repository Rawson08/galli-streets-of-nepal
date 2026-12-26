import {chipwork} from './pause.js';
// No waiting while playing: a thing whose shader or pictures are not ready yet is left out of the picture, made ready beside the game, and shown a moment later.
// Works for everything in the scene, whoever added it. on = only while the game loop draws (test pictures wait for everything instead).
const MAPS=['map','normalMap','roughnessMap','metalnessMap','aoMap','emissiveMap','alphaMap'];
export class Ready{
  constructor(R,scene,cam,target){this.on=false;this.R=R;this.scene=scene;this.cam=cam;this.target=target;this.done=new WeakMap;this.asked=new WeakMap;this.queue=[];this.busy=0;this.working=false;
    const draw=R.renderBufferDirect.bind(R);R.renderBufferDirect=(c,s,g,m,o,r)=>{if(this.on&&s===scene&&!this.ok(m,o))return;
      if(this.first&&s===scene){const k=this.kind(o),d=this.first.get(m)||0;if(d&k)return;if(performance.now()>this.till){this.left++;return}this.first.set(m,d|k)}
      draw(c,s,g,m,o,r)}}
  // the first use of a shader is slow in the driver as well: draw a few new ones on the canvas, under the picture that follows in the same frame. Returns how many are left
  under(seen,ms=6){const R=this.R,t=R.getRenderTarget();this.first=seen;this.till=performance.now()+ms;this.left=0;try{R.setRenderTarget(null);R.render(this.scene,this.cam)}finally{this.first=null;R.setRenderTarget(t)}return this.left}
  // the same material needs another shader for instanced, coloured, skinned or shadow-receiving things
  kind(o){return 1<<((o.isInstancedMesh?1:0)|(o.isInstancedMesh&&o.instanceColor?2:0)|(o.isSkinnedMesh?4:0)|(o.receiveShadow?8:0))}
  ok(m,o){const k=this.kind(o),d=this.done.get(m)||0;if(d&k)return true;const a=this.asked.get(m)||0;if(!(a&k)){
      this.asked.set(m,a|k);
      // A newly selected ride can otherwise wait behind the entire street.
      // Check ancestry only once per new material and shader variant.
      let p=o;while(p&&p!==this.priority)p=p.parent;
      if(p)this.prepare(m,o,k);
      else{this.queue.push([m,o,k]);if(!this.working)this.work()}
    }return false}
  // what is drawn already counts as ready
  mark(o){for(const m of[].concat(o.material))this.done.set(m,(this.done.get(m)||0)|this.kind(o))}
  async pictures(m,U){const R=this.R,rest=()=>new Promise(r=>setTimeout(r,0)),T=new Set;for(const n of MAPS)if(m[n]?.isTexture)T.add(m[n]);for(const n in U||{}){const v=U[n]?.value;if(v?.isTexture)T.add(v)}
    for(const t of T){if(t.isRenderTargetTexture||!t.image||R.properties.get(t).__version===t.version)continue;if(t.image instanceof HTMLImageElement&&t.image.complete){const i=t.image;t.image=await createImageBitmap(i,{imageOrientation:t.flipY?'flipY':'none',premultiplyAlpha:'none',colorSpaceConversion:'none'}).catch(()=>i)}if(chipwork()){(this.late??=new Set).add(t);continue}await rest();R.initTexture(t)}}
  async work(){this.working=true;while(this.queue.length)await this.prepare(...this.queue.shift());this.working=false}
  async prepare(m,o,k){this.busy++;const R=this.R,done=this.done,rest=()=>new Promise(r=>setTimeout(r,0));try{
      await this.pictures(m,m.uniforms);
      await rest();const old=R.getRenderTarget(),to=this.target();let w;try{if(to)R.setRenderTarget(to);w=R.compileAsync(o,this.cam,this.scene)}finally{R.setRenderTarget(old)}await Promise.race([w,new Promise(r=>setTimeout(r,8000))])
      await this.pictures(m,R.properties.get(m).uniforms);   // pictures that only the shader knows about
      // three asks the driver for the names inside a shader at its first draw and waits for the answer behind everything that is still to be done: ask here, between two pictures
      const g=R.properties.get(m).currentProgram;if(g?.isReady()){await rest();g.getUniforms();g.getAttributes()}
    }catch(e){console.warn('ready',e)}done.set(m,(done.get(m)||0)|k);this.busy--}
}
