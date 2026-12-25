// Small things that happen near you when you are just riding around. One at a time, never twice in a row, and they go away by themselves.
import {pick,RIVALS,DARE} from './lines.js';
import {stopped,takeAway,TYPE} from './help.js';
const KIND=[
  {id:'lift',icon:'🙋',color:'#ffd166',say:()=>'Dai! Dai! Can you give me a lift?',label:'Someone needs a lift'},
  {id:'friend',icon:'🙋',color:'#ff8fc7',say:()=>'Oi! Nice bike! Take me for a ride?',label:'A friend wants a ride'},
  {id:'goat',icon:'🐐',color:'#f4a261',say:()=>'My goat ran away! Can you catch her?',label:'A goat has run away'},
  {id:'parcel',icon:'📦',color:'#c9a6ff',say:()=>'Somebody left a parcel here. It has an address on it.',label:'A lost parcel'},
  {id:'stuck',icon:'🔧',color:'#7bdff2',say:()=>'Dai! It just stopped. Can you push?',label:'A car has stopped'},
  {id:'dare',icon:'🏁',color:'#4cc9f0',label:'A rider wants to race'}];
export class Events{
  constructor(J){this.J=J;this.ev=null;this.wait=16;this.last=''}
  clear(){const e=this.ev;if(e?.car&&!e.keep)takeAway(this.J.G,e.car);if(e?.who&&e.who!==true){e.who.event=false;if(!e.keep)this.J.draw.leave(e.who)}this.ev=null;this.wait=22+Math.random()*20}
  tick(dt){const J=this.J,G=J.G,p=G.player;if(!J.ready||J.panel?.open)return;const e=this.ev;if(e){const d=Math.hypot(e.x-p.pos.x,e.z-p.pos.z);J.settle(e);if(e.k.id==='stuck'&&!e.car&&e.y!==null&&d<130)e.car=stopped(G,e);if(!e.who&&e.y!==null&&d<130&&e.k.id!=='parcel'){e.who=J.person(e)||true;if(e.who!==true)e.who.event=true}
      if((e.left-=dt)<0||d>260){this.clear();return}if(!e.told&&d<75&&e.y!==null){e.told=true;J.hud.say(e.text,4)}if(e.k.id==='friend'&&!e.wv&&e.who?.a&&d<60){e.wv=true;J.friend.grown(e.who.a);e.who.a.play('wave')}if(d<5&&Math.abs(p.v)<5&&e.y!==null){const w=e.who;e.keep=true;if(e.k.id==='friend'){if(!J.friend.board(e))e.keep=false;this.clear();return}this.J.start('ev_'+e.k.id,{end:e,who:w===true?null:w,rival:e.rival,car:e.car})}return}
    if(G.camera.mode==='free'||J.air()||J.kind()==='walk'&&J.save.d.done<1)return;if(J.caller?.open||(this.wait-=dt)>0)return;this.wait=12;this.make()}
  make(id){const J=this.J,p=J.G.player,opts=KIND.filter(k=>k.id!==this.last&&(k.id!=='goat'||J.draw.goat)&&(k.id!=='dare'||J.kind()!=='walk')&&(k.id!=='friend'||J.G.player.spec?.two&&!J.friend.a)),k=KIND.find(k=>k.id===id)||pick(opts),r=J.nav.away({x:p.pos.x,z:p.pos.z,h:p.h},55,130,J.size()>1?1:J.size());if(!r)return null;const w=pick(RIVALS);this.last=k.id;
    return this.ev={k,type:TYPE(),...r.end,sx:0,sz:0,y:null,left:75,rival:w,text:k.id==='dare'?`${w}: ${pick(DARE)}`:k.say(),...(()=>{const q=J.nav.P(r.end.e,r.end.s,r.end.dir,Math.min(9,r.end.w)/2+.8);return{sx:q.x,sz:q.z}})()}}
  rings(L,mk){const e=this.ev;if(!e)return;if(e.y!==null)L.push({x:e.x,y:e.y,z:e.z,r:3.6,color:e.k.color,beam:18,pulse:true});mk.push({x:e.x,z:e.z,icon:e.k.icon,color:e.k.color,label:e.k.label,id:'event'})}
}
