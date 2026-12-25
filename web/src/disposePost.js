// N8AOPass inherits the empty Three.js Pass.dispose(). Its targets and triangles are private to this chain.
export function disposePost(comp,ao){
  for(const k of ['beautyRenderTarget','writeTargetInternal','readTargetInternal','accumulationRenderTarget','depthDownsampleTarget','transparencyRenderTargetDWFalse','transparencyRenderTargetDWTrue','depthMipAtlas','neuralCompositerMaterial','neuralDenoiseMaterial','bluenoise','accumulationQuad','depthDownsampleQuad','effectShaderQuad','poissonBlurQuad','effectCompositerQuad','depthCopyPass'])ao[k]?.dispose();
  for(const pass of comp.passes)pass.dispose();
  comp.dispose()
}
