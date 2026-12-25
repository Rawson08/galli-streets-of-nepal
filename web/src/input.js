// Keys, touches and gamepad become G.ctl, the only thing the rest of the game reads.
import {Mouse} from './mouse.js';
const $=s=>document.querySelector(s),clamp=(v,a,b)=>v<a?a:v>b?b:v;
export const buzz=(G,p)=>{if(G.settings?.buzz!==false&&navigator.userActivation?.hasBeenActive!==false)try{navigator.vibrate?.(p)}catch(e){}};
export class Input{
  constructor(G){this.G=G;const keys=this.keys={},cv=G.canvas;this.hold={};this.ptr=new Map();this.stick=null;this.locked=false;this.used={};
    addEventListener('keydown',e=>{if(e.metaKey||e.altKey||e.ctrlKey&&e.code!=='ControlLeft')return;const inUi=e.target.closest?.('#sheet,#big,#result'),field=/INPUT|SELECT|TEXTAREA/.test(e.target.tagName);
      if(!G.started){if(!e.repeat&&(e.code==='Enter'||e.code==='Space')&&!e.target.closest?.('a,.pick')){e.preventDefault();G.begin()}return}
      if(e.repeat){if(/Arrow|Space/.test(e.code)&&!inUi)e.preventDefault();return}
      if(field&&e.code!=='Escape')return;if(inUi&&/Enter|Space|Tab|Arrow/.test(e.code))return;keys[e.code]=1;if(/Arrow|Space|Tab/.test(e.code))e.preventDefault();G.emit('key',e.code)});
    addEventListener('keyup',e=>{keys[e.code]=0});
    // ---- touches and mouse on the picture: the steering side makes a stick, anywhere else turns the camera
    const stickSide=(x,y)=>{const l=G.settings?.lefty,w=innerWidth,h=innerHeight,f=x/w;return (l?f>.56:f<.44)&&y>h*(h>w?.5:.24)};
    cv.addEventListener('pointerdown',e=>{if(!G.started||this.locked)return;try{cv.setPointerCapture(e.pointerId)}catch(_){}const t=e.pointerType!=='mouse'||G.touch,p={k:'look',x:e.clientX,y:e.clientY,t:performance.now(),touch:e.pointerType!=='mouse'};
      if(t&&!this.stick&&stickSide(e.clientX,e.clientY)){p.k='stick';this.stick=p;p.vx=p.vy=0;this.showStick(p,0,0)}this.ptr.set(e.pointerId,p)});
    cv.addEventListener('pointermove',e=>{const p=this.ptr.get(e.pointerId);if(!p)return;p.t=performance.now();if(p.k==='stick'){const R=this.radius(),ride=this.riding;let x=e.clientX-p.x,y=e.clientY-p.y,l=Math.hypot(x,y);
        // on wheels sideways and up/down are two things: a thumb that drifts up never weakens the steering. In cars up/down does nothing at all
        if(ride){const far=v=>Math.abs(v)>R*1.25?v-Math.sign(v)*R*1.25:0;p.x+=far(x);p.y+=far(y);p.vx=clamp((e.clientX-p.x)/R,-1,1);p.vy=clamp((p.y-e.clientY)/R,-1,1);const s=G.player.spec?.two||G.player.spec?.kind==='heli'?Math.max(1,Math.hypot(p.vx,p.vy)):0;this.showStick(p,p.vx*R*.8/(s||1),s?-p.vy*R*.8/s:0);return}
        // the base follows a thumb that slides too far, so turning back answers at once
        if(l>R*1.25){const o=l-R*1.25;p.x+=x/l*o;p.y+=y/l*o;x=e.clientX-p.x;y=e.clientY-p.y;l=R*1.25}const m=Math.min(1,l/R);p.vx=l?x/l*m:0;p.vy=l?-y/l*m:0;this.showStick(p,p.vx*R*.8,-p.vy*R*.8);return}
      const dx=e.clientX-p.x,dy=e.clientY-p.y;let other=null;for(const q of this.ptr.values())if(q!==p&&q.k==='look')other=q;
      if(other){const a=Math.hypot(p.x-other.x,p.y-other.y),b=Math.hypot(e.clientX-other.x,e.clientY-other.y);G.camera.wheel((a-b)*4)}else{const s=G.settings?.look??1;G.camera.look(dx*s,dy*s*(G.settings?.invert?-1:1));this.used.look=(this.used.look||0)+Math.abs(dx)+Math.abs(dy)}p.x=e.clientX;p.y=e.clientY});
    const up=e=>this.drop(e.pointerId);for(const t of['pointerup','pointercancel','lostpointercapture'])cv.addEventListener(t,up);
    cv.addEventListener('wheel',e=>{e.preventDefault();G.camera.wheel(e.deltaY)},{passive:false});
    this.pads();this.phoneManners();this.mouse=new Mouse(G,this)}
  radius(){return clamp(Math.min(innerWidth,innerHeight)*.13,46,64)}
  showStick(p,x,y){const s=$('#stick');s.style.left=p.x+'px';s.style.top=p.y+'px';s.classList.add('on');s.firstElementChild.style.transform=`translate(${x}px,${y}px)`}
  drop(id){const p=this.ptr.get(id);if(!p)return;this.ptr.delete(id);if(p===this.stick){this.stick=null;const s=$('#stick');s.classList.remove('on');s.style.left=s.style.top='';s.firstElementChild.style.transform=''}if(p.el)this.press(p,null)}
  // let go of everything: a call came in, the phone was turned, a menu opened
  release(){for(const id of[...this.ptr.keys()])this.drop(id);for(const k in this.keys)this.keys[k]=0;for(const k in this.hold)this.hold[k]=false;document.querySelectorAll('.on[data-hold]').forEach(b=>b.classList.remove('on'))}
  lock(v){this.locked=v;if(v){this.release();this.mouse.free()}else this.mouse.take()}
  // ---- buttons. data-hold = held down (a thumb may slide from Go to Brake), data-tap = done once
  press(p,b){if(p.el===b)return;if(p.el){const k=p.el.dataset.hold;p.el.classList.remove('on');if(k&&![...this.ptr.values()].some(q=>q!==p&&q.el===p.el))this.hold[k]=false}p.el=b;if(b){b.classList.add('on');const k=b.dataset.hold;if(k){this.hold[k]=true;this.used[k]=1}buzz(this.G,8);if(b.dataset.down)this.G.emit('pad',b.dataset.down)}}
  pads(){const root=$('#hud'),at=(x,y,pad)=>{for(const b of root.querySelectorAll('[data-hold]')){if(!b.offsetParent)continue;const r=b.getBoundingClientRect(),m=b===pad?14:4;if(x>r.left-m&&x<r.right+m&&y>r.top-m&&y<r.bottom+m)return b}return null};
    root.addEventListener('pointerdown',e=>{const b=e.target.closest('button');if(!b||this.locked)return;if(e.pointerType==='mouse'&&e.button)return;try{b.setPointerCapture(e.pointerId)}catch(_){}const p={k:'pad',t:performance.now(),touch:e.pointerType!=='mouse',el:null,x:e.clientX,y:e.clientY,b};this.ptr.set(e.pointerId,p);this.press(p,b)});
    root.addEventListener('pointermove',e=>{const p=this.ptr.get(e.pointerId);if(!p||p.k!=='pad')return;p.t=performance.now();if(p.b.id==='bJump'&&!p.slid&&e.clientY-p.y>24){p.slid=true;this.press(p,null);this.G.emit('slide!')}if(p.slid)return;if(p.b.dataset.hold)this.press(p,at(e.clientX,e.clientY,p.el));else if(p.el&&Math.hypot(e.clientX-p.x,e.clientY-p.y)>40)this.press(p,null)});
    // a finger lifted on a tap button does its action here; mouse and keyboard use the click that follows
    root.addEventListener('pointerup',e=>{const p=this.ptr.get(e.pointerId);if(!p)return;const b=p.el;this.drop(e.pointerId);if(b&&p.touch&&!b.dataset.hold)this.G.emit('tap',b)});
    root.addEventListener('pointercancel',e=>this.drop(e.pointerId));root.addEventListener('lostpointercapture',e=>{const p=this.ptr.get(e.pointerId);if(p&&p.k==='pad')this.drop(e.pointerId)});
    root.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(!b.dataset.hold)this.G.emit('tap',b)})}
  // ---- what phones do that a game does not want
  phoneManners(){const G=this.G,no=e=>e.cancelable&&e.preventDefault(),play=[G.canvas,$('#hud')];
    for(const el of play){el.addEventListener('touchstart',no,{passive:false});el.addEventListener('touchmove',no,{passive:false});el.addEventListener('contextmenu',no)}
    for(const t of['gesturestart','gesturechange','dblclick','selectstart','dragstart'])document.addEventListener(t,e=>{if(!e.target.closest?.('input'))no(e)},{passive:false});
    // pointers the phone forgot to end: fingers on the glass are the truth
    const count=e=>{const l=[...this.ptr].filter(([,p])=>p.touch).sort((a,b)=>a[1].t-b[1].t);let n=l.length-e.touches.length;for(const[id]of l){if(n--<=0)break;this.drop(id)}};
    let pending;document.addEventListener('touchstart',e=>{clearTimeout(pending);count(e)},{passive:true});for(const t of['touchend','touchcancel'])document.addEventListener(t,e=>{clearTimeout(pending);pending=setTimeout(count,0,{touches:e.touches})},{passive:true});
    const rel=()=>this.release();addEventListener('blur',rel);addEventListener('pagehide',rel);document.addEventListener('visibilitychange',rel);
    // Safari tells the new size late after turning the phone or folding its bars: ask again until it is right
    let w=innerWidth,h=innerHeight;const fit=()=>{scrollTo(0,0);if(innerWidth!==w||innerHeight!==h){if((innerWidth>innerHeight)!==(w>h))rel();w=innerWidth;h=innerHeight;dispatchEvent(new Event('resize'))}};const later=()=>{for(const t of[60,250,600,1200])setTimeout(fit,t)};
    addEventListener('orientationchange',()=>{rel();later()});window.visualViewport?.addEventListener('resize',later)}
  // the rider's weight from a stick: a clear push, mostly up or down, starts it; it holds until the stick is nearly back, so you can steer meanwhile
  weight(s,x,y){const a=Math.abs(y),d=Math.sign(y);if(s.w!==d||a<.3)s.w=a>.45&&a>1.2*Math.abs(x)?d:0;return s.w?d*Math.min(1,(a-.3)/.6):0}
  get riding(){const G=this.G,m=G.player.mode;return G.camera.mode!=='free'&&m!=='walk'&&m!=='fall'&&m!=='chute'}
  // called 60 times a second, before the player moves
  tick(dt){this.G.film?.tick(dt);const G=this.G,c=G.ctl,k=this.keys,h=this.hold,free=G.camera.mode==='free',m=G.player.mode,ride=this.riding,two=ride&&!!G.player.spec?.two,heli=ride&&G.player.spec?.kind==='heli';let body=0,x=0,y=0,gas=0,brake=0,run=false,up=0;
    if(G.started&&!this.locked){x=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0);y=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0);
      if(k.Backquote&&m==='walk'&&!free){x*=.32;y*=.32} // an easy stroll
      const s=this.stick;if(s){const a=Math.abs(s.vx),l=Math.hypot(s.vx,s.vy);
        if(ride){ // the stick only steers, gently near the middle; gas and brake are buttons. On two wheels up and down move the rider's weight
          if(a>.08)x+=Math.sign(s.vx)*Math.pow((a-.08)/.92,1.2);if(two)body=this.weight(s,s.vx,s.vy);if(heli&&Math.abs(s.vy)>.12)y+=Math.sign(s.vy)*(Math.abs(s.vy)-.12)/.88}
        else if(l>.14){const q=(l-.14)/.86/l*(m==='walk'&&!free?1:Math.sqrt(l));x+=s.vx*q;y+=s.vy*q;if(l>.93)run=true}}
      let gp;if(!this.noPad)try{gp=navigator.getGamepads?.()?.[0]}catch{this.noPad=true}h.gpJump=false;if(gp){const a=v=>Math.abs(v)>=.15?v:0,b=i=>gp.buttons[i]?.pressed;x+=a(gp.axes[0]);if(!ride||heli)y-=a(gp.axes[1]);else if(two)body=body||this.weight(this.gpW||={},gp.axes[0]||0,-gp.axes[1]||0);gas=gp.buttons[7]?.value||0;brake=gp.buttons[6]?.value||0;const dx=a(gp.axes[2]),dy=a(gp.axes[3]);if(dx||dy)G.camera.look(dx*dt*450,dy*dt*370);run=run||b(10)||b(1);h.gpJump=b(0);up+=(b(5)?1:0)-(b(4)?1:0);const now=(b(3)?1:0)|(b(9)?2:0)|(b(8)?4:0)|(b(2)?8:0);const d=now&~(this.gpWas||0);this.gpWas=now;if(d&1)G.emit('key','KeyF');if(d&2)G.emit('key','Escape');if(d&4)G.emit('key','KeyM');if(d&8)G.emit('key','KeyG');if(ride){const n=(b(5)?1:0)|(b(4)?2:0),e=n&~(this.gpG||0);this.gpG=n;if(e)G.hands?.shift(e&1?1:-1)}}
      run=run||!!(k.ShiftLeft||k.ShiftRight||h.run);if(k.Backquote&&m==='walk'&&!free)run=false;up+=(k.KeyE||free&&k.Space||h.up?1:0)-(k.KeyQ||h.down?1:0);if(two)body+=(k.KeyQ?1:0)-(k.KeyX?1:0)}
    else if(G.started&&ride&&Math.abs(G.player.v)>.4)brake=1;   // a menu or the map is open: roll to a stop
    if(heli){/* the stick leans it, the two pedals are up and down */c.x=clamp(x,-1,1);c.y=clamp(y,-1,1);c.up=this.locked?0:clamp(Math.max(gas,h.gas||k.Space||k.PageUp?1:0)-Math.max(brake,h.brake||k.KeyQ||k.ShiftLeft||k.ShiftRight||k.PageDown?1:0),-1,1);c.gas=c.brake=c.body=0;c.hand=c.jump=c.run=false;c.cam=G.camera.heading;c.dragging=false;for(const p of this.ptr.values())if(p.k==='look')c.dragging=true;return}
    c.x=clamp(x,-1,1);c.y=clamp(y,-1,1);c.gas=Math.max(gas,c.y,h.gas?1:0,0);c.brake=Math.max(brake,-c.y,h.brake?1:0,0);if(ride)c.y=clamp(c.gas-c.brake,-1,1);c.body=clamp(body,-1,1);c.hand=!!(ride&&(k.Space&&!this.locked||h.hand));c.jump=!!(!ride&&!free&&(k.Space&&!this.locked||h.jump||h.gpJump));c.run=run;c.up=clamp(up,-1,1);c.cam=G.camera.heading;
    c.dragging=false;for(const p of this.ptr.values())if(p.k==='look')c.dragging=true}
}
