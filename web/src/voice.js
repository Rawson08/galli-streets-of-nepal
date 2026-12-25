// The way from sound.js to the engine room (engine.js): an AudioWorklet, or a worker whose pieces are lined up one after another on pages without https.
export class Voice{
  constructor(ac,own,rest,voices){this.ac=ac;this.own=own;this.rest=rest;this.voices=voices;this.kind=null;this.n=0;this.wait=0;this.ahead=4;this.next=0;this.calm=0;this.size=ac.sampleRate>46000?2048:1920;this.held={}}
  async open(force){const a=this.ac;if(a.audioWorklet&&force!=='worker')try{await a.audioWorklet.addModule('engine.js');const n=this.node=new AudioWorkletNode(a,'galli',{numberOfInputs:0,numberOfOutputs:2,outputChannelCount:[1,2],processorOptions:{voices:this.voices}});n.connect(this.own,0);n.connect(this.rest,1);this.port=n.port;this.kind='worklet';this.flush();return}catch(e){console.warn('worklet',e)}
    const w=this.w=new Worker('engine.js');w.onmessage=e=>this.piece(e.data);w.postMessage({sr:a.sampleRate,voices:this.voices});this.port=w;this.kind='worker';this.flush()}
  close(){this.node?.disconnect();if(this.node)this.node.port.onmessage=null;this.w?.terminate();this.port=null}
  flush(){const h=this.held;this.held={};if(Object.keys(h).length)this.port.postMessage(h)}
  // m = {engine, me, air, cars, bang}: see Rack.take
  send(m){if(!this.port){Object.assign(this.held,m);return}if(this.kind==='worker'){const a=this.ac,left=(this.next-a.currentTime)*a.sampleRate/this.size+this.wait,k=a.state==='running'?Math.max(0,Math.min(6,Math.ceil(this.ahead-left))):0;if(k){m.make=k;m.size=this.size;this.wait+=k}}this.port.postMessage(m)}
  piece(o){const a=this.ac,now=a.currentTime;this.wait=Math.max(0,this.wait-1);if(this.next<now+.004){if(this.n++)this.ahead=Math.min(8,this.ahead+1);this.next=now+.03;this.calm=now}else if(now-this.calm>12&&this.ahead>4){this.ahead--;this.calm=now}   /* too late: keep more in stock from now on */
    const n=o[0].length,put=(ch,to)=>{const b=a.createBuffer(ch.length,n,a.sampleRate);ch.forEach((x,i)=>b.copyToChannel?b.copyToChannel(x,i):b.getChannelData(i).set(x));const s=a.createBufferSource();s.buffer=b;s.connect(to);s.start(this.next);s.onended=()=>s.disconnect()};put([o[0]],this.own);put([o[1],o[2]],this.rest);this.next+=this.size/a.sampleRate}
}
