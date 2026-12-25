// In the water. Everything is measured from the surface; river.js says how deep, how fast and how high (player.swim wade water under rapid).
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,PALM,GRIP,CLAV,FOOT,KNEE,FP,FY,TOE,CHEST,N,stand} from './puppet.js';
const PI=Math.PI,clamp=(x,a,b)=>x<a?a:x>b?b:x,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),mix=(a,b,k)=>a+(b-a)*k,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),sin=Math.sin,cos=Math.cos;
const v3=(p,A,i,x,y,z)=>{const o=A+i*3;p[o]=i?-x:x;p[o+1]=y;p[o+2]=z};
export class Swim{
  constructor(M){this.M=M;this.G=M.G;this.a=stand();this.t=0;this.ph=0;this.kB=this.kC=this.kR=this.kU=0;this.r=0;this.h=0;this.wet=0;this.dry=0;this.shake=0;this.lift=0}
  get level(){const P=this.M.pl;return(Number.isFinite(P.water)?P.water:P.vis.y+1.35)-P.vis.y-Math.min(3,P.under||0)}
  // hands at work: head up, nothing goes under but the legs
  tread(p,w){const t=this.t,b=sin(t*2.5)*.025,hy=w-.60+b;p[HIP]=0;p[HIP+1]=hy;p[HIP+2]=-.08;p[BODY]=.2;p[BODY+1]=sin(t*1.25)*.05;p[BODY+2]=0;p[SPINE]=.02;p[SPINE+1]=-p[BODY+1];p[SPINE+2]=0;
    for(const i of[0,1]){const q=t*3.6,s=sin(q),c=cos(q),e=t*4.4+i*PI;v3(p,HAND,i,.44+.13*s,w-.24+.03*c,.27-.06*s);v3(p,ELB,i,.8,-.5,-.5);v3(p,FING,i,.35,-.05,1);v3(p,PALM,i,.35*c,-1,.1);p[GRIP+i]=.12;p[CLAV+i]=.1;p[CHEST+i]=0;v3(p,FOOT,i,.17+.07*sin(e),hy-.64+.06*cos(e),.05+.17*cos(e));v3(p,KNEE,i,.55,.2,1);p[FP+i]=.65+.3*sin(e);p[FY+i]=i?-.35:.35;p[TOE+i]=0}}
  // calm: arms part, legs like a frog, then a glide
  breast(p,w){const q=this.ph%1,a=ease((q-.1)/.3)*(1-ease((q-.62)/.2)),inn=ease((q-.38)/.17)*(1-ease((q-.6)/.2)),up=sin(PI*clamp((q-.25)/.42,0,1)),l=ease((q-.42)/.2)*(1-ease((q-.68)/.14)),out=sin(PI*clamp((q-.58)/.27,0,1)),hy=w-.27-.03*up;
    p[HIP]=0;p[HIP+1]=hy;p[HIP+2]=-.2;p[BODY]=1.3-.2*up;p[BODY+1]=p[BODY+2]=0;p[SPINE]=-.12-.22*up;p[SPINE+1]=p[SPINE+2]=0;
    for(const i of[0,1]){v3(p,HAND,i,.07+.42*a*(1-inn)+.05*inn,w-.13-.14*a,mix(.88,mix(.6,.42,inn),a));v3(p,ELB,i,1,.1*(1-inn)-.5*inn,-.3);v3(p,FING,i,mix(-.05,.4*(1-inn)-.5*inn,a),-.25*a,1);v3(p,PALM,i,mix(.25,-.3*inn,a),mix(-1,-.5,a),mix(0,-1,a));p[GRIP+i]=.1;p[CLAV+i]=.3*(1-a);p[CHEST+i]=0;
      v3(p,FOOT,i,.07+.13*l+.26*out,hy-.06-.05*l+.02,mix(-.96,-.56,l));v3(p,KNEE,i,.25+1.3*l,-1,.35);p[FP+i]=mix(2.75,1.75,Math.max(l,out*.6));p[FY+i]=(i?-1:1)*.7*l;p[TOE+i]=0}}
  // fast: one arm pulls while the other comes over, the body rolls with them, the legs beat
  crawl(p,w){const q=this.ph%1,rl=sin(q*2*PI),hy=w-.20;p[HIP]=0;p[HIP+1]=hy;p[HIP+2]=-.22;p[BODY]=1.44;p[BODY+1]=0;p[BODY+2]=0;p[SPINE]=-.1;p[SPINE+1]=0;p[SPINE+2]=0;this.roll=rl*.42;
    for(const i of[0,1]){const u=(q+(i?.5:0))%1,pull=u<.56,k=pull?u/.56:(u-.56)/.44,zs=hy;if(pull){const s=sin(PI*k),z=mix(.92,-.02,ease(k));v3(p,HAND,i,.17+.06*s-.05*k,w-.08-.47*s,z);v3(p,ELB,i,1,.35,.2);v3(p,FING,i,-.1,-1*s-.15,.35+(1-s)*.6*(1-k));v3(p,PALM,i,0,-.35,-1)}
      else{const s=sin(PI*k);v3(p,HAND,i,.2+.16*s,w-.1+.27*s,mix(-.02,.92,ease(k)));v3(p,ELB,i,.8,1.2,-.25);v3(p,FING,i,.05,-.55*s-.1,.35+k*.8);v3(p,PALM,i,.2,-.8,-.7)}
      p[GRIP+i]=.1;p[CLAV+i]=.35*(pull?1-k:k);p[CHEST+i]=0;const e=this.kick+i*PI;v3(p,FOOT,i,.085,w-.27+.13*sin(e),-1.0);v3(p,KNEE,i,.12,-1,.15);p[FP+i]=2.6+.3*sin(e+.9);p[FY+i]=0;p[TOE+i]=0}}
  // carried by fast water: on the back, feet first, arms wide
  rapids(p,w){const t=this.t,b=sin(t*3.3)*.05+sin(t*5.1)*.03,hy=w-.36+b;p[HIP]=0;p[HIP+1]=hy;p[HIP+2]=-.05;p[BODY]=-.95+b;p[BODY+1]=sin(t*2.1)*.12;p[BODY+2]=sin(t*2.7)*.14;p[SPINE]=.45;p[SPINE+1]=p[SPINE+2]=0;
    for(const i of[0,1]){const e=t*6.2+i*2.2;v3(p,HAND,i,.62+.08*sin(e),w-.12+.12*cos(e),-.18+.1*sin(e));v3(p,ELB,i,.6,-.4,-1);v3(p,FING,i,1,-.1,.3);v3(p,PALM,i,0,-1,0);p[GRIP+i]=.1;p[CLAV+i]=.2;p[CHEST+i]=0;v3(p,FOOT,i,.14,w-.12+b+.05*sin(e),.66);v3(p,KNEE,i,.25,1,.3);p[FP+i]=-.65;p[FY+i]=0;p[TOE+i]=0}}
  draw(p,dt){const P=this.M.pl,L=this.M.loco,w=this.level,v=Number.isFinite(P.swimV)?P.swimV:Math.hypot(P.vx,P.vz),un=P.under||0,D=damp;this.t+=dt;dt=Math.max(dt,.001);
    let tr=(P.visH-this.h+3*PI)%(2*PI)-PI;this.h=P.visH;this.r=D(this.r,clamp(tr/dt,-3,3),4,dt);this.late=D(this.late||0,this.r,2.2,dt);
    const kU=ease((un-.1)/.35);this.kU=D(this.kU,kU,6,dt);this.kC=D(this.kC,ease((v-.95)/.3)*(1-kU),4,dt);this.kB=D(this.kB,Math.max(ease((v-.3)/.3),kU),3.6,dt);this.kR=D(this.kR,ease(((P.rapid||0)-.35)/.3),4,dt);
    const per=mix(1.75,1.25,this.kC)/clamp(.7+v*.35,.8,1.5),o=this.ph;this.ph+=dt/per;this.kick=(this.kick||0)+dt*mix(9,14.5,clamp(v-.8,0,1));
    if(!un&&this.kB>.4){const c=this.kC>.5;if((c?Math.floor(this.ph*2)!==Math.floor(o*2):Math.floor(this.ph)!==Math.floor(o))){const s=c?(Math.floor(this.ph*2)&1?-1:1):0,h=P.visH;this.G.emit('stroke',{x:P.vis.x+sin(h)*.85+cos(h)*.2*s,y:P.vis.y+w,z:P.vis.z+cos(h)*.85-sin(h)*.2*s,force:clamp(.2+v*.3,.2,.8)})}}
    const a=this.a,put=(f,k)=>{if(k<.004)return;f.call(this,a,w);for(let i=0;i<N;i++)p[i]=mix(p[i],a[i],k)};this.roll=0;this.tread(p,w);put(this.breast,ease(this.kB));put(this.crawl,ease(this.kC));const roll=this.roll*ease(this.kC);put(this.rapids,this.kR);
    // the trunk turns about the body's length, not about the way ahead: hands stay where the stroke wants them
    if(Math.abs(roll)>.002){p[BODY+1]+=roll*sin(p[BODY]);p[BODY+2]+=roll*cos(p[BODY])}
    // legs follow a turn with a little delay, the body bends into it
    const lean=this.kB*(1-this.kR),k=clamp(this.late*.16,-.3,.3)*lean;for(const i of[0,1]){p[FOOT+i*3]+=-k*1.1;p[HAND+i*3]+=clamp(this.r*.06,-.14,.14)*lean}p[SPINE+2]-=k*.9;p[HIP]-=k*.25;
    // the face: ahead when treading, down in the crawl with a breath every second stroke, up in the rapids
    L.look(p,dt,1-.8*this.kC);const br=Math.max(0,sin(this.ph*PI-.4))**6*this.kC;p[HEAD]=mix(mix(p[HEAD],.25,ease(this.kB)),.95,ease(this.kC))-this.kR*.35;p[HEAD+1]+=br*1.15;if(this.kU>.01)p[HEAD]=mix(p[HEAD],.7,this.kU);L.old=null;this.wet=1;this.dry=0}
  // through the air into deep water: head first with a run-up, else feet first
  dive(p,dt,head){const P=this.M.pl,k=clamp((3.2-P.vy)/10,0,1);this.t+=dt;p[HIP]=0;p[HIP+1]=.9;p[HIP+2]=0;p[BODY+1]=p[BODY+2]=0;p[SPINE+1]=p[SPINE+2]=0;for(const i of[0,1]){p[CHEST+i]=0;p[GRIP+i]=.08;p[TOE+i]=0;p[FY+i]=0;v3(p,KNEE,i,.1,0,1)}
    if(head){const a=mix(.75,2.55,ease(k)),c=cos(a),s=sin(a),pike=(1-k)*.5,ca=cos(a-pike*1.6),sa=sin(a-pike*1.6);p[BODY]=a;p[SPINE]=pike;p[HEAD]=a+.1;for(const i of[0,1]){v3(p,HAND,i,.07,.9+1.08*cos(a+pike*.8),1.08*sin(a+pike*.8));v3(p,ELB,i,1,s*.3,-c*.3);v3(p,FING,i,-.08,cos(a),sin(a));v3(p,PALM,i,.1,-s,c);p[CLAV+i]=.4;v3(p,FOOT,i,.06,.9-.78*ca,-.78*sa);p[FP+i]=a+.95}}
    else{const f=sin(this.t*8)*.05;p[BODY]=.03;p[SPINE]=.05;p[HEAD]=.35;p[HEAD+1]=p[HEAD+2]=0;for(const i of[0,1]){v3(p,HAND,i,.62,1.55+(i?f:-f),.12);v3(p,ELB,i,.5,-.7,-.6);v3(p,FING,i,.8,.5,.1);v3(p,PALM,i,0,-.8,.6);p[CLAV+i]=.2;v3(p,FOOT,i,.07,.13+.03*i,.02+.08*(i?1:-1)*(1-k));p[FP+i]=.7}}}
  // legs in the water, arms kept dry; afterwards water runs off, and he shakes himself like a dog
  after(p,dt){const P=this.M.pl,L=this.M.loco,G=this.G,wd=P.wade||0;this.lift=damp(this.lift,ease((wd-.5)/.3),5,dt);if(wd>.25){this.wet=Math.max(this.wet,Math.min(1,wd));this.dry=0}else if(this.wet>0){this.dry+=dt;this.wet=Math.max(0,this.wet-dt/22)}
    if(this.lift>.01){const s=L.t*3.1,sw=sin(L.ph*2*PI)*.05;for(const i of[0,1]){const m=i?-1:1;L.reach(p,i,this.lift,.47,Math.max(1.12,Math.min(1.42,wd+.3))+.04*sin(s+i*2)+m*sw,.2,.9,-.7,-.3,.45,.15,.9,0,-1,.1,.2)}p[BODY+1]*=1+.8*this.lift;p[HIP+1]-=.03*this.lift}
    if(!this.shook&&this.wet>.55&&this.dry>.7&&L.still>.45){this.shook=true;this.shake=1.25;G.emit('shake',{x:P.pos.x,y:P.pos.y,z:P.pos.z})}if(wd>.8||P.swim)this.shook=false;
    if(this.shake>0){this.shake-=dt;const t=1.25-this.shake,k=ease(t/.2)*ease(this.shake/.35),s=sin(t*44)*k;p[HEAD+1]=s*.55;p[HEAD]=.35*k;p[SPINE+1]=sin(t*44-.7)*.4*k;p[BODY+1]=sin(t*44-1.5)*.16*k;p[SPINE]+=.3*k;p[HIP+1]-=.05*k;for(const i of[0,1])L.reach(p,i,k,.36+.05*s*(i?-1:1),.98,.16,.8,-.4,-.6,.3,-.8,.4,-.6,-.3,-.6,.1);if((this.dT=(this.dT||0)-dt)<0){this.dT=.07;G.life?.puff?.(P.pos.x,P.pos.y+1.1+Math.random()*.5,P.pos.z,'drip',5)}}
    else if(this.wet>.15&&wd<.3&&(this.dT=(this.dT||0)-dt)<0){this.dT=.13+.5*(1-this.wet);const a=Math.random()*6.28;G.life?.puff?.(P.vis.x+cos(a)*.17,P.vis.y+.45+Math.random()*.6,P.vis.z+sin(a)*.17,'drip',1)}}
}
