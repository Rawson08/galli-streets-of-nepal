// Water, made of bubbles. A bubble that closes under the surface rings like a small bell: f = 3.26 / radius (Minnaert), dies away sooner the smaller it is, and climbs in pitch as it rises
// (after K. van den Doel, "Physically based models for liquid sounds", 2005). Everything here is a shower of such bubbles, each drawn anew; plain noise is only the thin spray on top.
const TAU=6.283185307,cl=(x,a,b)=>x<a?a:x>b?b:x;
const NB=72,NS=20;
// what sound.js sends as `water`: steady things, 0..1 unless noted. wade/slow = legs moving in water, bow = wheels ploughing, bowV m/s, rapL rapR = broken water left and right, near = how close that is, hum = deep pool, far = the river from afar, rain = drops on the surface
export const WATER=['wade','slow','bow','bowV','rapL','rapR','near','hum','far','rain'];
export class Water{
  constructor(sr,R){this.sr=sr;this.R=R;const f=()=>new Float32Array(NB);this.re=f();this.im=f();this.f=f();this.up=f();this.top_=f();this.d=f();this.l=f();this.r=f();this.wait=new Int32Array(NB);this.on=new Uint8Array(NB);this.top=0;
    this.S=Array.from({length:NS},()=>({t:0,at:0,len:0,rate:0,a:0,b:0,g:0,l:0,r:0,up:0,spray:0,shape:0,lo:0,hi:0,s1:0,s2:0,e:0}));this.v={};this.t={};for(const k of WATER)this.v[k]=this.t[k]=0;this.last=-1;this.w=[0,0,0,0,0,0];this.n=[0,0,0,0,0,0,0,0];this.active=0}
  // one bubble. mm = radius, g = loudness, up = how strongly it climbs, wait = samples until it sounds
  bubble(mm,g,l,r,up,wait){let k=-1,q=1e9;for(let i=0;i<NB;i++){if(!this.on[i]){k=i;break}const e=(this.re[i]*this.re[i]+this.im[i]*this.im[i])*(this.l[i]+this.r[i]);if(e<q&&!this.wait[i]){q=e;k=i}}if(k<0||this.on[k]&&q>1e-5)return;
    const m=mm*.001,d=.13/m+.0072*Math.pow(m,-1.5);this.f[k]=Math.min(3.26/m,this.sr*.4);this.d[k]=d*.8;this.top_[k]=this.f[k]*(1+Math.min(1.1,up*1.6));this.up[k]=this.f[k]*up*d*.8;this.re[k]=0;this.im[k]=g*.62*(mm<3?Math.pow(mm/3,.5):Math.pow(3/mm,.25));this.l[k]=l;this.r[k]=r;this.wait[k]=wait|0;this.on[k]=1}
  // a shower: from `at` seconds, for about `len`; rate a second at its height; radii a..b mm; spray = thin noise between lo and hi Hz; shape 0 = sudden, 1 = swells and sinks
  shower(at,len,rate,a,b,g,l,r,up,spray,lo,hi,shape=0){let s=this.S[0];for(const q of this.S){if(!q.g){s=q;break}if(q.t/q.len>s.t/s.len)s=q}s.t=-at;s.len=len;s.rate=rate;s.a=a;s.b=b;s.g=g;s.l=l;s.r=r;s.up=up;s.spray=spray;s.lo=1-Math.exp(-TAU*lo/this.sr);s.hi=1-Math.exp(-TAU*hi/this.sr);s.shape=shape;s.s1=s.s2=0;s.e=0}
  // foot, wheel or body goes in. depth in metres, k = force (.1 step, 1 a wheel at speed, 3 a fall from the sky), pan -1..1, g loudness
  splash(k,depth,pan,g){const R=this.R,u=()=>R.u(),o=(a,b)=>a+(b-a)*R.u();let way;do way=u()*4|0;while(way===this.last);this.last=way;
    const p=cl(pan+R.n()*.16,-1,1),L=Math.cos((p+1)*.7854)*g,Q=Math.sin((p+1)*.7854)*g,big=cl((k-.35)/1.6,0,1),deep=cl(depth/.7,0,1),F=Math.sqrt(cl(k,.05,3))*(1.5+1.3*(1-cl(depth/.4,0,1))*(1-big)),soft=1-.45*deep*(1-big);
    // the slap of the surface: only a few thousandths of a second
    this.shower(0,o(.012,.03)*(1+big*2),260,.5,2.5,F*.55*soft*o(.6,1.15),L,Q,.1,1.1*(1-.35*deep)*1.5+big*.8,500+500*u(),2600+3600*u()*(1-.5*deep));
    // the hole behind it closes: one to three large bubbles, soon after
    const n=1+(way&1)+(big>.3?2:0);for(let i=0;i<n;i++)this.bubble(o(5,9)+deep*o(2,9)+big*o(4,22),F*o(.28,.62)*(.4+.6*deep+big*.5),L,Q,o(.12,.5),this.sr*(o(.015,.06)+.07*deep+.05*i*u()+big*.05));
    // torn water: many small ones, thinning out
    this.shower(o(.01,.035),(way===2?.7:1)*(o(.07,.14)+.17*deep+.4*big),(180+380*big)*(way===1?1.5:1),.55+.9*deep,3.2+4.5*deep+4*big,F*.6*o(.7,1.2),L,Q,o(.08,.3),.30+.12*big,600,6000-2600*deep);
    // the leg pulls out again, water runs together
    if(!big&&depth>.16)this.shower(o(.16,.3),o(.2,.36)+.22*deep,70+110*deep,1.3+deep,5.5+6*deep,F*.5*o(.6,1.1),L,Q,o(.15,.45),.24,250,2600,1);
    // drips fall back, one by one
    const m=(way===3?4:2)+(u()*3|0)+big*14|0;let t=o(.1,.2)+big*.22;for(let i=0;i<m;i++){t+=o(.02,.13)*(1+.4*i/m);const z=cl(p+R.n()*(.35+.3*big),-1,1);this.bubble(o(.55,1.5)+u()*u()*1.6,F*o(.14,.42)*(1-.5*i/m)*(1-.3*deep),Math.cos((z+1)*.7854)*g,Math.sin((z+1)*.7854)*g,o(.3,1.3),this.sr*t)}
    if(big>.2)this.shower(.18+.2*big,.35+.75*big,150+260*big,.5,2.6,F*.42,L,Q,.3,.16*big,1500,7000,1)}
  // a hand draws through the water; one swimmer's stroke
  stroke(pan,g){const R=this.R,o=(a,b)=>a+(b-a)*R.u(),L=Math.cos((pan+1)*.7854)*g,Q=Math.sin((pan+1)*.7854)*g;this.shower(0,o(.03,.05),200,.8,3.5,.6,L,Q,.15,.45,500,3000);this.shower(o(.05,.12),o(.45,.7),o(90,170),1.6,9,o(.5,.8),L,Q,o(.15,.4),.3,220,2200,1);for(let i=0;i<4;i++)this.bubble(o(.6,1.9),o(.15,.4),L,Q,o(.4,1.2),this.sr*(o(.5,.95)))}
  // breath going up past the ears
  breath(g){const R=this.R;let t=0;for(let i=0;i<9+R.u()*8;i++){t+=.03+.09*R.u();const p=R.n()*.5;this.bubble(3+R.u()*11,g*(.35+.5*R.u()),1-p,1+p,.3+.9*R.u(),this.sr*t)}}
  render(L,Rr,n){const V=this.v,T=this.t,sr=this.sr,R=this.R,t=n/sr,a=1-Math.exp(-t/.09);for(const k of WATER)V[k]+=(T[k]-V[k])*a;const w=this.w,z=this.n;
    // steady water never is: each stream swells and sinks on its own
    for(let i=0;i<6;i++)w[i]+=(R.n()*2.4-w[i])*Math.min(1,t*[1.3,2.1,3.4,.8,7,.35][i]);const m=(i,d)=>Math.max(.12,1+d*w[i]);
    const go=(rate,lo,hi,g,pan,wide,up)=>{let x=rate*t;while(x>0){if(R.u()<x){const p=cl(pan+wide*R.n(),-1,1),q=R.u(),b=R.u();this.bubble(lo*Math.pow(hi/lo,q),g*(.25+b*b*1.6),Math.cos((p+1)*.7854),Math.sin((p+1)*.7854),up*(.1+R.u()*R.u()),R.u()*n)}x--}};
    if(V.bow>.01){const s=cl(V.bowV/9,0,1);go(160+620*V.bow,.5,6.5-2.5*s,V.bow*.3*m(2,.45),0,.85,.35);go(26,5,15,V.bow*.42*m(1,.6),0,.4,.4)}
    if(V.wade>.01)go((60+70*V.wade)*m(1,.9),1.2+1.6*V.slow,5+9*V.slow,V.wade*.24,0,.7,.45);
    const rp=V.rapL+V.rapR;if(rp>.01){const p=(V.rapR-V.rapL)/rp*.75,N=V.near;go((190+640*N)*cl(rp,0,1.4)*m(0,.35),.75+.6*(1-N),7.5,(.07+.115*N)*Math.min(1,rp)*m(4,.3),p,.55,.45);go(17*N*m(2,.8),6,14,.24*Math.min(1,rp),p,.5,.5)}
    if(V.far>.01)go(70*V.far*m(3,.5),2,9,.055*V.far,0,.9,.3);if(V.hum>.01)go(7*V.hum*m(3,.7),8,17,.12*V.hum,0,.6,.35);if(V.rain>.01)go(420*V.rain,.45,1.7,.1*(.4+V.rain),0,1,.8);
    // showers
    for(const s of this.S){if(!s.g)continue;const t0=s.t;s.t+=t;if(s.t<=0)continue;const x=s.t/s.len;if(x>4.5){s.g=0;continue}const e=s.shape?x<1?Math.sin(1.5708*x):Math.exp(-(x-1)*2.4):Math.exp(-x*1.6);let q=s.rate*e*t;while(q>0){if(R.u()<q){const b=R.u();this.bubble(s.a*Math.pow(s.b/s.a,R.u()),s.g*(.3+1.1*b*b)*(.35+.65*e),s.l*(1+.3*R.n()),s.r*(1+.3*R.n()),s.up*(.4+1.2*R.u()),R.u()*n)}q--}
      if(s.spray&&e>.004){const e1=s.g*s.spray*e*(.55+.45*Math.abs(R.n())),e0=s.e,de=(e1-e0)/n;s.e=e1;let g=e0,s1=s.s1,s2=s.s2;for(let i=0;i<n;i++){g+=de;const x=R.n();s1+=(x-s1)*s.hi;s2+=(s1-s2)*s.lo;const y=(s1-s2)*g;L[i]+=y*s.l;Rr[i]+=y*s.r}s.s1=s1;s.s2=s2}}
    // the bed under it: soft rushing that breathes, never flat
    const bow=V.bow*.2*m(4,.35)*m(2,.25),bed=rp*(.05+.13*V.near)*m(0,.3)+V.far*.03*m(3,.35),hum=V.hum*.10*m(5,.4)+rp*(.03+.07*V.near),wa=V.wade*.13*m(4,.6)*m(2,.5);
    if(bow+bed+hum+wa>2e-4){const c1=1-Math.exp(-TAU*(1100+3000*cl(V.bowV/10,0,1)*(V.bow>.02?1:0)+900*V.near)/sr),c2=1-Math.exp(-TAU*260/sr),c3=1-Math.exp(-TAU*120/sr),G=bow+bed+wa,pl=rp>.01?.5+.5*V.rapL/rp:.8,pr=rp>.01?.5+.5*V.rapR/rp:.8;const g0=this.g0||0,h0=this.h0||0;this.g0=G;this.h0=hum;for(let i=0;i<n;i++){const k=i/n,g=(g0+(G-g0)*k)*1.6,h=(h0+(hum-h0)*k)*5,x=R.n(),y=R.n();z[0]+=(x-z[0])*c1;z[1]+=(z[0]-z[1])*c2;z[2]+=(y-z[2])*c1;z[3]+=(z[2]-z[3])*c2;z[4]+=(x-z[4])*c3;z[5]+=(z[4]-z[5])*c3;const b=z[5]*h;L[i]+=(z[0]-z[1])*g*pl+b;Rr[i]+=(z[2]-z[3])*g*pr+b}}else this.g0=this.h0=0;
    // bubbles
    let cnt=0;for(let k=0;k<NB;k++){if(!this.on[k])continue;cnt++;let i0=this.wait[k];if(i0>=n){this.wait[k]=i0-n;continue}this.wait[k]=0;const f=this.f[k]=Math.min(this.f[k]+this.up[k]*(n-i0)/sr,this.top_[k],sr*.4),q=Math.exp(-this.d[k]/sr),W=TAU*f/sr,c=Math.cos(W)*q,s=Math.sin(W)*q,l=this.l[k],r=this.r[k];let x=this.re[k],y=this.im[k];for(let i=i0;i<n;i++){const X=x*c+y*s;y=y*c-x*s;x=X;L[i]+=x*l;Rr[i]+=x*r}this.re[k]=x;this.im[k]=y;if(x*x+y*y<1e-9)this.on[k]=0}this.active=cnt}
  // big falls press against a soft ceiling instead of clipping
  static soft(x){const a=Math.abs(x);return a<.5?x:Math.sign(x)*(.5+.45*(1-Math.exp(-(a-.5)/.45)))}
}
