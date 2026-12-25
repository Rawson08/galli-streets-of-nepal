// The look of windows, doors, shutters, railings and stains of the houses (shapes: facades.js, picture sheet: tools/bake_facades.py).
// A window is one flat rectangle; its depth (reveal, frame set back, grille in front, curtains and a room behind the glass) is worked out for every dot.
import * as THREE from 'three';
import {KIND} from './facades.js';
const V=`#include <common>
attribute vec4 aCol,aK,aS;flat varying vec4 vK;varying vec4 vC,vS;varying vec2 vF;varying vec3 vE,vW;flat varying vec3 vN2;`,V2=`#include <begin_vertex>
{vec3 wp=(modelMatrix*vec4(position,1.)).xyz,n=normalize(normal),e=cameraPosition-wp;vE=vec3(dot(e,vec3(n.z,0.,-n.x)),e.y,dot(e,n));vK=aK;vC=aCol;vS=aS;vF=uv;vW=wp;vN2=n;}`;
const F=(n,deep)=>`#include <common>
${deep?'uniform float deep;uniform vec3 sunW;float selfs=1.;float rib(float y){return y<.1||y>2.52?1.:pow(abs(sin(y*40.277)),.7);}':''}
flat varying vec4 vK;varying vec4 vC,vS;varying vec2 vF;varying vec3 vE,vW;flat varying vec3 vN2;uniform sampler2D fac,facn;uniform vec4 cr[${n}];uniform float night;
vec3 lin(vec3 c){return pow(c,vec3(2.2));}float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec3 nmap(vec4 t,vec3 n,float k){vec2 d=(t.xy*2.-1.)*k;return normalize(n+vec3(n.z,0.,-n.x)*d.x+vec3(0.,1.,0.)*d.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}`;
export function facadeMaterials({fac,cells,U,low}){
  // the bumps and stains come after the start: until then flat and clean
  const deep=!!U.deep,one=(c,srgb)=>{const t=new THREE.DataTexture(new Uint8Array(c),1,1);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return t},night=U.night,stain=one([255,255,255,255],true);
  const cr={value:KIND.map(n=>new THREE.Vector4(...cells[n]))},u={fac:{value:fac},facn:{value:one([128,128,190,255])},cr,night};
  const open=new THREE.MeshStandardMaterial({roughness:.6});open.customProgramCacheKey=()=>'fac-open'+low;open.onBeforeCompile=s=>{Object.assign(s.uniforms,u,deep&&{deep:U.deep,sunW:U.sunW});s.vertexShader='#define USE_UV\n'+s.vertexShader.replace('#include <common>',V).replace('#include <begin_vertex>',V2);
    s.fragmentShader=s.fragmentShader.replace('#include <common>',F(KIND.length,deep)).replace('#include <color_fragment>',`
vec3 wN=vN2,fx=vec3(0.);float rgh=.85,met=0.,ao=1.,dst=length(vE);{
 int code=int(vK.x+.5),k=code&31,g=code>>5;float seed=vK.y/255.,b=vS.a*.255;vec2 sz=vK.zw/50.,q=vec2(vF.x*1.,vF.y)*sz-b,sn=sz-2.*b;vec3 d=-vE/dst;float dz=max(-d.z,.06);
 float D=k<5?.11:k==5?.07:k<9?.09:k==9?.0:k==10?.05:k==11?.03:k==12?.0:.05;
 vec4 c=cr[k];vec2 gx=dFdx(vF)*sz/sn*c.zw,gy=dFdy(vF)*sz/sn*c.zw;vec3 tint=lin(vC.rgb),trim=lin(vS.rgb);
 if(q.x<0.||q.y<0.||q.x>sn.x||q.y>sn.y){diffuseColor.rgb=trim*(.82+.3*vn(vW.xz*7.+vW.y*5.));}
 else{
  vec2 h=q+d.xy*(D/dz);
  ${deep?`if(k==9&&deep>.5&&dst<12.){ // the ribs of a shutter
   float fd=1.-smoothstep(7.,12.,dst),H=.013*fd,mk=2.7/sn.y,sy=d.y*H/max(dz,.16),z=0.,r=1.,z0=0.,g0=0.;for(int i=0;i<8;i++){z+=.125;r=z-(1.-rib((q.y+sy*z)*mk));if(r>=0.)break;z0=z;g0=-r;}z=mix(z0,z,clamp(g0/max(g0+r,1e-4),0.,1.));h=q+vec2(d.x*H/max(dz,.16),sy)*z;
   vec3 sl=vec3(dot(sunW,vec3(vN2.z,0.,-vN2.x)),sunW.y,dot(sunW,vN2));if(sl.z>.03&&z>.05){float m=0.,su=sl.y*H/max(sl.z,.12);for(int i=1;i<5;i++){float w=z*(1.-float(i)/5.);m=max(m,w-(1.-rib((h.y+su*(z-w))*mk)));}selfs=1.-fd*.85*smoothstep(.03,.25,m);}}`:''}vec2 lo=step(h,vec2(0.)),hi=step(sn,h);
  if(D>0.&&(lo.x+lo.y+hi.x+hi.y)>0.){ // the sides of the hole
   float dp=min(min(d.x<0.?q.x/-d.x:9.,d.x>0.?(sn.x-q.x)/d.x:9.),min(d.y<0.?q.y/-d.y:9.,d.y>0.?(sn.y-q.y)/d.y:9.))*dz/D;ao=mix(.85,.5,dp);bool ud=(d.y>0.?(sn.y-q.y)/d.y:q.y/max(-d.y,1e-4))<=(d.x>0.?(sn.x-q.x)/d.x:q.x/max(-d.x,1e-4));
   diffuseColor.rgb=trim*.9;wN=ud?vec3(0.,d.y>0.?-1.:1.,0.):vec3(vN2.z,0.,-vN2.x)*(d.x>0.?-1.:1.);if(ud&&d.y>0.)ao*=.6;
  }else{
   vec2 e=clamp(h/sn,vec2(.004),vec2(.996)),uv=c.xy+vec2(e.x,1.-e.y)*c.zw;vec4 t=textureGrad(fac,uv,gx,gy),m=textureGrad(facn,uv,gx,gy);float gl=1.-t.a;
   vec3 col=lin(t.rgb)*tint*1.25;wN=nmap(m,vN2,1.5);rgh=m.b;
   if(k==9){col*=.86+.22*vn(vec2(vW.y*3.,seed*99.));met=.12;}
   ao=mix(1.,mix(.42,1.,smoothstep(-.05,.42,sn.y-h.y)*.6+.4*smoothstep(0.,.18,min(h.x,sn.x-h.x))),D>0.?1.:0.);
   if(gl>.02){vec3 in_=vec3(.022,.024,.026);float lit=0.;
    if(k==12||k==4){in_=tint*(k==12?.75:.35)+.01;met=mix(met,.82,gl);lit=step(.52,fract(seed*7.7))*.35;}
    else if(k==11||k==13){in_=vec3(.012);lit=k==11?step(.5,seed)*.25:0.;}
    else{float cv=fract(seed*13.7);cv=cv<.28?0.:.14+cv*.38;vec2 hc=q+d.xy*((D+.09)/dz);float x=hc.x/sn.x,mx=min(x,1.-x);vec2 hr=q+d.xy*((D+1.8)/dz);
     float wall_=smoothstep(-.3,2.4,hr.y);in_=vec3(.030,.028,.025)*(.5+wall_)+vec3(.05,.045,.035)*step(.93,fract(hr.x*.7+seed*3.))*step(hr.y,1.3);
     lit=step(.42,fract(seed*5.3))*(k==10?1.3:.9);
     if(mx<cv||(cv>0.&&hc.y>sn.y*.93)){float cs=fract(seed*31.);vec3 cc=cs<.2?vec3(.34,.07,.07):cs<.38?vec3(.55,.47,.33):cs<.54?vec3(.08,.22,.24):cs<.7?vec3(.52,.50,.46):cs<.85?vec3(.42,.24,.07):vec3(.30,.13,.25);float fo=sin(hc.x*52.+sin(hc.y*3.)*.8);in_=cc*(.50+.28*fo)*(.75+.25*vn(hc*vec2(9.,6.)));lit*=.8;}
     if(k==10){in_+=vec3(.05,.045,.04);}}
    col=mix(col,in_,gl);rgh=mix(rgh,.07,gl);wN=normalize(mix(wN,vN2+vec3(vn(vW.zx*1.3+vW.y)-.5,vn(vW.xz*1.7+vW.y*1.3)-.5,vn(vW.xz+vW.y*2.)-.5)*.035,gl));
    fx+=gl*night*lit*(in_*1.8+vec3(.16))*mix(vec3(1.,.63,.29),vec3(.80,.92,1.),step(.8,fract(seed*17.)));ao=mix(ao,max(ao,.75),gl);}
   if(g>0){ // the iron grille stands in front of the glass
    vec4 gc=cr[13+g];vec2 rp=max(vec2(1.),floor(sn/vec2(1.5,1.6)+.5));vec2 gg=vec2(rp.x>1.5?rp.x*.5:1.,1.);vec2 p1=q+d.xy*(.035/dz);if(p1.x>0.&&p1.y>0.&&p1.x<sn.x&&p1.y<sn.y){vec2 ge=clamp(p1/sn,.004,.996);vec4 a=textureGrad(fac,gc.xy+vec2(ge.x,1.-ge.y)*gc.zw,gx/c.zw*gc.zw,gy/c.zw*gc.zw);${low?'':'vec2 gs=clamp((h+vec2(.03,.05))/sn,.004,.996);float sa=textureGrad(fac,gc.xy+vec2(gs.x,1.-gs.y)*gc.zw,gx/c.zw*gc.zw,gy/c.zw*gc.zw).a;col*=1.-.4*sa;fx*=1.-.3*sa;'}
     float cs=fract(seed*3.1);vec3 ic=cs<.4?vec3(.55,.54,.50):cs<.65?vec3(.035,.04,.045):cs<.85?vec3(.05,.16,.13):vec3(.22,.08,.05);float w=smoothstep(.25,.6,a.a);col=mix(col,lin(a.rgb)*ic*1.4,w);rgh=mix(rgh,.6,w);met*=1.-w;fx*=1.-w;wN=normalize(mix(wN,vN2,w));}}
   diffuseColor.rgb=col;}
 }
 float dst2=vn(vW.xz*.9+vW.y*1.1);diffuseColor.rgb*=.88+.2*dst2;}
diffuseColor.rgb*=mix(1.,ao,.6);`)
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=rgh;').replace('#include <metalnessmap_fragment>','float metalnessFactor=met;').replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*wN);')
     .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=fx;').replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=mix(1.,ao,.7);'+(deep?'reflectedLight.directDiffuse*=selfs;reflectedLight.directSpecular*=selfs;':''))};
  // railings and other cut-outs
  const cell='int k=int(vK.x+.5);vec4 c=cr[k];vec2 r=vec2(vF.x*16.,vF.y),e=vec2(clamp(fract(r.x),.003,.997),clamp(r.y,.004,.996)),gx=dFdx(r)*c.zw,gy=dFdy(r)*c.zw;vec2 uv=c.xy+vec2(e.x,1.-e.y)*c.zw;vec4 t=textureGrad(fac,uv,gx,gy);float px=length(vec2(length(gx),length(gy)))*'+(low?1024:2048)+'.;if(t.a*(1.+.35*clamp(log2(max(px,1.)),0.,4.))<.42)discard;';
  const cut=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.6});cut.customProgramCacheKey=()=>'fac-cut'+low;cut.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader='#define USE_UV\n'+s.vertexShader.replace('#include <common>',V).replace('#include <begin_vertex>',V2);
    s.fragmentShader=s.fragmentShader.replace('#include <common>',F(KIND.length)).replace('#include <color_fragment>',`vec3 wN;float rgh;{${cell}vec4 m=textureGrad(facn,uv,gx,gy);vec3 n=gl_FrontFacing?vN2:-vN2;wN=nmap(m,n,1.3);rgh=m.b;diffuseColor.rgb=lin(t.rgb)*lin(vC.rgb)*1.25;}`).replace('#include <roughnessmap_fragment>','float roughnessFactor=rgh;').replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*wN);')};
  // their shadows have holes too
  const cutDepth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});cutDepth.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader='#define USE_UV\n'+s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aK;flat varying vec4 vK;varying vec2 vF;').replace('#include <begin_vertex>','#include <begin_vertex>\nvK=aK;vF=uv;');s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nflat varying vec4 vK;varying vec2 vF;uniform sampler2D fac;uniform vec4 cr[${KIND.length}];`).replace('#include <clipping_planes_fragment>',`{${cell}}`)};
  // rain streaks, damp, bare patches, cracks: they darken what is behind them and fade out in the distance
  const dirt=new THREE.MeshBasicMaterial({map:stain,blending:THREE.MultiplyBlending,premultipliedAlpha:true,transparent:true,depthWrite:false,fog:false,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});dirt.customProgramCacheKey=()=>'fac-dirt';dirt.onBeforeCompile=s=>{s.uniforms.fadeR={value:low?45:110};s.uniforms.wx=U.wx||{value:new THREE.Vector4};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aCol;varying float vA,vD;').replace('#include <project_vertex>','#include <project_vertex>\nvA=aCol.a;vD=length(mvPosition.xyz);');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vA,vD;uniform float fadeR;uniform vec4 wx;').replace('#include <map_fragment>','vec3 st=texture2D(map,vMapUv).rgb;diffuseColor=vec4(mix(vec3(1.),st,min(1.,vA*(1.+.5*wx.x))*(1.-smoothstep(fadeR*.55,fadeR,vD))),1.);')};
  return{open,cut,cutDepth,dirt,fac,cr,pictures(n,s){const a=u.facn.value,b=dirt.map;u.facn.value=n;dirt.map=s;a.dispose();b.dispose()}}}
