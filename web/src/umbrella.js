// How an umbrella is held, for the player (moves/umbrella.js) and for the walkers (poses.js, actors.js). Metres, for a grown man; +x left, +y up, +z ahead; the right hand holds it.
// The upper arm hangs down, the elbow is bent a little more than square, the fist closes round the handle before the shoulder; the shaft leans back and passes beside the head.
export const HOLD={wrist:[-.220,-.178,.268],elbow:[-.28,-1,-.12],lean:.275,fist:[.082,.030],curl:1.25},
 // [distance from the shaft, height above the fist] of the open cloth from the top to the rim, and of the folded one; r = half the width
 CLOTH=[[.012,.915],[.21,.892],[.385,.835],[.525,.742]],SHUT=[[.012,.915],[.026,.66],[.035,.38],[.022,.115]],SHAFT=[-.075,.965],RIBS=8;
// the way of the shaft: back by lean, to the side by side (+ = left)
export const shaft=(o,lean=HOLD.lean,side=0)=>o.set(Math.sin(side),Math.cos(lean)*Math.cos(side),-Math.sin(lean)*Math.cos(side));
// fingers lie across the shaft, the palm looks to the left. f, p are made square to the shaft u
export const fist=(u,f,p)=>{f.set(.22,.15,1);f.addScaledVector(u,-f.dot(u)).normalize();p.crossVectors(u,f).normalize()};
// the player's: name and colours. In the save as look.umb, -1 = he goes without
export const COLORS=[['Navy','#1d2c4f'],['Maroon','#6b1522'],['Green','#1c4a36'],['Black','#17181b'],['Red and white','#b3202c','#e6e0d4']];
