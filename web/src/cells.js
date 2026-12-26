// Draws only the part of a big mesh that can be seen. The triangles of a mesh are sorted into squares and by the way they face; for every picture (and for the
// shadow picture) the squares out of view and the walls that turn their back are left out. sortCells runs in the map's worker, the rest in the game.
export const ROW=13;   // start, count, box (x0 y0 z0 x1 y1 z1), kind, the two outermost directions of the wall normals (x z x z)
// kinds: 0 anything, 1 flat and looking up, 2 flat and looking down, 3-6 walls, 7 = ground, never in the shadow picture
// pos: st numbers per point; size: side of a square in the same unit; ground: so many indices at the start are ground; wall: false = do not sort by direction. Changes ix, returns the rows
export function sortCells(pos,st,ix,size,ground=0,wall=true){const n=ix.length/3|0,G=ground/3,key=new Uint32Array(n),ang=new Float32Array(n);let x0=1e9,z0=1e9,x1=-1e9,z1=-1e9;
  for(let i=0;i<n*3;i++){const p=ix[i]*st,x=pos[p],z=pos[p+2];if(x<x0)x0=x;if(x>x1)x1=x;if(z<z0)z0=z;if(z>z1)z1=z}
  const X0=Math.floor(x0/size),Z0=Math.floor(z0/size),W=Math.floor(x1/size)-X0+1,H=Math.floor(z1/size)-Z0+1,A=W*H,N=A*8,cnt=new Uint32Array(N+1);
  for(let t=0;t<n;t++){const a=ix[t*3]*st,b=ix[t*3+1]*st,c=ix[t*3+2]*st,ax=pos[a],ay=pos[a+1],az=pos[a+2],ux=pos[b]-ax,uy=pos[b+1]-ay,uz=pos[b+2]-az,vx=pos[c]-ax,vy=pos[c+1]-ay,vz=pos[c+2]-az;let k=0;
    if(t<G)k=7;else if(wall){const nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,l=Math.hypot(nx,ny,nz);if(l>0){const y=ny/l;if(y>.9999)k=1;else if(y<-.9999)k=2;else if(Math.abs(y)<.004){let q=Math.atan2(nz,nx);if(q<-Math.PI/4)q+=2*Math.PI;ang[t]=q;k=3+Math.min(3,Math.floor((q+Math.PI/4)/(Math.PI/2)))}}}
    // squares are walked to and fro, so that neighbours stay together
    const i=Math.floor((ax+(ux+vx)/3)/size)-X0,j=Math.floor((az+(uz+vz)/3)/size)-Z0,o=(k===7?0:k+1)*A+j*W+(j&1?W-1-i:i);key[t]=o;cnt[o+1]++}
  let used=0;for(let i=0;i<N;i++){if(cnt[i+1])used++;cnt[i+1]+=cnt[i]}
  const at=cnt.slice(),out=new ix.constructor(ix.length),row=new Int32Array(N),R=new Float32Array(used*ROW),lo=new Float32Array(N).fill(1e9),hi=new Float32Array(N).fill(-1e9);let r=0;
  for(let i=0;i<N;i++)if(cnt[i+1]>cnt[i]){const k=i/A|0;R.set([cnt[i]*3,(cnt[i+1]-cnt[i])*3,1e9,1e9,1e9,-1e9,-1e9,-1e9,k?k-1:7],row[i]=r);r+=ROW}
  for(let t=0;t<n;t++){const q=key[t],o=row[q],d=at[q]++*3;for(let e=0;e<3;e++){const v=ix[t*3+e],p=v*st;out[d+e]=v;for(let c=0;c<3;c++){const s=pos[p+c];if(s<R[o+2+c])R[o+2+c]=s;if(s>R[o+5+c])R[o+5+c]=s}}if(ang[t]<lo[q])lo[q]=ang[t];if(ang[t]>hi[q])hi[q]=ang[t]}
  for(let i=0;i<N;i++)if(cnt[i+1]>cnt[i]&&R[row[i]+8]>2&&R[row[i]+8]<7)R.set([Math.cos(lo[i]),Math.sin(lo[i]),Math.cos(hi[i]),Math.sin(hi[i])],row[i]+9);
  ix.set(out);return R}

const P=new Float64Array(24),L=new Float64Array(24),MAX=4096,ST=new Int32Array(MAX),CT=new Int32Array(MAX),OFF=new Int32Array(MAX),MP=new Float64Array(16);
function planes(c){const a=c.projectionMatrix.elements,b=c.matrixWorldInverse.elements,m=MP;for(let i=0;i<4;i++)for(let j=0;j<4;j++)m[i*4+j]=a[j]*b[i*4]+a[4+j]*b[i*4+1]+a[8+j]*b[i*4+2]+a[12+j]*b[i*4+3];
  for(let i=0;i<4;i++){const w=m[i*4+3];for(let k=0;k<3;k++){P[k*8+i]=w+m[i*4+k];P[k*8+4+i]=w-m[i*4+k]}}}
