// No telephone numbers in the game, not even made-up ones: somebody could own them. Without a browser:  node tools/phone_check.mjs
// Reads everything that puts words on boards, shutters, vehicles, posters and papers: the game (src), the page, the word lists (docs) and the tools that paint the picture sheets.
// It finds numbers written out (071-..., 98........, +977 ..., in both kinds of digits) and code that puts them together (a prefix with the rest by chance, a row of digits in the word sheet).
// A picture sheet painted by hand cannot be read here: look at it.
import {readFileSync,existsSync,readdirSync,statSync} from 'node:fs';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('..',import.meta.url)),SELF=/tools\/phone_check\.mjs$/,latin=s=>s.replace(/[०-९]/g,c=>c.charCodeAt(0)-0x966);
const SEP='[ .\\-–‑/]?',RULES=[
  ['a mobile number',new RegExp(`(?<![\\w.,#-])9[678]${SEP}(?:[\\dxX]${SEP}){7}[\\dxX](?![\\w.,])`)],
  ['a town number',new RegExp(`(?<![\\w.,#-])0(?:71|1|61|56|21|41|81|91)[ \\-–/](?:[\\dxX]${SEP}){5,6}(?![\\w.])`)],
  ['a town number',/(?<![\w.,#-])071\d{6}(?!\w)/],['the code of Nepal',/\+ ?977/],
  ['a number put together',/['"`](?:\+?977|0?71|9[78]\d{0,6})[ \-]?(?:\$\{|['"`]\s*\+)/],['a number put together',/['"`](?:0?71|9[678])-?['"`]\s*,\s*\.\.\./]];
export function find(text){const out=[];latin(text).split('\n').forEach((l,i)=>{for(const[n,r]of RULES){const m=l.match(r);if(m)out.push([i+1,n,m[0]])}});return out}
// the files git knows; a copy without git (a ZIP from the website of the project) is read folder by folder
export function list(git=true){const T=['src','docs','tools','public/index.html','public/manifest.json'];if(git&&existsSync(root+'.git'))return execFileSync('git',['ls-files','-co','--exclude-standard',...T],{cwd:root,encoding:'utf8'}).split('\n');
  const out=[],go=q=>{if(!existsSync(root+q))return;if(!statSync(root+q).isDirectory())return out.push(q);for(const n of readdirSync(root+q))if(n!=='node_modules'&&n[0]!=='.')go(q+'/'+n)};T.forEach(go);return out}
export function check(){const bad=[],files=list().filter(f=>/\.(js|mjs|py|json|html|css|txt)$/.test(f)&&!SELF.test(f)&&existsSync(root+f));
  for(const f of files){/* long lists of measures are no text: only what stands in quotes counts in json */let t=readFileSync(root+f,'utf8');if(f.endsWith('.json'))t=t.split('\n').map(l=>(l.match(/"[^"]*"/g)||[]).join(' ')).join('\n');for(const[l,n,m]of find(t))bad.push(`${f}:${l} ${n}: ${m}`)}
  // the shader of the boards can only show what is in the word list: no single digits to put in a row, nothing longer than a year
  const J=JSON.parse(readFileSync(root+'docs/boards.json','utf8')),W=[];(function walk(o,k){if(k==='about')return;if(typeof o==='string'){if(k!=='picture'&&!/^#?[\da-f]{6}$/i.test(o))W.push(o)}else if(o&&typeof o==='object')for(const q in o)walk(o[q],Array.isArray(o)?k:q)})(J,'');
  for(const w of W)if(/\d{5}|\d[\d \-]{5,}\d/.test(latin(w)))bad.push('docs/boards.json a word with a long number: '+w);
  if(/['"`](?:0123456789|०१२३४५६७८९)[-–]?['"`]/.test(readFileSync(root+'tools/bake_boards.mjs','utf8')))bad.push('tools/bake_boards.mjs a row of digits in the word sheet');
  return bad}
if(process.argv[1]&&fileURLToPath(import.meta.url).toLowerCase()===process.argv[1].replace(/\//g,'\\').toLowerCase()||process.argv[1]?.endsWith('phone_check.mjs')){
  // the check checks itself first
  const yes=['फोन 071-012345','०७१-५४०१२३','98XXXXXXXX','९८४७०१२३४५','984-7012345','+977 71','`98${n}`',"'071-'+n","'9847'+r"],no=['2083','रु 250 / 350','11:00 2:15 5:30','x:98.123456','0.9812345678','lu 71 pa 3602','#981234','[98,187,160]','v=98123'+'45678.5e3'];
  const wrong=[...yes.filter(s=>!find(s).length).map(s=>'missed '+s),...no.filter(s=>find(s).length).map(s=>'false alarm '+s)];if(wrong.length){console.error('the check itself is broken: '+wrong.join(' | '));process.exit(2)}
  const b=check();console.log(b.length?b.join('\n')+'\nFAILED: '+b.length:'no telephone numbers');process.exit(b.length?1:0)}
