// The look of vehicles: paint, liveries worked out in the shader (sharp at any distance, no pictures), age, words and pictures from one shared sheet.
// Used by traffic (one instance after another) and by the player's own vehicle (SOLO: the same numbers as uniforms).
// va = [age 0..1, seed 0..1, packed numbers, bits of the options that are fitted]
import * as THREE from 'three';
import {ROUTES,COMPANY,SLOGAN,FIXED} from './names.js';
import {lend} from './slim.js';
import {lampU,LAMP_F,LAMP_USE,UNPACK,SL_V,offGlass} from './lampglass.js';
const lin=h=>[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});
// second and third colours: 0 white 1 black 2 red 3 orange 4 yellow 5 green 6 teal 7 sky 8 blue 9 navy 10 purple 11 pink 12 cream 13 silver 14 maroon 15 grey
export const PAL=['#f4f3ee','#141416','#c4161c','#ee6a10','#f5c21a','#0f8a4b','#0e9c97','#3aa0dc','#1551a8','#10255c','#5a2a8c','#e2347e','#f3e4c0','#b9bdc2','#6e1420','#54585c'].map(lin);
export const P_=['white','black','red','orange','yellow','green','teal','sky','blue','navy','purple','pink','cream','silver','maroon','grey'];
const FX=Object.keys(FIXED);
// the sheet, 2048 x 2048: first cell x,y,w,h, cells in a row, how many, how one is chosen (0 name 1 route 2 by chance 3 the first), kind (0 picture over the paint, 1 words, 2 lit board, 3 painted board, 4 picture)
export const SLOT={name:[0,0,512,64,2,16,0,1],led:[1024,0,512,64,2,16,1,2],board:[1024,0,512,64,2,16,1,3],slogan:[0,512,512,64,2,16,2,1],art:[0,1024,256,256,4,7,2,0],win:[1024,1024,256,256,4,4,2,4],cloth:[1024,1280,256,256,4,3,2,4],sticker:[0,1536,128,128,8,16,2,0],load:[1024,1536,256,256,4,4,3,4],
  sand:[1280,1536,256,256,1,1,3,4],hay:[1536,1536,256,256,1,1,3,4],box:[1792,1536,256,256,1,1,3,4],brick:[1024,1536,256,256,1,1,3,4],tail:[0,1792,512,256,4,4,2,0],tarp:[1024,1280,256,256,1,1,3,4],seat:[1280,1280,256,256,1,1,3,4],check:[1536,1280,256,256,1,1,3,4],marks:[1792,1280,256,256,1,1,3,0],nep:[768,1280,128,128,2,3,2,0],learn:[896,1408,128,128,1,1,3,0]};
