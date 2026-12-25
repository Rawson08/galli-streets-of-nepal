// Pictures inside a model file: decoded straight from their bytes. The loader itself makes a web address for each one first, and on a slow phone that held the whole game up for a second.
import {Texture} from 'three';
export const pics=p=>{const old=p.loadImageSource;p.loadImageSource=function(n,loader){const d=p.json.images[n];
  if(d.bufferView===undefined||!loader.isImageBitmapLoader||p.sourceCache[n]!==undefined)return old.call(p,n,loader);
  return p.sourceCache[n]=p.getDependency('bufferView',d.bufferView).then(b=>createImageBitmap(new Blob([b],{type:d.mimeType}),{premultiplyAlpha:'none',colorSpaceConversion:'none'})).then(m=>{const x=new Texture(m);x.needsUpdate=true;x.userData.mimeType=d.mimeType;return x})};
  return{name:'pics'}};
