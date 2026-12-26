// Yards where buses stand and people wait between them, [x0,z0,x1,z1]: their lanes are for walking, no traffic goes through.
const BAYS=[[38,703,87,752]];
export const inBays=(x,z)=>BAYS.some(y=>x>y[0]&&x<y[2]&&z>y[1]&&z<y[3]);
// half of what vehicles drive on: divided roads carry a shoulder in their width
export const halfRoad=e=>(e.c==='trunk'&&e.w>=14?(e.w>16?8.5:12):e.w)/2;