FX.forEach((k,i)=>SLOT[k]=[1024+(i%4)*256,512+(i>>2)*64,256,64,1,1,3,1]);
// hand-painted boards and borders of trucks, mesh and slats of grilles, a lamp behind glass, painted eyes, the words at the back. Always after the words above: the models know the cells by number
export const MORE={panel:[1024,768,256,192,4,4,2,4],band:[1024,960,256,64,2,2,2,4],panel2:[1024,768,256,192,4,4,2,4],band2:[1024,960,256,64,2,2,2,4],gril:[1536,960,128,64,1,1,3,4],lens:[1664,960,128,64,1,1,3,4],louv:[1792,960,256,64,1,1,3,4],eye:[0,1024,256,256,1,1,3,0],horn:[512,576,512,64,1,1,3,1]};Object.assign(SLOT,MORE);
export const SLOTS=Object.keys(SLOT),slotNo=n=>200+SLOTS.indexOf(n);
export const uni=()=>U;
const U={sheet:{value:null},pal:{value:PAL.map(c=>new THREE.Vector3(...c))},slA:{value:SLOTS.map(k=>new THREE.Vector4(SLOT[k][0]/2048,SLOT[k][1]/2048,SLOT[k][2]/2048,SLOT[k][3]/2048))},slB:{value:SLOTS.map(k=>new THREE.Vector4(...SLOT[k].slice(4)))},nite:{value:0},cars:{value:null}};
const n=SLOTS.length;
export const VERT=`attribute vec4 PCOL,PVT;
#ifdef SOLO
uniform vec4 uPt,uVa;uniform vec3 uDim;const float fade=1.;
#else
attribute vec4 paint,va;attribute float fade;attribute vec2 wh;flat varying vec4 vLm;varying vec3 vSl;
${SL_V}
#endif
uniform vec4 PARK;uniform vec3 pal[16];uniform vec4 slA[${n}],slB[${n}];varying float vF;varying vec4 vC;varying vec3 vT,vPt,vP3,vN3;varying vec2 vU,vLv;flat varying vec4 vS,vI;flat varying vec3 vB,vD;flat varying float vMis;
`,VBODY=`
#ifdef SOLO
vec4 pt=uPt,vv=uVa;float rq=floor(_crm.a*255.+.5),op=_vt.z;vC=vec4(_crm.rgb,_vt.y/255.);vT=vec3(_vt.x,floor(rq/16.)*17.,mod(rq,16.)*17.);vLv=vec2(position.x/uDim.x+.5,position.y/uDim.y);
#else
vec4 pt=paint,vv=va;float op=vt.w;if(wh.y>0.){float a=pt.w/wh.y,cc=cos(a),ss=sin(a);vec2 q=position.xy-wh;transformed.xy=wh+vec2(q.x*cc+q.y*ss,q.y*cc-q.x*ss);}vC=vcol;vT=vt.xyz;vLv=vec2(wh.x,-wh.y);
#endif
float bits=vv.w;if(op>.5&&mod(floor(bits/exp2(op)),2.)<.5)transformed=vec3(0.);
#ifdef SOLO
if(abs(_vt.y-243.)<.5)transformed+=normalize(normal)*.02;
#else
if(abs(vcol.a*255.-243.)<.5)transformed+=normalize(normal)*.02;   // lettering stands clear of the simpler panes
#endif

#ifdef SOLO
vF=1.;
#else
${UNPACK}vF=fadeF_;vSl=bodyLight((modelMatrix*instanceMatrix*vec4(position,1.)).xyz);vLm=vec4(normalize((modelViewMatrix*instanceMatrix*vec4(1.,0.,0.,0.)).xyz),op>.5?0.:lampF_);   // garlands, tape and stickers do not shine
#endif
vPt=pt.rgb;vU=uv;vP3=position;vN3=normal;vMis=mod(floor(vv.w/65536.),4.);float pk=vv.z;vB=pal[int(mod(pk,16.))];vD=pal[int(mod(floor(pk/16.),16.))];vI=vec4(-1.,mod(floor(pk/256.),8.),vv.y,vv.x);
#if !defined(SOLO)&&defined(USE_INSTANCING)
if(abs(vcol.a*255.-230.)<.5){mat4 mw=modelMatrix*instanceMatrix;vB=((cameraPosition-mw[3].xyz)*mat3(mw))/dot(mw[0].xyz,mw[0].xyz);vD=vec3(mod(floor(vv.w/262144.),4.),0.,0.);}   // glass: where the eye is, who is in
#endif
vS=vec4(0.);
int si=int(vT.x+.5)-200;if(si>=0){vec4 A=slA[si],Q=slB[si];float k=Q.z<.5?mod(floor(pk/32768.),16.):Q.z<1.5?mod(floor(pk/2048.),16.):Q.z<2.5?floor(fract(vv.y*(7.31+float(si)*1.37))*Q.y):0.;k=min(k,Q.y-1.);vS=vec4(A.x+A.z*mod(k,Q.x),A.y+A.w*floor(k/Q.x),A.zw);vI.x=Q.w;}`;
export const FRAG=`precision highp sampler2DArray;
#ifndef SOLO
uniform sampler2DArray tl;
#endif
uniform sampler2D sheet,cars;uniform float nite;varying float vF;varying vec4 vC;varying vec3 vT,vPt,vP3,vN3;varying vec2 vU,vLv;flat varying vec4 vS,vI;flat varying vec3 vB,vD;flat varying float vMis;vec3 lit_;float paint_,dent_;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float bnd(float t,float w,float f){return smoothstep(f,-f,abs(t)-w);}
// x 0 = back .. 1 = front, y 0 = road .. 1 = roof
vec3 livery(vec2 p,float d,float s,vec3 A,vec3 B,vec3 D){vec2 fw=fwidth(p);float f=max(fw.x*.6+fw.y,.002),r=1.-p.x,k=fract(s*13.7);vec3 c=A;
 if(d<.5)return c;
 if(d<1.5){float a=.10+.02*k+.95*pow(max(r-.12,0.),1.55+k*.7),b=a-.075-.10*r;c=mix(c,B,smoothstep(-f,f,a-p.y)*smoothstep(-.005,.005,r-.12));c=mix(c,D,bnd(p.y-a-.035-.03*r,mix(-f,.012+.022*r,smoothstep(.09,.30,r)),f));c=mix(c,A,bnd(p.y-b,.010+.012*r,f)*step(.3,r));c=mix(c,D,bnd(p.y-b+.10*r+.02,.008+.02*r,f)*step(.42,r));}
 else if(d<2.5){float a=.40+.17*sin((p.x*1.15+k*.4)*5.2)*(.55+.45*r);c=mix(c,B,smoothstep(-f,f,a-p.y));c=mix(c,vec3(.86),bnd(p.y-a-.012,.012,f));c=mix(c,D,bnd(p.y-a-.055-.03*sin(p.x*5.),.020,f));}
 else if(d<3.5){float q=r*3.4+(p.y-.4)*(.9+.5*k);for(int i=0;i<5;i++){float w=.24-.042*float(i),m=2.9-float(i)*.36;c=mix(c,i==1||i==3?D:B,bnd(q-m,w*.55,f*3.));}c=mix(c,B,smoothstep(-f,f,.14-p.y));}
 else if(d<4.5){for(int i=0;i<4;i++){float y=.30+.075*float(i)+(.035+.012*float(i))*sin(p.x*(9.+2.*k)+float(i)*.55)+.10*r*float(i);c=mix(c,i%2==0?B:D,bnd(p.y-y,.022,f));}c=mix(c,B,smoothstep(-f,f,.17+.02*sin(p.x*9.)-p.y));}
 else if(d<5.5){for(int i=0;i<6;i++){float g=float(i)/5.,a=.18+.72*g*pow(max(r,0.),1.2)+.05*g;float w=(.035-.012*g)*smoothstep(.02+g*.1,.55+g*.2,r)*(1.-.4*r);c=mix(c,i%2==0?B:D,bnd(p.y-a,w,f));}}
 else if(d<6.5){c=mix(c,B,bnd(p.y-.365,.055,f));c=mix(c,D,bnd(p.y-.365,.028,f));vec2 q=vec2(fract(p.x*24.)-.5,(p.y-.365)*18.);c=mix(c,B,smoothstep(.03,-.03,abs(q.x)+abs(q.y)-.38)*step(fw.x*24.,.5));c=mix(c,B,smoothstep(-f,f,.16-p.y));c=mix(c,D,bnd(p.y-.175,.009,f));}
 else{float a=.40+.012*k;c=mix(c,B,smoothstep(-f,f,a-p.y));c=mix(c,D,bnd(p.y-a-.022,.011,f));}
 return c;}
#ifndef SOLO
float ell(vec3 o,vec3 d,vec3 c,vec3 r){vec3 p=(o-c)/r,q=d/r;float a=dot(q,q),b=dot(p,q),k=b*b-a*(dot(p,p)-1.);if(k<0.)return 1e3;float t=(-b-sqrt(k))/a;return t<0.?1e3:t;}
void body(vec3 o,vec3 d,vec3 h,vec3 shirt,inout float t,inout vec3 c){float a=ell(o,d,h+vec3(.02,.67,0.),vec3(.10,.13,.09)),b=ell(o,d,h+vec3(0.,.28,0.),vec3(.15,.30,.21));if(b<t){t=b;c=shirt*(.55+.45*smoothstep(.0,.5,o.y+d.y*b-h.y));}if(a<t){t=a;vec3 p=o+d*a-h;c=p.y>.73||p.x<-.01?vec3(.02,.017,.015):vec3(.33,.19,.115);}}
// what is seen through a window: seats, the people, the light of the windows on the far side
vec3 cabin(float s){vec3 o=vP3,e=vP3-vB,d=normalize(e);float W=vT.z*.01,sx=vU.x,sy=vU.y,z0=W*.5,top=sy+(W>1.?1.5:.84),u=fract(s*5.1);vec3 up=u<.35?vec3(.13,.13,.14):u<.65?vec3(.25,.19,.13):u<.85?vec3(.05):vec3(.17,.04,.035);
 vec3 g=(mix(vec3(sx-vT.y*.05,sy-.35,-W),vec3(sx+1.1,top,W),step(0.,d))-o)/(d+vec3(1e-5));g=max(g,0.);float t=min(g.x,min(g.y,g.z));vec3 p=o+d*t,c=up*.35;if(t<g.y&&p.y>sy+.24&&p.y<top-.10){float post=smoothstep(.05,.09,abs(fract((p.x-sx)/.95+.3)-.5));c=mix(up*.3,vec3(.135,.155,.165)*(.7+.6*smoothstep(.2,.7,p.y-sy)),t==g.z?1.-(1.-post)*.9:1.);}else if(t==g.y&&d.y>0.)c=vec3(.075);
 for(int i=0;i<3;i++){float x=sx-.14-.8*float(i),q=(x-o.x)/(d.x+1e-5);if(x<sx-vT.y*.05+.1||q<=0.||q>t)continue;p=o+d*q;float y=p.y-sy,z=abs(abs(p.z)-z0);if(y>-.12&&(y<.50&&(z<W*.32||i>0&&W<1.&&abs(p.z)<W-.1)||y<.70&&z<.12)){t=q;c=up*(.25+.75*smoothstep(-.1,.6,y))*(d.x<0.?.8:.5)*(1.-.35*smoothstep(W*.2,W*.32,z));}}
 if(d.y<0.){float q=(sy+.30-o.y)/d.y;vec3 r=o+d*q;if(q>0.&&q<t&&r.x>sx+.50){t=q;p=r;c=mix(up*.25,vec3(.045),.7)*(.7+.5*smoothstep(sx+.5,sx+1.1,r.x));}}   // dashboard, steering wheel 
 {float q=(sx+.42-o.x)/(d.x+1e-5);vec3 r=o+d*q;if(q>0.&&q<t){vec2 w=vec2((r.y-sy-.33)*1.15,r.z-z0);float l=length(w);if(abs(l-.19)<.017||l<.19&&abs(w.x)<.014){t=q;c=vec3(.018);}else if(d.x>0.&&r.y<sy+.30){t=q;c=vec3(.02);}}}
 if(mod(vD.x,2.)>.5){float k=fract(s*61.);vec3 a=k<.3?vec3(.42,.44,.46):k<.55?vec3(.10,.17,.30):k<.75?vec3(.30,.07,.05):vec3(.09,.10,.09);body(o,d,vec3(sx,sy,z0),a,t,c);if(vD.x>1.5){body(o,d,vec3(sx,sy,-z0),a.brg,t,c);if(k>.5)body(o,d,vec3(sx-.8,sy,z0*.8),a.gbr,t,c);}}
 c*=fract(s*77.)<.18?.22:.8;
 if(o.x>sx+.45&&vN3.x>.5&&fract(s*43.)<.55){float g=top-.10-.09*(1.-pow(abs(fract(o.z/W+.5)-.5)*2.,2.)),v=o.y-g;if(W>1.&&abs(v)<.035)c=mix(vec3(.75,.25,.01),vec3(.80,.52,.03),step(.5,fract(o.z*9.)))*(.7+.3*cos(o.z*170.));}   // flowers across the inside of the windscreen
 return mix(vec3(.05),c,smoothstep(70.,35.,length(e)));}
#endif
vec3 suit(inout float rg,inout float mt){vec3 b=vC.rgb*vC.rgb;float cd=vC.a*255.,age=vI.w,sd=vI.z;int Lr=int(vT.x+.5);float vC_=1.;bool sh=Lr>=200,car_=Lr==199;vec3 tx=vec3(1.),ao=b;vec2 ct=car_?vec2(texture2D(cars,vU*vec2(1.,.5)).r,texture2D(cars,vU*vec2(1.,.5)+vec2(0.,.5)).r):vec2(1.);if(car_){ao*=ct.x*ct.x;b*=ct.x*ct.x;if(cd>235.&&cd<247.&&ct.y<.75){vC_=0.;rg=ct.y<.3?55.:170.;mt=ct.y<.3?215.:0.;}}lit_=vec3(0.);paint_=0.;dent_=0.;
#ifndef SOLO
 if(abs(cd-230.)<.5){rg=16.;mt=0.;return mix(cabin(sd),vec3(.27,.22,.165),.05+.22*age);}
 if(Lr>0&&!sh&&!car_)tx=texture(tl,vec3(vU,float(Lr-1))).rgb;
#endif
 if(vC_<.5){}else if(sh||abs(cd-244.)<.5){b=ao*livery(vLv,vI.y,sd,vPt,vB,vD);paint_=1.;}
 else if(abs(cd-245.)<.5){
b=ao*vPt;paint_=1.;}else if(abs(cd-240.)<.5){b=ao*vB;paint_=1.;}else if(abs(cd-236.)<.5){b=ao*vD;paint_=1.;}
 else if(vC.a>.97&&Lr>0&&!car_&&vPt.r>=0.&&(vC.a>.998||vC.a<.985)){float mx=max(tx.r,max(tx.g,tx.b)),mn=min(tx.r,min(tx.g,tx.b)),k=smoothstep(.25,.5,(mx-mn)/max(mx,.02))*smoothstep(.02,.08,mx);if(vC.a<.985)k=smoothstep(.02,.06,tx.g-tx.r);if(vC.a<.978)k=smoothstep(.0,.03,tx.b-tx.r);/* 249: only what is blue */if(vC.a<.9745)k=(1.-smoothstep(.1,.2,(mx-mn)/max(mx,.001)))*smoothstep(.016,.022,mx)*(1.-smoothstep(.06,.08,mx));/* 248: the dark grey panels of a motorbike, its stripes stay */tx=mix(tx,vC.a<.9745?vPt:vPt*(mx*1.5+.1),k);paint_=k;}
 else if(vC.a>.98&&vPt.r>=0.){b=vPt;paint_=1.;}
 else if(Lr>0&&!sh&&!car_)paint_=.6;
 if(sh){vec2 e=vec2(.5)/vec2(textureSize(sheet,0));vec4 t=texture2D(sheet,vS.xy+clamp(vU*vS.zw,e,vS.zw-e));float m=vI.x;float lA=dot(abs(cd-243.)<.5?vPt:b,vec3(.3,.6,.1)),ol=lA>.32?step(.35,fract(sd*31.)):1.;if(abs(cd-243.)<.5&&(m<.5?t.a:max(t.r,t.g*ol))<.32)discard;
  if(m<.5)b=mix(b,ao*t.rgb/max(t.a,.01),t.a);else if(m<1.5){vec3 w=lA>.32?(dot(vB,vec3(.3,.6,.1))>.13?(fract(sd*13.)<.5?vec3(.42,.012,.012):vec3(.012,.03,.16)):vB):(sd>.5?vec3(.9,.88,.8):vec3(.92,.62,.05)),o=lA>.32?vec3(.9):vec3(.02);b=mix(mix(b,ao*o,t.g*ol),ao*w,t.r);}
  else if(m<2.5){vec3 c=fract(sd*9.7)<.6?vec3(1.,.42,.03):fract(sd*9.7)<.8?vec3(1.,.08,.04):vec3(.75,.95,1.);vec2 g=fract(vU*vec2(192.,24.))-.5;float dots=mix(1.,smoothstep(.5,.2,length(g)),smoothstep(.55,.2,fwidth(vU.x)*192.));b=vec3(.012)+c*t.r*.3;lit_=c*t.r*dots*(1.4+1.2*nite);paint_=0.;rg=.25;}
  else if(m<3.5){float z=fract(sd*5.3);vec3 g=z<.4?vec3(.55,.02,.02):z<.65?vec3(.02,.06,.25):z<.85?vec3(.85,.62,.05):vec3(.85),c=z<.65?vec3(.92):z<.85?vec3(.45,.01,.01):vec3(.03,.08,.35);b=ao*mix(g,c,t.r);paint_=.6;}
  else{b=ao*t.rgb;paint_=0.;}}
 vec3 P=vP3,sq=vec3(sd*31.,sd*17.,sd*9.);float w1=vn(P*1.7+sq),w2=vn(P*8.+sq),nz=(w1*.65+w2*.35)*2.-1.;
 if(paint_>.4){
  if(vMis>.5&&abs(vN3.z)>.5&&(vN3.z>0.)==(fract(sd*17.)>.5)){float a=vMis<1.5?-.33:1.15,z=vMis<1.5?.64:2.15,y0=vMis<1.5?.22:.4,y1=vMis<1.5?1.02:1.1;if(P.x>a&&P.x<z&&P.y>y0&&P.y<y1){vec3 q=fract(sd*23.)<.45?vec3(.23,.235,.24):fract(sd*23.)<.75?vD:vB;/* round corners and the gap round the door, not a bare rectangle */vec2 oh=vec2(z-a,y1-y0)*.5,od=abs(P.xy-vec2(a+z,y0+y1)*.5)-oh+.11;float of=length(max(od,0.))+min(max(od.x,od.y),0.)-.11,ow=max(fwidth(P.y),.004);b=mix(b,q,.95*smoothstep(ow,-ow,of+.012));b*=1.-.6*smoothstep(.012+ow,.003,abs(of+.012));rg=max(rg,150.*step(of,-.012));}}
  float fd=smoothstep(.38,.95,age),l=dot(b,vec3(.3,.6,.1));b=mix(b,mix(vec3(l),b,.62)*.86+.03,fd*clamp(.78+.35*nz,0.,1.));rg=mix(rg*(age<.18?.55:1.),150.,fd);mt*=1.-fd;
  float ru=smoothstep(.60,1.,age),lo=smoothstep(1.0,.15,P.y);float rn=(w1*.45+w2*.35+.20*vn(P*31.+sq))*(.72+.55*lo)+.10*ru*lo,rk=ru*smoothstep(.62,.80,rn);b=mix(b,b*vec3(.80,.60,.44),ru*smoothstep(.46,.70,rn)*.75);b=mix(b,mix(vec3(.115,.034,.012),vec3(.045,.018,.010),smoothstep(.5,.62,w2)),rk);rg=mix(rg,235.,rk);mt*=1.-rk;dent_=smoothstep(.55,1.,age)*(1.-rk*.5);}
 if(abs(vC.a-.996)<.0015&&dot(vNormal,vViewPosition)<-.02)b=vec3(.035,.034,.032);   // the inside of the metal is not painted
 b*=tx;vec3 mud=vec3(.27,.22,.165)*mix(.42,1.,smoothstep(.0,.14,dot(b,vec3(.3,.6,.1))));if(rg<30.&&mt>50.)b=mix(b,mud,.07*age);else{b=mix(b,mud,(.05+.52*age)*smoothstep(.55+.75*age,.08,P.y+.14*nz));b=mix(b,mud,.27*smoothstep(.18,.9,age)*(.6+.5*nz)*smoothstep(-.2,.9,vN3.y+.35));rg=mix(rg,215.,.55*age*smoothstep(.9,.2,P.y));}
 return b;}
`;
const V0=s=>s.replace('PCOL,PVT','vcol,vt');
export function dressShader(s,solo,extra){Object.assign(s.uniforms,U,extra,solo?null:lampU());
  s.vertexShader=(solo?'#define SOLO\n':'')+s.vertexShader.replace('#include <common>','#include <common>\n'+(solo?VERT.replace('PCOL,PVT','_crm,_vt'):V0(VERT))).replace('#include <begin_vertex>','#include <begin_vertex>\n{'+VBODY+'}');
  s.fragmentShader=(solo?'#define SOLO\n':'')+s.fragmentShader.replace('void main() {',FRAG+(solo?'':'#define LAMP_BAD (fract(vI.z*7.3)>.45?.3:0.)\n#define LAMP_AGE vI.w\n#define LAMP_CAR 1.\n'+LAMP_F)+'\nvoid main() {').replace('#include <color_fragment>',`if(vF<.99){float dt_=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));if(vF<-.5?dt_<vF+2.:dt_>=vF)discard;}float rg_=vT.y,mt_=vT.z;diffuseColor.rgb${solo?'*':''}=suit(rg_,mt_);`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=max(rg_/255.,.045);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mt_/255.;')
    .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(dent_>.01){vec3 q=vec3(sin(vP3.x*5.3+vI.z*50.)*sin(vP3.y*7.1),sin(vP3.y*6.7+vI.z*20.)*sin(vP3.z*5.9),sin(vP3.z*6.1)*sin(vP3.x*7.7+vI.z*70.));normal=normalize(normal+dent_*.13*q);}')
    .replace('#include <emissivemap_fragment>',(solo?'#include <emissivemap_fragment>':LAMP_USE.replace('LAMP_P','vP3')+';')+'\ntotalEmissiveRadiance+=lit_;').replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(2.2));')}
// numbers of one vehicle's look as the shader wants them
export const pack=l=>l.b+16*l.c+256*l.d+2048*l.route+32768*l.name;
// the player's own: a material of its own, whose numbers are changed when he takes another one
export function soloMat(dim){const u={uPt:{value:new THREE.Vector4(.5,.5,.5,0)},uVa:{value:new THREE.Vector4(.2,.3,0,65535)},uDim:{value:new THREE.Vector3(...dim)}},m=new THREE.MeshStandardMaterial({roughness:1,metalness:1,envMapIntensity:1.1,side:THREE.DoubleSide});m.name='suit';m.userData.u=u;m.onBeforeCompile=s=>dressShader(s,true,u);m.customProgramCacheKey=()=>'suit1';return m}
// ---- the sheet: painted pictures from the file, words written here from the lists in names.js
export async function sheet(low,bitmap){const S=low?1024:2048,k=S/2048,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d');if(bitmap)g.drawImage(bitmap,0,0,S,S);bitmap?.close?.();g.setTransform(k,0,0,k,0,0);
  const F="Yatra,Mukta,'Kohinoor Devanagari','Noto Sans Devanagari','Nirmala UI',system-ui,sans-serif";try{await document.fonts.load('40px Yatra','गल्ली')}catch{}
  // red = the letters, green = their outline and shadow. A word is centred by its ink, and smaller if its vowel signs would run out of the cell
  const word=(t,x,y,w,h,o)=>{g.save();g.beginPath();g.rect(x+1,y+1,w-2,h-2);g.clip();g.clearRect(x,y,w,h);g.fillStyle='#000';g.fillRect(x,y,w,h);const s=h*(o.s||.74);g.font=`${s}px ${F}`;g.textAlign='center';g.textBaseline='middle';const M=g.measureText(t),m=M.width,A=M.actualBoundingBoxAscent,D=M.actualBoundingBoxDescent,e=o.flat?3:s*.085+2,f=(w-14)/m,z=Math.min(1,(h-2*e)/(A+D),f/.7);g.translate(x+w/2,y+h/2+(A-D)/2*z);g.scale(Math.min(1.35*z,f),z);g.lineJoin='round';if(!o.flat){g.strokeStyle='#0f0';g.lineWidth=s*.17;g.strokeText(t,0,0);g.globalCompositeOperation='source-over'}g.fillStyle=o.flat?'#f00':'#f00';g.fillText(t,0,0);g.restore()};
  const grid=(L,s,f,o={})=>L.forEach((t,i)=>{const q=SLOT[s];word(f?f(t):t,q[0]+i%q[4]*q[2],q[1]+(i/q[4]|0)*q[3],q[2],q[3],o)});
  grid(COMPANY,'name');grid(ROUTES,'board',r=>r.b?`${r.a} – ${r.b}`:r.a,{flat:1,s:.8});grid(SLOGAN,'slogan');for(const k of FX){const q=SLOT[k];word(FIXED[k],q[0],q[1],q[2],q[3],{})}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=low?4:8;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;U.sheet.value=t;t.onUpdate=()=>{if(t.source.data===c&&!t.kept){t.onUpdate=null;setTimeout(()=>{t.source.data={width:S,height:S,data:null,lent:true};c.width=c.height=0},0)}};return t}

// the file keeps its corners as whole numbers in a frame of its own; the look needs metres
// a model of several pieces has its scale on the group above them
export function allMetres(r,car){const up=new Set,L=[];r.updateMatrixWorld(true);r.traverse(o=>o.isMesh&&L.push(o));for(const o of L){const u=o.parent;if(u&&u!==r&&u.children.every(c=>c.isMesh)&&Math.abs(u.scale.x-1)>1e-9){u.updateMatrix();o.updateMatrix();o.matrix.premultiply(u.matrix);o.matrix.decompose(o.position,o.quaternion,o.scale);up.add(u)}}for(const u of up){u.position.set(0,0,0);u.quaternion.identity();u.scale.set(1,1,1);u.updateMatrix()}L.forEach(metres);return offGlass(r,car)}
export function metres(o){const g=o.geometry,p=g.attributes.position,m=g.attributes.normal,n=p.count,P=new Float32Array(n*3),N=new Int8Array(n*4),v=new THREE.Vector3,x=new THREE.Matrix3;o.updateMatrix();x.getNormalMatrix(o.matrix);for(let i=0;i<n;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrix).toArray(P,i*3);v.fromBufferAttribute(m,i).applyMatrix3(x).normalize();N[i*4]=v.x*127;N[i*4+1]=v.y*127;N[i*4+2]=v.z*127}g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,4,true));for(const k of['uv','_crm','_vt']){const a=g.attributes[k];if(a?.isInterleavedBufferAttribute){const T=a.data.array.constructor,A=new T(n*a.itemSize);for(let i=0;i<n;i++)for(let c=0;c<a.itemSize;c++)A[i*a.itemSize+c]=a.data.array[i*a.data.stride+a.offset+c];g.setAttribute(k,new THREE.BufferAttribute(A,a.itemSize,a.normalized))}}o.position.set(0,0,0);o.quaternion.identity();o.scale.set(1,1,1);o.updateMatrix();g.boundingSphere=g.boundingBox=null;return o}

