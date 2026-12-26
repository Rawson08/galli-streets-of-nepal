// Everything the player has earned. Stays on this phone or computer; no account, no real money.
import {Journal} from './journal.js';
const K='galli.jobs.1',day=()=>{const d=new Date;return Math.floor((d-d.getTimezoneOffset()*6e4)/864e5)};
const FRESH=()=>({money:0,xp:0,best:{},stars:{},kites:[],photos:{},up:{},paint:{},fits:{},shop:[],dmg:{},paints:['plain'],done:0,fares:0,momo:0,day:0,streak:0,near:0,found:[],hi:0,first:0,gear:[],wear:{helmet:'std',top:'',tail:''},cloth:[],look:{},sp:[],pads:[],rec:{},n:{},mine:0,kiteReward:false});
export const LEVELS=[['New in town',0],['Known face',120],['Galli regular',320],['Tole hero',650],['Chowk star',1150],['Pride of Butwal',1900],['Butwal legend',3000]];
export class Save{
  constructor(G){this.d=FRESH();this.log=new Journal(K,this.d,G)}
  put(){this.log.put()}
  ghost(id,g){const k=K+'.g.'+id;try{if(g)localStorage.setItem(k,g);else return localStorage.getItem(k)}catch(e){this.log.warn(e)}return null}
  pic(id,g){const k=K+'.p.'+id;try{if(g)localStorage.setItem(k,g);else return localStorage.getItem(k)}catch(e){this.log.warn(e)}return null}
  get level(){let l=0;while(l+1<LEVELS.length&&this.d.xp>=LEVELS[l+1][1])l++;return l}
  // first finished job of a day gives a small bonus. Missing a day costs nothing but the row
  today(){const t=day(),d=this.d;if(d.day===t)return 0;d.streak=d.day===t-1?d.streak+1:1;d.day=t;return 30+10*Math.min(7,d.streak)}
}
// rides are kept as numbers in text: x, z, y, h, five times a second
export const pack=a=>{const b=new Int16Array(a),u=new Uint8Array(b.buffer);let s='';for(let i=0;i<u.length;i++)s+=String.fromCharCode(u[i]);return btoa(s)};
export const unpack=t=>{try{const s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new Int16Array(u.buffer)}catch(e){return null}};
