// How much is on the screen. Three choices for everything (full, auto, clean) and one for each part.
// auto = there when it helps: the map while riding, with a job or a place to go; buttons until your hands know them.
// Whatever is faded still works. A short tap on an empty place, or N, shows everything for a few seconds.
export const PRESET={full:{map:'on',spd:'on',btn:'on',marks:'on',arrow:true,tips:true,names:true,talk:true},auto:{map:'auto',spd:'auto',btn:'auto',marks:'auto',arrow:true,tips:true,names:true,talk:true},clean:{map:'off',spd:'off',btn:'off',marks:'off',arrow:false,tips:false,names:false,talk:false}};
export const PARTS=[['map','Round map','On foot it goes away, unless you have somewhere to go',1],['spd','Speed','Only while you move',1],['btn','Buttons','They fade once you know them, and still work',1],['marks','Job marks in the street','Bright lights, or only a thin line on the ground',['Bright','Soft','Off']],['arrow','Arrows on the road','They show the way during a job'],['tips','Ideas for jobs','“Want to…?” now and then'],['names','Names of places','When you arrive somewhere'],['talk','What people say','']];
const NAME={full:'Everything on the screen',auto:'Only what you need',clean:'Clean screen'},LEARN=45,B=document.body.classList;
const css=`#map,#spd,#top,#money,#bKeys,#pads .pad,#stick{transition:opacity .45s}#stick.on{transition:none}
.s-map #map,.s-spd #spd,.s-cash #money{opacity:0}.s-spd #spd,.s-cash #money{pointer-events:none}.s-map #info{left:calc(var(--l) + 4px)}
.s-top #top>button{opacity:0}.touch.s-top #top>button{opacity:.22}.s-top #bKeys{opacity:0}
.s-btn #pads .pad,.s-btn #stick:not(.on){opacity:.13}.s-btn #pads .pad.on{opacity:.42}.s-btn #pads .pad span{opacity:0}.s-gone #pads .pad,.s-gone #stick:not(.on){opacity:0}.s-gone #pads .pad.on{opacity:.2}.s-btn #stick.on{opacity:.4!important}.s-gone.touch #top>button{opacity:.1}
/* the way to go: a small quiet sign instead of a big blue one */
.s-soft #way{opacity:.72;font-size:12px}.s-soft #way i{left:-9px;top:-9px;width:18px;height:18px;background:#1a153699;box-shadow:0 0 0 1px #fffdf6b0;font-size:8px}.s-soft #way span{top:12px}
/* the bike he fell off: this one has to be seen at once */
#way.mine{opacity:1;font-size:14px}#way.mine i{left:-16px;top:-16px;width:32px;height:32px;background:#f2b632;color:#1a1536;box-shadow:0 0 0 2px #fffdf6;font-size:16px}#way.mine span{top:20px}
@media(orientation:portrait){.s-map #info{top:calc(var(--t) + 62px)}}`;
export class Screen{
  constructor(ui){this.ui=ui;this.G=ui.G;this.peekT=0;this.lin={map:0,spd:0,cash:0};this.t=0;this.know=ui.set.know??={};this.kind='';this.sinceSave=0;
    const s=document.createElement('style');s.textContent=css;document.head.append(s);
    let d=null;addEventListener('pointerdown',e=>{d={x:e.clientX,y:e.clientY,t:e.timeStamp,free:!e.target.closest?.('button,#sheet,#big,#result,#title,a,input')}},true);
    addEventListener('pointerup',e=>{if(d&&d.free&&this.G.touch&&e.timeStamp-d.t<260&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<12)this.peek();d=null},true)}
  get set(){return this.ui.set}
  part(k){const v=this.set['s_'+k];return v??PRESET.auto[k]}
  // which of the three the parts add up to; null = your own mixture
  get now(){for(const n in PRESET)if(Object.keys(PRESET[n]).every(k=>this.part(k)===PRESET[n][k]))return n;return null}
  use(n){for(const k in PRESET[n])this.set['s_'+k]=PRESET[n][k];this.ui.save('s_map',PRESET[n].map);this.t=0;this.peekT=0}
  next(){const o=['full','auto','clean'],n=o[(o.indexOf(this.now??'full')+1)%3];this.use(n);this.ui.say(NAME[n]+(n==='clean'?this.G.touch?'. Tap an empty place to see it all.':'. N shows it all for a moment.':''),2.6);return n}
  peek(s=4){this.peekT=s;this.t=0}
  get shown(){return this.peekT>0}
  // is the round map there? (hidden = nobody has to draw it)
  get noMap(){return this.off?.map}
  // how far away the lights of waiting jobs are seen; the goal of a running job is not asked
  get reach(){const m=this.part('marks');return this.shown||m==='on'?1e9:m==='auto'?45:0}
  frame(dt){if(this.peekT>0&&(this.peekT-=dt)<=0)this.t=0;const G=this.G,u=this.ui,k=u.last,L=this.lin;
    if(G.touch&&G.input&&(Math.abs(G.ctl.x)+Math.abs(G.ctl.y)>.2||G.ctl.gas>.2||G.ctl.brake>.2)&&(this.know[k]||0)<LEARN){this.know[k]=(this.know[k]||0)+dt;if((this.sinceSave+=dt)>8){this.sinceSave=0;try{localStorage.galli=JSON.stringify(this.set)}catch(e){}}}
    if(k!==this.kind){this.kind=k;this.fresh=G.time+3.5;this.t=0}
    if((this.t-=dt)>0)return;this.t=.15;const p=G.player,job=!!G.jobs?.active,to=!!(u.map.pin||G.jobs?.goal||G.camera.craft),teach=!!u.steps,all=this.shown||teach,ride=k==='ride',air=k==='fall'||k==='chute',T=G.time;
    if(ride||air||k==='free'||job||to)L.map=T+3;if(ride&&Math.abs(p.v)>.6||air||k==='free')L.spd=T+2.5;if(this.cash!==u.cash||job){this.cash=u.cash;L.cash=T+4}
    B.toggle('s-soft',this.part('marks')!=='on');const show=(n,till)=>all||n==='on'||n==='auto'&&T<till,b=this.part('btn'),fresh=T<(this.fresh||0),o=this.off={map:!show(this.part('map'),L.map),spd:!show(this.part('spd'),L.spd),cash:!(all||T<L.cash||b==='on'),btn:!all&&!fresh&&(b==='off'||b==='auto'&&(this.know[k]||0)>=LEARN),gone:!all&&!fresh&&b==='off'};
    o.top=!all&&(b==='off'||b==='auto'&&(G.touch?o.btn:!!document.pointerLockElement));for(const n in o)B.toggle('s-'+n,!!o[n])}
}
