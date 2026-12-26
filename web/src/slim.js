// Phones close a page that uses too much memory. What the graphics card has got is not kept a second time in the page: a lost context loads the page again anyway.
import {get} from './pause.js';
// gives the memory back now, not at the next clean-up: while riding fast these pile up to hundreds of megabytes

const empty=a=>{const o=a.array;if(!o.length)return;a.array=new o.constructor(0);try{if(o.byteOffset===0&&o.byteLength===o.buffer.byteLength)o.buffer.transfer?.(0)}catch{}};

export const freeGeo=g=>{for(const k in g.attributes){const a=g.attributes[k].data||g.attributes[k];if(a.lent)empty(a)}if(g.index?.lent)empty(g.index);g.dispose()};

// arrays of a mesh that nobody reads or changes later
export const lendGeo=g=>{const go=a=>a&&!a.lent&&(a.lent=true,a.onUpload(function(){empty(this)}));for(const k in g.attributes)go(g.attributes[k].data||g.attributes[k]);go(g.index);return g};
// a picture that is only ever drawn by the graphics card
export const lend=t=>{if(!t)return t;t.onUpdate=()=>{const d=t.source.data;if(!d||d.lent)return;t.onUpdate=null;t.source.data={width:d.width,height:d.height,depth:d.depth,data:null,lent:true};setTimeout(()=>d.close?.(),0)};return t};
// a picture straight as pixels: an <img> is decoded and kept once more by the browser

// (a browser short of memory refuses to unpack a picture now and then: wait and ask again, or whole parts of the town stay away)
const unpackPic=async b=>{try{return await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch{const i=new Image,u=i.src=URL.createObjectURL(b);try{await i.decode();return i}finally{URL.revokeObjectURL(u)}}};
export const bits=async u=>{const r=await get(u);if(!r.ok)throw Error(u);const b=await r.blob();for(let n=0;;n++)try{return await unpackPic(b)}catch(e){if(n>4)throw e;await new Promise(r=>setTimeout(r,400<<n))}};

