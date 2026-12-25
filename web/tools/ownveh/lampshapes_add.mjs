// Puts the lamp outlines of the own vehicles (lampshapes_add.json) into src/lampshapes.json of branch lights. Run once after that branch is joined: node tools/ownveh/lampshapes_add.mjs
import fs from 'fs';const f='src/lampshapes.json',A=JSON.parse(fs.readFileSync('tools/ownveh/lampshapes_add.json')),S=JSON.parse(fs.readFileSync(f));Object.assign(S,A);
fs.writeFileSync(f,'{\n'+Object.entries(S).map(([k,v])=>JSON.stringify(k)+':'+JSON.stringify(v)).join(',\n')+'\n}\n');console.log(Object.keys(A).length,'types added');
