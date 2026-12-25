// Read-only audit of the explicitly permitted delivered packs. No Unreal access.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'..'),base='Art/dot';
const packs={galli_v003:'Galli_Parts_v003',galli_v004:'Galli_QualityPairs_v004',galli_v005:'Galli_Parts_v005',galli_v007:'Galli_SurfaceStudy_v007'};
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const reports=[];
for(const [id,folder]of Object.entries(packs)){
 const dir=path.join(base,folder),inventory=fs.readFileSync(path.join(dir,'SHA256SUMS.txt'),'utf8');let checked=0,fail=[];
 for(const line of inventory.trim().split(/\r?\n/)){
  const m=line.match(/^([a-fA-F0-9]{64})\s+(.+)$/);if(!m)throw Error('Inventory format');const p=path.join(dir,m[2].trim());if(!fs.existsSync(p)||hash(fs.readFileSync(p))!==m[1].toLowerCase())fail.push(m[2]);checked++;
 }
 const reg=JSON.parse(fs.readFileSync(path.join(dir,'asset_registry.json')));
 reports.push({package_id:id,folder,inventory_entries:checked,failed:fail,registry_sha256:hash(fs.readFileSync(path.join(dir,'asset_registry.json'))),asset_ids:reg.assets.map(a=>a.asset_id)});
 if(fail.length)throw Error('Delivered inventory mismatch: '+folder+' '+fail.join(', '));
}
const indexPath=path.join(base,'Galli_Reference_Index_v009_r4/asset-index.json'),index=JSON.parse(fs.readFileSync(indexPath));
const timber=index.entries.filter(e=>/window/i.test(e.ref.asset_id)&&/wood|timber/i.test(e.ref.asset_id+' '+(e.description||'')+' '+e.display_name));
const desired={galli_v003:['wall_pillar','floor_beam','balcony_rail','parapet'],galli_v004:['rolling_shutter','window_grill'],galli_v005:['shop_glass_front','signboard_frame','wood_house_door'],galli_v007:['wall_plain','wall_window_opening']};
const selected=index.entries.filter(e=>desired[e.ref.package_id]?.includes(e.ref.asset_id)&&(e.ref.package_id!=='galli_v007'||e.ref.material_preset==='new'));
let refs=[];
for(const e of selected){const file=path.join(base,packs[e.ref.package_id],e.export.relative_path),b=fs.readFileSync(file);if(e.export.sha256!==hash(b))throw Error('r4 index differs from delivered bytes: '+file);refs.push({ref:e.ref,file,relative_path:e.export.relative_path,bytes:b.length,sha256:hash(b),metrics:e.metrics,pivot:e.pivot_reported});}
function glb(file){const raw=fs.readFileSync(file);let p=12,doc,bin;while(p<raw.length){const n=raw.readUInt32LE(p),t=raw.subarray(p+4,p+8).toString();if(t==='JSON')doc=JSON.parse(raw.subarray(p+8,p+8+n).toString());if(t==='BIN\0')bin=raw.subarray(p+8,p+8+n);p+=8+n;}
 function acc(n){const a=doc.accessors[n],v=doc.bufferViews[a.bufferView],c={VEC3:3,VEC2:2,SCALAR:1}[a.type],s={5126:4,5123:2,5125:4}[a.componentType];return Array.from({length:a.count},(_,i)=>Array.from({length:c},(_,j)=>{const off=(v.byteOffset||0)+(a.byteOffset||0)+i*(v.byteStride||c*s)+j*s;return a.componentType===5126?bin.readFloatLE(off):a.componentType===5123?bin.readUInt16LE(off):bin.readUInt32LE(off);}));}return {doc,acc};}
const signs=[];
for(const r of refs.filter(r=>r.ref.asset_id==='signboard_frame')){
 const {doc,acc}=glb(r.file);const mat=doc.materials.findIndex(m=>m.name==='SignFace');const prim=doc.meshes[0].primitives.filter(p=>p.material===mat);if(prim.length!==1)throw Error('Expected one SignFace primitive');const p=prim[0],pos=acc(p.attributes.POSITION),uv=acc(p.attributes.TEXCOORD_0),norm=acc(p.attributes.NORMAL);const xmin=Math.min(...pos.map(p=>p[0])),xmax=Math.max(...pos.map(p=>p[0])),zmin=Math.min(...pos.map(p=>p[1])),zmax=Math.max(...pos.map(p=>p[1]));
 for(let i=0;i<pos.length;i++){if(Math.abs(uv[i][0]-(pos[i][0]-xmin)/(xmax-xmin))>1e-5||Math.abs(uv[i][1]-(zmax-pos[i][1])/(zmax-zmin))>1e-5||norm[i][2]<.99)throw Error('Sign orientation/full-face UV failed');}
 signs.push({ref:r.ref,face_width_m:xmax-xmin,face_height_m:zmax-zmin,uv:'PASS full 0..1; U left-to-right; glTF V image-top-to-bottom; front Blender -Y',front_y_m:-pos[0][2]});
}
const report={status:'PASS',packs:reports,index_sha256:hash(fs.readFileSync(indexPath)),index_entries:index.entries.length,selected_references:refs.length,timber_window_matches:timber.map(e=>({ref:e.ref,description:e.description})),sign_face_checks:signs,limits:'Fresh byte/registry and sign-UV verification only. No UE or source/placement survey verification.'};
fs.writeFileSync(path.join(root,'qa/existing_pack_audit.json'),JSON.stringify(report,null,2)+'\n');fs.writeFileSync(path.join(root,'existing_refs.json'),JSON.stringify(refs,null,2)+'\n');
console.log(JSON.stringify({status:report.status,inventory_entries:reports.map(p=>[p.package_id,p.inventory_entries]),index_entries:index.entries.length,selected:refs.length,timber_matches:timber.length,signs}));
