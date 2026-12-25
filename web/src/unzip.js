import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
export async function unzip(r){
  if(typeof DecompressionStream!=='function'||!r.body?.pipeThrough)return gunzipSync(new Uint8Array(await r.arrayBuffer()));
  return new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
}
