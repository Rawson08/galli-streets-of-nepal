// Runs in the worker: the road meets every bridge without a hole or a step.
// The map cuts the road's end at a slant and the deck's end square, or lays one a few cm higher: slits up to over a metre deep and edges of 4-8 cm stay open.
// Along lines 30 cm apart, from 3 m on the deck to 9 m off it, what is drawn is compared with the height the wheels feel: slits are filled with tarmac and small steps get a ramp of 6 %.
// bridge_ends.json comes from  tools/bridge_ends.mjs list ; the same tool tests the result. The footway ramps of the Tinau bridge belong to its model (tools/landmarks/bridge.py).
import {opened} from './road_open.js';import L from './bridge_ends.json';   // [x, z of the end, direction away from the bridge x, z, half width with footways]
const S=200,DS=.05,DO=.3,A0=-3,A1=9,N=Math.round((A1-A0)/DS)+1,GAP=.06,STEP=.095,RISE=.06,FAR=26,EACH=4,TAR=[67,66,63,1];
export function ends(out,key,yb){const[a,b]=key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128,H=out.height,PV=out.paved;
  const gy=(x,z)=>{const u=Math.min(127.99,x+64),v=Math.min(127.99,z+64),i=u|0,j=v|0,f=u-i,g=v-j,k=j*129+i;return((H[k]*(1-f)+H[k+1]*f)*(1-g)+(H[k+129]*(1-f)+H[k+130]*f)*g)/50},P=[],C=[],I=[],n0=out.build?out.build.pos.length/3:0;
  for(const[ex,ez,dx,dz,hw]of L){const X=ex-ox,Z=ez-oz;if(Math.abs(X)>64+12+hw||Math.abs(Z)>64+12+hw)continue;
    const M=Math.round(2*hw/DO)+1,Y=new Float32Array(N*M).fill(-1e9),K=new Int32Array(N*M).fill(-1),px=(i,m)=>X+dx*(A0+i*DS)-dz*(m*DO-hw),pz=(i,m)=>Z+dz*(A0+i*DS)+dx*(m*DO-hw);
    // what is drawn there, seen from above
    // (whole triangles are thrown out by plain numbers first: most of a square is nowhere near)
    const HT=new Float32Array(N*M).fill(NaN);for(let m=0;m<M;m++)for(let i=0;i<N;i++){const x=px(i,m),z=pz(i,m);if(x>=-64&&x<=64&&z>=-64&&z<=64)HT[m*N+i]=gy(x,z)}
    const cx=(X+dx*3)*S,cz=(Z+dz*3)*S,far=Math.hypot(6,hw)*S;
    for(let s=0;s<2;s++){const q=s?out.build:out.ground;if(!q)continue;const p=q.pos,ix=q.ix,n=ix.length;for(let t=0;t<n;t+=3){const a=ix[t]*3,b=ix[t+1]*3,c=ix[t+2]*3,ax=p[a],az=p[a+2],bx=p[b],bz=p[b+2],kx=p[c],kz=p[c+2];
        if(ax<cx-far&&bx<cx-far&&kx<cx-far||ax>cx+far&&bx>cx+far&&kx>cx+far||az<cz-far&&bz<cz-far&&kz<cz-far||az>cz+far&&bz>cz+far&&kz>cz+far)continue;
        if((bz-az)*(kx-ax)-(bx-ax)*(kz-az)<=0)continue;   // only what faces up
        const u0=((ax/S-X)*dx+(az/S-Z)*dz-A0)/DS,w0=((az/S-Z)*dx-(ax/S-X)*dz+hw)/DO,u1=((bx/S-X)*dx+(bz/S-Z)*dz-A0)/DS,w1=((bz/S-Z)*dx-(bx/S-X)*dz+hw)/DO,u2=((kx/S-X)*dx+(kz/S-Z)*dz-A0)/DS,w2=((kz/S-Z)*dx-(kx/S-X)*dz+hw)/DO,D=(w1-w2)*(u0-u2)+(u2-u1)*(w0-w2);if(Math.abs(D)<1e-6)continue;
        const y0=p[a+1]/S,y1=p[b+1]/S,y2=p[c+1]/S,m0=Math.max(0,Math.ceil(Math.min(w0,w1,w2))),m1=Math.min(M-1,Math.floor(Math.max(w0,w1,w2))),i0=Math.max(0,Math.ceil(Math.min(u0,u1,u2))),i1=Math.min(N-1,Math.floor(Math.max(u0,u1,u2))),k4=ix[t]*4,own=s===1&&q.col[k4]<130&&q.col[k4+1]<130&&q.col[k4+2]<130,fa=(w1-w2)/D,ga=(w2-w0)/D;
        for(let m=m0;m<=m1;m++){let f=fa*(i0-u2)+(u2-u1)*(m-w2)/D,g=ga*(i0-u2)+(u0-u2)*(m-w2)/D;for(let i=i0,k=m*N+i0;i<=i1;i++,k++,f+=fa,g+=ga){if(f<-1e-4||g<-1e-4||f+g>1.0001)continue;const y=f*y0+g*y1+(1-f-g)*y2;if(y>Y[k]&&y<=HT[k]+.35){Y[k]=y;if(own)K[k]=k4}}}}}
    const flat=(k,i,y)=>{for(let j=4;j<=FAR;j+=2)if(i-j>=0&&Y[k-j]>y+.012+RISE*DS*j||i+j<N&&Y[k+j]>y+.012+RISE*DS*j)return false;return true};   // nothing higher near: no ramp
    const R=new Float32Array(N*M).fill(NaN),bad=new Uint8Array(N*M);let any=false;
    for(let m=0;m<M;m++)for(let i=0;i<N;i++){const k=m*N+i,h=HT[k];if(h!==h)continue;const x=px(i,m),z=pz(i,m),c=Math.min(127,z+64|0)*128+Math.min(127,x+64|0),road=PV[c>>3]&128>>(c&7),y=Y[k],even=q=>q<0||q>=N||Math.abs(Y[m*N+q]-y)<.03,slit=y<h-GAP&&(y<h-.3||!even(i-20)||!even(i+20))/* a road that lies evenly is right: then the felt height is wrong */,at=slit?h:y;if(slit&&!road)continue;let e=-1e9,w=-1;
      if(!slit&&i&&i<N-1&&Y[k-1]<=y+.004&&Y[k+1]<=y+.004&&flat(k,i,y)){R[k]=y-.01;continue}
      for(let j=Math.max(0,i-FAR),j1=Math.min(N-1,i+FAR);j<=j1;j++){const q=Y[m*N+j],r=q-at;if(r>STEP||r<-STEP||!slit&&r<=0)continue;const v=q-RISE*DS*Math.abs(j-i);if(v>e){e=v;w=j}}
      if(slit){R[k]=e>-1e8?e:h-.012;bad[k]=1;any=true}else if(e>y+.012){R[k]=e;bad[k]=1;any=true}else R[k]=y-.01;if(w>=0&&K[k]<0)K[k]=K[m*N+w]}
    // the ground the wheels feel (one point a metre) follows the road that is seen; points at the rim of the square are shared with the next one and stay
    {const h1=hw-2.4+1.1,U=out.under;for(let j=Math.max(1,Math.floor(Z+64-13));j<=Math.min(127,Z+64+13);j++)for(let i=Math.max(1,Math.floor(X+64-13));i<=Math.min(127,X+64+13);i++){const x=i-64-X,z=j-64-Z,u=Math.round((x*dx+z*dz-A0)/DS),w=z*dx-x*dz,m=Math.round((w+hw)/DO);if(u<0||u>=N||Math.abs(w)>h1||m<0||m>=M)continue;let r=R[m*N+u];for(let q=1,g=w>0?-1:1;Number.isNaN(r)&&q<5&&m+g*q>=0&&m+g*q<M;q++)r=R[(m+g*q)*N+u];/* just beside the tarmac: as high as its edge */if(Number.isNaN(r))continue;const k=j*129+i,d=Math.round(r*50+.4)-H[k];if(!d||Math.abs(d)>13||d<0&&opened(i-64+ox,j-64+oz))continue;H[k]+=d;if(U&&U[k])U[k]=Math.max(0,U[k]+d)}}
    if(!any)continue;
    // the patch: only round what was found
    const V=new Map,nb=Math.ceil(N/EACH),NB=new Uint8Array(nb*M),vert=(i,m)=>{const k=m*N+i;let v=V.get(k);if(v===undefined){v=n0+P.length/3;P.push(Math.round(px(i,m)*S),Math.round(R[k]*S),Math.round(pz(i,m)*S));const c=K[k],q=out.build?.col;c>=0?C.push(q[c],q[c+1],q[c+2],q[c+3]):C.push(...TAR);V.set(k,v)}return v};
    for(let m=0;m<M;m++)for(let i=0;i<N;i++)if(bad[m*N+i]){const c=i/EACH|0;for(let q=Math.max(0,m-2);q<=Math.min(M-1,m+1);q++)for(let j=Math.max(0,c-2);j<=Math.min(nb-1,c+1);j++)NB[q*nb+j]=1;i+=EACH-1-i%EACH}
    for(let m=0;m+1<M;m++)for(let i=0;i+EACH<N;i+=EACH){if(!NB[m*nb+i/EACH])continue;const Q=[m*N+i,m*N+i+EACH,(m+1)*N+i,(m+1)*N+i+EACH].map(k=>R[k]);if(Q.some(Number.isNaN)||Math.max(...Q)-Math.min(...Q)>.12)continue;const p=vert(i,m),q=vert(i+EACH,m),r=vert(i,m+1),s=vert(i+EACH,m+1);I.push(p,r,q,q,r,s)}}
  if(!I.length)return;const B=out.build,n=n0+P.length/3,cat=(A,b,k)=>{const o=new A.constructor(n*k);o.set(A);if(b)o.set(b,n0*k);return o};
  if(!B){out.build={pos:Int16Array.from(P),nor:Int8Array.from({length:n*4},(_,i)=>i%4===1?127:0),col:Uint8Array.from(C),uv:null,ix:n>65535?Uint32Array.from(I):Uint16Array.from(I)};return}
  const ix=new(n>65535?Uint32Array:Uint16Array)(B.ix.length+I.length);ix.set(B.ix);ix.set(I,B.ix.length);B.pos=cat(B.pos,P,3);B.nor=cat(B.nor,Int8Array.from({length:P.length/3*4},(_,i)=>i%4===1?127:0),4);B.col=cat(B.col,C,4);if(B.uv)B.uv=cat(B.uv,null,2);B.ix=ix}
