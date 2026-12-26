// Pictures inside a model file: decoded straight from their bytes. The loader itself makes a web address for each one first, and on a slow phone that held the whole game up for a second.
import {Texture} from 'three';
const same=new Map;
export const pics=p=>{const old=p.loadImageSource;p.loadImageSource=function(n,loader){const d=p.json.images[n];
  if(d.bufferView===undefined||!loader.isImageBitmapLoader||p.sourceCache[n]!==undefined)return old.call(p,n,loader);
  // the same picture in several files (marked by tools/slim_parked.py): one place on the graphics chip for all of them, as three keeps one per source
  const k=d.extras?.same;if(k&&same.has(k))return p.sourceCache[n]=same.get(k).then(t=>{const x=new Texture;x.source=t.source;x.version=1;x.userData.mimeType=d.mimeType;return x});
  const go=p.sourceCache[n]=p.getDependency('bufferView',d.bufferView).then(b=>createImageBitmap(new Blob([b],{type:d.mimeType}),{premultiplyAlpha:'none',colorSpaceConversion:'none'})).then(m=>{const x=new Texture(m);x.needsUpdate=true;x.userData.mimeType=d.mimeType;return x});if(k){same.set(k,go);go.catch(()=>same.delete(k))}return go};
  return{name:'pics'}};
