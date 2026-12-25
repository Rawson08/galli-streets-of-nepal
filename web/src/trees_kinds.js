// What the baker (tools/trees_page.js) and the game (trees.js) must agree on.
// CELL: place of each spray on the leaf sheet, in quarters of its width: x, y (from the top), width, height
export const CELL={mangoA:[0,0,1,1],mangoB:[1,0,1,1],peepal:[2,0,1,1],sal:[3,0,1,1],ashoka:[0,1,1,1],hedge:[1,1,1,1],boug:[2,1,1,1],bougG:[3,1,1,1],coco:[0,2,1,2],sissoo:[1,2,1,1],vine:[1,3,1,1],banana:[2,2,1,2],grass:[3,2,.5,1],bark:[3.5,2,.5,1],neem:[3,3,1,1]};
export const cellUV=k=>{const[x,y,w,h]=CELL[k],e=.004;return[x/4+e/4,y/4+e/4,(w-2*e)/4,(h-2*e)/4]};
// kinds with pictures for far away, in the order of the picture sheet, and kinds that exist only close by
export const KINDS=['mango','peepal','sal','neem','ashoka','royal','sissoo','banana','boug','clump'],SMALL=['hedge','shrub','kans','ball','thuja','creeper','weed'];
// half width of the crown in metres at size 1
export const SPREAD={mango:4.3,peepal:6.2,sal:3,neem:4,ashoka:.85,royal:3.2,sissoo:3.2,banana:1.8,boug:1.6,clump:13};
export const GRID=5;
// GRID x GRID directions on the upper half of a ball: the middle of the square is straight above, its rim is the horizon
export function frameDir(i,j){const u=i/(GRID-1)*2-1,v=j/(GRID-1)*2-1,x=(u+v)/2,z=(u-v)/2,y=1-Math.abs(x)-Math.abs(z),l=Math.hypot(x,y,z);return[x/l,Math.max(0,y)/l,z/l]}
// right and up of the picture taken from direction d
export function frameAxes(x,y,z){const l=Math.hypot(x,z),rx=l<1e-4?1:z/l,rz=l<1e-4?0:-x/l;return[rx,0,rz,y*rz,z*rx-x*rz,-y*rx]}
// how tall a plant is and how thick its trunk is (radius at breast height), metres at size 1; Trees.body(p) gives both for one plant
export const TALL={mango:8.6,peepal:13.6,sal:15.9,neem:9.9,ashoka:10,royal:11.8,sissoo:11.3,banana:3.3,boug:2.9,hedge:.95,shrub:1.3,kans:1.2,ball:2.3,thuja:2.3,creeper:2.4,weed:.7},TRUNK={mango:.22,peepal:.66,sal:.25,neem:.18,ashoka:.105,royal:.25,sissoo:.14,banana:.11,boug:.05};
