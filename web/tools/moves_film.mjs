// What the player's own camera sees during a climb, as a sheet of pictures, and a check that the camera is never in or behind something:
// PORT=8420 node tools/moves_film.mjs <out.png> [x z] [seconds between] [first]
import {open,at} from './_mv.mjs';
const out=process.argv[2],X=+(process.argv[3]||293.65),Z=+(process.argv[4]||-39.75),step=+(process.argv[5]||.35),first=process.argv[6]==='first';
const {b,p,errors}=await open({q:'q=low&phone=weak&touch',w:844,h:390});
try{await p.waitForFunction(()=>G.moves,null,{timeout:40000});await at(p,X,Z);
 await p.evaluate(()=>{const o=document.createElement('canvas');o.id='strip';o.style.cssText='position:fixed;left:0;top:0;z-index:99';document.body.append(o);window.M=G.moves;const s=document.createElement('style');s.textContent='body>*:not(#strip){visibility:hidden!important}';document.head.append(s)});
 const r=await p.evaluate(async([X,Z,step,first])=>{P.setMode('walk');P.place(X,Z,0);P.near.at(X,Z,9);M.holds.px=1e9;for(let i=0;i<900;i++){M.holds.tick();if(i>5&&!M.holds.job)break;await new Promise(r=>setTimeout(r))}
  const q=M.holds.pipes.slice().sort((a,b)=>Math.hypot(a.x-X,a.z-Z)-Math.hypot(b.x-X,b.z-Z))[0];if(!q)return'no pipe';P.place(q.x-q.nx*2.2,q.z-q.nz*2.2,q.h);P.wasJump=false;G.camera.view=first?'first':'chase';G.camera.first=true;G.camera.yaw=0;G.camera.pit=first?.03:.2;G.camera.camH=q.h;const o=document.querySelector('#strip'),x=o.getContext('2d'),C={x:0,y:0,jump:false,run:false,gas:0,brake:0,up:0},W2=270,H2=125,cols=6,T=(q.y1-q.y0)/1.9+5,n=Math.min(48,Math.ceil(T/step));o.width=cols*W2;o.height=Math.ceil(n/cols)*H2;const ray=new G.THREE.Raycaster,v=new G.THREE.Vector3,bad=[];let t=0,shut=0,N=0;
  for(let i=0;i<n;i++){for(let k=0;k<Math.round(step*60);k++){t+=1/60;C.y=t>.4&&t<T-1.5?1:0;C.jump=t>.75&&t<.85;C.cam=M.climb.s||P.roof?P.h:q.h;Object.assign(G.ctl,C);P.step(1/60,C);M.tick(1/60);P.lag=1/60;G.camera.frame(1/60);M.frame(1/60);
    // is the camera inside a house, or is there a wall between it and him?
    N++;const c=G.cam.position;if(W.inside(c.x,c.y,c.z)&&P.support(c.x,c.z,c.y+30)>c.y+.1){shut++;if(bad.length<6)bad.push('inside '+t.toFixed(2))}}
   W.update(P.pos.x,P.pos.z,true,0,0);g.light.frame(g.R,g.cam,P.vis,P.h,1);g.draw();x.drawImage(G.canvas,(i%cols)*W2,(i/cols|0)*H2,W2,H2);x.fillStyle='#fff';x.font='11px sans-serif';x.fillText(t.toFixed(1)+' '+(M.climb.s||M.state),(i%cols)*W2+4,(i/cols|0)*H2+12)}
  return{pipe:[q.x,q.y0,q.z,q.y1],shut,N,bad,end:P.pos.y}},[X,Z,step,first]);console.log(JSON.stringify(r),errors.slice(0,2));await p.setViewportSize({width:1620,height:1050});await p.locator('#strip').screenshot({path:out})}finally{await b.close()}
