// What the driver's hands and feet do, as data: by kind of vehicle, and per type where one differs. A new type needs nothing here: it gets what its kind has.
// horn: thumb = button beside the left grip, palm = middle of the wheel, bulb = rubber ball beside the left grip, cord = pull cord from the roof, bell = lever of a bicycle bell
// snd: which horn [sample or 'air' (tunes) / 'bulb' (made), pitch, loudness]
// shift: foot = lever at the left foot, clutch at the left hand; twist = left grip turns; stick = lever between the seats, clutch at the left foot; null = no gears to change
// rev: the melody when it goes back (REV below), 'beep', or null
// kick: how the engine starts: kick, button, key
import {SPECS} from './specs.js';
const KIND={
  cycle:{horn:'bell',snd:['bell',1,.6],shift:null,rev:null},
  moto:{horn:'thumb',snd:['beep',1,.5],shift:'foot',rev:null,kick:'button'},
  auto:{horn:'thumb',snd:['beep',.84,.5],shift:'twist',rev:null,kick:'button'},
  car:{horn:'palm',snd:['horn',1,.5],shift:'stick',rev:null,kick:'key'},
  van:{horn:'palm',snd:['horn',.88,.5],shift:'stick',rev:'micro',kick:'key'},
  bus:{horn:'cord',snd:['air',1,.5],shift:'stick',rev:'bus',kick:'key'},
  truck:{horn:'palm',snd:['air',.94,.5],shift:'stick',rev:'truck',kick:'key'}};
const TYPE={
  scooter:{snd:['beep',1.13,.42],shift:null},EScooter:{snd:['beep',1.24,.4],shift:null,kick:null},SportScooter:{snd:['beep',1.08,.45],shift:null},
  RX100:{snd:['beep',.93,.5],kick:'kick'},Classic350:{snd:['beep',.8,.55],kick:'kick'},FZ16:{snd:['beep',.96,.5]},AdvBike:{snd:['beep',.9,.55]},
  Maruti800:{snd:['horn',1.12,.45]},OldTaxi:{snd:['horn',1.12,.45]},WagonR:{snd:['horn',1.1,.45]},WagonTaxi:{snd:['horn',1.1,.45]},Scorpio:{snd:['horn2',1.02,.5]},Jeep:{snd:['horn2',.95,.5]},Suv:{snd:['horn2',1,.5]},
  AutoRickshaw:{horn:'bulb',snd:['bulb',1,.6]},TukTuk:{shift:null,kick:null,snd:['tuk',1,.5]},ERick:{shift:null,kick:null,snd:['tuk',1.03,.5]},ERick2:{shift:null,kick:null,snd:['tuk',.97,.5]},ERick3:{shift:null,kick:null,snd:['tuk',1.08,.5]},ELoadOpen:{shift:null,kick:null,snd:['tuk',.95,.5]},ELoadBox:{shift:null,kick:null,snd:['tuk',1,.5]},ELoadCage:{shift:null,kick:null,snd:['tuk',.93,.5]},ELoadTarp:{shift:null,kick:null,snd:['tuk',1.05,.5]},Scooter2:{snd:['beep',1.17,.43],shift:null},EMicro:{shift:null,rev:'beep',kick:null},ECar:{shift:null,rev:'beep'},EHatch:{shift:null,rev:'beep'},Swift:{rev:'beep'},Sedan:{rev:'beep'},
  Tractor:{horn:'thumb',snd:['horn2',.78,.55],shift:'stick',rev:null},SchoolBus:{rev:'micro',snd:['school',1,.5]},SchoolVan:{snd:['school',1.04,.5]},MidiBus:{rev:'micro'}};
const made=new Map;
export const controls=t=>{let c=made.get(t);if(!c&&SPECS[t]){c={...KIND[SPECS[t].kind]||KIND.car,...TYPE[t]};made.set(t,c)}return c||KIND.car};
// places inside the driver's place models (data/k), metres [ahead, up, to the right], as tools/cockpit/kits.py built them.
// parts: pieces of a model that move on their own: from which piece, the box they lie in, the point they turn about
const LONG={sign:['base',[5.02,1.505,.55],[-.93,.36,0],.13],knob:[4.715,1.405,.25],parts:{stick:['base',[4.66,.93,.18],[4.90,1.46,.30],[4.86,.95,.22]]},cord:[4.63,2.05,.36],roof:2.62};
export const KITS={
  car:{sign:['base',[.618,.897,.352],[-.93,.36,0],.11],wipers:{at:[[1.00,.985,.50],[1.00,.985,-.10]],lean:.77},knob:[.395,.665,0],parts:{stick:['base',[.34,.515,-.062],[.48,.71,.062],[.42,.52,0]]}},bus:LONG,truck:LONG,auto:{bulb:[.02,.075,-.135],sign:['steer',[-.062,.028,0],[-.62,.78,0],.085],parts:{wiper:['base',[.72,1.08,-.33],[1.08,1.575,.0],[.86,1.55,-.02]]},wipeAxis:[1,.25,0],wipeBy:-1.0},
  moto:{sign:['steer',[.030,.110,0],[-.62,.78,0],.085]},scooter:{sign:['steer',[-.088,.158,0],[-.62,.78,0],.075]},bike:{},
  erick:{sign:['steer',[-.113,.145,0],[-.66,.75,0],.10]},tractor:{sign:['base',[-.229,1.231,0],[-.62,.785,0],.095],knob:[-.458,1.195,.04],parts:{stick:['base',[-.50,.985,.0],[-.38,1.24,.085],[-.42,.97,.03]]}}};
// where the knob goes in each gear: [to the right, ahead], in parts of the lever's play. The last one is reverse
export const GATE=[[-1,1],[-1,-1],[0,1],[0,-1],[1,1],[1,-1]],BACK=[1,-1];
// melodies for going back: [half tones from A4, seconds], none = a pause. The truck's is by Beethoven (free for everyone), the others were written for the game
const N=(s,d)=>s.split(' ').map(q=>q==='-'?[null,d]:[+q,d]);
export const REV={truck:N('7 6 7 6 7 2 5 3 0 - -9 -5 0 2 - - -',.17),bus:N('-2 0 3 5 7 - 5 3 0 - 3 0 -2 -5 - -',.19),micro:N('10 7 5 7 3 5 0 - 3 5 7 5 3 - -',.15)};
