// Boards of the made-up shops, billboards and painted adverts: each is put together in the shader from a name, a trade, a line, a picture, colours and a style.
// Words and pictures: tools/bake_boards.mjs from docs/boards.json. One board is four corners with three numbers: name, kind, look (style 0-7 | colours 0-7 <<3 | chance <<6).
// The rule that keeps equal boards apart: the map is laid out in squares of 5 x 5 tiles; each of the 25 tiles has its own share of the names, so the next equal board is 4 tiles (512 m) away,
// less what a long house reaches out of its tile (up to 110 m). For adverts of the street life, which stay inside their tile, squares of 4 x 4 do.
import {COUNT as N,K,COL} from './boards_data.js';
export const UP=N.shops,AD=UP+N.upper,NOTE=AD+N.products,END=NOTE+N.notices;
export const goodsOf=kind=>K[kind][0];
// what the open shop under a board of this trade shows (kinds of src/shopfronts.js), finer than the goods above; -1 stays shut
const WARE={5:16,6:24,7:16,13:21,14:21,25:27,27:19,28:26,29:27,33:26,38:22,39:22,40:22,41:22,44:18,45:18,46:18,47:18,48:18,49:23,50:18,51:18,52:18,56:23,59:24,63:17,66:20,69:27,74:25};
export const wares=trade=>WARE[trade]??K[trade][0];
// picks boards for one tile. part 0 = the houses (worker), 1 = the street life: they share out the painted adverts
export class Boards{
  constructor(tx,tz,part=0){const m=v=>(v%5+5)%5;this.c=m(tx)+m(tz)*5;this.d=(tx&3)+(tz&3)*4;this.part=part;this.n=new Uint8Array(256);this.used=new Set;this.real=new Set([-1]);this.o=((tx*31+tz*17)%N.products+N.products)%N.products;this.a=0;this.m=0}
  // the next free name for this kind of shop, or -1. Of the 10 names of a trade the houses have the first 8 (upper floors: 4), the street life the others
  name(k){const h=k<UP?8:4,e=this.part?10:h;for(let j=this.n[k]||(this.part?h:0);j<e;j++){const v=this.c+25*j+k*37&255;if(this.used.has(v)&&j<e-1)continue;this.n[k]=j+1;this.used.add(v);return v}return -1}
  // a shop: r = chance 0..1, main = beside a wide road; goods, ware = only shops that sell this (null when all of them have their names already)
  shop(r,main,goods,ware){const w=k=>ware!==undefined?+(wares(k)===ware):goods===undefined?K[k][main?3:2]:+(K[k][0]===goods),e=this.part?10:8;let s=0;for(let k=0;k<UP;k++)if(this.n[k]<e)s+=w(k);if(!s)return null;let t=r*s,k=0;for(;k<UP-1;k++)if(this.n[k]<e&&(t-=w(k))<0)break;const v=this.name(k);return v<0?null:[v,k]}
  upper(r){const k=UP+(r*N.upper|0),v=this.name(k);return v<0?null:[v,k]}
  // an advert: brand + product, now and then a notice (festival, health, places to see)
  ad(){if(this.part&&this.a%3===2||this.a>=N.products){const i=this.d+16*this.m;if(this.part&&i<N.notices){this.m++;this.a++;return[0,NOTE+i]}}
    if(this.a>=N.products)return null;const i=(this.o+7*this.a+20*this.part)%N.products;this.a++;return[((this.part?25+this.d:this.c)+i*7)%N.brands,AD+i]}
}
// the look of a shop board by chance: flex print, painted tin, old paint, glowing box, single letters, hand-written
export const look=(r,colours,extra)=>(r<.42?0:r<.55?1:r<.67?2:r<.80?3:r<.91?4:5)|(colours*8&7)<<3|(extra*4&3)<<6;
export const PAINT=1,OLD=2,SHUT=6,PRINT=7;
// middle colour of a board, for the shine on wet roads: 0xrrggbb
export const tint=(kind,lk)=>{const c=COL[K[kind][1]*8+(lk>>3&7)],m=(a,b)=>a*.72+b*.28|0;return m(c[0]>>16,c[1]>>16)<<16|m(c[0]>>8&255,c[1]>>8&255)<<8|m(c[0]&255,c[1]&255)};
// width : height in one byte, 60..250 = 0.05..9.6; as the alpha of the corner colour it also says "this is a made-up board"
export const shape=a=>Math.max(61,Math.min(250,Math.round(60+a*20)));
export const isBoard=a=>a>=60&&a<=250;
export const uniforms=()=>({bdT:{value:null},bdW:{value:null},bdP:{value:null},bdOn:{value:0}});
// bdMake(id, width : height, place 0..1 (0,0 = top left), its two changes per pixel) -> colour (linear), cover. bdGl = gloss, bdLi = light of its own after dark
export const GLSL=`uniform highp sampler2D bdT;uniform sampler2D bdW,bdP;uniform float bdOn;float bdGl=0.,bdLi=0.;
vec4 bdt(int i){return texelFetch(bdT,ivec2(i&255,i>>8),0);}
float bdh(vec3 k,float n){return fract(sin(dot(k,vec3(12.99,78.23,37.72))+n*4.137)*4375.85);}
float bdq(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float bdn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(bdq(i),bdq(i+vec2(1,0)),f.x),mix(bdq(i+vec2(0,1)),bdq(i+vec2(1,1)),f.x),f.y);}
// a line of one or two words round (c.x,c.y), h high and at most w wide: how far inside the letters (texels), and texels per pixel
vec2 bdr(vec2 p,vec2 gx,vec2 gy,int a,int b,vec2 c,float h,float w){vec4 A=a<0?vec4(0):bdt(a),B=b<0?vec4(0):bdt(b);float H=max(max(A.w,B.w),1.),g=A.z>0.&&B.z>0.?-2.:0.,L=max(A.z+B.z+g,1.),s=h/H,k=min(1.,w/(L*s));vec2 z=vec2(s*k,s*min(1.,k/.68)),q=(p-c)/z+vec2(L,H)*.5;
 if(q.y<.5||q.y>H-.5||q.x<.5||q.x>L-.5)return vec2(-9.,1.);if(A.z>0.&&q.x>A.z+g*.5){q.x-=A.z+g;A=B;}else if(A.z<=0.)A=B;q.x=clamp(q.x,.5,A.z-.5);
 vec2 X=gx/z,Y=gy/z,S=vec2(2048.,4096.);return vec2((textureGrad(bdW,(A.xy+q)/S,X/S,Y/S).r-.5)*10.,max(length(X),length(Y)));}
// a telephone number. 071-0xxxxx: made up, nobody has one like that
vec2 bdd(vec2 p,vec2 gx,vec2 gy,vec3 k,vec2 c,float h,float w){vec4 A=bdt(1280);float s=h/max(A.w,1.),m=min(1.,w/(200.*s));vec2 z=vec2(s*m,s*min(1.,m/.7)),q=(p-c)/z+vec2(100.,A.w*.5);if(q.x<0.||q.x>=200.||q.y<.5||q.y>A.w-.5)return vec2(-9.,1.);float j=floor(q.x/20.),n=j==1.?7.:j==2.?1.:j==3.?10.:j<5.?0.:floor(bdh(k,j+20.)*9.99);
 vec2 X=gx/z,Y=gy/z,S=vec2(2048.,4096.);return vec2((textureGrad(bdW,(A.xy+vec2(6.+n*20.+q.x-j*20.,q.y))/S,X/S,Y/S).r-.5)*10.,max(length(X),length(Y)));}
float bdc(vec2 d,float b){return clamp((d.x+b)/max(d.y,.55)+.5,0.,1.);}
vec4 bdi(vec2 p,vec2 gx,vec2 gy,int n,vec2 c,float s){vec2 q=(p-c)/s+.5;if(q.x<.01||q.x>.99||q.y<.01||q.y>.99)return vec4(0);vec2 S=s*vec2(8.,9.);return textureGrad(bdP,(vec2(n&7,n>>3)+q)/vec2(8.,9.),gx/S,gy/S);}
vec4 bdMake(vec3 id,float asp,vec2 uv,vec2 ux,vec2 uy){
 if(bdOn<.5)return vec4(.55,.49,.39,1.);
 asp=floor(asp*20.+.5)*.05+.001;   // the same for every pixel: a board exactly at a limit between two layouts would show both
 vec2 m=vec2(asp,1.),p=uv*m,gx=ux*m,gy=uy*m;
 if(asp<.5){p=vec2(1.-uv.y,uv.x*asp)/asp;gx=vec2(-ux.y,ux.x*asp)/asp;gy=vec2(-uy.y,uy.x*asp)/asp;asp=1./asp;}   // tall and narrow: written upwards
 int nm=int(id.x+.5),kd=int(id.y+.5),sd=int(id.z+.5),st=sd&7;vec4 K=bdt(1536+kd);int ty=int(K.y),pc=int(K.x),pb=2048+(int(K.z)*8+((sd>>3)&7))*4,a=ty==0?nm:ty==1?1312+nm:-1,e=ty==0?256+nm:ty==1?1376+nm:-1,b=512+kd,be=768+kd,su=1024+kd;
 vec3 g=vec3(2.2),c0=pow(bdt(pb).rgb/255.,g),c1=pow(bdt(pb+1).rgb/255.,g),c2=pow(bdt(pb+2).rgb/255.,g),c3=pow(bdt(pb+3).rgb/255.,g),col;
 float h1=bdh(id,1.),h2=bdh(id,2.),h3=bdh(id,3.),h4=bdh(id,4.),h5=bdh(id,5.),fw=max(length(gx),length(gy)),al=1.;vec2 T,U=vec2(-9.,1.);
 if(st==6){ // written on a shutter with a brush
  vec3 ink=h1<.45?vec3(.78,.76,.68):h1<.75?vec3(.80,.56,.08):h1<.9?vec3(.80,.66,.30):vec3(.62,.78,.80);   // pale paint with a dark edge: can be read on a shutter of any colour
  p.y+=.012*sin(p.x*7.+h2*6.);T=bdr(p,gx,gy,a,b,vec2(asp*.5,.36),.62,asp*.94);U=bdd(p,gx,gy,id,vec2(asp*.5,.78),.36,asp*.7);float in1=max(bdc(T,-.1),bdc(U,-.1)),rim=max(bdc(T,1.5),bdc(U,1.1));al=max(in1,rim*.72)*(.68+.32*smoothstep(.25,.55,bdn(p*9.+id.xy)));bdLi=.12;bdGl=0.;return vec4(mix(ink*.05,ink,in1),al);}
 if(ty==0){
  int ly=int(h1*7.);bool wide=asp>4.2,ic=wide&&(ly==2||ly==3||ly==5),ir=wide&&ly==5,tel=ly==4&&asp>5.4;float l=ic?1.06:.12,r=asp-(ir?1.06:tel?2.15:.12),x=(l+r)*.5,w=r-l;
  col=st==0||st==3?mix(c0,c1,h2<.6?p.y:uv.x):c0;if(st==4){col=c0*.3+.006;col*=.86+.14*step(.03,fract(p.x*.8));}
  if(st==0&&h4<.35)col=mix(col,c1*.6,smoothstep(0.,fw,p.x-asp*.72+p.y*.6));if(st==0&&h4>.72)col=mix(col,c3,smoothstep(0.,fw,p.y-.93));
  if(st==5)p+=.012*vec2(sin(p.y*11.+h2*9.),sin(p.x*5.+h3*9.));
  float B=st==5?-.35:h5<.3?-.45:h5>.7?.5:0.;int two=ly==3?su:-1;
  if(ly==1){T=bdr(p,gx,gy,e,be,vec2(x,.34),.74,w);U=bdr(p,gx,gy,a,b,vec2(x,.76),.54,w*.8);}
  else if(ly==6)T=bdr(p,gx,gy,a,b,vec2(x,.47),1.06,w);
  else{T=bdr(p,gx,gy,a,b,vec2(x,.38),.84,w);U=two>=0?bdr(p,gx,gy,two,-1,vec2(x,.81),.46,w*.86):bdr(p,gx,gy,e,be,vec2(x,.82),.42,w*.9);}
  if(tel){float q=smoothstep(0.,fw,p.x-asp+2.03);col=mix(col,c2,q);vec2 V=bdr(p,gx,gy,1281,-1,vec2(asp-1.02,.28),.46,1.8),D=bdd(p,gx,gy,id,vec2(asp-1.02,.68),.52,1.86);col=mix(col,c0,q*max(bdc(V,.2),bdc(D,.2)));}
  if(st==4){if(dot(c2,vec3(.33))<.3)c2=h5<.5?vec3(.80,.52,.13):vec3(.82);if(dot(c3,vec3(.33))<.25)c3=vec3(.62);vec2 o=vec2(.022,.035),S=bdr(p-o,gx,gy,ly==1?e:a,ly==1?be:b,vec2(x,ly==1?.34:ly==6?.47:.38),ly==1?.74:ly==6?1.06:.84,w);col*=1.-.75*bdc(S,1.);c2=mix(c2,vec3(1.),.25)*(.72+.5*smoothstep(.75,.1,p.y));}
  if(st==0&&h3<.45&&dot(c2,vec3(.33))>.3)col=mix(col,c1*.2,bdc(T,2.1));
  col=mix(col,c3,bdc(U,.1));col=mix(col,c2,bdc(T,B));
  if(ic||ir){vec2 c=vec2(ir&&p.x>asp*.5?asp-.56:.56,.5);{col=mix(col,vec3(.86),smoothstep(fw,0.,length(p-c)-.43));vec4 q=bdi(p,gx,gy,pc,c,.66);col=mix(col,q.rgb,q.a);}}
  if((st==1||st==5)&&h4<.6){vec2 q=min(p,vec2(asp,1.)-p);float d=abs(min(q.x,q.y)-.065)-.014;col=mix(col,c3,smoothstep(fw,0.,d));}
 }else{
  vec2 c=vec2(asp*.5,.5);col=mix(c0,c1,clamp(uv.x*.6+p.y*.4,0.,1.));if(h2<.35&&st>2){float s=fract(atan(p.y-1.1,p.x-asp*.3)*3.5);col=mix(col,c1*1.12+.02,smoothstep(.0,.06,s)*smoothstep(.56,.5,s));}
  float s;vec4 I;vec2 E;float sb=.17;
  if(asp>=3.){s=.86;float side=h1<.5?.52:asp-.52,l=h1<.5?1.05:.1,w=asp-1.15;T=bdr(p,gx,gy,a,b,vec2(l+w*.5,.33),.78,w);U=bdr(p,gx,gy,su,-1,vec2(l+w*.5,.78),.44,w*.94);c=vec2(side,.5);E=vec2(-9.,1.);sb=0.;}
  else if(asp>=1.5){s=.74;float cx=h1<.5?.44:asp-.44,l=h1<.5?.84:.06,w=asp-.9;c=vec2(cx,.42);
   if(ty==1){T=bdr(p,gx,gy,a,-1,vec2(l+w*.5,.235),.47,w);U=bdr(p,gx,gy,b,-1,vec2(l+w*.5,.50),.42,w);E=bdr(p,gx,gy,su,-1,vec2(l+w*.5,.725),.21,w);}
   else{T=bdr(p,gx,gy,b,-1,vec2(l+w*.5,.29),.54,w);U=bdr(p,gx,gy,su,-1,vec2(l+w*.5,.60),.32,w);E=vec2(-9.,1.);}}
  else{s=min(.5,asp*.62);T=bdr(p,gx,gy,a,b,vec2(asp*.5,.16),.32,asp*.92);c=vec2(asp*.5,.485);U=bdr(p,gx,gy,su,-1,vec2(asp*.5,.785),.17,asp*.92);E=vec2(-9.,1.);sb=.13;}
  I=bdi(p,gx,gy,pc,c,s);if(st>2||h3<.5){col=mix(col,mix(col,vec3(1.),.72),.9*smoothstep(s*.62,s*.42,length(p-c)));}col=mix(col,I.rgb,I.a);
  if(st>2&&h4<.5)col=mix(col,c1*.2,bdc(T,2.1)*step(.3,dot(c2,vec3(.33))));
  col=mix(col,c3,bdc(U,.2));col=mix(col,c3,bdc(E,.1));col=mix(col,c2,bdc(T,.3));
  if(sb>0.){float q=smoothstep(0.,fw,p.y-1.+sb);col=mix(col,c2,q);bool n=asp>1.5&&ty==1&&h5<.5;float w=n?asp*.6:asp*.94;vec2 D=bdr(p,gx,gy,e,be,vec2(n?.05+w*.5:asp*.5,1.005-sb*.5),sb*1.75,w);col=mix(col,c0,q*bdc(D,.2));if(n){D=bdd(p,gx,gy,id,vec2(asp*.82,1.-sb*.5),sb*1.5,asp*.32);col=mix(col,c0,q*bdc(D,.2));}}
 }
 // sun, dust, rain and years
 float old=st==2?.62:st==1?.28*h2:st==3||st==4?.08:.34*h2*h2,n=bdn(p*vec2(2.2,3.)+id.xy),n2=bdn(p*13.+id.yz),lum=dot(col,vec3(.3,.55,.15));
 col=mix(col,vec3(lum)*.72+vec3(.16,.15,.13),old*(.6+.4*n));
 float run=bdn(vec2(p.x*9.+id.x,p.y*.7));col*=1.-(.10+.3*old)*smoothstep(.55,.95,run)*(1.-p.y*.6);col=mix(col,vec3(.24,.19,.13),(.05+.22*old)*smoothstep(.45,1.,p.y+n*.4)*(.4+.6*n2));
 if(st==1||st==2){float q=(st==2?.62:.74)+(ty>0?.09:0.),e2=min(min(p.x,asp-p.x),min(p.y,1.-p.y));float n3=bdn(p*27.+id.zx),o=smoothstep(q,q+.05,n*.34+n2*.33+n3*.33+.16*smoothstep(.08,0.,e2));col=mix(col,ty==0?mix(vec3(.17,.065,.03),vec3(.30,.27,.23),n):vec3(.42,.38,.32),o*(ty>0?.6:.8));}
 if(st==0&&h5>.86){vec2 q=vec2(h1<.5?p.x:asp-p.x,h2<.5?p.y:1.-p.y);float d=q.x*.8+q.y+.1*bdn(p*17.)-.34;if(d<0.)al=0.;else col=mix(vec3(.75),col,smoothstep(0.,.035,d));}
 bdGl=st==0||st==3||st==7?1.:st==4?.7:.1;bdLi=ty>0&&st<3?.13:st==3?1.12:st==4?.8:.9;return vec4(col,al);}
`;
