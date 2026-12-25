// Places in the list of 60 numbers that describe a pose (puppet.js explains them), and the pose of standing. No 3D here: poses.js uses them too, for the walkers.
export const HIP=0,BODY=3,SPINE=6,HEAD=9,HAND=12,ELB=18,FING=24,PALM=30,GRIP=36,CLAV=38,FOOT=40,KNEE=46,FP=52,FY=54,TOE=56,CHEST=58,N=60;
export const stand=()=>{const p=new Float32Array(N);p.set([0,.88,0, 0,0,0, 0,0,0, 0,0,0, .25,-.45,.03,-.25,-.45,.03, .5,-.3,-1,-.5,-.3,-1, 0,-1,.15,0,-1,.15, -1,0,-.1,1,0,-.1, .35,.35, 0,0, .11,.102,.0,-.11,.102,.0, .12,0,1,-.12,0,1, 0,0, .16,-.16, 1,1, 1,1]);return p};
