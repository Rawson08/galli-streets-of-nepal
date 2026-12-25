// Where engine_core.js runs. In an AudioWorklet when the browser allows it (https), otherwise in a plain worker that sends short pieces (see voice.js).
import {Rack} from './engine_core.js';
if(typeof registerProcessor==='function')registerProcessor('galli',class extends AudioWorkletProcessor{
  constructor(o){super();this.k=new Rack(sampleRate,o.processorOptions.voices);this.port.onmessage=e=>{this.k.take(e.data);if(e.data.ack)this.port.postMessage(e.data.ack)}}
  process(_,[a,b]){this.k.render(a[0],b[0],b[1]||b[0],a[0].length);return true}});
else{let k,tail,OV=96;const fade=x=>{const n=x.length;for(let i=0;i<OV;i++){const g=(i+.5)/OV;x[i]*=g;x[n-1-i]*=g}return x};
  self.onmessage=({data:m})=>{if(m.sr){k=new Rack(m.sr,m.voices);tail=null;return}if(!k)return;k.take(m);
    // each piece shares its last samples with the next one and both are faded there, so that no seam can click
    for(let q=0;q<(m.make||0);q++){const N=m.size,o=[0,1,2].map(()=>new Float32Array(N+OV)),s=tail?OV:0;if(tail)for(let c=0;c<3;c++)o[c].set(tail[c]);k.render(o[0].subarray(s),o[1].subarray(s),o[2].subarray(s),N+OV-s);tail=o.map(x=>x.slice(N));o.forEach(fade);self.postMessage(o,o.map(x=>x.buffer))}}}
