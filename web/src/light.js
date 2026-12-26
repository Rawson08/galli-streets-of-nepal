// Sun, sky, haze, colour and time of day.
// Every material gets the haze, the two-step shadows and the colour curve, because the shared shader pieces are changed here, before anything is compiled.
import * as THREE from 'three';
import {season} from './hours.js';
const C=THREE.ShaderChunk;
// ---- haze: thicker near the ground and with distance, glowing around the sun. scene.fog.near = whole number: height of the ground; what is behind the point: morning mist, 0 to .95, that lies about 18 m deep on it. .far = metres after which the haze is thick
C.fog_fragment='';
C.fog_pars_fragment=`#ifdef USE_FOG
uniform vec3 fogColor;uniform float fogNear;uniform float fogFar;varying float vFogDepth;
#if defined(STANDARD)&&NUM_DIR_LIGHTS>0
#define HAZE_SUN
#endif
#endif`;
C.tonemapping_fragment=`#ifdef USE_FOG
{float hd=vFogDepth;vec3 hc=fogColor;float up=0.;
#ifdef HAZE_SUN
hd=length(vViewPosition);vec3 hv=-vViewPosition/max(hd,.001);up=(vec4(hv,0.)*viewMatrix).y;float hs=max(dot(hv,directionalLights[0].direction),0.);hc+=directionalLights[0].color*(.055*hs*hs+.19*pow(hs,9.))*mix(1.,exp(-max(cameraPosition.y,0.)/90.),.6);
#endif
hd*=hd/(hd+45.);   // what stands near keeps its full colour
float hk=up*hd/90.,hb=exp(-max(cameraPosition.y,0.)/90.),hi=abs(hk)<.001?1.:(1.-exp(-hk))/hk;
float ho=hd/fogFar*(hb*hi+.028),hm=fract(fogNear);if(hm>.01){float mk=clamp(up*hd/18.,-8.,60.);ho+=hm*hd/170.*exp(-max(cameraPosition.y-floor(fogNear),0.)/18.)*(abs(mk)<.001?1.:(1.-exp(-mk))/mk);}
gl_FragColor.rgb=mix(gl_FragColor.rgb,hc,1.-exp(-ho));}
#endif
`+C.tonemapping_fragment;
// ---- shadows: light 0 = sharp and near, light 1 = the whole town, drawn once. Light 1 gives no light of its own.
C.lights_fragment_begin=C.lights_fragment_begin.replace(/directLight\.color \*= \( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap\[ i \][^;]*;/,`
#if UNROLLED_LOOP_INDEX == 0
{float sh=1.;if(receiveShadow){
#if NUM_DIR_LIGHT_SHADOWS > 1
vec3 sc=vDirectionalShadowCoord[0].xyz;float se=smoothstep(.40,.48,max(abs(sc.x-.5),abs(sc.y-.5)));
if(se<1.)sh=getShadow(directionalShadowMap[0],directionalLightShadow.shadowMapSize,directionalLightShadow.shadowIntensity,directionalLightShadow.shadowBias,directionalLightShadow.shadowRadius,vDirectionalShadowCoord[0]);
if(se>0.)sh=mix(sh,getShadow(directionalShadowMap[1],directionalLightShadows[1].shadowMapSize,directionalLightShadows[1].shadowIntensity,directionalLightShadows[1].shadowBias,directionalLightShadows[1].shadowRadius,vDirectionalShadowCoord[1]),se);
#else
sh=getShadow(directionalShadowMap[0],directionalLightShadow.shadowMapSize,directionalLightShadow.shadowIntensity,directionalLightShadow.shadowBias,directionalLightShadow.shadowRadius,vDirectionalShadowCoord[0]);
#endif
}directLight.color*=sh;}
#endif`).replace(/(directionalLight = directionalLights\[ i \];[\s\S]*?)RE_Direct\( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight \);/,`$1
#if UNROLLED_LOOP_INDEX == 0
RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#if defined(STANDARD)&&!defined(FLAT_SHADED)
float cv=length(fwidth(vNormal));if(cv>.002){float rv=1.-saturate(dot(geometryNormal,geometryViewDir)),rb=max(dot(-geometryViewDir,directLight.direction),0.);reflectedLight.directDiffuse+=directLight.color*(material.diffuseColor+.04)*(.6*rv*rv*rv*rb*rb*smoothstep(.002,.03,cv));}   // light behind something round (people, vehicles, leaves) shines round its edge; walls and boards stay as they are
#endif
#endif`);
// ---- colour: AgX (soft bright parts), then a little contrast, colour and warmth. The same on phones and desktops.
C.tonemapping_pars_fragment=C.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`vec3 CustomToneMapping(vec3 color){color=clamp(AgXToneMapping(color),0.,1.);vec3 c=pow(color,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.72);float l=dot(c,vec3(.25,.6,.15));c=max(mix(vec3(l),c,1.28),0.)*mix(vec3(.955,1.,1.02),vec3(1.035,1.,.94),smoothstep(.08,.7,l));return pow(c,vec3(2.2));}`);

