// The plan of the day: hour, weather and season say what stands where, how many people and vehicles are about, and what is heard.
// Everybody who needs to know the time of day asks here, so that the hours are written down once. Plain numbers, nothing is made while playing.
import {NOW} from './looks.js';
export {NOW as hour};
// ---- hours of the shops, the vegetable market and the schools (read by shopfronts.js, market.js and the way to school)
export const DAY={shutters:{dark:4.5,first:6.25,last:7.5},market:{open:5.5,quiet:9.5,shut:19},school:{go:[9.4,10.15],home:[15.9,16.7]}};
// ---- the parts of a day in the street, as bits: tea in the morning, the usual day, food carts in the evening, packing up, night
export const MORNING=1,BY_DAY=2,EVENING=4,PACKING=8,NIGHT=16;
const PARTS=[[4.7,MORNING],[9.6,BY_DAY],[17,EVENING],[22.6,PACKING],[23.7,NIGHT]];
export const part=h=>{let p=NIGHT;for(const q of PARTS)if(h>=q[0])p=q[1];return p};
// how much is going on, as [hour, share] points: on foot, on wheels
const FOOT=[[0,.14],[4.4,.14],[5.4,.55],[7,.85],[8.5,1],[20.8,1],[22,.7],[23.4,.28],[24,.14]],WHEELS=[[0,.22],[4.4,.22],[5.6,.5],[7.5,.85],[9,1],[20.6,1],[22,.6],[23.5,.3],[24,.22]];
const at=(l,h)=>{for(let i=1;i<l.length;i++)if(h<=l[i][0]){const a=l[i-1],b=l[i];return a[1]+(b[1]-a[1])*(h-a[0])/(b[0]-a[0])}return l[l.length-1][1]};
export const foot=h=>at(FOOT,h)*(1-.3*heat(h)),wheels=h=>at(WHEELS,h);
// people who run for their health: early, and a few before dark
export const jog=h=>h>=4.8&&h<7.8?.16:h>=16.5&&h<18.4?.03:0;
// pigeons on the squares and paper kites over the roofs: only in daylight
export const birds=h=>h>=6&&h<18;
// how loud the talk at the food carts is, 0 to 1
const TALK=[[0,0],[4.8,0],[5.8,.35],[8.5,.4],[10,0],[16.8,0],[18,.8],[21.5,.8],[22.8,.15],[23.6,0],[24,0]];
export const talk=h=>at(TALK,h);
// ---- weather
export const hard=G=>(G.weather?.rain||0)>.45;      // rain that sends people under a roof
export const damp=G=>(G.weather?.rain||0)>.12;
// ---- the season, from the calendar: 0 winter, 1 spring and early summer, 2 monsoon, 3 autumn
export const WINTER=0,SPRING=1,MONSOON=2,AUTUMN=3;
const MONTH=[0,0,1,1,1,2,2,2,2,3,3,0];let today=-1,chosen=-1;
export const season=()=>chosen>=0?chosen:today<0?today=MONTH[new Date().getMonth()]:today;
// the choice in Settings: 'auto' is the calendar
export const SEASONS=['winter','spring','monsoon','autumn'];
export const setSeason=v=>{chosen=SEASONS.indexOf(v)};
// how many of a hundred people are dressed for the cold, as a share. misty = the number for the day from light.js (a thick morning or not)
export const chill=(h,misty=0)=>{const s=season(),early=h>=4.5&&h<9,late=h>18.5||h<4.5;return Math.min(1,[early?.8:late?.7:.3,early?.2:late?.05:0,0,early?.5:late?.4:.04][s]+(misty>0&&early?.25:0))};
// noon in the hot months: who can stays in the shade
export const heat=h=>(season()===SPRING?1:season()===MONSOON?.6:0)*(h>11&&h<15.5?1:0);
// ---- everything that decides what stands in the street, as bits: the part of the day, and with it cold mornings (small fires) and wet evenings (corn over coals)
export const COLD=32,WET=64;
export const plan=G=>{const h=NOW(G),p=part(h);return p|(h>=4.7&&h<9&&(season()===WINTER||G.light?.misty>0)?COLD:0)|((p===EVENING||p===BY_DAY&&h>15)&&(season()===MONSOON||damp(G))?WET:0)};
