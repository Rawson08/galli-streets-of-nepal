// Every running sound of a vehicle and of the air around it, made sample by sample. No recordings are played here, so nothing ever repeats.
// Pure arithmetic: runs in an AudioWorklet, in a plain worker (src/engine_audio.js) and in node (tools/engine_test.mjs).
//
// An engine is a crank that turns. Each time a cylinder fires, a puff of pressure goes into the exhaust pipe, is thrown back from its open end, and leaves through the
// silencer; every puff has its own strength and moment. The intake gulps, valves tick, diesels knock, turbos whistle. TONE holds the colour of real engines.
import {TONE,TRIM} from './engine_tone.js';
import {Water,WATER} from './water_core.js';
import {Crash} from './crash_core.js';
const TAU=6.283185307,cl=(x,a,b)=>x<a?a:x>b?b:x;
// rev = turns of the crank for one full cycle (4-stroke 2, 2-stroke 1). fire = when each cylinder fires (0..1 of a cycle). idle, red in turns a minute.
// len = length of a puff (ms), hiss = rushing gas in it, pipe = [way there and back in ms, how much returns, how dull], sat = how hard loud puffs flatten
// box = resonances of silencer and body [Hz, sharpness, strength]; suck = intake [Hz, sharpness, strength]; tick = valves [Hz, strength]; knock = diesel hammering
// wild = how uneven the puffs are when idling, lope = how much the crank slows between puffs, pop = crackle when letting go, whine = [teeth a turn of the wheels side, strength], turbo = strength
export const ENGINES={
  // a small tractor of the kind that has one big cylinder: tuk ... tuk ... tuk, each stroke to be heard by itself, a heavy flywheel and an upright pipe
  thump:{tone:'diesel',rev:2,fire:[0],idle:560,red:1750,len:9,hiss:.38,pipe:[8.4,.34,.55],sat:3.6,box:[[64,2.6,1.7],[118,2.6,1],[290,2.8,.45]],suck:[140,1.7,.7],tick:[1500,.1],knock:1.7,wild:.13,lope:.24,whine:[9.2,.08],vol:1,rattle:.45,trim:2.6},
  // motors. lines = [times the speed of the shaft, strength with no load, more with load]; the pattern (2 5 10 15 30 36 40) was measured on a real electric scooter (697379)
  // hum = the 100 Hz growl of the controller, sing = its whistle when it pulls from a standstill, chain = slack in the drive
  erick:{elec:true,idle:0,red:2700,vol:1,trim:.32,hum:.05,sing:.03,chain:1,lines:[[2,.05,.03],[5,.03,.05],[10,.03,.09],[15,.02,.06],[30,.03,.1],[36,.008,.035],[40,.006,.03]]},
  ecar:{elec:true,idle:0,red:9400,vol:1,trim:.42,hum:0,sing:.012,chain:.1,lines:[[2,.03,.02],[6,.022,.03],[8,.02,.05],[16,.008,.03],[24,.004,.022]]},
  evan:{elec:true,idle:0,red:8200,vol:1,trim:.5,hum:.015,sing:.018,chain:.35,lines:[[2,.05,.03],[4,.035,.04],[9,.03,.06],[12,.015,.05],[18,.008,.035],[27,.004,.02]]},
  pulsar:{tone:'single',rev:2,fire:[0],idle:1400,red:9200,len:2.1,hiss:.5,pipe:[4.6,.55,.42],sat:1.5,box:[[128,2.2,.7],[410,2.5,.4]],suck:[330,1.6,.5],tick:[4300,.1],wild:.16,lope:.13,pop:.35,vol:1},
  fz:{tone:'single',rev:2,fire:[0],idle:1300,red:8600,len:2.9,hiss:.32,pipe:[6.1,.6,.55],sat:1.2,box:[[92,2.6,1.2],[285,2,1.1],[560,2.5,.35]],suck:[300,1.6,.9],tick:[3600,.12],wild:.12,lope:.11,pop:.16,vol:1},
  apache:{tone:'single',rev:2,fire:[0],idle:1500,red:10200,len:1.6,hiss:.85,pipe:[3.9,.66,.24],sat:2.6,box:[[158,2,.6],[640,3,.55],[1250,3,.25]],suck:[420,2,.6],tick:[5200,.12],wild:.2,lope:.12,pop:.8,vol:.95},
  rx100:{tone:'two',rev:1,fire:[0],idle:1350,red:8600,len:1.25,hiss:.6,pipe:[2.5,.78,.2],sat:2.2,box:[[205,4,.9],[620,5,.9],[1380,5,.4]],suck:[520,2.5,.7],tick:[3900,.05],wild:.34,lope:.1,pop:.12,four:true,vol:.95},
  scooter:{tone:'scooter',rev:2,fire:[0],idle:1700,red:7600,len:2.4,hiss:.3,pipe:[3.3,.42,.6],sat:1,box:[[185,2.4,.7],[520,2,.8]],suck:[430,2,.8],tick:[4800,.17],belt:.3,wild:.12,lope:.09,pop:.03,vol:.9},
  auto:{tone:'auto',rev:2,fire:[0],idle:1250,red:6200,len:2.6,hiss:.65,pipe:[3.6,.6,.3],sat:2.2,box:[[118,3,.9],[330,3.5,.8],[880,4,.35]],suck:[290,2,.5],tick:[2600,.22],wild:.27,lope:.2,pop:.3,rattle:.35,vol:1},
  cng:{tone:'auto',rev:2,fire:[0],idle:1350,red:5900,len:3.4,hiss:.28,pipe:[4.2,.5,.5],sat:1.3,box:[[104,3,1.1],[245,3,.55],[1700,5,.2]],suck:[210,2,.6],tick:[3100,.3],wild:.12,lope:.16,pop:.05,rattle:.3,vol:1},
  // an old carburettor three against a newer quiet one
  maruti:{tone:'car',rev:2,fire:[0,.345,.66],idle:950,red:5900,len:2.1,hiss:.55,pipe:[6.1,.56,.35],sat:2,box:[[128,2.6,1],[390,3,.9],[960,4,.4]],suck:[360,2.2,.9],tick:[3300,.17],wild:.2,lope:.09,pop:.12,whine:[9.4,.12],vol:.85,uneven:.36,rattle:.1},
  wagonr:{tone:'car',rev:2,fire:[0,.334,.667],idle:820,red:6200,len:3,hiss:.24,pipe:[9.6,.38,.65],sat:1,box:[[82,2,1],[215,2,.6]],suck:[260,1.6,.55],tick:[4100,.05],wild:.09,lope:.05,pop:.02,whine:[7.1,.035],vol:.85,uneven:.16},
  four:{tone:'car',rev:2,fire:[0,.249,.502,.75],idle:780,red:6400,len:2,hiss:.36,pipe:[9.2,.4,.55],sat:1.2,box:[[118,1.6,.5],[340,2.2,.5]],suck:[440,1.8,.7],tick:[4400,.05],wild:.06,lope:.02,pop:.07,whine:[8.1,.035],vol:.85,uneven:.09},
  jeep:{tone:'diesel',rev:2,fire:[0,.252,.497,.753],idle:800,red:4400,len:3.2,hiss:.45,pipe:[8.6,.52,.55],sat:2,box:[[84,2.2,1.2],[225,2.6,.8],[540,3,.3]],suck:[280,1.5,.4],tick:[2900,.05],knock:1,wild:.12,lope:.06,whine:[6.2,.05],turbo:1,vol:.95,uneven:.28},
  innova:{tone:'diesel',rev:2,fire:[0,.25,.5,.75],idle:760,red:4100,len:3.9,hiss:.2,pipe:[11.2,.36,.75],sat:1.1,box:[[66,1.8,1],[160,2,.5]],suck:[230,1.5,.3],tick:[2500,.04],knock:.5,wild:.08,lope:.04,whine:[7.6,.06],turbo:.4,vol:.9,uneven:.1},
  van:{tone:'diesel',rev:2,fire:[0,.247,.5,.754],idle:740,red:4000,len:3.9,hiss:.22,pipe:[11.4,.45,.75],sat:1.2,box:[[62,1.8,1.1],[150,2.2,.5]],suck:[210,1.5,.3],tick:[2500,.07],knock:1,wild:.13,lope:.06,whine:[5.1,.08],turbo:.2,vol:.95,uneven:.2,rattle:.12},
  bus:{tone:'bus',rev:2,fire:[0,.166,.334,.5,.667,.833],idle:560,red:2700,len:4.6,hiss:.3,pipe:[14,.5,.72],sat:1.6,box:[[52,1.8,1.2],[132,2.4,.7],[310,2.5,.3]],suck:[180,1.6,.4],tick:[2100,.05],knock:.9,wild:.1,lope:.05,whine:[11.4,.2],turbo:1,air:1,vol:1,uneven:.22,rattle:.2},
  truck:{tone:'truck',rev:2,fire:[0,.17,.33,.503,.664,.836],idle:600,red:2500,len:4.2,hiss:.5,pipe:[11.5,.62,.45],sat:2.6,box:[[64,2.2,1.4],[96,2.5,.8],[215,3,.6],[540,3,.25]],suck:[160,1.6,.35],tick:[1800,.06],knock:1.35,wild:.17,lope:.07,whine:[8.7,.12],turbo:.7,air:1,vol:1,uneven:.42,rattle:.32},
  // three big cylinders under a thin bonnet, the pipe upright beside it
  tractor:{tone:'diesel',rev:2,fire:[0,.338,.662],idle:680,red:2300,len:2.6,hiss:.4,pipe:[7.6,.3,.6],sat:2.4,box:[[72,2.4,1.5],[128,2.6,.9],[330,2.6,.4]],suck:[150,1.6,.4],tick:[1700,.08],knock:1.5,wild:.16,lope:.09,whine:[9.2,.1],vol:1,uneven:.4,rattle:.4},
  elec:{elec:true,idle:0,red:3200,vol:1,rattle:.3},
  // three blades, a tail rotor and a small turbine (chopper below); red = the rotor's own speed
  heli:{elec:true,heli:true,idle:0,red:395,vol:1}
};
// a small ringing thing
class Ring{constructor(sr){this.sr=sr;this.a=this.b=this.y=this.z=0;this.g=1}
  set(f,q,g=1){const w=TAU*Math.min(f,this.sr*.45)/this.sr,r=Math.exp(-w/(2*q));this.a=2*r*Math.cos(w);this.b=-r*r;this.g=g*(1-r)*2*Math.sin(w);return this}
  go(x){const v=this.g*x+this.a*this.y+this.b*this.z+1e-20;this.z=this.y;this.y=v;return v}}
