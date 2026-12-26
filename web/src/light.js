// Sun, sky, haze, colour and time of day.
// Every material gets the haze, the two-step shadows and the colour curve, because the shared shader pieces are changed here, before anything is compiled.
import * as THREE from 'three';
const C=THREE.ShaderChunk;
// ---- haze: thicker near the ground and with distance, glowing around the sun. scene.fog.near = height of the ground, .far = metres after which it is thick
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
hd=length(vViewPosition);vec3 hv=-vViewPosition/max(hd,.001);up=(vec4(hv,0.)*viewMatrix).y;float hs=max(dot(hv,directionalLights[0].direction),0.);hc+=directionalLights[0].color*(.05*hs*hs+.13*pow(hs,9.))*mix(1.,exp(-max(cameraPosition.y-fogNear,0.)/90.),.6);
#endif
float hk=up*hd/90.,hb=exp(-max(cameraPosition.y-fogNear,0.)/90.),hi=abs(hk)<.001?1.:(1.-exp(-hk))/hk;
gl_FragColor.rgb=mix(gl_FragColor.rgb,hc,1.-exp(-hd/fogFar*(hb*hi+.028)));}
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
#endif`);
// ---- colour: AgX (soft bright parts), then a little contrast, colour and warmth. The same on phones and desktops.
C.tonemapping_pars_fragment=C.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`vec3 CustomToneMapping(vec3 color){color=clamp(AgXToneMapping(color),0.,1.);vec3 c=pow(color,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.55);float l=dot(c,vec3(.25,.6,.15));c=max(mix(vec3(l),c,1.28),0.)*vec3(1.02,1.,.965);return pow(c,vec3(2.2));}`);

