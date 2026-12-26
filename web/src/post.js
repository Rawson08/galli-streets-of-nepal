// The picture effects of strong computers, in a file of their own (public/post.js): phones never load them.
export {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
export {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
export {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
export {SMAAPass} from 'three/examples/jsm/postprocessing/SMAAPass.js';
export {N8AOPass} from 'n8ao';
// The shading pass draws the see-through things two more times, to know how much of the shading they hide. It went through the whole scene for that, worked out again where everything is
// and drew the sun's shadows again, twice in every picture. Only the opacity of these drawings is used: take the see-through things the picture itself has just drawn, and nothing else.
export function sparing(ao,R,scene,cam){
  const seen=new Set,none=[],draw=R.renderBufferDirect;ao.configuration.transparencyAware=true;   // asked for by hand: no search through the scene
  R.renderBufferDirect=function(c,s,g,m,o,r){if(m.transparent&&c===cam&&s===scene&&o.material.transparent&&R.getRenderTarget()===ao.beautyRenderTarget)seen.add(o);return draw.call(this,c,s,g,m,o,r)};
  ao.renderTransparency=()=>{const all=scene.children,back=scene.background,color=R.getClearColor(ao._c.clone()),alpha=R.getClearAlpha(),M=R.shadowMap,auto=[R.autoClearDepth,scene.matrixWorldAutoUpdate,M.autoUpdate,M.needsUpdate],L=[...seen],kids=L.map(o=>o.children),lights=all.filter(o=>o.isLight);
    const pass=(to,deep)=>{R.setRenderTarget(to);R.clear(true,true,true);ao.depthCopyPass.render(R);scene.children=lights.concat(L.filter(o=>o.material.depthWrite===deep&&!o.userData.treatAsOpaque));R.render(scene,cam)};
    try{for(const o of L)o.children=none;scene.background=null;R.autoClearDepth=false;scene.matrixWorldAutoUpdate=false;M.autoUpdate=M.needsUpdate=false;R.setClearColor(0,0);const U=ao.depthCopyPass.material.uniforms;U.depthTexture.value=ao.beautyRenderTarget.depthTexture;
      pass(ao.transparencyRenderTargetDWFalse,false);pass(ao.transparencyRenderTargetDWTrue,true)}
    finally{L.forEach((o,i)=>o.children=kids[i]);scene.children=all;scene.background=back;R.autoClearDepth=auto[0];scene.matrixWorldAutoUpdate=auto[1];M.autoUpdate=auto[2];M.needsUpdate=auto[3];R.setClearColor(color,alpha);seen.clear()}}}
