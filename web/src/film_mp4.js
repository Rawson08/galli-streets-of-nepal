// The smallest MP4 file that holds one H.264 picture track with even timing. Header first, so it also plays while it downloads.
// info = {w,h,fps,avcC(Uint8Array)}, S = [{data:Uint8Array,key:bool}] in playing order. Gives a Blob.
export function mp4({w,h,fps,avcC},S){
  const u32=n=>[n>>>24&255,n>>>16&255,n>>>8&255,n&255],u16=n=>[n>>8&255,n&255],str=s=>[...s].map(c=>c.charCodeAt(0)),z=n=>Array(n).fill(0);
  const join=l=>{let n=0;for(const a of l)n+=a.length;const o=new Uint8Array(n);n=0;for(const a of l){o.set(a,n);n+=a.length}return o},box=(t,...l)=>{const b=join(l);return join([u32(b.length+8),str(t),b])},full=(t,v,f,...l)=>box(t,[v,...u32(f).slice(1)],...l);
  const N=S.length,T=fps*1000,D=N*1000,M=[...u32(65536),...z(12),...u32(65536),...z(12),...u32(1073741824)],keys=[];S.forEach((s,i)=>s.key&&keys.push(i+1));let size=8;for(const s of S)size+=s.data.length;
  const avc1=box('avc1',z(6),u16(1),z(16),u16(w),u16(h),u32(0x480000),u32(0x480000),z(4),u16(1),z(32),u16(24),[255,255],box('avcC',avcC),box('colr',str('nclx'),u16(1),u16(1),u16(1),[0]));
  const head=at=>{const stbl=box('stbl',full('stsd',0,0,u32(1),avc1),full('stts',0,0,u32(1),u32(N),u32(1000)),full('stss',0,0,u32(keys.length),join(keys.map(u32))),full('stsc',0,0,u32(1),u32(1),u32(N),u32(1)),full('stsz',0,0,u32(0),u32(N),join(S.map(s=>u32(s.data.length)))),full('stco',0,0,u32(1),u32(at)));
    return box('moov',full('mvhd',0,0,z(8),u32(T),u32(D),u32(65536),u16(256),z(10),M,z(24),u32(2)),box('trak',full('tkhd',0,3,z(8),u32(1),z(4),u32(D),z(8),z(8),M,u32(w*65536),u32(h*65536)),box('mdia',full('mdhd',0,0,z(8),u32(T),u32(D),u16(0x55c4),z(2)),full('hdlr',0,0,z(4),str('vide'),z(12),str('Video'),[0]),box('minf',full('vmhd',0,1,z(8)),box('dinf',full('dref',0,0,u32(1),full('url ',0,1))),stbl))))};
  const f=box('ftyp',str('isom'),u32(512),str('isomiso2avc1mp41')),at=f.length+head(0).length+8;
  return new Blob([f,head(at),join([u32(size),str('mdat')]),...S.map(s=>s.data)],{type:'video/mp4'})}