// which stretches of the index list are needed? Neighbours with a small gap between them are drawn as one. Returns how many
function pick(o,c,side,shadow,reach,gap){const e=o.matrixWorld.elements,s=e[0],tx=e[12],ty=e[13],tz=e[14],R=o.cells,hid=o.off,C=c.matrixWorld.elements,flat=c.isOrthographicCamera;
  for(let q=0;q<24;q+=4){const a=P[q],b=P[q+1],d=P[q+2];L[q]=a*s;L[q+1]=b*s;L[q+2]=d*s;L[q+3]=a*tx+b*ty+d*tz+P[q+3]}
  const cx=flat?C[8]:(C[12]-tx)/s,cy=flat?C[9]:(C[13]-ty)/s,cz=flat?C[10]:(C[14]-tz)/s,far=reach/s,turn=side===0?1:side===1?-1:0;let n=0,end=-1;
  next:for(let r=0;r<R.length;r+=ROW){const k=R[r+8];if(shadow&&k===7||hid&&hid[r/ROW]){if(hid&&hid[r/ROW]===2)end=-1e9;/* a door's other state: never drawn along with its neighbours */continue}const x0=R[r+2],y0=R[r+3],z0=R[r+4],x1=R[r+5],y1=R[r+6],z1=R[r+7];
    if(reach&&!flat){const dx=Math.max(x0-cx,0,cx-x1),dz=Math.max(z0-cz,0,cz-z1);if(dx*dx+dz*dz>far*far)continue}
    if(turn){if(k===1){if(flat?cy*turn<=0:turn>0?cy<=y0:cy>=y1)continue}else if(k===2){if(flat?cy*turn>=0:turn>0?cy>=y1:cy<=y0)continue}
      else if(k>2&&k<7){let seen=false;for(let q=9;q<13&&!seen;q+=2){const a=R[r+q]*turn,b=R[r+q+1]*turn;seen=flat?a*cx+b*cz>0:a*(cx-(a>0?x0:x1))+b*(cz-(b>0?z0:z1))>0}if(!seen)continue}}
    for(let q=0;q<24;q+=4){const a=L[q],b=L[q+1],d=L[q+2];if(a*(a>0?x1:x0)+b*(b>0?y1:y0)+d*(d>0?z1:z0)+L[q+3]<0)continue next}
    const a=R[r],m=R[r+1];if(n&&a-end<=gap)CT[n-1]=a+m-ST[n-1];else{if(n===MAX)break;ST[n]=a;CT[n++]=m}end=a+m}
  return n}
// o.cells = the rows; o.off = one byte per row, 1 = leave out; o.reach = nothing further than so many metres from the eye (0 = any); o.only = 'shadow': seen by the sun alone;
// o.least = no shadow when fewer indices than this are left.
// All stretches of a mesh go to the graphics chip in one call. Returns a switch: cells(false) draws everything again, for tests
// PCs take the plain way: some laptops' graphics drivers turn the combined call and corners of three short numbers into spikes. ?draw=multi, split or whole is for tests
export const PLAIN=typeof navigator!=='undefined'&&!/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),WAY=typeof location!=='undefined'&&new URLSearchParams(location.search).get('draw')||(PLAIN?'split':'multi');
export const wide=p=>{if(!PLAIN||WAY==='multi')return p;const n=p.length/3,o=new p.constructor(n*4);for(let i=0,j=0,k=0;i<n;i++){o[k++]=p[j++];o[k++]=p[j++];o[k++]=p[j++];o[k++]=1}return o};
// phones after dark: pieces with fewer indices than this throw no shadow, the moon's would not be seen (cockpit.js sets it)
export const NIGHT={least:0};
export function install(R){const real=R.renderBufferDirect.bind(R),gl=R.getContext(),ext=WAY==='multi'&&gl.getExtension('WEBGL_multi_draw'),plain=gl.drawElements.bind(gl);let on=WAY!=='whole',left=0;
  gl.drawElements=(mode,count,type,at)=>{const n=left;if(!n)return plain(mode,count,type,at);left=0;const w=type===gl.UNSIGNED_INT?4:2;for(let i=0;i<n;i++)OFF[i]=ST[i]*w;if(ext)ext.multiDrawElementsWEBGL(mode,CT,0,type,OFF,0,n);else for(let i=0;i<n;i++)plain(mode,CT[i],type,OFF[i])};
  R.renderBufferDirect=(c,s,g,m,o,r)=>{const shadow=s===null;if(o.only&&!shadow)return;if(!o.cells||!on||m.wireframe)return real(c,s,g,m,o,r);
    planes(c);const n=pick(o,c,m.side,shadow,o.reach||0,150);if(!n)return;const D=g.drawRange,d0=D.start,d1=D.count;let sum=0;for(let i=0;i<n;i++)sum+=CT[i];if(shadow&&sum<Math.max(o.least||0,NIGHT.least))return;
    // three counts and draws 'sum' indices; the call itself is caught above and draws the stretches instead
    D.start=n===1?ST[0]:0;D.count=sum;left=n===1?0:n;try{real(c,s,g,m,o,r)}finally{left=0;D.start=d0;D.count=d1}R.info.runs=(R.info.runs||0)+n-1};
  return v=>on=v}
