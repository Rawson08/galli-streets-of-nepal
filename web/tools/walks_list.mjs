import {Quaternion} from 'three';
// What tools/walks_bake.mjs makes: name -> the recording it comes from, and what is changed on it. Hands: 0 left, 1 right. Metres, x left, y up, z ahead.
// walks that were there before: only their feet are planted
export const PLANT=['walk','walk2','slow','fast'];
const rx=a=>new Quaternion(Math.sin(a/2),0,0,Math.cos(a/2));
// back and one sole against a wall that is 30 cm behind the other foot
const lean=(B,t,V,go)=>{B.p[0].z-=.17;B.fk();B.bend(1,-.1);B.bend(4,.12);const[l,an]=go[1];B.q[l+2].copy(rx(1.45)).multiply(B.r[l+2].q);B.q[l+3].copy(rx(1.45)).multiply(B.r[l+3].q);an.set(B.p[l].x-.02,.4,-.19);go[1][2]=new V(-.12,.1,1);go[0][1].z+=.06};
// right down on the heels, arms over the knees
const squat=(B,t,V,go)=>{B.p[0].y=B.leg*.27;B.p[0].z-=.17;B.fk();B.bend(1,.42);B.bend(2,.2);B.bend(4,-.35);go.forEach((g,i)=>{const s=i?-1:1;g[1].x=s*.15;g[1].z+=.02;g[2]=new V(s*.3,.75,1)})};
const knees=(B,t,V)=>{for(const i of[0,1]){const s=i?-1:1,k=B.p[i?21:12];B.hand(i,new V(k.x-s*(.05+i*.03),k.y-.0+i*.02,k.z+.17),new V(s,.25,-.3),new V(-s*.45,-.55,.7),new V(-s*.4,-.8,-.4),.35)}};
export const LIST={
 wOld:{file:'Old_FW',long:1.45,quick:1.25,straight:12},
 wTired:{file:'Heavyset_FW',pick:1,mod:(B,t)=>{B.bend(1,.1);B.bend(3,.1);B.bend(4,.2)}},
 wHurry:{file:'Rushed_FW'},
 wHeavy:{file:'Heavyset_FW'},
 // the bag hangs straight down from the left hand, which hardly swings
 wBag:{file:'walk-female.glb',only:'f',mod:(B,t,V)=>{B.bend(2,0,0,-.05);const c=B.p[7];B.hand(0,new V(c.x+.07,c.y-.5,c.z+.03),new V(.4,0,-1),new V(.05,-1,.05),new V(-1,0,0),.9,.8)}},
 wChild:{file:'walk-happy.glb'},
 wPhone:{file:'OnPhoneRight_FW'},
 wText:{file:'texting-walk.glb'},
 // the right hand on the bundle, at the same place of the head as in walkHead
 wHead:{file:'Neutral_FW',pick:2,mod:(B,t,V)=>{B.bend(4,-.04);const h=B.p[5];B.hand(1,new V(h.x-.17,h.y+.2,h.z+.05),new V(-1,.1,.3),new V(.5,.8,.1),new V(1,-.3,0),.5)}},
 wShoulder:{file:'Heavyset_FW',pick:3,mod:(B,t,V)=>{B.bend(2,0,0,.1);const h=B.p[16];B.hand(1,new V(h.x-.06,h.y+.2,h.z+.17),new V(-1,-.3,.5),new V(.3,.9,-.2),new V(.8,0,-.4),.6)}},
 wStrollA:{file:'Neutral_FW',pick:4,near:1.0},
 wStrollB:{file:'ArmsBehindBack_FW'},
 wPocket:{file:'HandsInPockets_FW'},
 iWait:{file:'HandsInPockets_ID',stand:1},
 iPhone:{file:'OnPhoneRight_ID',stand:1},
 iBehind:{file:'ArmsBehindBack_ID',stand:1},
 iTalk:{file:'idle-talking.glb',stand:1,pre:(B,t,V,go)=>{B.p[0].z*=.4;B.fk();for(const g of go){g[1].x*=.75;g[1].z*=.4}}},
 iListen:{file:'idle-listening.glb',stand:1},
 // back against a wall 24 cm behind the feet, arms folded, one knee bent
 iLean:{file:'ArmsFolded_ID',stand:1,keep:1,pre:lean},
 iSquat:{file:'ArmsFolded_ID',stand:1,pre:squat,mod:knees},
 iText:{file:'HandsInPockets_ID',stand:1,sec:6,mod:(B,t,V)=>{B.bend(4,.3);B.bend(5,.22);const c=B.p[3];B.hand(1,new V(c.x-.06,c.y-.2,c.z+.29),new V(-.6,-1,-.2),new V(.35,.55,.8),new V(.3,.75,-.6),.5)}},
};
