// Computers: the mouse looks around without a button held. The browser keeps the pointer (pointer lock) while you play and gives it back for menus, or with Esc.
export class Mouse{
  constructor(G,input){this.G=G;this.input=input;const cv=this.cv=G.canvas;this.ours=0;this.esc=-1e4;this.key=-1e4;this.can=!G.touch&&!!cv.requestPointerLock&&!/film|shot/.test(location.search.replace('film=0',''));if(!this.can)return;
    G.on('begin',()=>this.take());
    cv.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')this.take()});
    document.addEventListener('mousemove',e=>{if(!this.on||input.locked)return;let dx=e.movementX,dy=e.movementY;if(Math.abs(dx)>400||Math.abs(dy)>400)return;   // some browsers report one huge jump now and then
      const s=(G.settings?.look??1)*.55;G.camera.look(dx*s,dy*s*(G.settings?.invert?-1:1));input.used.look=(input.used.look||0)+Math.abs(dx)+Math.abs(dy)});
    // Esc takes the pointer away before the game hears the key: do what Esc does. If the key still arrives, it must not count twice
    addEventListener('keydown',e=>{if(e.code!=='Escape')return;if(performance.now()-this.esc<400){e.stopImmediatePropagation();e.preventDefault()}else this.key=performance.now()},true);
    document.addEventListener('pointerlockchange',()=>{const now=performance.now();if(this.on){this.ours=0;if(input.locked||!this.want)this.free();return}if(this.ours){this.ours=0;return}if(!G.started||input.locked||!document.hasFocus()||now-this.key<400)return;this.esc=now;G.emit('key','Escape')})}
  get on(){return document.pointerLockElement===this.cv}
  get want(){return this.can&&this.G.settings?.mouse!==false}
  take(){if(!this.want||!this.G.started||this.on||this.input.locked)return;try{const p=this.cv.requestPointerLock();p?.catch?.(()=>{})}catch(e){}}   // refused right after Esc: the next click takes it
  free(){if(this.on){this.ours=1;document.exitPointerLock()}}
}
