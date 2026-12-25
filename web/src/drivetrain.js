// Engine speed, gears and load of whatever the player drives. Runs with the game (60 times a second), whether the sound is on or not:
// player.js dips its push when `gear` goes up, so what is heard, felt and seen is one thing.
import {SPECS} from './specs.js';
import {ENGINES} from './engine_core.js';
const cl=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,k)=>a+(b-a)*k;
// ratios against top gear; the engine reaches 94% of its red line at the vehicle's top speed
export const BOX={
  Pulsar135:['pulsar',[2.9,1.95,1.42,1.16,1]],TVS_Apache:['apache',[2.75,1.86,1.4,1.15,1]],FZ16:['fz',[2.7,1.82,1.37,1.14,1]],RX100:['rx100',[2.85,1.72,1.24,1]],scooter:['scooter',null],
  Maruti800:['maruti',[3.9,2.35,1.48,1]],WagonR:['wagonr',[4.5,2.45,1.64,1.25,1]],Swift:['four',[4.3,2.4,1.62,1.25,1]],Scorpio:['jeep',[4.7,2.6,1.66,1.22,1]],Innova:['innova',[4.5,2.45,1.6,1.2,1]],HiAce:['van',[4.8,2.7,1.7,1.24,1]],
  AutoRickshaw:['auto',[4.1,2.3,1.45,1]],TukTuk:['elec',null],ERick:['elec',null],ERick2:['elec',null],ERick3:['elec',null],ELoadOpen:['elec',null],ELoadBox:['elec',null],ELoadCage:['elec',null],ELoadTarp:['elec',null],Heli:['heli',null],IndianBus:['bus',[6.1,3.55,2.2,1.46,1]],CoachA:['bus',[6.1,3.55,2.2,1.46,1]],Tata2515:['truck',[6.7,4,2.55,1.68,1.24,1]],MidiBus:['bus',[6.1,3.55,2.2,1.46,1]],Tipper:['truck',[6.7,4,2.55,1.68,1.24,1]],Tractor:['tractor',[3.2,1.75,1]],Scooter2:['scooter',null],
  Compact:['wagonr',[4.5,2.45,1.64,1.25,1]],Hatch:['four',[4.3,2.4,1.62,1.25,1]],Hatch80:['maruti',[3.9,2.35,1.48,1]],Sedan:['four',[4.3,2.4,1.62,1.25,1]],Wagon:['innova',[4.5,2.45,1.6,1.2,1]],OldTaxi:['maruti',[3.9,2.35,1.48,1]],WagonTaxi:['innova',[4.5,2.45,1.6,1.2,1]],EHatch:['elec',null],ECar:['elec',null],VanHire:['van',[4.8,2.7,1.7,1.24,1]],SchoolVan:['van',[4.8,2.7,1.7,1.24,1]],Ambulance:['van',[4.8,2.7,1.7,1.24,1]],PoliceVan:['van',[4.8,2.7,1.7,1.24,1]],PickupD:['jeep',[4.7,2.6,1.66,1.22,1]],Suv:['innova',[4.5,2.45,1.6,1.2,1]],Jeep:['jeep',[4.7,2.6,1.66,1.22,1]],EMicro:['elec',null],Hatch2:['four',[3.9,2.3,1.5,1.13,1]],BusLong:['bus',[6.1,3.55,2.2,1.46,1]],TruckNose:['truck',[6.7,4,2.55,1.68,1.24,1]],HighAmbulance:['van',[4.8,2.7,1.7,1.24,1]],JeepPolice:['jeep',[4.7,2.6,1.66,1.22,1]],JeepLong:['jeep',[4.7,2.6,1.66,1.22,1]],Micro2:['van',[4.8,2.7,1.7,1.24,1]],PickupS:['jeep',[4.7,2.6,1.66,1.22,1]],SchoolBus:['bus',[5.9,3.3,2.05,1.4,1]],Coach:['bus',[6.1,3.55,2.2,1.46,1]]};
