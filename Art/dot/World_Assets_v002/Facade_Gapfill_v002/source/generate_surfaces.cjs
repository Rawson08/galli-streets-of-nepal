// Original tileable numeric surfaces, no photographic or third-party input.
const fs=require('fs'),path=require('path'),png=require('./image_tools.cjs');const root=path.resolve(__dirname,'..'),N=512,P=N-1;
const clamp=x=>Math.max(0,Math.min(255,Math.round(x))),fract=x=>x-Math.floor(x),smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
const surfaces=[{id:'ceramic_tiled_band',repeat_m:[.8,.8],tile_m:[.2,.2],grout_m:.003,depth_m:.0015,roughness:.32,metallic:0},{id:'painted_acp_panels',repeat_m:[2,2],tile_m:[1,1],grout_m:.008,depth_m:.002,roughness:.35,metallic:0},{id:'running_bond_brick',repeat_m:[1,1],tile_m:[.25,1/12],grout_m:.009,depth_m:.004,roughness:.82,metallic:0}];
const noise=(u,v)=>Math.sin(u*2*Math.PI*17+Math.sin(v*2*Math.PI*3))*.45+Math.cos(v*2*Math.PI*23+Math.sin(u*2*Math.PI*5))*.3;
for(const s of surfaces){const heights=new Float64Array(N*N),colors=Buffer.alloc(N*N*4),orm=Buffer.alloc(N*N*4),normal=Buffer.alloc(N*N*4);const nx=Math.round(s.repeat_m[0]/s.tile_m[0]),ny=Math.round(s.repeat_m[1]/s.tile_m[1]);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const u=(x%P)/P,v=(y%P)/P,row=Math.floor(v*ny),offset=s.id==='running_bond_brick'?(row%2)*.5:0,tx=fract(u*nx+offset),ty=fract(v*ny),edge=Math.min(Math.min(tx,1-tx)*s.tile_m[0],Math.min(ty,1-ty)*s.tile_m[1]);
  const face=smooth(s.grout_m*.35,s.grout_m*.8,edge),col=(Math.floor(u*nx+offset)+nx)%nx,id=row*nx+col,n=noise(u,v);let c;
  if(s.id==='ceramic_tiled_band')c=(row===1?[104,134,126]:[210,206,187]).map(a=>a+n*2+(id%3-1)*2);
  else if(s.id==='painted_acp_panels')c=[80,108,121].map(a=>a+(id%3-1)*3+n*.7);
  else c=[150+(id*7%19),70+(id*11%13),48+(id*3%11)].map(a=>a+n*5);
  const grout=s.id==='painted_acp_panels'?[33,39,43]:s.id==='ceramic_tiled_band'?[116,116,107]:[137,130,112];const i=y*N+x,k=i*4;
  for(let j=0;j<3;j++)colors[k+j]=clamp(grout[j]*(1-face)+c[j]*face);colors[k+3]=255;
  heights[i]=s.depth_m*face+face*n*(s.id==='running_bond_brick'?.00016:.000015);
  orm[k]=clamp(210+45*face);orm[k+1]=clamp((s.roughness*face+.92*(1-face))*255);orm[k+2]=0;orm[k+3]=255;
 }
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const at=(a,b)=>heights[((b+P)%P)*N+(a+P)%P],dhx=(at(x+1,y)-at(x-1,y))/(2*s.repeat_m[0]/P),dhy=(at(x,y+1)-at(x,y-1))/(2*s.repeat_m[1]/P),len=Math.hypot(dhx,dhy,1),k=(y*N+x)*4;
  normal[k]=clamp((-dhx/len*.5+.5)*255);normal[k+1]=clamp((dhy/len*.5+.5)*255);normal[k+2]=clamp((1/len*.5+.5)*255);normal[k+3]=255;
 }
 for(const [suffix,data]of [['BaseColor',colors],['ORM',orm],['NormalDX',normal]])png.write(path.join(root,'surfaces',s.id+'__'+suffix+'.png'),N,N,data);
 s.files={base_color:`surfaces/${s.id}__BaseColor.png`,orm:`surfaces/${s.id}__ORM.png`,normal_dx:`surfaces/${s.id}__NormalDX.png`};s.mapping='Repeat in physical metres with planar X/Z projection on vertical fronts; use triplanar elsewhere. Not baked to existing UV0.';s.provenance='Original numeric periodic pattern; no scan or local style claim';
}
const config={resolution_px:[N,N],channels:{BaseColor:'sRGB RGB; A=255',ORM:'linear R=occlusion, G=roughness, B=metallic; A=255',NormalDX:'linear DirectX tangent normal; +green relative to image V-down; UE normal import, no extra green flip'},surfaces};fs.writeFileSync(path.join(root,'surface_materials.json'),JSON.stringify(config,null,2)+'\n');console.log('SURFACES_GENERATED',surfaces.length,'sets / 9 PNGs');