const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),geo=(a,b,t)=>a.map((v,i)=>v**(1-t)*b[i]**t),sm=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
// The shadow picture moves along with the player in whole dots of its own, to the side, upwards and in depth as seen from the sun: else every shadow's edge crawls while he drives.
// (whole steps to the east and north are of no use, the picture is turned towards the sun)
const still=(T,d,q)=>{const h=Math.hypot(d.x,d.z)||1e-6;for(const[x,y,z,s]of[[d.z/h,0,-d.x/h,q],[-d.x*d.y/h,h,-d.z*d.y/h,q],[d.x,d.y,d.z,1]]){const v=T.x*x+T.y*y+T.z*z,k=Math.round(v/s)*s-v;T.x+=x*k;T.y+=y*k;T.z+=z*k}return T};
export class Light{
  constructor(scene,q,world){this.scene=scene;this.q=q;this.world=world;this.time=16.6;this.night=0;this.cx=this.cz=0;
    // read by other parts: dir = towards the sun (or moon), color, haze (THREE.Color), glow = colour of the haze around the sun, night 0..1
    this.dir=world.sunDir;this.color=new THREE.Color(1,.8,.55);this.haze=new THREE.Color;this.glow=new THREE.Color;
    scene.fog=new THREE.Fog(0,4,1500);this.flat=!q.deep;this.fogC=new THREE.Color;this.misty=-1;this.tint();
    const S=this.sun=new THREE.DirectionalLight(0xffffff,4);scene.add(S,S.target);S.castShadow=true;const T=this.town=new THREE.DirectionalLight(0xffffff,0);
    const setup=(l,size,half,far)=>{const s=l.shadow;s.mapSize.set(size,size);const c=s.camera;c.left=c.bottom=-half;c.right=c.top=half;c.near=1;c.far=far;c.updateProjectionMatrix()};
    // the town's shadows, drawn once per position of the sun
    if(q.shadow){this.half=q.shadowR;setup(S,q.shadow,this.half,340);S.shadow.bias=-.0004;S.shadow.normalBias=.05;S.shadow.radius=1.5;T.castShadow=true;scene.add(T,T.target);this.big=T}else this.big=S;
    setup(this.big,q.low?2048:4096,740,1700);const B=this.big.shadow;B.autoUpdate=false;B.needsUpdate=false;B.normalBias=.35;B.bias=-.0006;B.radius=1.1;
    this.hemi=new THREE.HemisphereLight(0xffffff,0xffffff,.6);scene.add(this.hemi);
    this.u={m:{value:null},hz:{value:this.haze},sd:{value:this.dir},sc:{value:new THREE.Color},lo:{value:new THREE.Vector3(1,1,1)},hi:{value:new THREE.Vector3(1,1,1)},nt:{value:0},yaw:{value:0},dw:{value:0}};
    this.sky=new THREE.Mesh(new THREE.SphereGeometry(6000,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:this.u,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform sampler2D m;uniform vec3 hz,sd,sc,lo,hi;uniform float nt,yaw,dw;varying vec3 d;float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){vec3 n=normalize(d);float el=asin(clamp(n.y,-1.,1.));vec2 u=vec2(atan(n.z,n.x)/6.2831853+.5+yaw,1.-(1.5707963-max(el,.01))/3.14159265/.537109);vec3 c=min(textureLod(m,u,0.).rgb,vec3(.86))*1.25;float l=dot(c,vec3(.3,.5,.2)),k=smoothstep(.0,.6,n.y);
c*=mix(lo,hi,k);float s=max(dot(n,sd),0.);c+=sc*(.05*s*s*s+.16*pow(s,14.))*(1.-.5*nt);
c=mix(hz+sc*(.055*s*s+.19*pow(s,9.)),c,smoothstep(-.02,.20+.22*dw,n.y)*(1.-.12*dw));
c+=nt*vec3(.036,.033,.032)*exp(-max(n.y,0.)*5.);   // glow of the town: the ridges stand dark before it
if(nt>.45){vec3 p=n*190.,q=floor(p),e=q+.5-p;float r=hs(q);if(r>.9968)c+=(nt-.45)*3.*vec3(.5,.55,.6)*smoothstep(.46,.12,length(e-n*dot(e,n)))*smoothstep(.05,.3,n.y)*(1.-smoothstep(.02,.09,l*.1))*(.25+.75*fract(r*7919.));}
c+=sc*(smoothstep(.99955,.99975,s)*9.+pow(s,900.)*1.6)*smoothstep(-.01,.03,n.y);gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));this.sky.renderOrder=-1;this.sky.frustumCulled=false;scene.add(this.sky)}
  // the haze on things is the haze of the sky. Drawn straight to the canvas, three hands the colour over as sRGB, although the shader needs it linear: turned round here
  tint(){this.scene.fog.color=this.flat?this.fogC.copy(this.haze).convertSRGBToLinear():this.haze}
  // 'morning', 'golden', 'dusk' or an hour of the day, 0..24. Sun rises in the east at 6, stands in the south at noon, sets in the west at 18.
  set(h){h={morning:8.1,golden:16.75,dusk:17.95,night:20.5}[h]??+h;if(!(h>=0))h=16.75;h%=24;this.time=h;const a=(h-6)/12*Math.PI,el=Math.sin(a)*.86,day=sm(-.10,.10,el),low=1-sm(.12,.62,el),night=this.night=1-sm(-.02,.10,el),dark=1-sm(-.17,.05,el),dusk=Math.max(0,1-Math.abs(el)/.12),dawn=sm(4.6,5.9,h)*(1-sm(6.9,8.6,h)),mist=dawn*this.morning(h),moon=el<-.06;   // night = lamps are on, dark = how little light the sky gives
    if(moon)this.dir.set(-.45,.62,.55).normalize();else{const az=(h-12)/6*(h<12?.3:.12),y=Math.max(.05,h<12?.17*sm(5.6,6.4,h):0,el),k=Math.sqrt(1-y*y);this.dir.set(-Math.sin(az)*k,y,Math.cos(az)*k)}   // a winter sun: low, over the south, so that it shines along the highways
    const sun=mix([1,.93,.82],[1,.60-.18*dusk,.27-.11*dusk],low);const S=this.sun,k=moon?1.*dark:6.6*sm(-.03,.2,el)*(1-.08*low);
    if(moon)S.color.setRGB(.55,.68,1);else S.color.setRGB(...sun);S.intensity=k;this.color.copy(S.color);
    this.haze.setRGB(...geo(mix([.56,.66,.76],[.78-.32*dusk,.62-.16*dusk,.47+.03*dusk],low).map((v,i)=>v+([.60,.66,.74][i]-v)*.8*dawn),[.024,.028,.044],dark));this.scene.fog.far=(2300-900*low+1300*dusk*(1-dawn))*(1-.2*dawn)*(1-.4*mist);this.mist=.95*mist;this.u.dw.value=mist;   /* with the sun on the horizon the hills stand dark and bluish, not in a pale veil */
    this.glow.copy(S.color).multiplyScalar(k*.13);this.u.sc.value.copy(S.color).multiplyScalar(k+1.5*dusk*(moon?0:1));this.u.nt.value=dark*dark;
    this.u.lo.value.set(...geo(mix([1,1,1],[1.12,.90-.15*dusk,.70-.1*dusk],low),[.058,.068,.105],dark));this.u.hi.value.set(...geo(mix([.92,.98,1.06],[.74,.80,.94],low),[.0065,.0095,.021],dark));
    this.hemi.color.setRGB(...geo(mix([.50,.72,1.04],[.58-.08*dawn+.26*dusk*(1-dawn),.68-.02*dawn-.05*dusk*(1-dawn),.83+.12*dawn-.22*dusk*(1-dawn)],low),[.195,.235,.32],dark));this.hemi.groundColor.setRGB(...geo(mix([.52,.45,.36],[.86,.58,.35],low),[.115,.105,.11],dark));this.hi0=(.57+.15*low)*(1-dark)+1.7*dark;this.dark=dark;   // the sky over a town is never black: roads, people and walls stay readable away from the lamps
    this.env0=geo([.54*(1-.25*low)],[.04],dark)[0];this.u.yaw.value=(this.photoAz??0)-Math.atan2(this.dir.z,this.dir.x)/6.2831853;
    this.world.U.night.value=night;this.world.U.low.value=low;this.dirty=true;this.tint();this.world.weather?.daylight()}
  // thick mist on some mornings, a clear blue dawn on the others: drawn anew for every new morning. How often: winter, spring, monsoon, autumn, as hours.js counts the seasons
  morning(h){if(this.misty<0||h<this.hour)this.misty=Math.random()<[.6,.15,.1,.35][season()]?1:0;this.hour=h;return this.misty}
  // shadows follow the player; the town's shadow picture is only redrawn when the sun has moved
  // alt: from high up the shade is deeper and the picture a little darker, or the town looks washed out
  frame(R,cam,p,heading,alt=0){this.scene.fog.near=this.mist>.01?Math.floor(this.world.height(p.x,p.z)??p.y)+this.mist:0;const up=sm(40,220,alt);R.toneMappingExposure=1.18-.14*up+(this.q.low?.42:.28)*(this.dark||0);/* the eye gets used to the dark; a phone in the open needs more */this.hemi.intensity=this.hi1=this.hi0*(1-.42*up);this.scene.environmentIntensity=this.env1=this.env0*(1-.3*up);
    const S=this.sun,d=this.dir;this.sky.position.copy(cam.position);
    if(this.q.shadow){const H=this.half,px=2*H/this.q.shadow,f=H*.55,x=p.x+Math.sin(heading)*f,z=p.z+Math.cos(heading)*f;still(S.target.position.set(x,p.y,z),d,px);S.position.copy(S.target.position).addScaledVector(d,170)}
    // the town's shadow lies round the player. New pieces of town and a player on the move: not more than once in four seconds
    const W=this.world,t=performance.now(),far=Math.abs(p.x-this.cx)+Math.abs(p.z-this.cz)>200;this.drew=false;if(!(this.due&&this.tst)&&(this.dirty||(W.townNew||far)&&t-(this.tst||-1e9)>4000)&&W.casters){this.dirty=W.townNew=false;this.tst=t;this.drew=true;if(far){const g=2*740/this.big.shadow.mapSize.x;this.cx=Math.round(p.x/g)*g;this.cz=Math.round(p.z/g)*g}this.townShadow(R)}}
  // The town's shadow is drawn through R.render in a small scene of its own: outside R.render, three cannot compile the materials it needs.
  // That scene has a second light that only shares the big light's shadow, and a camera that sees nothing, so the game's scene is never touched.
  townShadow(R){const B=this.big,o=this.own??=(()=>{const scene=new THREE.Scene,l=new THREE.DirectionalLight(0xffffff,0),eye=new THREE.OrthographicCamera(-1,1,1,-1,.1,1);l.castShadow=true;l.shadow=B.shadow;scene.add(l,l.target);eye.position.y=1e5;eye.lookAt(0,2e5,0);return{scene,l,eye,rt:new THREE.WebGLRenderTarget(1,1)}})();
    if(this.world.casters.parent!==o.scene)o.scene.add(this.world.casters);still(o.l.target.position.set(this.cx,0,this.cz),this.dir,2*740/B.shadow.mapSize.x);o.l.position.copy(o.l.target.position).addScaledVector(this.dir,850);
    // the big light itself stands in the same place, because the receiving materials ask it
    if(B!==this.sun||!this.q.shadow){B.position.copy(o.l.position);B.target.position.copy(o.l.target.position);B.updateMatrixWorld();B.target.updateMatrixWorld()}
    const M=R.shadowMap,old=R.getRenderTarget(),auto=M.autoUpdate,need=M.needsUpdate;B.shadow.needsUpdate=true;M.autoUpdate=true;
    try{R.setRenderTarget(o.rt);R.render(o.scene,o.eye)}catch(e){this.dirty=(this.fails=(this.fails||0)+1)<5;console.error('town shadow',e)}finally{B.shadow.needsUpdate=false;M.autoUpdate=auto;M.needsUpdate=need;R.setRenderTarget(old)}}
}
