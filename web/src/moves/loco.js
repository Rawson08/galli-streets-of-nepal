// On foot: idle, start, walk, jog, sprint, stop, turning, air and landings. The legs are worked out, not played back: a foot that is down stays where it is in the world.
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,PALM,GRIP,CLAV,FOOT,KNEE,FP,FY,TOE,CHEST} from './puppet.js';
const PI=Math.PI,clamp=(x,a,b)=>x<a?a:x>b?b:x,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),wrap=a=>((a+PI)%(2*PI)+2*PI)%(2*PI)-PI,mix=(a,b,k)=>a+(b-a)*k,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),sin=Math.sin,cos=Math.cos;
// speed -> metres for two steps, and the part of that time a foot is on the ground
// where a foot looks for a whole tread, from the place it would come down
const UP=[0,.07,-.07,.14,-.14],DOWN=[0,.05,-.05,.1,-.1,.15,-.15,-.2,-.25,.2,-.3];
const LEN=[[.3,.66],[.7,1.02],[1,1.24],[1.4,1.46],[2,1.76],[2.5,1.9],[3.5,2.5],[5,3.2],[6.8,3.8],[9,4.4]],DUTY=[[1.8,.62],[2.6,.46],[3.5,.35],[5,.27],[6.8,.23]];
const tab=(T,v)=>{if(v<=T[0][0])return T[0][1];for(let i=1;i<T.length;i++)if(v<T[i][0])return mix(T[i-1][1],T[i][1],(v-T[i-1][0])/(T[i][0]-T[i-1][0]));return T[T.length-1][1]};
// an arm by its joints, in the chest's frame: a = upper arm forward, e = elbow bend, o = away from the body, c = forearm across
export function arm(p,i,a,e,o=.2,c=.12,grip=.35){const m=i?-1:1,k=i*3,ux=m*sin(o),uy=-cos(a)*cos(o),uz=sin(a)*cos(o),fx=-m*sin(c),fy=-cos(a+e)*cos(c),fz=sin(a+e)*cos(c);p[HAND+k]=m*.21+.286*ux+.271*fx;p[HAND+k+1]=.107+.286*uy+.271*fy;p[HAND+k+2]=-.005+.286*uz+.271*fz;p[ELB+k]=ux;p[ELB+k+1]=uy;p[ELB+k+2]=uz-.02;p[FING+k]=fx;p[FING+k+1]=fy;p[FING+k+2]=fz;p[PALM+k]=-m;p[PALM+k+1]=0;p[PALM+k+2]=-.15;p[GRIP+i]=grip;p[CHEST+i]=1;p[CLAV+i]=0}
export class Loco{
  constructor(M){this.M=M;this.G=M.G;this.f=[0,1].map(i=>({i,x:0,y:0,z:0,yaw:0,up:false,t:0,sx:0,sz:0,sy:0,sp:0,sl:0,pv:0,rk:0,cx:0,fp:0,lx:0,lz:0,gy:0,ty:0,o:0,oT:0,seen:0,cl:0,tilt:0,tT:0,top:0,lift:0,over:0}));this.ph=0;this.v=0;this.af=0;this.r=0;this.low=0;this.dip=0;this.dipV=0;this.go=false;this.ly=this.lp=0;this.t=0;this.still=0;this.sway=0;this.swayTo=.03;this.swayT=2;this.fid=null;this.fidT=7;this.lead=0;this.w=0;this.bx=0;this.bz=1;this.old=null;this.rn=this.sr=0;this.pk=0;this.hk=0;this.hT=5;this.give=this.gv=0}
  // both feet at once under the body (after a fall, a climb, a jump of the camera)
  plant(){const P=this.M.pl,x=P.vis.x,z=P.vis.z,s=sin(P.visH),c=cos(P.visH);for(const f of this.f){const m=f.i?-1:1,lx=m*.11,lz=m*.03;f.x=x+c*lx+s*lz;f.z=z-s*lx+c*lz;f.yaw=P.visH;f.up=false;f.fp=f.over=f.o=0;this.ground(f);this.lay(f,P.visH)}this.old={x,z,h:P.visH}}
  // the feet stay where the last pose had them (after lying, a landing, a chair) and step from there to a good place by themselves
  from(p){const P=this.M.pl,x=P.vis.x,z=P.vis.z,s=sin(P.visH),c=cos(P.visH);this.plant();for(const f of this.f){const k=FOOT+f.i*3,X=p[k],Z=p[k+2];if(p[k+1]>.25||Math.hypot(X,Z)>.75)continue;f.x=x+c*X+s*Z;f.z=z-s*X+c*Z;f.yaw=P.visH+p[FY+f.i]-(f.i?-.15:.15);this.ground(f)}}
  ground(f){const P=this.M.pl,y=P.vis.y,r=P.onRoof,g=P.support(f.x,f.z,y+.5+Math.min(.45,P.steep||0),P.near.world);P.onRoof=r;f.y=g<y-.55||g<-900?y:g}
  // how high the ground is somewhere near him
  at(x,z,no){const P=this.M.pl,r=P.onRoof,g=P.support(x,z,P.vis.y+.5+Math.min(.45,P.steep||0),P.near.world);P.onRoof=r;return g<P.vis.y-.55||g<-900?no:g}
  // a foot lies on a slope as the slope does
  lay(f,h){const s=sin(h),c=cos(h),d=this.at(f.x+s*.11,f.z+c*.11,f.y)-this.at(f.x-s*.06,f.z-c*.06,f.y);f.tT=Math.abs(d)<.06?Math.atan2(d,.17):0}
  // the way of a foot through the air: it goes for the ground where it will come down, a whole foot on one step, and over what lies between
  fly(f,t,x,z,s,c,lx,lz,dt){const w=this.dn>.3,X=x+c*lx+s*lz,Z=z-s*lx+c*lz;if(!f.seen){f.o=f.oT=0}if(f.seen<3&&t>.2+f.seen*.2){f.seen++;const e=o=>Math.abs(this.at(X+s*(o+.13),Z+c*(o+.13),f.gy)-this.at(X+s*(o-(w?.11:.07)),Z+c*(o-(w?.11:.07)),f.gy)),e0=e(0);const lo=w?this.f[1-f.i].y-.4:-1e9;if((e(f.oT)>.05||w&&this.at(X+s*f.oT,Z+c*f.oT,f.gy)<lo)&&e0<.45)for(const o of w?DOWN:UP)if(e(o)<.03&&(!w||this.at(X+s*o,Z+c*o,f.gy)>lo)){f.oT=o;break}}
    f.o=damp(f.o,f.oT,26,dt);const g=this.at(X+s*f.oT,Z+c*f.oT,f.gy);f.ty=t<.12?g:damp(f.ty,g,24,dt);f.y=mix(f.gy,f.ty,f.ty>f.gy?ease(t*(1.7+Math.min(1,(f.ty-f.gy)*3))):ease((t-.25)/.75));f.top=Math.max(f.ty>f.gy+.04||f.gy>f.ty+.04?this.at(f.x+s*.2,f.z+c*.2,f.y):-1e9,this.at(f.x,f.z,f.y),/* going down: the heel must be past the edge first */f.gy>f.ty+.04?this.at(f.x-s*.1,f.z-c*.1,f.y):-1e9)}
  // now and then, at a slow pace: hands behind the back as the old men do, or one in the pocket
  stroll(p,v,dt){const M=this.M,on=this.go&&v<1.55&&!M.hands&&!this.pk&&!this.G.ctl.jump;if(!on){this.hT=Math.max(this.hT,5);this.hOn=false}else if((this.hT-=dt)<0){this.hOn=!this.hOn;if(this.hOn)this.hW=Math.random()*3|0;this.hT=this.hOn?7+Math.random()*7:9+Math.random()*12}
    const k0=this.hk=clamp(this.hk+(this.hOn?1.5:-2.6)*dt,0,1);if(k0<=0)return;const k=ease(k0),x=p[HIP],y=p[HIP+1];
    if(this.hW)this.reach(p,this.hW-1,k,.168+x*(this.hW>1?-1:1),y+.035,.05,.95,-.05,-.85,-.3,-.95,.12,-1,.1,.1,.15);
    else{this.reach(p,0,k,.05,y+.06,-.235,.9,-.2,-.55,-.8,-.55,-.1,0,.1,-1,.35);this.reach(p,1,k,.03,y+.03,-.2,.9,-.2,-.55,-.8,-.55,-.1,0,.1,-1,.5);p[SPINE]-=.05*k}}
  // the knees give after a landing
  land(v){this.dipV-=clamp(v,0,9)*.34;this.go=false;this.plant()}
  // the head goes with the camera, never further than a neck turns
  look(p,dt,k=1){const G=this.G,P=this.M.pl,C=G.camera;let y=C.mode==='free'?0:wrap(C.heading-P.visH),x=C.mode==='free'?0:clamp((C.pit-.2)*.45,-.45,.5);if(Math.abs(y)>2.2){y=0;x=0}y=clamp(y,-1.05,1.05)*k;this.ly=damp(this.ly,y,5,dt);this.lp=damp(this.lp,x*k,5,dt);p[HEAD]=this.lp;p[HEAD+1]=this.ly;p[HEAD+2]=-this.ly*.08}
  walk(p,dt){const P=this.M.pl,x=P.vis.x,z=P.vis.z,h=P.visH,s=sin(h),c=cos(h),F=this.f;if(!this.old||(x-this.old.x)**2+(z-this.old.z)**2>1){this.plant();this.v=P.v}
    const O=this.old,dx=x-O.x,dz=z-O.z,moved=Math.hypot(dx,dz),v0=this.v;dt=Math.max(dt,.001);this.v=damp(this.v,Math.min(9,moved/dt),16,dt);const v=this.v,turn=wrap(h-O.h)/dt;this.r=damp(this.r,clamp(turn,-6,6),7,dt);this.af=damp(this.af,clamp((v-v0)/dt,-14,14),7,dt);O.x=x;O.z=z;O.h=h;this.t+=dt;
    const K_=this.pk=clamp(this.pk+(P.tow?.push?1:-1)*dt*4,0,1),run=ease((v-1.9)/1.1)*(1-K_),spr=clamp((v-3.8)/3,0,1)*(1-K_),L0=mix(tab(LEN,v),.62+.24*v,K_)*(1-.42*clamp(((P.steep||0)-.22)/.45,0,1)),L=mix(L0,/* one tread a step */clamp(.32/(this.sm=Math.max(.2,P.steep||0,(this.sm||0)-.3*dt)),.62,.8),this.dn=damp(this.dn||0,v<1.5&&!P.air?clamp(((P.down||0)-.12)/.2,0,1):0,8,dt)),d=mix(tab(DUTY,v),.66,K_),st=L*d,a=st*mix(.385,.365,run)-.3*K_,D=(1-d)*L,R=this.rn=damp(this.rn,run,10,dt),S=this.sr=damp(this.sr,spr,10,dt);
    // the way of the feet follows the way of the body, which may slide a little sideways
    const tk=K_>0?0:ease((Math.abs(turn)-1.6)/3);if(moved>1e-4||tk>0){const n=moved||1;this.bx=damp(this.bx,mix((dx*c-dz*s)/n,0,tk),9+12*tk,dt);this.bz=damp(this.bz,mix((dx*s+dz*c)/n,1,tk),9+12*tk,dt)}
    // what is left of the turn: the feet go down for the way he will look, not for the way he looks in the middle of it
    const left=P.want!==undefined&&K_===0?clamp(wrap(P.want-h),-2.4,2.4):0;
    // a quick turn makes steps of its own, one for each quarter: the foot on that side opens first, the other one comes round
    const going=v>(this.go?.22:.4)||tk>(this.go?.02:.2);/* a step on the spot counts in the world, a step of the walk from his body: one that is under way begins again from where the foot is */if(going&&!this.go)for(const f of F)if(f.up){f.up=false;f.air=1}
    if(going&&!this.go&&(F[0].air||F[1].air)){this.ph=F[0].air?d:(.5+d)%1;F[0].air=F[1].air=0;this.s1=tk>.2?0:.5}else if(going&&!this.go&&tk>.2){this.ph=(turn>0?d:.5+d)-.01;this.s1=0}else if(going&&!this.go){const al=f=>(f.x-x)*s+(f.z-z)*c;this.ph=al(F[0])<=al(F[1])?d-.01:.5+d-.01;this.s1=.5}this.go=going;if(going){/* the first step from standing is a short one */let g=moved/L;if(this.s1>0){g*=mix(1.4,1.15,run);this.s1-=g}const p0=this.ph;this.ph=(this.ph+Math.max(g,Math.min(.2,Math.abs(turn)*dt/PI*tk)))%1;/* a leg that is left far behind hurries */for(const f of F){const q=(this.ph+(f.i?.5:0))%1;if(!f.up&&q<d&&q>.2&&(Math.hypot(f.x-x,f.z-z)>(this.tk>.03?Math.min(.5,st-a+.045):st-a+.045)||tk>0&&((f.x-x)*c-(f.z-z)*s)*(f.i?-1:1)<.01))this.ph=(this.ph+Math.min(d-q,/* out of reach: up at once, not dragged */this.tk>.03&&Math.hypot(f.x-x,f.z-z)>.5?1:dt*(tk>0?4:2.4)))%1}/* on slow pictures too a foot is seen in the air: never a whole step at once */if((this.ph-p0+1)%1>.3)this.ph=(p0+.3)%1}
    for(const f of F){const m=f.i?-1:1;let lift=0,fp=0;const loc=()=>{f.lx=(f.x-x)*c-(f.z-z)*s;f.lz=(f.x-x)*s+(f.z-z)*c},glob=()=>{f.x=x+c*f.lx+s*f.lz;f.z=z-s*f.lx+c*f.lz};
      if(going){const q=(this.ph+(f.i?.5:0))%1;
        if(q<d){if(f.up){f.up=false;this.ground(f);this.lay(f,h);f.cl=0;this.M.step(f,v)}loc();const k=q/d,far=Math.hypot(f.lx,f.lz),most=Math.max(.62,st*.75+.14)+.2*K_;
          // never stretched: what the leg cannot reach any more is let go
          if(far>most){f.lx*=most/far;f.lz*=most/far;glob()}
          fp=k<.18?-mix(.3,.1,run)*(1-k/.18)*(1-1.7*this.dn):k>.55?mix(.95,1.0,run)*ease((k-.55)/.45):0}
        else{if(!f.up){f.up=true;loc();f.sx=f.lx;f.sz=f.lz;f.sp=f.fp;f.sy=wrap(f.yaw-h);f.sl=f.lift;f.rk=tk;f.cx=0;f.gy=f.y;f.seen=0;f.oT=0}
          const t=(q-d)/(1-d),t2=t*t,t3=t2*t,h0=2*t3-3*t2+1,h1=t3-2*t2+t,h2=3*t2-2*t3,h3=t3-t2,V=-D*mix(.55,.8,run),/* a foot already in the air is brought round softly */rem=left*(f.rk=damp(f.rk,tk,14,dt)),rs=sin(rem),rc=cos(rem),w0=m*mix(.095,.055,spr),/* and against the way he still slides */sx=clamp((dx*c-dz*s)/dt*.07,-.3,.3)*f.rk,sz=Math.min(0,clamp((dx*s+dz*c)/dt*.07,-.3,.3))*f.rk,w=w0*rc+a*rs+sx,az=a*rc-w0*rs+sz;
          f.lx=h0*f.sx+(h1+h3)*V*this.bx+h2*(w+this.bx*a);f.lz=h0*f.sz+(h1+h3)*V*this.bz+h2*this.bz*(az+f.o);if(f.rk>.01){/* in a turn a leg goes round the other one, never through it */const o=F[1-f.i],e=o.up?0:.1-m*(f.lx-((o.x-x)*c-(o.z-z)*s));f.cx=damp(f.cx,Math.max(0,e)*f.rk,e>0?26:12,dt);f.lx+=m*f.cx}glob();this.fly(f,t,x,z,s,c,w+this.bx*(a+D*(1-t)),this.bz*(az+D*(1-t)),dt);f.yaw=h+mix(f.sy,rem,ease(t*1.4));
          lift=mix(.05*Math.min(1,v/1.2)+.02,.2+.17*spr,run)*sin(PI*Math.pow(t,mix(.8,.66,run)))+f.sl*(1-ease(t*2));fp=f.sp*(1-t)*(1-t)+mix(.16,.95+.25*spr,run)*sin(PI*Math.min(1,t*1.25))*(1-t)-mix(.3,.08,run)*ease((t-.6)/.4)*(1-1.7*this.dn);lift+=f.cl=damp(f.cl,Math.max(0,f.top+.035-f.y-lift),30,dt)}
        f.fp=fp;this.still=0}
      else{const hx=m*.108,hz=m*mix(.028,.17,K_)-.4*K_,X=x+c*hx+s*hz,Z=z-s*hx+c*hz,o=F[1-f.i];
        if(!f.up){const e=Math.hypot(f.x-X,f.z-Z),ya=Math.abs(wrap(h-f.yaw));if((e>.12||ya>.5)&&(!o.up||e>.45)){f.up=true;f.t=0;f.sx=f.x;f.sz=f.z;f.sy=wrap(f.yaw-h);f.sp=f.fp;f.w=true}}
        else if(!f.w){f.w=true;f.t=0;f.sx=f.x;f.sz=f.z;f.sy=wrap(f.yaw-h);f.sp=f.fp}   // was in the middle of a step
        if(f.up){f.t+=dt/(this.still<.3?.17:.25);const k=ease(f.t);f.x=mix(f.sx,X,k);f.z=mix(f.sz,Z,k);f.yaw=h+f.sy*(1-k);lift=.06*sin(PI*Math.min(1,f.t));fp=f.sp*(1-k)+.25*sin(PI*k);if(f.t>=1){f.up=f.w=false;this.lay(f,h);this.M.step(f,.5)}}else fp=f.fp*Math.exp(-14*dt);f.fp=fp;loc()}
      if(going)f.w=false;if(!going||!f.up){const y=f.y;this.ground(f);if(f.up)f.y=damp(y,f.y,18,dt)}f.lift=lift;
      // hips do not turn further than this over a foot: on the ground it turns with them on its ball, the heel a little up
      const ya=wrap(f.yaw-h),yb=f.i?clamp(ya,-.42,.45):clamp(ya,-.45,.42);if(yb!==ya){const y0=f.yaw+(f.i?-.15:.15),y1=y0+yb-ya;f.yaw=h+yb;if(!f.up){f.x+=.125*(sin(y0)-sin(y1));f.z+=.125*(cos(y0)-cos(y1));f.lx=(f.x-x)*c-(f.z-z)*s;f.lz=(f.x-x)*s+(f.z-z)*c;f.pv=1}}f.pv=damp(f.pv,0,9,dt);if(!f.up&&f.pv>.02&&f.fp<.22*f.pv)f.fp=mix(f.fp,.22,f.pv);f.tilt=damp(f.tilt,f.tT,14,dt);this.foot(p,f,lift,h)}
    if(!going)this.still+=dt;
    // hips: up and down twice a cycle, over the foot that carries, lower on uneven ground and after a landing
    const ph=this.ph*2*PI;this.w=damp(this.w,going?1:0,8,dt);const W=this.w;this.dipV+=(-this.dip*190-this.dipV*21)*dt;this.dip=clamp(this.dip+this.dipV*dt,-.4,.05);
    this.low=damp(this.low,clamp(Math.min(F[0].y,F[1].y)-P.vis.y,-.45,.02),14,dt);/* down the stairs the hips follow the line of the stairs, not every tread */if(this.dn>.02){const y=P.vis.y;let g=0;for(const o of[-.3,-.15,0,.15,.3])g+=this.at(x+s*o,z+c*o,y)/5;this.gl=this.gl===undefined?y+this.low:damp(this.gl,g-.045,13,dt);this.low=mix(this.low,clamp(this.gl-y,-.4,.1),this.dn)}else this.gl=undefined;
    const bob=mix(.008*cos(2*(ph-.31*2*PI)),-(.032+.012*spr)*cos(2*(ph-d*PI)),run)*W;p[HIP]=.024*cos(ph-.31*2*PI)*(1-.6*run)*W;let hy=.898-mix(.014,.05,run)*W-.03*spr+bob+this.dip+this.low*.92-Math.abs(this.af)*.004;
    {/* in a turn the hips are over the foot he turns on */let q=0;if(tk>0&&F[0].up!==F[1].up){const f=F[F[0].up?1:0],m=f.i?-1:1;if(m*f.lx<.05)q=clamp(f.lx-m*.05,-.13,.13)*tk}this.hs=damp(this.hs||0,q,9,dt);p[HIP]+=this.hs}
    p[HIP+2]=-.01+.03*R+clamp(this.af,-9,0)*.006;
    const ln=clamp(v*this.r/9.8,-.55,.55)*.62*(1-.8*(this.tk=damp(this.tk||0,tk,20,dt)));p[HIP]+=sin(ln)*.34;hy-=Math.abs(ln)*.06;
    p[BODY]=.015+.085*R+.10*S+clamp(this.af*.016,-.22,.16);p[BODY+1]=-(.16)*cos(ph)*W;p[BODY+2]=-ln*.72+.035*sin(ph)*W*(1-R*.4);
    p[SPINE]=.035+.05*R+.04*S-this.dip*.9;p[SPINE+1]=(.19+.17*R+.05*S)*cos(ph)*W;p[SPINE+2]=-p[BODY+2]*.55;
    // arms swing against the legs
    for(let i=0;i<2;i++){const f=-cos(ph)*(i?-1:1),A=mix(.46*Math.min(1,v/1.2),.62+.3*S,R)*W;arm(p,i,mix(-.09,-.18,R)*W+.04+f*A+(f>0?.12*R*f:0),mix(.2+.24*Math.max(0,f)*W,1.42+.22*f,R),mix(.17,.24,R),mix(.1,.34+.22*Math.max(0,f),R),mix(.35,.75,R))}
    hy=this.body(p,hy,v,R,S,W);this.stroll(p,v,dt);
    p[KNEE]=.12;p[KNEE+3]=-.12;p[KNEE+1]=p[KNEE+4]=0;p[KNEE+2]=p[KNEE+5]=1;p[TOE]=p[TOE+1]=1;
    this.look(p,dt,1-.35*S);if(K_>0){p[HIP+2]-=.1*K_;hy-=.07*K_}if(this.still>.2)hy+=this.idle(p,dt);
    // the legs must reach the ground. The hips begin to give before a foot lands and rise again after it has left: never from one picture to the next
    let give=0;for(const f of F){const k=f.i*3,q=(this.ph+(f.i?.5:0))%1,t=going&&f.up?(q-d)/(1-d):0;let e;if(f.up&&(!going||t<.5)){f.over=damp(f.over,0,going?mix(11,15,run):12,dt);e=f.over}
      else{/* in the air: as if the foot were already where it will land */const air=going&&f.up,ax=(air?p[HIP]*.5:p[FOOT+k]-p[HIP]-(f.i?-.088:.088)),az=(air?this.bz*(a+f.o)-mix(.02,-.03,run):p[FOOT+k+2])-p[HIP+2]+(f.i?-.088:.088)*sin(p[BODY+1]),o=hy-((air?f.ty-P.vis.y+.118:p[FOOT+k+1]-(f.up?f.lift:0))+Math.sqrt(Math.max(.2,mix(.631,.612,run)-ax*ax-az*az))),n=.013;e=Math.min(mix(.13,.2,run),o<-n?0:o<n?(o+n)*(o+n)/(4*n):o);if(f.up)e*=ease((t-.5)/.5);else f.over=e}
      if(e>give)give=e}
    /* a soft spring, so that the head keeps its line */for(let n=Math.min(4,Math.ceil(dt*60)),e=Math.min(dt,.066)/n;n>0;n--){this.gv+=((give-this.give)*1700-this.gv*82)*e;this.give+=this.gv*e}hy-=this.give;
    p[HIP+1]=hy}
  // back, shoulders and arms as a real person moved them, at the moment of the step the legs are in now; the legs stay on the ground by themselves
  body(p,hy,v,run,spr,W){const K=this.M.clips;if(!K.has('jog')||W<.02||this.plain)return hy;const a=this.ua??=new Float32Array(p.length),b=this.ub??=new Float32Array(p.length),at=(n,q)=>K.at(n,this.ph*K.t[n].T,q),mx=(q,r,k)=>{for(let i=0;i<q.length;i++)q[i]+=(r[i]-q[i])*k};
    if(run<1)at('walk',a);if(run>0){at('jog',b);if(spr>0){const c=this.uc??=new Float32Array(p.length);at('sprint',c);mx(b,c,spr)}if(run<1)mx(a,b,run);else a.set(b)}
    const w=W*Math.min(1,v/1.1),h=mix(.55,.5,run)*w;p[BODY]+=(mix(.02,mix(.1,.2,spr),run)-.015-.085*run-.1*spr)*w;p[BODY+2]+=(a[BODY+2]-.035*sin(this.ph*2*PI)*(1-run*.4))*.7*w;p[SPINE]=mix(p[SPINE],a[SPINE]*mix(.45,.55,run)-this.dip*.9,w);p[SPINE+1]=mix(p[SPINE+1],a[SPINE+1]*mix(1,.62,run)-p[BODY+1]*.5,w);p[SPINE+2]=mix(p[SPINE+2],a[SPINE+2]*.6-p[BODY+2]*.55,w);
    for(let i=HAND,k=w*mix(.5,.6,run);i<CLAV+2;i++)p[i]=mix(p[i],a[i],k);return hy+(a[HIP+1]-mix(.88,.83,run))*h*.6}
  // a foot from its flat place on the ground: it rolls over the heel or the ball
  foot(p,f,lift,h){const k=f.i*3,P=this.M.pl,a=f.fp,pz=a>0?.125:-.055,py=-.1,b=a-f.tilt,s=sin(b),c=cos(b),yw=wrap(f.yaw-h),ya=yw+(f.i?-.15:.15),oy=py+pz*Math.tan(f.tilt)-(py*c-pz*s),oz=pz-(py*s+pz*c);p[FOOT+k]=f.lx+sin(ya)*oz;p[FOOT+k+1]=f.y-P.vis.y+.102+lift+oy;p[FOOT+k+2]=f.lz+cos(ya)*oz;p[FP+f.i]=b;p[FY+f.i]=ya}
  // standing: breath, weight from one leg to the other, and now and then something people do
  idle(p,dt){const t=this.t,k=ease((this.still-.2)/.5),b=sin(t*1.55);if((this.swayT-=dt)<0){this.swayT=3+Math.random()*4;this.swayTo=-Math.sign(this.swayTo)*(.02+Math.random()*.03)}this.sway=damp(this.sway,this.swayTo,1.7,dt);const w=this.sway*k;p[HIP]+=w;p[BODY+2]+=w*1.3;p[SPINE+2]-=w*1.9;p[SPINE]+=.014*b*k;p[HAND+1]+=.006*b*k;p[HAND+4]+=.006*b*k;
    if(this.G.ctl.dragging)this.fidT=Math.max(this.fidT,3);const wet=this.M.umb?.k>0;/* one hand holds the umbrella: he only looks about */if(wet&&this.fid&&!/look|neck/.test(this.fid.n)){this.fid=null;this.M.cut(.3)}if(!this.fid){if((this.fidT-=dt)<0&&!this.M.hands){const n=wet?['look','neck']:['look','hips','scratch','stretch','watch','neck'];if(!wet&&this.M.clips.has('fold'))n.push('fold','fold');this.fid={n:n[Math.random()*n.length|0],t:0}}}else{const F=this.fid,D={look:3.4,hips:5.5,scratch:2.2,stretch:2.8,watch:2.4,neck:2.4,fold:7}[F.n];F.t+=dt;this.fidget(p,F.n,F.t,ease(F.t/.45)*ease((D-F.t)/.5));if(F.t>D){this.fid=null;this.fidT=6+Math.random()*8}}
    return -Math.abs(w)*.12}
  // a hand to a place in the character's frame, k = how much; x values are for the left side and turned round for the right
  reach(p,i,k,x,y,z,ex,ey,ez,fx,fy,fz,px,py,pz,g){const m=i?-1:1,o=i*3,s=(q,v)=>{p[q]=mix(p[q],v,k)};s(HAND+o,m*x);s(HAND+o+1,y);s(HAND+o+2,z);s(ELB+o,m*ex);s(ELB+o+1,ey);s(ELB+o+2,ez);s(FING+o,m*fx);s(FING+o+1,fy);s(FING+o+2,fz);s(PALM+o,m*px);s(PALM+o+1,py);s(PALM+o+2,pz);s(GRIP+i,g);s(CHEST+i,0)}
  fidget(p,n,t,k){const x=p[HIP];
    if(n==='fold'){const a=this.ua??=new Float32Array(p.length);this.M.clips.at('fold',t,a);for(let i=HAND;i<CLAV+2;i++)p[i]=mix(p[i],a[i],k);p[SPINE]-=.03*k;p[HEAD+1]+=sin(t*.9)*.35*k}
    else if(n==='look')p[HEAD+1]+=sin(t*1.9)*.75*k;
    else if(n==='neck'){p[HEAD+2]+=sin(t*3)*.3*k;p[HEAD]+=.15*k}
    else if(n==='hips')for(const i of[0,1])this.reach(p,i,k,.205+x*(i?-1:1),1.0,-.03,1,-.1,-.5,-.35,-.35,.85,-.9,-.1,-.1,.25);
    else if(n==='scratch'){this.reach(p,1,k,.13,1.66+.012*sin(t*17)*k,-.05,1,-.2,.2,-.5,.7,-.25,-.85,-.1,.2,.6);p[HEAD+2]-=.12*k;p[HEAD]+=.12*k}
    else if(n==='stretch'){for(const i of[0,1]){this.reach(p,i,k,.07,2.0,-.02,1,.1,-.1,-.55,.8,0,0,.6,-.8,.6);p[CLAV+i]=.35*k}p[SPINE]-=.2*k;p[HEAD]-=.3*k}
    else if(n==='watch'){this.reach(p,0,k,.05,1.22,.31,1,-.6,.1,-.95,.05,.25,0,-1,.1,.6);p[HEAD]+=.42*k;p[HEAD+1]+=.1*k}}
  // off the ground: first the push, then the legs come under for the landing
  air(p,dt){const P=this.M.pl,v=Math.hypot(P.vx,P.vz),up=clamp(P.vy/4.9,-1,1),k=(1-up)/2,r=clamp(v/5,0,1),L=this.lead,T=1-L,t=this.t+=dt,F=clamp((-P.vy-4.5)/3,0,1),w=sin(t*9)*.1*F;this.w=0;this.go=false;this.still=0;this.old=null;
    p[HIP]=0;p[HIP+1]=.9;p[HIP+2]=0;p[BODY]=mix(.1*r,.02+.1*r,k);p[BODY+1]=(L?-1:1)*-.12*r*(1-k);p[BODY+2]=0;p[SPINE]=mix(-.02,.14,k);p[SPINE+1]=-p[BODY+1]*1.6;p[SPINE+2]=0;
    const leg=(i,x,y,z,a)=>{const o=i*3,m=i?-1:1;p[FOOT+o]=m*x;p[FOOT+o+1]=y;p[FOOT+o+2]=z;p[FP+i]=a;p[FY+i]=m*.12;p[KNEE+o]=m*.2;p[KNEE+o+1]=.1;p[KNEE+o+2]=1;p[TOE+i]=0};
    leg(L,.1,mix(mix(.42,.6,r),.2,k),mix(.12+.22*r,.12+.14*r,k),mix(.25,-.12,k));leg(T,.11,mix(mix(.27,.42,r),.17,k),mix(-.06-.42*r,-.02-.1*r,k),mix(.95,.2,k));
    for(const i of[0,1]){const s=i===L?-1:1;arm(p,i,mix(1.25-.5*r+.75*r*s,.3+.12*s,k),mix(.75,.6,k),mix(.32,1.0+.3*F,k)+w*s,.1,.3);p[CLAV+i]=.12*k}this.look(p,dt,.8);p[HEAD]+=.18*k}
}
