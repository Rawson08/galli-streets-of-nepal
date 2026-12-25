// Packs the baked places. usage: node tools/cockpit/pack.mjs <raw folder>   -> public/data/k/*.glb
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';import {reorder} from '@gltf-transform/functions';import fs from 'fs';
await MeshoptEncoder.ready;await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder}),d=process.argv[2];
for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.glb'))){const D=await io.read(d+'/'+f);await D.transform(reorder({encoder:MeshoptEncoder}));
 // positions to a twentieth of a millimetre, small ones as short numbers
 for(const m of D.getRoot().listMeshes())for(const p of m.listPrimitives()){const n=p.getAttribute('POSITION').getCount(),i=p.getIndices();if(n<65536&&i.getComponentType()===5125)i.setArray(new Uint16Array(i.getArray()))}
 D.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});const b=await io.writeBinary(D);fs.writeFileSync('public/data/k/'+f,b);let v=0;for(const m of D.getRoot().listMeshes())for(const p of m.listPrimitives())v+=p.getAttribute('POSITION').getCount();console.log(f,(b.length>>10)+' KB',v,'corners')}
