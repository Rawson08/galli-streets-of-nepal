// Rolling out of a high landing, lying, and getting up again with weight.
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,PALM,GRIP,CLAV,FOOT,KNEE,FP,FY,TOE,CHEST} from './nums.js';
import {move,play} from './keys.js';
const PI=Math.PI,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),mix=(a,b,k)=>a+(b-a)*k;
const FLOOR={pa:[0,-1,0],f:[-.1,0,1]};
export const UP=move([[0,{hip:[0,.17,-.25],body:[1.47,0,.05],sp:[.02,.1,0],head:[1.0,.35,.1],h:[.3,.06,.42],e:[1,.2,-.6],...FLOOR,g:.15,a:[.13,.11,-1.0],k:[.35,-1,.1],fp:1.35,toe:0}],
  [.26,{hip:[0,.17,-.25],body:[1.44,0,0],sp:[-.12,0,0],head:[.75,0,0]}],
  [.5,{hip:[0,.52,-.36],body:[1.12,0,0],sp:[.2,0,0],head:[.7,0,0],h:[.25,.08,.34],e:[.8,0,-.8],a:[.13,.12,-.78],k:[.2,-.7,1],fp:1.15}],
  [.72,{hip:[0,.56,-.1],body:[.62,0,0],sp:[.25,0,0],head:[.35,0,0],hL:[.17,.6,.3],hR:[-.24,.09,.27],fL:[-.2,-.4,1],paL:[0,-1,-.3],aL:[.15,.102,.22],aR:[-.11,.13,-.5],k:[.15,.1,1],fpL:0,fpR:.95,toe:1}],
  [.88,{hip:[.02,.78,.03],body:[.3,0,0],sp:[.2,0,0],head:[.15,0,0],hL:[.18,.72,.3],hR:[-.27,.62,.16],fR:[0,-1,.3],paR:[1,0,0],aR:[-.11,.115,-.18],fpR:.4}],
  [1,{hip:[0,.89,0],body:[.02,0,0],sp:[.04,0,0],head:[0,0,0],h:[.26,.86,.05],e:[.6,-.3,-1],f:[0,-1,.2],pa:[-1,0,0],a:[.11,.102,.02],fp:0,g:.35}]]);
// k 0..1 through one turn over the shoulder
const HY=[[0,.78],[.14,.62],[.32,.66],[.48,.7],[.66,.22],[.8,.42],[1,.86]];
export function roll(p,k){let i=1;while(HY[i][0]<k&&i<HY.length-1)i++;const y=mix(HY[i-1][1],HY[i][1],ease((k-HY[i-1][0])/(HY[i][0]-HY[i-1][0]))),a=ease((k-.02)/.84)*2*PI,q=ease(k/.16)*(1-ease((k-.72)/.24)),s=Math.sin(a),c=Math.cos(a),g=ease((k-.68)/.14),e=1-ease(k/.13);
  p[HIP]=0;p[HIP+1]=y;p[HIP+2]=0;p[BODY]=a;p[BODY+1]=.35*q;p[BODY+2]=-.25*q;p[SPINE]=1.15*q;p[SPINE+1]=p[SPINE+2]=0;p[HEAD]=a+1.35*q;p[HEAD+1]=p[HEAD+2]=0;
  for(let i=0;i<2;i++){const m=i?-1:1,o=i*3,set=(A,x,Y,Z)=>{p[A+o]=x;p[A+o+1]=Y*c-Z*s;p[A+o+2]=Y*s+Z*c};set(HAND,m*.2,.0,.4);p[HAND+o+1]+=y;const rd=ease(k/.1)*(1-ease((k-.3)/.1));p[HAND+o+1]=mix(p[HAND+o+1],.09,rd);p[HAND+o+2]=mix(p[HAND+o+2],.42-k*.6,rd);
    set(FOOT,m*.13,-.36,.26);p[FOOT+o+1]=Math.max(.1,mix(p[FOOT+o+1]+y,.102,Math.max(g,e)));p[FOOT+o+2]=mix(p[FOOT+o+2],m*.05-.02,Math.max(g,e));set(KNEE,m*.3,.25,1);set(ELB,m*.7,-.7,.1);set(FING,-m*.4,-.5,.7);set(PALM,-m*.6,-.2,-.6);if(rd>.5){p[FING+o]=0;p[FING+o+1]=0;p[FING+o+2]=1;p[PALM+o]=0;p[PALM+o+1]=-1;p[PALM+o+2]=0}
    p[GRIP+i]=.35;p[CLAV+i]=0;p[FP+i]=mix(a+.5,2*PI,g)-2*PI*(k>.5?1:0);p[FY+i]=0;p[TOE+i]=g;p[CHEST+i]=0}if(k<=.5)for(const i of[0,1])p[FP+i]=Math.min(p[FP+i],PI)}
export const getUp=(p,k)=>play(UP,k,p);
// the recorded ones. flat: he stays on his back at the end; back: he went off backwards
export function rollC(C,p,k,flat,back){if(back&&C.has('knock'))C.at('knock',.12+k*.7,p);else C.at('roll',flat?.25+k*.5:.4+k*.88,p)}
export const upC=(C,p,k)=>C.at('getup',.14+k*1.26,p);