const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),geo=(a,b,t)=>a.map((v,i)=>v**(1-t)*b[i]**t),sm=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
export class Light{
  constructor(scene,q,world){this.scene=scene;this.q=q;this.world=world;this.time=16.6;this.night=0;this.cx=this.cz=0;
    // read by other parts: dir = towards the sun (or moon), color, haze (THREE.Color), glow = colour of the haze around the sun, night 0..1
    this.dir=world.sunDir;this.color=new THREE.Color(1,.8,.55);this.haze=new THREE.Color;this.glow=new THREE.Color;
    scene.fog=new THREE.Fog(0,4,1500);scene.fog.color=this.haze;   // the same object, so that it follows the time of day
    const S=this.sun=new THREE.DirectionalLight(0xffffff,4);scene.add(S,S.target);S.castShadow=true;const T=this.town=new THREE.DirectionalLight(0xffffff,0);
    const setup=(l,size,half,far)=>{const s=l.shadow;s.mapSize.set(size,size);const c=s.camera;c.left=c.bottom=-half;c.right=c.top=half;c.near=1;c.far=far;c.updateProjectionMatrix()};
    // the town's shadows, drawn once per position of the sun
    if(q.shadow){this.half=q.shadowR;setup(S,q.shadow,this.half,340);S.shadow.bias=-.0004;S.shadow.normalBias=.05;S.shadow.radius=1.5;T.castShadow=true;scene.add(T,T.target);this.big=T}else this.big=S;
    setup(this.big,q.low?2048:4096,740,1700);const B=this.big.shadow;B.autoUpdate=false;B.needsUpdate=false;B.normalBias=.35;B.bias=-.0006;B.radius=1.1;
    this.hemi=new THREE.HemisphereLight(0xffffff,0xffffff,.6);scene.add(this.hemi);
    this.u={m:{value:null},hz:{value:this.haze},sd:{value:this.dir},sc:{value:new THREE.Color},lo:{value:new THREE.Vector3(1,1,1)},hi:{value:new THREE.Vector3(1,1,1)},nt:{value:0},yaw:{value:0}};
    this.sky=new THREE.Mesh(new THREE.SphereGeometry(6000,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:this.u,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform sampler2D m;uniform vec3 hz,sd,sc,lo,hi;uniform float nt,yaw;varying vec3 d;float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){vec3 n=normalize(d);float el=asin(clamp(n.y,-1.,1.));vec2 u=vec2(atan(n.z,n.x)/6.2831853+.5+yaw,1.-(1.5707963-max(el,.01))/3.14159265/.537109);vec3 c=min(textureLod(m,u,0.).rgb,vec3(.86))*1.25;float l=dot(c,vec3(.3,.5,.2)),k=smoothstep(.0,.6,n.y);
c*=mix(lo,hi,k);float s=max(dot(n,sd),0.);c+=sc*(.05*s*s*s+.16*pow(s,14.))*(1.-.5*nt);
c=mix(hz+sc*(.05*s*s+.13*pow(s,9.)),c,smoothstep(-.02,.20,n.y));
if(nt>.3){vec3 p=n*190.,q=floor(p),e=q+.5-p;float r=hs(q);if(r>.9968)c+=(nt-.3)*2.4*vec3(.5,.55,.6)*smoothstep(.46,.12,length(e-n*dot(e,n)))*smoothstep(.05,.3,n.y)*(1.-smoothstep(.02,.09,l*.1))*(.25+.75*fract(r*7919.));}
c+=sc*(smoothstep(.99955,.99975,s)*9.+pow(s,900.)*1.6)*smoothstep(-.01,.03,n.y);gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));this.sky.renderOrder=-1;this.sky.frustumCulled=false;scene.add(this.sky)}
  // 'morning', 'golden', 'dusk' or an hour of the day, 0..24. Sun rises in the east at 6, stands in the south at noon, sets in the west at 18.
  set(h){h={morning:8.1,golden:16.75,dusk:17.95,night:20.5}[h]??+h;if(!(h>=0))h=16.75;h%=24;this.time=h;const a=(h-6)/12*Math.PI,el=Math.sin(a)*.86,day=sm(-.10,.10,el),low=1-sm(.12,.62,el),night=this.night=1-sm(-.02,.10,el),dark=1-sm(-.13,.13,el),dusk=Math.max(0,1-Math.abs(el)/.12),moon=el<-.06;   // night = lamps are on, dark = how little light the sky gives
    if(moon)this.dir.set(-.45,.62,.55).normalize();else{const az=(h-12)/6*.62,y=Math.max(.05,el),k=Math.sqrt(1-y*y);this.dir.set(-Math.sin(az)*k,y,Math.cos(az)*k)}   // a winter sun: low, over the south, so that it shines along the highways
    const sun=mix([1,.93,.82],[1,.62-.20*dusk,.30-.14*dusk],low);const S=this.sun,k=moon?.42*dark:5.6*sm(-.03,.2,el)*(1-.18*low);
    if(moon)S.color.setRGB(.55,.68,1);else S.color.setRGB(...sun);S.intensity=k;this.color.copy(S.color);
    this.haze.setRGB(...geo(mix([.56,.66,.76],[.70-.24*dusk,.60-.14*dusk,.52-.02*dusk],low),[.010,.016,.032],dark));this.scene.fog.far=3300-700*low+900*dusk;   /* with the sun on the horizon the hills stand dark and bluish, not in a pale veil */
    this.glow.copy(S.color).multiplyScalar(k*.13);this.u.sc.value.copy(S.color).multiplyScalar(k+1.5*dusk*(moon?0:1));this.u.nt.value=dark*dark;
    this.u.lo.value.set(...geo(mix([1,1,1],[1.12,.90-.15*dusk,.70-.1*dusk],low),[.022,.032,.065],dark));this.u.hi.value.set(...geo(mix([.92,.98,1.06],[.74,.80,.94],low),[.010,.016,.036],dark));
    this.hemi.color.setRGB(...geo(mix([.60,.76,1],[.66,.68,.84],low),[.17,.215,.335],dark));this.hemi.groundColor.setRGB(...geo(mix([.52,.45,.36],[.60,.42,.27],low),[.115,.105,.11],dark));this.hi0=(.8+.35*low)*(1-dark)+1.05*dark;this.dark=dark;   // the sky over a town is never black: roads, people and walls stay readable away from the lamps
    this.env0=geo([.62*(1-.25*low)],[.04],dark)[0];this.u.yaw.value=(this.photoAz??0)-Math.atan2(this.dir.z,this.dir.x)/6.2831853;
    this.world.U.night.value=night;this.world.U.low.value=low;this.dirty=true;this.world.weather?.daylight()}
  // shadows follow the player; the town's shadow picture is only redrawn when the sun has moved
  // alt: from high up the shade is deeper and the picture a little darker, or the town looks washed out
  frame(R,cam,p,heading,alt=0){const up=sm(40,220,alt);R.toneMappingExposure=1.18-.14*up+(this.q.low?.42:.28)*(this.dark||0);/* the eye gets used to the dark; a phone in the open needs more */this.hemi.intensity=this.hi1=this.hi0*(1-.42*up);this.scene.environmentIntensity=this.env1=this.env0*(1-.3*up);
    const S=this.sun,d=this.dir;this.sky.position.copy(cam.position);
    if(this.q.shadow){const H=this.half,px=2*H/this.q.shadow,f=H*.55,x=p.x+Math.sin(heading)*f,z=p.z+Math.cos(heading)*f;S.target.position.set(Math.round(x/px)*px,Math.round(p.y),Math.round(z/px)*px);S.position.copy(S.target.position).addScaledVector(d,170)}
    // the town's shadow lies round the player. New pieces of town and a player on the move: not more than once in four seconds
    const W=this.world,t=performance.now(),far=Math.abs(p.x-this.cx)+Math.abs(p.z-this.cz)>200;if((this.dirty||(W.townNew||far)&&t-(this.tst||-1e9)>4000)&&W.casters){this.dirty=W.townNew=false;this.tst=t;if(far){const g=2*740/this.big.shadow.mapSize.x;this.cx=Math.round(p.x/g)*g;this.cz=Math.round(p.z/g)*g}this.townShadow(R)}}
  // The town's shadow is drawn through R.render in a small scene of its own: outside R.render, three cannot compile the materials it needs.
  // That scene has a second light that only shares the big light's shadow, and a camera that sees nothing, so the game's scene is never touched.
  townShadow(R){const B=this.big,o=this.own??=(()=>{const scene=new THREE.Scene,l=new THREE.DirectionalLight(0xffffff,0),eye=new THREE.OrthographicCamera(-1,1,1,-1,.1,1);l.castShadow=true;l.shadow=B.shadow;scene.add(l,l.target);eye.position.y=1e5;eye.lookAt(0,2e5,0);return{scene,l,eye,rt:new THREE.WebGLRenderTarget(1,1)}})();
    if(this.world.casters.parent!==o.scene)o.scene.add(this.world.casters);o.l.target.position.set(this.cx,0,this.cz);o.l.position.copy(o.l.target.position).addScaledVector(this.dir,850);
    // the big light itself stands in the same place, because the receiving materials ask it
    if(B!==this.sun||!this.q.shadow){B.position.copy(o.l.position);B.target.position.copy(o.l.target.position);B.updateMatrixWorld();B.target.updateMatrixWorld()}
    const M=R.shadowMap,old=R.getRenderTarget(),auto=M.autoUpdate,need=M.needsUpdate;B.shadow.needsUpdate=true;M.autoUpdate=true;
    try{R.setRenderTarget(o.rt);R.render(o.scene,o.eye)}catch(e){this.dirty=(this.fails=(this.fails||0)+1)<5;console.error('town shadow',e)}finally{B.shadow.needsUpdate=false;M.autoUpdate=auto;M.needsUpdate=need;R.setRenderTarget(old)}}
}
