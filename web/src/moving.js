import {WebGLRenderTarget,DepthTexture,UnsignedIntType,UnsignedShortType,DepthFormat,RedFormat,LessEqualCompare,LinearFilter,Matrix4} from 'three';
// A shadow picture is depth alone, but three gives it colours as well, four bytes a dot that nobody looks at: 48 MB too many for 4096 dots each way. Made here with one byte instead,
// and with two bytes of depth instead of four: steps of 5 mm close by and 26 mm for the whole town, far below what the shadows are moved to keep things from shading themselves.
// A device that will not have it so (none known) gets what three makes.
const made=(R,w,h,look)=>{const go=(o,type)=>{const m=new WebGLRenderTarget(w,h,{...o,depthTexture:new DepthTexture(w,h,type)});m.depthTexture.format=DepthFormat;if(look)Object.assign(m.depthTexture,look);return m},m=go({format:RedFormat},UnsignedShortType),gl=R.getContext(),t=R.getRenderTarget();R.setRenderTarget(m);const ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;R.setRenderTarget(t);if(ok)return m;m.dispose();return go({},UnsignedIntType)};
export const slim=(R,s)=>{if(s.map||!s.mapSize.x)return;s.map=made(R,s.mapSize.x,s.mapSize.y,{compareFunction:LessEqualCompare,minFilter:LinearFilter,magFilter:LinearFilter});s.camera.updateProjectionMatrix()};
// Shadows of what moves, new in every picture, while those of the town are drawn every second picture only. Before, both waited: at 90 km/h the own vehicle's shadow
// lay .4 m behind in every second picture, and the whole vehicle blinked. The town's part is kept as a copy; the moving things are drawn over it.
// on() = the town's part is saved in this picture; mine() = the things that move (roots in the scene)
export class Moving{
  constructor(R,scene,sun,on,mine){this.R=R;this.kept=false;const M=R.shadowMap,all=M.render,s=sun.shadow,A=new Matrix4,B=new Matrix4,a=new Matrix4,b=new Matrix4,none=()=>{},group={visible:true,layers:{test:()=>true},children:null};
    // over what is there already, seen from where the sun stood for the copy
    const over=(L,cam)=>{group.children=L;const clear=R.clear;a.copy(sun.matrixWorld);b.copy(sun.target.matrixWorld);sun.matrixWorld.copy(A);sun.target.matrixWorld.copy(B);R.clear=none;s.needsUpdate=M.needsUpdate=true;try{all.call(M,[sun],group,cam)}finally{R.clear=clear;sun.matrixWorld.copy(a);sun.target.matrixWorld.copy(b)}};
    M.render=(lights,sc,cam)=>{if(sc!==scene||!M.enabled||!M.autoUpdate&&!M.needsUpdate||!lights.includes(sun)||s.autoUpdate||!on()){if(sc===scene&&(M.autoUpdate||M.needsUpdate)&&(s.autoUpdate||s.needsUpdate))this.kept=false;return all.call(M,lights,sc,cam)}
      const L=mine();
      if(s.needsUpdate||!this.kept){s.needsUpdate=true;const hid=L.filter(o=>o.visible);for(const o of hid)o.visible=false;try{all.call(M,lights,sc,cam)}finally{for(const o of hid)o.visible=true}
        A.copy(sun.matrixWorld);B.copy(sun.target.matrixWorld);this.copy(s.map,this.store(s.map));this.kept=true}
      else{all.call(M,lights,sc,cam);this.copy(this.rt,s.map)}
      over(L,cam)}}
  store(m){if(this.rt?.width!==m.width){this.rt?.dispose();this.rt=made(this.R,m.width,m.height)}return this.rt}
  copy(from,to){const R=this.R,gl=R.getContext(),S=R.state,f=t=>R.properties.get(t).__webglFramebuffer,w=from.width,h=from.height;S.bindFramebuffer(gl.READ_FRAMEBUFFER,f(from));S.bindFramebuffer(gl.DRAW_FRAMEBUFFER,f(to));gl.disable(gl.SCISSOR_TEST);gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.DEPTH_BUFFER_BIT,gl.NEAREST);
    S.bindFramebuffer(gl.READ_FRAMEBUFFER,null);const t=R.getRenderTarget();R.setRenderTarget(null);R.setRenderTarget(t)}
}
