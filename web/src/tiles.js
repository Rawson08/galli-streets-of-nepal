// Rebuild only the nine affected lists when tiles arrive or leave. Keep collision order.
const empty=[];
export class TileMap extends Map{
  lists=new Map;
  near(a,b){return this.lists.get(a*65536+b)||empty}
  set(k,t){super.set(k,t);this.refresh(t);return this}
  delete(k){const t=this.get(k);if(!super.delete(k))return false;this.refresh(t);return true}
  clear(){super.clear();this.lists.clear()}
  refresh({tx,tz}){for(let a=tx-1;a<=tx+1;a++)for(let b=tz-1;b<=tz+1;b++){
    const key=a*65536+b,l=this.lists.get(key)||[];l.length=0;
    for(let i=a-1;i<=a+1;i++)for(let j=b-1;j<=b+1;j++){const t=this.get(i+'_'+j);if(t)l.push(t)}
    this.lists.set(key,l)}}
}

export function townReady(w){return new Promise((ok,no)=>{
  const worker=w.worker,t=setTimeout(()=>fail(Error('Town timed out')),45000);
  function fail(e){clearTimeout(t);w.workerError=e;no(e)}
  worker.onerror=worker.onmessageerror=e=>fail(Error(e.message||'Map worker failed'));
  let wait=[];worker.ready=()=>{const l=wait;wait=null;l.forEach(take)};   // what comes before the materials exist is kept
  worker.onmessage=e=>wait?wait.push(e):take(e);
  function take(e){const m=e.data;try{if('river'in m)w.river.got(m.i,m.river);else if(m.town){w.addTown(m);if(!w.townWait){clearTimeout(t);ok()}}else if(m.townError)fail(Error(m.townError));else w.add(m)}catch(err){fail(err)}}
})}
