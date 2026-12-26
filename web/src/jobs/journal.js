// Each gain is durable before waiting for a lock. A closed tab's pending entries
// are replayed on load. The receipt in the same write as the total prevents double credit.
const KEEP=15000;   // ms
const copy=d=>JSON.parse(JSON.stringify(d)),counts=['money','xp','done','fares','momo','near','hi'];
function delta(a,b){const p={};
  for(const k of counts)if(b[k]!==a[k])p[k]=b[k]-a[k];
  for(const k of ['kites','found','paints','gear','sp','pads','cloth']){const l=b[k].filter(v=>!a[k].includes(v));if(l.length)p[k]=l}
  for(const k of ['best','stars','photos','up','paint','fits','wear','look','dmg','rec','n'])for(const id in b[k])if(b[k][id]!==a[k][id])(p[k]??={})[id]=b[k][id];
  if(b.day!==a.day){p.day=b.day;p.streak=b.streak}
  if(b.first&&!a.first)p.first=1;
  if(b.mine&&!a.mine)p.mine=b.mine;
  if(b.kiteReward&&!a.kiteReward){p.kiteReward=true;p.xp=(p.xp||0)-100}
  return p}
function apply(d,p){
  for(const k of counts)if(p[k])d[k]+=p[k];
  for(const k of ['kites','found','paints','gear','sp','pads','cloth'])if(p[k])for(const v of p[k])if(!d[k].includes(v))d[k].push(v);
  for(const k of ['best','stars','photos','up','paint','fits','wear','look','dmg','rec','n'])for(const id in p[k]){const v=p[k][id],old=d[k][id];d[k][id]=k==='paint'||k==='fits'||k==='wear'||k==='look'||k==='dmg'||old==null?v:k==='best'?Math.min(old,v):Math.max(old,v)}
  if(p.day>d.day){d.day=p.day;d.streak=p.streak}
  if(p.first)d.first=1;
  if(p.mine&&!d.mine)d.mine=p.mine;
  if(p.kiteReward&&!d.kiteReward){d.xp+=100;d.kiteReward=true}
  return d}
export class Journal{
  constructor(key,d,G){this.key=key;this.prefix=key+'.pending.';this.fresh=copy(d);this.d=d;this.base=copy(d);this.G=G;
    this.sync(true);
    globalThis.addEventListener?.('storage',e=>{if(e.key===key||e.key?.startsWith(this.prefix))this.sync()});
    globalThis.addEventListener?.('pagehide',()=>this.put());
    globalThis.document?.addEventListener('visibilitychange',()=>{if(document.hidden)this.put()});
    G?.on('begin',()=>{if(this.error)this.notice()})}
  notice(){this.G?.emit('say','Could not save progress. Check browser storage before leaving.',7)}
  warn(e){console.warn('Save failed',e);if(!this.error)this.notice();this.error=true}
  read(){
    const s=localStorage.getItem(this.key),old=s===null?{}:JSON.parse(s);if(!old||typeof old!=='object'||Array.isArray(old))throw Error('Invalid save');
    const d=Object.assign(copy(this.fresh),old);
    for(const k in this.fresh)if(d[k]==null||typeof d[k]!==typeof this.fresh[k]||Array.isArray(d[k])!==Array.isArray(this.fresh[k]))throw Error('Invalid save: '+k);
    const ids=Object.keys(localStorage).filter(k=>k.startsWith(this.prefix)).sort(),seen=new Set(d.receipts);
    for(const id of ids)if(!seen.has(id)){const p=localStorage.getItem(id);if(p)apply(d,JSON.parse(p))}
    if(localStorage.getItem(this.key)!==s)return this.read();
    d.money=Math.max(0,d.money);return {d,ids,open:ids.some(id=>!seen.has(id))}}
  sync(recover=false){try{
    const {d,ids,open}=this.read(),pending=delta(this.base,this.d);this.base=copy(d);Object.assign(this.d,apply(d,pending));
    if(!recover)this.changed?.();if(open||recover&&ids.length)this.flush()   // something is not in the stored total yet
  }catch(e){this.warn(e)}}
  put(){try{
    const p=delta(this.base,this.d);if(!Object.keys(p).length)return;
    const id=this.prefix+Date.now()+'.'+Math.random().toString(36).slice(2);
    localStorage.setItem(id,JSON.stringify(p));this.base=copy(this.d);this.error=false;this.flush()
  }catch(e){this.warn(e)}}
  flush(){if(this.busy)return;
    const commit=()=>{this.busy=false;const {d,ids}=this.read(),now=Date.now(),was=new Set(d.receipts),at=d.receiptAt||{};
      if(!ids.some(id=>!was.has(id)||now-(at[id]??0)>KEEP))return;
      // The lock does not make another tab's last write visible here at once, so this total
      // may replace a newer one. Entries therefore stay for a while after they are counted:
      // whatever got lost is simply counted again, and the receipts prevent double credit.
      const all={};for(const id of ids)all[id]=was.has(id)?at[id]??now:now;
      const gone=globalThis.navigator?.locks?ids.filter(id=>was.has(id)&&now-all[id]>KEEP):[];
      for(const id of was)if(!all[id]&&now-(at[id]??now)<KEEP*4)all[id]=at[id]??now;
      d.rev=(d.rev||0)+1;d.receipts=Object.keys(all);d.receiptAt=all;localStorage.setItem(this.key,JSON.stringify(d));
      for(const id of gone)localStorage.removeItem(id);
      this.sync()};
    if(!globalThis.navigator?.locks)return commit();
    this.busy=true;navigator.locks.request(this.key,commit).catch(e=>{this.busy=false;this.warn(e)})}
}