// electric ones and the tractor: these come first
const NEW={Tractor:['thump',[3.4,1.8,1]],EHatch:['ecar',null],ECar:['ecar',null],EMicro:['evan',null]};for(const k of['ERick','ERick2','ERick3','ELoadOpen','ELoadBox','ELoadCage','ELoadTarp'])NEW[k]=['erick',null];
// a type that is not in the list gets the box of its kind
const LIKE={moto:'Pulsar135',auto:'AutoRickshaw',car:'WagonR',van:'HiAce',bus:'IndianBus',truck:'Tata2515'};
export const boxOf=t=>NEW[t]||BOX[t]||BOX[LIKE[SPECS[t]?.kind]]||null;
export const engineOf=(type,q=0)=>type==='AutoRickshaw'?q<.5?'auto':'cng':boxOf(type)?.[0]||null;
// for other people's vehicles: engine speed at a road speed, without remembering anything
export const rpmAt=(type,v,q)=>{const b=boxOf(type),E=ENGINES[engineOf(type,q)],s=SPECS[type],x=Math.abs(v)/s.top;if(E.elec)return x*E.red;if(!b[1])return x<.04?E.idle:E.idle+(E.red-E.idle)*(.35+.5*x);const R=b[1];let r=E.idle;for(let g=0;g<R.length;g++){r=E.red*.94*x*R[g];if(r<E.red*(.5+.16*q))break}return Math.max(E.idle,r)};
export class Drivetrain{
  constructor(G){this.G=G;this.type=null;this.key=null;this.E=null;this.gear=0;this.rpm=0;this.load=0;this.lug=0;this.cut=false;this.jake=0;this.heat=0;this.t=0;this.on=0;this.shiftT=0;this.dir=0;this.since=9;this.osc=0;this.oscT=0;this.low=0;this.high=.92;this.free=false;this.spin=0;this.warm={};this.events=[];this.wob=0;this.wt=0;this.stall=0;this.was=0;this.soon=0;this.manual=false;this.ask=0;this.dead=0}
  say(k,g){if(this.events.length<8)this.events.push(k,g)}
  // a new vehicle under the player (or none)
  change(type,moving){if(this.type&&this.E)this.warm[this.type]=[this.heat,this.G.time||0];this.type=type;this.spec=SPECS[type];const b=boxOf(type);this.q=Math.random();this.key=b?engineOf(type,this.q):null;this.E=this.key?ENGINES[this.key]:null;this.R=b?.[1]||null;this.gear=0;this.shiftT=0;this.load=this.lug=this.jake=this.osc=0;this.cut=false;this.t=0;this.stall=0;this.soon=this.ask=this.dead=0;if(!this.E)return;
    const w=this.warm[type],E=this.E;this.heat=w?Math.max(.1,w[0]-((this.G.time||0)-w[1])/240):moving?1:.12+.5*Math.random();this.wait=moving||E.elec?0:E.red<3000?.85:E.knock?.75:.7;this.rpm=E.elec?0:E.idle*(moving?1:1.7);this.on=0;
    if(moving&&this.R){const v=Math.abs(this.G.player.v);while(this.gear<this.R.length-1&&this.at(v,this.gear)>E.red*.7)this.gear++}}
  at(v,g){return this.E.red*.94*v/this.spec.top*this.R[g]}
  step(dt){const G=this.G,p=G.player,type=p.spec?p.type||(p.mode in SPECS?p.mode:null)||this.find(p.spec):SPECS[p.mode]?p.mode:G.heli?.heard?'Heli':null;if(type!==this.type)this.change(type,Math.abs(p.v)>2);const E=this.E;if(!E){this.gear=0;this.rpm=0;this.load=0;return}
    const s=this.spec=SPECS[type],c=G.ctl,v=Math.abs(p.v),free=G.camera?.mode==='free'||G.film?.on,I=E.idle,D=E.red;if(E.heli){const H=G.heli;this.on=H.spool>.015?1:0;this.rpm=D*H.spool;this.load=H.flying?H.load:H.auto?.5:.1;this.gear=0;this.heat=1;return}let gas=free?0:cl((c.gas||0)*1.25,0,1);const brake=free?0:c.brake||0;this.t+=dt;if(this.t<this.wait){this.on=0;return}
    // water in the engine (wet.js): first it coughs, then it is silent until it catches again
    if(p.wet?.stalled){this.on=0;this.load=this.lug=0;this.gear=0;this.drowned=true;return}if(this.drowned){this.drowned=false;this.rpm=I*1.6}if(p.wet?.cough)gas*=.1;
    // gears by hand: too high a gear from a standstill, and it stops. Gas starts it again, in first
    if(this.dead){this.on=0;this.load=this.lug=0;this.rpm=0;if(this.dead===1){if(gas<.05)this.dead=2}else if(this.dead===2){if(gas>.05){this.dead=2.9;G.emit('restart')}}else if((this.dead-=dt)<2.05){this.dead=0;this.gear=0;this.rpm=I*1.6}return}
    this.on=1;this.heat=Math.min(1,this.heat+dt/50);this.since+=dt;
    if(p.v<-.3||brake>.05&&p.v<.3)gas=Math.max(gas,p.v<-.05?brake*.6:0);
    // the right hand of a real driver is never quite still
    this.wt-=dt;if(this.wt<0){this.wt=.25+Math.random()*.9;this.wob=Math.random()*2-1}this.wb=(this.wb||0)+(this.wob-(this.wb||0))*Math.min(1,dt*3);
    const x=v/s.top,hill=cl(-(p.pitch||0)*2.6,-.5,.6);let want=gas>.03?gas*cl(.6+.5*cl((1-x)*1.6,0,1)*(1-.25*x)+hill+.07*this.wb,.22,1):0;
    if(E.elec){this.rpm=D*Math.min(1.1,x);this.load+=(want-this.load)*(1-Math.exp(-dt*9));this.gear=0;return}
    const air=p.lastG!==undefined&&p.pos.y>p.lastG+.3,loose=air||c.hand&&v<1.2&&gas>.2;let to,k;
    if(!this.R){     // scooter: the belt finds its own ratio, the engine sits where it pulls best
      const hang=gas>.05?mix(.4,.6,gas)+.34*cl((x-.55)/.45,0,1):0,w=I+(D-I)*(gas>.05?Math.max(hang*cl(.55+v*.22,0,1),x*.86):v>1.5?x*.74:0);to=loose?D*1.01:w*(1+.015*this.wb);k=to>this.rpm?5.5:3.2}
    else{const R=this.R,last=R.length-1,wheel=this.at(v,this.gear);let lock=true;
      if(this.shiftT>0){this.shiftT-=dt;const u=1-this.shiftT/this.T;want=this.dir>0?0:u<.7?.55:.2;to=this.dir>0?mix(this.from,wheel,cl(u*1.25-.15,0,1)):wheel*1.05;k=this.dir>0?26:20;lock=false;
        if(this.shiftT<=0){this.osc=(this.dir>0?-1:1)*D*.028*(.5+gas);this.oscT=0;this.say('clunk',(s.len>6?.8:s.two?.3:.38)*(.7+.6*Math.random()))}}
      else if(loose){to=D*1.03;k=4.6;lock=false;this.since=0}
      else{to=wheel;k=30;
        // pulling away the clutch slips: the engine waits above idle until the wheels have caught up
        const bite=I+(D-I)*mix(.1,s.two?.4:E.red<3000?.3:.27,gas)*(1-.25*cl(v/3,0,1));if(this.gear===0&&wheel<bite){to=v<.25&&gas<.05?I*1:gas>.05?bite*(1+.03*this.wb):Math.max(I,wheel);k=gas>.05?7:5;lock=false}
        if(!this.gear||gas<.03&&wheel<I*1.05)to=Math.max(to,I);
        // up and down through the box, never at quite the same moment
        this.soon=0;if(this.since>.3&&lock){const up=D*this.high*mix(.6,1,cl(gas*1.1,0,1));this.soon=!this.manual&&this.gear<last&&gas>.05&&wheel>up*.86&&p.v>0?1:0;if(this.manual)this.byHand(s,v,last,gas);else if(this.gear<last&&gas>.05&&wheel>up&&p.v>0)this.swap(1,s);
          else if(this.gear>0){const low=this.at(v,this.gear-1),lazy=wheel<D*(gas>.1?mix(.3,.4,gas):0)||wheel<I*(brake>.1?1.5:1.25);this.low=lazy?this.low+dt:0;if(lazy&&low<D*.86&&this.low>(gas>.1?.28:.12))this.swap(-1,s);else if(lazy)this.soon=1}}
        if(this.gear>0&&v<.6&&!this.manual)this.gear=0}
      // too slow for this gear: it hammers and shakes
      const lug=this.shiftT<=0&&lock&&this.gear&&gas>.1?cl((I*1.9-wheel)/(I*.8),0,1):0;if(this.was>1.5&&v<.5&&brake>.3&&!this.stall)this.stall=.32;this.stall=Math.max(0,this.stall-dt);this.lug+=((this.stall>0?.8:lug)-this.lug)*Math.min(1,dt*12)}
    this.was=v>1.5?v:v<.4?0:this.was;
    if(p.veh?.bedTo&&p.veh.bed<1)to=Math.max(to,I*2.1);   /* the pump of the tipping bed needs revs */
    const cold=1+.24*(1-this.heat);if(to<I*cold)to=I*cold;if(this.stall>0)to=I*.72;
    this.rpm+=(to-this.rpm)*(1-Math.exp(-dt*k));if(this.osc){this.oscT+=dt;const e=this.osc*Math.exp(-this.oscT/.16);this.rpm+=e*Math.sin(this.oscT*34)*dt*14;if(this.oscT>.7)this.osc=0}
    // the limiter: sparks stop until it has dropped a little
    if(this.rpm>D){this.rpm=D;this.cut=true;this.back=D*(.962+.012*Math.random())}if(this.cut){this.rpm-=D*1.5*dt;if(this.rpm<this.back)this.cut=false}
    if(E.air){const j=gas<.03&&brake>.15&&v>5&&this.rpm>I*1.7?1:0;this.jake+=(j-this.jake)*Math.min(1,dt*7)}
    this.load+=((this.cut?.9:want)-this.load)*(1-Math.exp(-dt*(want>this.load?14:20)))}
  swap(d,s){this.from=this.rpm;this.gear+=d;this.dir=d;this.T=this.shiftT=(s.len>6?.5:s.two?.19:.3)*(d<0?.9:1);this.since=0;this.low=0;this.high=.87+.075*Math.random()}
  // the driver changes gear himself: ask = 1 up, -1 down
  byHand(s,v,last,gas){const a=this.ask;this.ask=0;if(a>0&&this.gear<last)this.swap(1,s);else if(a<0&&this.gear>0){if(this.at(v,this.gear-1)<this.E.red*1.04)this.swap(-1,s);else this.say('clunk',.9)}
    else if(this.gear>1&&gas>.25&&v<.7&&this.since>.4){this.dead=1;this.say('clunk',.8);this.G.emit('stalled')}}
  // how much of the engine's push reaches the wheels: all of it in automatic
  get pull(){if(this.dead)return 0;if(!this.manual||!this.R||!this.E)return 1;const w=this.at(Math.abs(this.G.player.v),this.gear),I=this.E.idle,D=this.E.red;return w>D*.985?0:this.gear?cl((w/I-.3)/1.3,.12,1):1}
  find(s){for(const k in SPECS)if(SPECS[k]===s)return k;return null}
}