export class Rand{constructor(s=1){this.s=s|0||7;for(let i=0;i<5;i++)this.n()}n(){this.s=Math.imul(this.s,1664525)+1013904223|0;return this.s*4.656612875e-10}u(){return this.n()*.5+.5}}
const decay=(ms,sr)=>Math.exp(-1000/(ms*sr));
export class Engine{
  // lite = the cheap version for other people's vehicles: half the samples, short colour filter, fewer layers
  constructor(sr,key,seed=1,lite=false){this.full=sr;this.lite=lite;this.tr=1;this.sr=lite?sr/2:sr;this.R=new Rand(seed*7919+13);this.set(key);this.rpm=this.to=this.E.idle||0;this.load=this.toLoad=0;this.gain=this.toGain=0;this.heat=1;this.cut=false;this.lug=0;this.jake=0;this.wheel=0;this.th=0;this.i=0;this.last=0}
  set(key){const E=this.E=ENGINES[key],sr=this.sr,R=this.R;this.key=key;this.tr=TRIM[key]||E.trim||1;if(E.heli){this.p=[0,0,0,0,0];this.hr=[new Ring(sr).set(74,1.6,1),new Ring(sr).set(168,2.2,1),new Ring(sr).set(430,1.6,1),new Ring(sr).set(1250,1.2,1)];this.b1=this.b2=this.b3=0;this.ph=this.air=this.slow=0;return}if(E.elec){this.p=[0,0,0,0,0];this.chain=new Ring(sr).set(2700,3,1);this.chain2=new Ring(sr).set(980,2.5,1);this.k=0;this.kn=0;this.lk=0;this.el=0;return}
    // no two engines of one make are alike
    const o=(a)=>1+a*R.n();this.cyl=E.fire.map((f,i)=>({t:i?f+.004*R.n():0,g:o((E.uneven||0)*.8)}));this.n=0;this.tune=o(.03);
    this.d=new Float32Array(Math.ceil(sr*.02)+4);this.dl=this.d.length;this.di=0;this.D=E.pipe[0]*o(.03)*sr/1000;this.pf=0;this.e1=this.e2=0;this.nz=0;this.dc=this.dcx=0;this.pp=0;
    this.box=E.box.slice(0,this.lite?2:4).map(([f,q,g])=>new Ring(sr).set(f*o(.04),q,g));this.in=new Ring(sr).set(E.suck[0],E.suck[1],E.suck[2]);this.i1=this.i2=0;this.tk=new Ring(sr).set(E.tick[0]*o(.05),4);this.te=0;this.ti=0;
    this.kr=E.knock?[1150,1900,3100].map((f,i)=>new Ring(sr).set(f*o(.05)*(E.red<3000?.72:1),5-i,[.9,1,.7][i])):null;this.ke=0;this.spool=0;this.tp=0;this.gp=0;this.bp=0;this.sig=0;this.rt=E.rattle?new Ring(sr).set(E.red<3000?620:1450,3.5,1):null;this.re=0;this.ov=0;this.skip=0;this.slow=0;this.sl2=0;this.str=0;this.lj=this.tj=this.fj=1;this.hash=0;
    const t=TONE[E.tone],h=this.lite?t.lite:t.full;this.h=Float32Array.from(h);this.hn=this.h.length;this.x=new Float32Array(this.hn*2);this.xi=0;this.psh=0;this.shp=0;this.l1=0;this.dt1=0}
  // one cylinder fires; late = part of a sample since it should have
  fire(c,late,r){const E=this.E,R=this.R,L=this.load,rp=(this.rpm-E.idle)/(E.red-E.idle),cold=1-this.heat;let a=.2+.8*L;const over=L<.06&&rp>.12;
    // a lazy or cold engine burns every charge differently; a pulling one is nearly regular
    const w=E.wild*(1+1.6*cold)*(1-.58*L)*(1-.4*cl(rp,0,1))+this.lug*.3;let g=c.g*(1+w*(R.n()+R.n())*.9);
    if(E.four&&L<.35){this.skip^=1;if(this.skip&&R.u()<.75-L)g*=.22}          // a two-stroke with the throttle closed misses every other beat: ring-ding-ding
    if(R.u()<(E.wild-.08)*.25*(1-L)*(1-rp)+cold*.05){g*=.12;this.un=1}else if(this.un){g*=1.45;this.un=0}
    if(this.cut&&R.u()<.8){g=0;this.un=1}
    if(over){a=.13+.1*rp;if(R.u()<E.pop*rp*.4){const k=.6+1.6*R.u();g+=k/a*.42;this.nz+=k*.5}}
    if(this.jake){a=Math.max(a,.62*this.jake*(.4+rp));g=.75+.25*c.g+.1*R.n();this.nz+=.5*this.jake}   /* exhaust brake: the engine works as a pump */
    const z=(1-.8*L)*(1-.75*cl(rp,0,1));this.lj=1+(.1+.9*E.wild*1.6)*z*R.n();this.tj=1+(.012+.16*E.wild)*z*(R.n()+R.n())*.5;this.fj=1+.5*z*R.n();
    this.str=.5+.5*g;g*=a*(E.knock?.75+.25*L:1)*(1+this.lug*.4);const f=Math.pow(this.k1,late),q=Math.pow(this.k2,late);this.e1+=g*f;this.e2+=g*q;this.nz+=g*E.hiss*1.6*(.6+.4*L)*this.fj;
    if(this.kr)this.ke+=E.knock*(.45+.55*R.u())*(.75+.75*cold+.25*L-.25*rp)*(.7+.3*c.g);if(E.tick&&!this.lite)this.te+=.5*E.tick[1]*(.6+.8*R.u())*(.7+.5*rp);
    if(this.rt)this.re+=E.rattle*R.u()*R.u()*(1.1-.7*rp)*(.6+this.lug)}
  // adds n samples to out
  render(out,n){if(this.E.heli)return this.chopper(out,n);if(this.E.lines)return this.motor(out,n);if(this.E.elec)return this.electric(out,n);if(!this.lite)return this.run(out,0,n,1);this.run(out,0,n>>1,2)}
  run(out,at,n,step){const E=this.E,R=this.R,sr=this.sr,T=n/sr,cyl=this.cyl,nc=cyl.length;const k=1-Math.exp(-T/.022);this.rpm+=(this.to-this.rpm)*k;this.load+=(this.toLoad-this.load)*(1-Math.exp(-T/.03));const g0=this.gain;this.gain+=(this.toGain-this.gain)*(1-Math.exp(-T/.05));if(this.gain<1e-4&&this.toGain===0)return;const dg=(this.gain-g0)/n;
    const L=this.load,rp=cl((this.rpm-E.idle)/(E.red-E.idle),0,1.1);
    // slow wandering: no two seconds at the same speed
    this.slow+=(R.n()*1.6-this.slow)*Math.min(1,T*2.2);this.sl2+=(R.n()*2-this.sl2)*Math.min(1,T*.35);const wander=1+(.03*this.slow+.022*this.sl2)*(1-.75*cl(rp*3,0,1))+.006*this.sl2;
    const rps=Math.max(3,this.rpm*wander*this.tj/60),inc=rps/E.rev/sr,lope=E.lope*(1-.8*cl(rp*2.5,0,1))+this.lug*.16;
    const len=E.len*this.lj*(1-.45*rp)*(.72+.42*L);this.k1=decay(len,sr);this.k2=decay(len*(.2-.07*L),sr);const nk=decay(len*1.6,sr),ik=decay(3.4-1.6*rp,sr),ik2=decay(.9,sr),tk=decay(.9,sr),kk=decay(.55,sr),rk=decay(9,sr);
    const d=this.d,dl=this.dl,ref=-E.pipe[1]*(.86+.14*L),dull=E.pipe[2]*(1.12-.3*L),sat=E.sat*(.45+.85*L),hot=this.D*(1.04-.09*rp-.04*L*this.heat),box=this.box,open=.3+.7*L,lp=cl(.12+.5*L+.25*rp,.1,.88);
    let lv=1/Math.max(.5,Math.sqrt(rps*nc/E.rev/24)),turbo=0,ti=0;if(E.turbo&&!this.lite){const w=cl(L*(.35+.75*rp),0,1);const was=this.spool;this.spool+=(w-was)*(1-Math.exp(-T/(w>was?.75:.4)));if(L<.1&&was>.42&&!this.sig){this.shp=was;this.sig=1}if(L>.4)this.sig=0;ti=TAU*(2300+(E.red<3000?4300:5600)*this.spool)*(1+.004*this.slow)/sr;turbo=E.turbo*.05*this.spool*this.spool*(.5+L)}
    const wh=E.whine&&!this.lite?E.whine[1]*cl(this.wheel/4,0,1)*(.25+.75*Math.abs(L-.15)):0,wi=E.whine?TAU*this.wheel*E.whine[0]*1.9/sr:0,belt=E.belt&&!this.lite?E.belt*cl(this.wheel/6,0,1)*.12:0,bi=TAU*(this.rpm/60*11.3)/sr,shk=decay(140,sr);
    this.hash+=((.35+.65*R.u())*(E.tick[1]*.5+.035)*(.55+.6*rp)-this.hash)*.05;const rust=this.hash;const h=this.h,hn=this.hn,x=this.x,vol=E.vol*this.tr;let th=this.th,G=g0;
    for(let i=0;i<n;i++){G+=dg;const c0=cyl[this.n];th+=inc*(1+lope*Math.cos(TAU*(th-c0.t)*nc));
      // who fires next?
      const nx=this.n+1<nc?cyl[this.n+1].t:1;if(th>=nx){let late=(th-nx)/inc;if(late>1)late=1;if(this.n+1>=nc){th-=1;this.n=0}else this.n++;const j=cyl[this.n];this.fire(j,late,rp);this.i1+=.8+.3*R.n();this.i2=this.i1}
      this.e1=this.e1*this.k1+1e-18;this.e2=this.e2*this.k2+1e-18;const ns=R.n();this.nz*=nk;let p=(this.e1-this.e2)*1.35+this.nz*ns*.9;
      // the pipe: the puff comes back upside down from the open end, duller each time
      let r=this.di-hot;if(r<0)r+=dl;const ri=r|0,rf=r-ri,b=d[ri]+(d[ri+1>=dl?0:ri+1]-d[ri])*rf;this.pf+=(b-this.pf)*(1-dull);let q=p+ref*this.pf;q=q*(1+.0)*1;const s=q*sat;q=(s>3?1:s<-3?-1:s*(27+s*s)/(27+9*s*s))/sat;d[this.di]=q;if(++this.di>=dl)this.di=0;
      // out of the silencer: mostly the change of pressure is heard
      this.l1+=(q-this.l1)*lp;const y0=this.l1;let y=(y0-this.pp)*5+y0*.3;this.pp=y0;for(let m=0;m<box.length;m++)y+=box[m].go(q)*.9;
      // the gulp of the intake, louder with an open throttle
      this.i1*=ik;this.i2*=ik2;y+=this.in.go((this.i1-this.i2)*(.8+ns*.9)*this.fj+rust*ns*.8)*open*.9;
      y-=(this.dc+=(y-this.dc)*.004);
      let m=0;this.te*=tk;m+=this.tk.go((this.te+rust)*ns)*2.4;
      if(this.kr){this.ke*=kk;const e=this.ke*ns;m+=(this.kr[0].go(e)+this.kr[1].go(e)+(this.lite?0:this.kr[2].go(e)))*.75}
      if(this.rt){this.re*=rk;m+=this.rt.go(this.re*ns)*.55}
      let z=y*lv+m*(.4+.35*lv);
      if(turbo>0){this.tp+=ti;if(this.tp>TAU)this.tp-=TAU;z+=turbo*(Math.sin(this.tp)+.35*ns)}if(this.shp>.001){this.shp*=shk;this.psh+=(ns-this.psh)*.5;z+=(ns-this.psh)*this.shp*E.turbo*.3*(.7+.3*Math.sin(this.tp*.0+i*.02))}
      // the colour of the real thing
      const w=this.xi;x[w]=x[w+hn]=z;let v=0;for(let a=0,b2=w+hn;a<hn;a++,b2--)v+=h[a]*x[b2];this.xi=w+1>=hn?0:w+1;
      if(wh){this.gp+=wi;if(this.gp>TAU)this.gp-=TAU;v+=wh*(Math.sin(this.gp)+.3*Math.sin(2*this.gp+.7))*(.8+.2*ns)*.5}
      if(belt){this.bp+=bi;if(this.bp>TAU)this.bp-=TAU;v+=belt*(Math.sin(this.bp)*(.5+.5*ns)+.5*ns*Math.max(0,Math.sin(this.bp*.09)))}
      v*=vol*G;if(step===1)out[at+i]+=v;else{const o=at+2*i;out[o]+=.5*(this.last+v);out[o+1]+=v;this.last=v}}
    this.th=th}
  // City Safari: coils singing in steps of the turning field, the chopper's faint whistle, a chain. Silent when it stands.
  // every blade that comes round slaps the air: a deep push, a crack of noise on top of it, louder when it leans or climbs. Behind it the tail rotor hums and the turbine sings
  chopper(out,n){const sr=this.full,T=n/sr,R=this.R,P=this.p,H=this.hr;this.rpm+=(this.to-this.rpm)*(1-Math.exp(-T/.08));this.load+=(this.toLoad-this.load)*(1-Math.exp(-T/.12));const g0=this.gain;this.gain+=(this.toGain-this.gain)*(1-Math.exp(-T/.06));if(this.gain<1e-4&&!this.toGain)return;const L=this.load,x=cl(this.rpm/395,0,1.1),f=this.rpm/60;this.slow+=(R.n()-this.slow)*Math.min(1,T*2.5);
    const w=1+.004*this.slow,inc=f*3*w/sr,tr=TAU*f*5.6*2*w/sr,t1=TAU*(900+3300*Math.sqrt(x))*w/sr,t2=TAU*(620+5700*Math.sqrt(x))*w/sr,gr=TAU*f*61*w/sr,k1=decay(26,sr),k2=decay(7+5*(1-x),sr),k3=decay(2.2,sr),hush=cl(x*1.6,0,1),a=.35+.65*x,tone=hush*hush,dg=(this.gain-g0)/n;let G=g0;
    for(let i=0;i<n;i++){G+=dg;this.ph+=inc;if(this.ph>=1){this.ph-=1;const s=(.8+.2*R.u())*a;this.b1=s*(.7+.5*L);this.b2+=s*(.35+1.25*L);this.b3+=s*(.12+.9*L*L)}
      this.b1*=k1;this.b2*=k2;this.b3*=k3;const ns=R.n();this.air+=(ns-this.air)*.16;P[0]+=tr;P[1]+=t1;P[2]+=t2;P[3]+=gr;const s0=Math.sin(P[0]);
      let y=H[0].go(this.b1)*3.4+H[1].go(this.b1*.5+this.b2*(.55+.45*ns))*2.1+H[2].go(this.b2*ns)*2.4+H[3].go(this.b3*ns)*1.5+this.air*(.10+.55*this.b2)*hush;
      y+=tone*(.075*(s0+.6*Math.sin(2*P[0])+.4*Math.sin(3*P[0]+.5))+.028*Math.sin(P[1]+.3*s0)+.016*Math.sin(P[2])+.022*Math.sin(P[3])*(.6+.6*L));out[i]+=y*.16*G}
    for(let q=0;q<5;q++)P[q]%=TAU*1000}
  // any electric motor: whole multiples of one turning shaft, so they stay locked together as it speeds up
  motor(out,n){const E=this.E,sr=this.full,T=n/sr,R=this.R,P=this.p;this.rpm+=(this.to-this.rpm)*(1-Math.exp(-T/.05));const was=this.load;this.load+=(this.toLoad-this.load)*(1-Math.exp(-T/.05));const g0=this.gain;this.gain+=(this.toGain-this.gain)*(1-Math.exp(-T/.05));if(this.gain<1e-4&&!this.toGain)return;const L=this.load,f=this.rpm/60,x=cl(this.rpm/E.red,0,1.2);this.slow=(this.slow||0)+(R.n()-(this.slow||0))*Math.min(1,T*3);
    if(L>.1&&was<=.1&&x<.05)this.lk=E.chain;const on=cl(x*16,0,1),inc=TAU*f*(1+.005*this.slow)/sr,W=E.lines,N=this.lite?Math.min(5,W.length):W.length,hi=TAU*100/sr,si=TAU*(3150+40*this.slow)/sr,hum=E.hum*(on*.35+L*(1.2-.7*x)),sing=E.sing*L*(1.1-x),lr=f*2.6/sr,ld=decay(2.2,sr),kd=decay(5,sr),v0=E.vol*this.tr*1.7,ch=E.chain*on*(.5+.7*x),A=this.am||=new Float32Array(8);for(let q=0;q<N;q++)A[q]=on*(W[q][1]+W[q][2]*L)*(f*W[q][0]>sr*.4?0:1);let G=g0;const dg=(this.gain-g0)/n;
    for(let i=0;i<n;i++){G+=dg;const a=P[0]+=inc,ns=R.n();P[1]+=hi;P[2]+=si;let y=0;for(let q=0;q<N;q++)y+=A[q]*Math.sin(a*W[q][0]);y*=1+.12*ns;if(hum>.001){const h=Math.sin(P[1]);y+=hum*(h+.6*h*h*h+.25*ns)}if(sing>.001)y+=sing*Math.sin(P[2]+.8*Math.sin(P[1]));
      if(E.chain){this.k+=lr;if(this.k>=1){this.k-=1;this.kn+=.18+.5*R.u()*R.u()+(R.u()<.06?.6:0)}this.kn*=ld;this.lk*=kd;y+=(this.chain.go(this.kn*ns)*.6+this.chain2.go(this.kn*ns)*.5)*ch+(this.lk>.002?this.chain2.go(this.lk*ns)*2:0)}out[i]+=y*v0*G}
    P[0]%=TAU;P[1]%=TAU;P[2]%=TAU*1000}
  electric(out,n){const sr=this.full,T=n/sr,R=this.R,P=this.p;this.rpm+=(this.to-this.rpm)*(1-Math.exp(-T/.05));const was=this.load;this.load+=(this.toLoad-this.load)*(1-Math.exp(-T/.04));const g0=this.gain;this.gain+=(this.toGain-this.gain)*(1-Math.exp(-T/.05));if(this.gain<1e-4&&!this.toGain)return;const L=this.load,x=cl(this.rpm/this.E.red,0,1.2),f=this.rpm/60;this.slow=(this.slow||0)+(R.n()-(this.slow||0))*Math.min(1,T*3);
    if(L>.1&&was<=.1&&x<.05)this.lk=1;                       // the contactor closes
    const on=cl(x*14,0,1),w=1+.006*this.slow,i0=TAU*f*4*w/sr,i1=TAU*f*24*w/sr,i2=TAU*f*48.2*w/sr,i3=TAU*(3150+40*this.slow)/sr,i4=TAU*f*17.3/sr,a0=.2*on*(.25+L),a1=.17*on*(.2+.8*L)*(1.15-.4*x),a2=.055*on*L,a3=.02*L*(1.1-x),a4=.13*on*(.35+.65*Math.abs(L-.3)),lr=f*2.6/sr,ld=decay(2.2,sr),kd=decay(5,sr),v0=this.E.vol*this.tr;let G=g0;const dg=(this.gain-g0)/n;
    for(let i=0;i<n;i++){G+=dg;P[0]+=i0;P[1]+=i1;P[2]+=i2;P[3]+=i3;P[4]+=i4;const ns=R.n();this.k+=lr;if(this.k>=1){this.k-=1;this.kn+=.18+.5*R.u()*R.u()+(R.u()<.06?.6:0)}this.kn*=ld;this.lk*=kd;
      const tri=Math.sin(P[1]);let y=a0*Math.sin(P[0])+a1*(tri+.35*tri*tri*tri)+a2*Math.sin(P[2])+a3*(Math.sin(P[3]+.8*Math.sin(P[0]))+Math.sin(P[3]*1.03))+a4*(Math.sin(P[4])*(.75+.25*ns));y+=(this.chain.go(this.kn*ns)*.6+this.chain2.go(this.kn*ns)*.5)*on*(.5+.7*x)+(this.lk>.002?this.chain2.go(this.lk*ns)*2:0);out[i]+=y*v0*G}
    for(let q=0;q<5;q++)P[q]%=TAU*1000}
}
// Tyres, wind, water, rain, brakes, cloth, bicycle, knocks: everything made of rushing or hitting. Values 0..1 come from sound.js
export const AIR=['wind','windF','buffet','roll','speed','rough','wet','skid','squeal','rain','roof','flap','flapF','wheel','chain','creak','cabin','leaves','pump','pumpF','oil'];
export class Air{
  constructor(sr,seed=5){this.sr=sr;this.R=new Rand(seed);this.v={};this.t={};for(const k of AIR)this.v[k]=this.t[k]=0;const r=(f,q,g)=>new Ring(sr).set(f,q,g);this.w1=r(400,.5,1);this.w2=r(520,.5,1);this.gs=[0,0,0,0];this.b1=this.b2=0;this.r1=r(210,.7,1);this.r2=r(900,.8,1);this.st=0;this.stone=[r(1700,3,1),r(3100,3,1),r(820,3,1)];this.hp=0;this.sq=[r(980,30,1),r(1540,34,1),r(2260,30,1)];this.sf=0;this.bq=[r(2100,60,1),r(3350,70,1)];this.dr=0;this.dp=[r(420,5,1),r(690,5,1),r(1150,4,1)];this.di=0;this.fe=0;this.fp=0;this.ft=1;this.cl=r(4300,4,1);this.cl2=r(2500,3,1);this.wp=0;this.we=0;this.cp=0;this.ce=0;this.ck=r(1900,2,1);this.hit=0;this.hr=[r(150,2,1),r(330,3,1),r(760,4,1)];this.ra=0;this.cr=r(620,14,1);this.cr2=r(1010,16,1);this.ct=0;this.cph=0;this.cf=0;this.lt=0;this.pf=0;this.ph=0;this.ph2=0;this.rs=[r(1350,5,1),r(2400,6,1)];this.fl=0;this.flt=0;this.k=0;this.spl=0;this.brk=0;this.bph=0}
  // knocks: a wheel in a hole, gears going in, a splash, pigeons
  bang(k,g){if(k==='hit'){this.hit+=g;this.ra+=g*.8;if(this.R.u()<.5)this.ct=Math.max(this.ct,g*.5)}else if(k==='clunk'){this.hit+=g*.5;this.ra+=g*.25}else if(k==='splash')this.spl+=g;else if(k==='wings'){this.fl=g;this.flt=0}}
  render(L,Rr,n){const V=this.v,T=this.t,sr=this.sr,R=this.R,t=n/sr,a=1-Math.exp(-t/.07);for(const k in V)V[k]+=(T[k]-V[k])*a;const gs=this.gs;gs[0]+=(R.n()*3-gs[0])*Math.min(1,t*2.2);gs[1]+=(R.n()*3-gs[1])*Math.min(1,t*1.7);gs[2]+=(R.n()*3-gs[2])*Math.min(1,t*5);gs[3]+=(R.n()*2.4-gs[3])*Math.min(1,t*.6);
    if((this.k+=n)>1500){this.k=0;this.w1.set(V.windF*(1+.22*gs[0])+60,.55,1);this.w2.set(V.windF*1.12*(1+.22*gs[1])+60,.55,1);const s=V.speed;this.r1.set((V.rough>.5?120:165)+s*7,.7,1);this.r2.set(650+s*32-V.rough*250,.7,1);this.sq[0].set(930+90*gs[0]+s*7,26,1);this.sq[1].set(1490+130*gs[1]+s*9,30,1);this.sq[2].set(2300+170*gs[0],24,1);this.bq[0].set(2050+40*gs[2],70,1);this.bq[1].set(3380+60*gs[1],80,1)}
    const w=V.wind,wl=w*(1+.45*gs[0]),wr=w*(1+.45*gs[1]),bf=V.buffet,s=V.speed,rl=V.roll,rg=V.rough,wet=V.wet,sk=V.skid,sq=V.squeal,rain=V.rain,roof=V.roof,fp=V.flap,wh=V.wheel,ch=V.chain,cab=V.cabin,lf=V.leaves*(1+.6*gs[3]);
    const pS=rl*(rg*s*22+1.5*s*.12)/sr,dS=rain*(3500)/sr*.12+roof*260/sr,sd=decay(1.1,sr),dd=decay(3.5,sr),hd=decay(16,sr),rd=decay(70,sr),fd=decay(26,sr),wd=decay(.8,sr),cd=decay(3,sr),spd=decay(130,sr),pawl=wh>.01?s/2.07*19/sr:0,link=ch>.01?(6+s*7)/sr:0,fr=V.flapF/sr,rat=(rl*rg*s*.7+.1*s*rl)*9/sr;
    if(this.gp>1e4*TAU)this.gp%=TAU*9;
    for(let i=0;i<n;i++){const x=R.n(),y=R.n();let l=0,r=0;
      this.b1+=(x-this.b1)*.012;this.b2+=(y-this.b2)*.011;if(w>.0005){l+=(this.w1.go(x)*1.1+this.b1*bf*7)*wl;r+=(this.w2.go(y)*1.1+this.b2*bf*7)*wr}
      let m=0;if(rl>.002){m+=rl*(this.r1.go(x)*.9+this.r2.go(y)*(.24+.3*rg)*(1+.3*gs[2]));if(R.u()<pS)this.st+=.25+R.u()*R.u()*1.7;this.st*=sd;const e=this.st*x;m+=(this.stone[0].go(e)+this.stone[1].go(e)*.8+this.stone[2].go(e)*.7)*(.06+.5*rg)*rl;if(wet>.01){this.hp+=(y-this.hp)*.35;m+=(y-this.hp)*wet*rl*.5*(1+.25*gs[0])}}
      if(this.spl>.002){this.spl*=spd;this.hp+=(y-this.hp)*.3;m+=(y-this.hp)*this.spl*.8}
      if(sk>.004){this.sf+=(x-this.sf)*.02;const e=x*(.5+Math.abs(this.sf)*9);m+=sk*((this.sq[0].go(e)*.9+this.sq[1].go(e)*.8+this.sq[2].go(e)*.4)*(1-.92*rg)*.9*(1-.65*wet)+this.r2.go(y)*(.25+.8*rg))}
      if(sq>.004){this.bph+=s/2/sr;const q=.55+.45*Math.sin(TAU*this.bph);m+=sq*q*(this.bq[0].go(x)*.8+this.bq[1].go(x)*.55)}
      if(rain>.004){this.lt+=(x-this.lt)*.3;l+=(x-this.lt)*rain*.32*(1+.12*gs[1]);this.ph+=(y-this.ph)*.3;r+=(y-this.ph)*rain*.32*(1+.12*gs[0])}
      if(dS>0){if(R.u()<dS)this.dr+=.3+R.u()*R.u()*1.8;this.dr*=dd;if(roof>.004){const e=this.dr*y;m+=roof*(this.dp[0].go(e)+this.dp[1].go(e)*.8+this.dp[2].go(e)*.6)*.75}else m+=this.dr*x*rain*.07}
      if(fp>.004){this.fp+=fr;if(this.fp>=this.ft){this.fp-=this.ft;this.ft=.55+R.u()*.95;this.fe+=.35+R.u()*.9}this.fe*=fd;this.pf+=(x-this.pf)*.18;const e=fp*(this.fe*.95+.13);l+=e*this.pf*2.1;r+=e*(this.pf*1.5+this.b2*3)}
      if(pawl){this.wp+=pawl*(1+.02*gs[2]);if(this.wp>=1){this.wp-=1;this.we+=.55+.35*R.u()}}if(this.we>.001){this.we*=wd;const e=this.we*x;m+=wh*(this.cl.go(e)*.9+this.cl2.go(e)*.5)*1.5}
      if(link){this.cp+=link;if(this.cp>=1){this.cp-=1;this.ce+=.2+.5*R.u()*R.u()+(R.u()<.04?.5:0)}}if(this.ce>.001){this.ce*=cd;m+=ch*this.ck.go(this.ce*y)*.9}
      if(this.hit>.001){this.hit*=hd;const e=this.hit*x;m+=(this.hr[0].go(e)*1.6+this.hr[1].go(e)+this.hr[2].go(e)*.5)*.9}
      if(cab>.01){if(R.u()<rat*cab)this.ra+=.1+.35*R.u()*R.u();if(this.ra>.001){this.ra*=rd;const e=this.ra*y*(.5+.5*Math.sin(this.ph2+=.021+.004*gs[2]));m+=cab*(this.rs[0].go(e)*.8+this.rs[1].go(e)*.6)}}else this.ra*=.999;
      if(this.ct>.002){this.ct*=.99996;this.cph+=(170+70*this.ct*(1+gs[2]*.3))/sr;if(this.cph>=1){this.cph-=1;this.cf+=.5+.5*R.u()}this.cf*=.93;m+=(this.cr.go(this.cf*x)+this.cr2.go(this.cf*x)*.7)*this.ct*V.creak*.9}
      if(this.fl>.003){this.flt+=1/sr;const e=Math.max(0,Math.sin(TAU*this.flt*13.5));this.fl*=.99995;this.pf+=(x-this.pf)*.18;m+=this.pf*e*this.fl*.9}
      // the bed of a tipper: gear pump under load, or oil running back through the valve
      if(V.pump>.003){this.gp=(this.gp||0)+TAU*V.pumpF*(1+.012*gs[2])/sr;const a=this.gp;m+=V.pump*(Math.sin(a)*.3+Math.sin(a*2+.6)*.2+Math.sin(a*3+1)*.11+Math.sin(a*5)*.05+Math.sin(a/9)*.16)*(.85+.3*x)}
      if(V.oil>.003){this.ov=(this.ov||0)+(x-(this.ov||0))*.22;m+=V.oil*(this.r2.go(x)*.25+(x-this.ov)*.16)*(1+.3*gs[2])}
      if(lf>.003){this.ph+=(y-this.ph)*.25;l+=(y-this.ph)*lf*.1;r+=(x-this.lt)*lf*.1;this.lt+=(x-this.lt)*.3}
      L[i]+=l+m;Rr[i]+=r+m}}
}
// The whole rack: the player's engine alone on its own way out (so that a closed cabin can dull it), everything else in stereo.
export class Rack{
  constructor(sr,voices=4){this.sr=sr;this.me=null;this.old=null;this.air=new Air(sr);this.crash=new Crash(sr,new Rand(1+Math.random()*1e6|0));this.water=new Water(sr,new Rand(sr+77+(Math.random()*1e6|0)));this.cars=[];for(let i=0;i<voices;i++)this.cars.push({e:null,l:0,r:0,tl:0,tr:0,lp:0,k:1,tk:1});this.b=new Float32Array(4096);this.wl=new Float32Array(128);this.wr=new Float32Array(128)}
  // messages from sound.js
  take(m){if(m.engine!==undefined){if(this.me){this.old=this.me;this.old.toGain=0}this.me=m.engine?new Engine(this.sr,m.engine,m.seed||1):null;if(this.me){this.me.rpm=m.rpm||0;this.me.heat=m.heat??1}}
    const e=this.me,p=m.me;if(e&&p){e.to=p[0];e.toLoad=p[1];e.toGain=p[2];e.wheel=p[3];e.lug=p[4];e.cut=!!p[5];e.heat=p[6];e.jake=p[7]||0}
    if(m.air)for(let i=0;i<AIR.length;i++)this.air.t[AIR[i]]=m.air[i];if(m.bang)for(const[k,g]of m.bang)k==='splash'?this.water.splash(.08,.02,0,g*2.2):this.air.bang(k,g);if(m.water)for(let i=0;i<WATER.length;i++)this.water.t[WATER[i]]=m.water[i];if(m.hits)for(const[k,f,p,g,v]of m.hits)k==='scrape'?this.crash.scrape(f,v,p,g):k==='hinge'?this.crash.hinge(f,v,p,g):this.crash.hit(k,f,p,g,v);if(m.drops)for(const[k,d,p,g]of m.drops)d===-1?this.water.stroke(p,g):d===-2?this.water.breath(g):this.water.splash(k,d,p,g);
    if(m.cars)for(let i=0;i<this.cars.length;i++){const c=this.cars[i],q=m.cars[i];if(!q)continue;if(q[0]&&q[0]!==c.id){c.id=q[0];c.e=new Engine(this.sr,q[1],q[0],true);c.e.rpm=q[2]}if(c.e){c.e.to=q[2];c.e.toLoad=q[3];c.e.toGain=q[4]>0?1:0;c.e.wheel=q[7]}c.tl=q[4]*Math.cos((q[5]+1)*.7854)*1.2;c.tr=q[4]*Math.sin((q[5]+1)*.7854)*1.2;c.tk=q[6]}}
  // own = the player's engine, L R = the rest
  render(own,L,R,n){own.fill(0,0,n);L.fill(0,0,n);R.fill(0,0,n);for(let o=0;o<n;o+=128){const m=Math.min(128,n-o),w=n===m?own:own.subarray(o,o+m),l=n===m?L:L.subarray(o,o+m),r=n===m?R:R.subarray(o,o+m);if(this.me)this.me.render(w,m);if(this.old){this.old.render(w,m);if(this.old.gain<1e-3)this.old=null}
      const wl=this.wl.fill(0),wr=this.wr.fill(0);this.water.render(wl,wr,m);this.crash.render(wl,wr,m);this.air.render(l,r,m);for(let i=0;i<m;i++){l[i]+=Water.soft(wl[i]*.8);r[i]+=Water.soft(wr[i]*.8)}const b=this.b;for(const c of this.cars){const e=c.e;if(!e||c.tl+c.tr+c.l+c.r<1e-4){if(e)e.gain=0;continue}b.fill(0,0,m);e.render(b,m);const dl=(c.tl-c.l)*.06/m,dr=(c.tr-c.r)*.06/m,k=c.k+=(c.tk-c.k)*.06;for(let i=0;i<m;i++){c.lp+=(b[i]-c.lp)*k;c.l+=dl;c.r+=dr;l[i]+=c.lp*c.l;r[i]+=c.lp*c.r}}}}
}
