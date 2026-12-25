// Do the numbers in src/boards_made.json belong to the sheet of shop boards in use? node tools/boards_made.mjs
import fs from 'fs';const J=f=>JSON.parse(fs.readFileSync(f,'utf8')),M=J('src/boards_made.json'),R=J('src/realshops_data.json'),n=Math.max(...R.map(r=>r[4]))+1,L=Object.values(M.made).flat();
const ok=M.n===n&&L.every(i=>R.some(r=>r[4]===i));console.log(ok?'PASS':'FAIL',`list made for ${M.n} boards, the shops use ${n}; ${L.length} boards get a made-up name, on ${R.filter(r=>L.includes(r[4])).length} shops`);process.exit(ok?0:1);