// shade and kind (paint, dull, metal) of the reworked cars: one grey picture with the two halves under each other, given to the graphics card as it is, one byte a point
// The game fetches it in parts, each with the first car that needs it: a whole one takes 24 MB for a moment on a phone.
export const CELL={Compact:0,Hatch:1,Sedan:2,Wagon:3,VanHire:4,Mpv:4,PickupD:5,Suv:6,Jeep:7};const cells=new Map;
export const carCell=(R,name,low)=>{const i=CELL[name];return i===undefined?null:Promise.all([part(R,'w',low),part(R,i,low)])};   // w = wheels and lamps, for all
function part(R,i,low){let p=cells.get(i);if(!p)cells.set(i,p=(async()=>{const L=low?768:1024,H=L/2,w=i==='w'?L*2:L,x=i==='w'?0:i%2*L,y=i==='w'?H*4:(i>>1)*H;let t=U.cars.value;
  if(!t){t=U.cars.value=new THREE.DataTexture(null,L*2,L*5,THREE.RedFormat,THREE.UnsignedByteType,undefined,undefined,undefined,THREE.LinearFilter,THREE.LinearMipmapLinearFilter,low?4:8);t.source.dataReady=false;t.generateMipmaps=true;t.unpackAlignment=1;t.needsUpdate=true}
  const b=await createImageBitmap(await(await fetch(`data/car/t${i}${low?'_s':''}.webp`)).blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'}),q=new THREE.Texture(b);for(const k of[0,1])R.copyTextureToTexture(q,t,new THREE.Box2(new THREE.Vector2(0,k*H),new THREE.Vector2(w,k*H+H)),new THREE.Vector2(x,y+k*L*2.5));b.close()})().catch(e=>{cells.delete(i);throw e}));return p}
export async function carSheet(url,low){const b=await createImageBitmap(await(await fetch(url)).blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'}),t=new THREE.Texture(b,undefined,undefined,undefined,THREE.LinearFilter,THREE.LinearMipmapLinearFilter,THREE.RedFormat);t.flipY=false;t.generateMipmaps=true;t.anisotropy=low?4:8;t.unpackAlignment=1;t.needsUpdate=true;U.cars.value=lend(t);return t}
