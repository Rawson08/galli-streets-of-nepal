// Jump out high above Butwal and land on the mark.
import {COL} from './lines.js';
import {roof} from './nav.js';
export const DROPS=[
  {id:'s_chowk',title:'Skydive: Mahendra Chowk',x:151,z:367,sub:'Land on the round island. The middle is worth most.',r:[3,9,20],pay:90},
  {id:'s_roof',title:'Skydive: roof landing',x:216.7,z:-68,roof:true,sub:'A flat roof above Traffic Chowk. Do not miss it.',r:[2.5,6,12],pay:120,level:1},
  {id:'s_bridge',title:'Skydive: Tinau bridge',x:-238,z:-240.3,sub:'The bridge is 7.5 metres wide. The river is wider.',r:[2.5,6,14],pay:150,level:2}];
export class Sky{
  constructor(J,K,o){this.J=J;this.G=J.G;this.K=K;this.o=o;this.d=K.drop;this.noTrail=true}
  begin(){const J=this.J,G=this.G,d=this.d;if(typeof G.player.skydive!=='function'){J.hud.say('No parachute yet.',3);return J.stop(false)}this.x=d.x;this.z=d.z;this.wasAir=false;this.done=false;this.t=0;const a=Math.random()*6.28,k=130+Math.random()*50,c=v=>Math.max(-460,Math.min(460,v));J.go({x:d.x,z:d.z,h:0},{r:-1,ring:false,fixed:true,way:false,side:false,icon:'🪂',label:'Landing mark',maxV:99,wait:99});G.player.skydive(c(d.x+Math.sin(a)*k),c(d.z+Math.cos(a)*k));J.hud.say('Steer to the pink rings. Open the parachute in time!',4)}
  // the top of the roof at the mark, or the ground
  top(){const W=this.G.world,g=this.J.goal;let y=W.height(this.x,this.z);if(y===null)return null;if(this.d.roof)y=roof(W,this.x,this.z,y);if(g)g.y=y;return y}
  tick(dt){const J=this.J,p=this.G.player;this.t+=dt;if((this.yT=(this.yT||0)-dt)<0){this.yT=.5;this.y=this.top()}if(J.air()){this.wasAir=true;const d=Math.hypot(p.pos.x-this.x,p.pos.z-this.z);J.hud.objective({title:'Land on the mark',sub:`${Math.round(d)} m away · ${Math.max(0,Math.round(p.pos.y-(this.y??p.pos.y)))} m up`})}else if(this.wasAir&&(this.dn=(this.dn||0)+dt)>.4)this.land();else if(!this.wasAir&&this.t>8){J.hud.say('The jump did not start.',2);J.stop(false)}}
  land(){if(this.done||!this.wasAir)return;this.done=true;const J=this.J,p=this.G.player,D=Math.hypot(p.pos.x-this.x,p.pos.z-this.z),off=this.d.roof&&this.y!==null&&p.pos.y<this.y-1.5,m=off?-1:this.d.r.findIndex(r=>D<=r),s=m<0?0:3-m,sv=J.save.d,id=this.d.id;if(s>(sv.stars[id]||0))sv.stars[id]=s;const pts=off?0:Math.max(0,Math.round(100-D*(m<0?2.2:2)));J.finish(s>0,{title:off?'Next to the house':m===0?'Bullseye!':m===1?'Very close!':m===2?'On the mark':D<60?'Nearly':'Wrong neighbourhood',medal:['gold','silver','bronze'][m],stars:s,money:s?this.d.pay*[1,.65,.4][m]:0,xp:s?20+s*20:6,lines:[`${D<10?D.toFixed(1):Math.round(D)} m from the middle, ${pts} points`,s===3?'The whole tole is clapping.':s?`The middle ring is ${this.d.r[0]} m`:'Open early, then make small turns.']})}
  rings(L){if(this.y==null)return;const R=this.d.r;[['#ffffff',R[2]],['#ffd166',R[1]],[COL.sky,R[0]]].forEach(([c,r],i)=>L.push({x:this.x,y:this.y+.1*i,z:this.z,r,color:c,beam:i===2?70:0,pulse:i===2}))}
}
