// Turning on foot as it is played: he stands, walks or runs one way and the stick or key goes another way. Is every leg one that a person could have?
// PORT=8420 node tools/turn_test.mjs <out folder> <BEFORE or AFTER> [pic]
import fs from 'fs';import {open,at} from './_mv.mjs';import {turns,cases} from './_turn.mjs';
const [,,out,word='',pic]=process.argv;fs.mkdirSync(out,{recursive:true});const {b,p,errors}=await open({q:pic?'q=mid':'q=low&phone=weak&touch',w:2400,h:1500});
try{await p.waitForFunction(()=>G.moves?.clips.on,null,{timeout:40000});await p.addStyleTag({content:'body>*:not(#strip){display:none!important}'});
await p.evaluate(turns,word);
 await at(p,...await p.evaluate(()=>[P.pos.x,P.pos.z]));
 const L=cases();const A=[];for(const c of L){const r=await p.evaluate(c=>turn(c).N,c);A.push({n:c.n,...r});console.log(c.n.padEnd(34),`toes out ${r.toeOut|0} in ${r.toeIn|0}  knee ${r.knee|0}  toe-knee ${r.tk|0}  side ${r.cross}  far ${r.far}  slide ${r.slide}  spin ${r.spin|0}  turned ${r.t} s  half a metre ${r.go} s`)}
 const M=k=>Math.max(...A.map(a=>a[k]));console.log('WORST','toes out',M('toeOut'),'in',M('toeIn'),'knee',M('knee'),'toe against knee',M('tk'),'side',Math.min(...A.map(a=>a.cross)),'far',M('far'),'slide',M('slide'));
 fs.writeFileSync(`${out}/${word}.json`,JSON.stringify(A,null,1));
 if(pic)for(const[c,name,e]of[[{from:'',to:'run',key:1,a:Math.PI},'standing with his face to the camera, then the up arrow',3],[{from:'run',to:'run',key:1,a:Math.PI},'running towards the camera, then the up arrow',3],[{from:'walk',to:'walk',a:Math.PI},'walking towards the camera, then stick up',4],[{from:'',to:'run',key:1,a:Math.PI/2},'standing sideways, then the up arrow',3],[{from:'',to:'walk',a:Math.PI*.75},'standing, 135 degrees, then a gentle stick',4]]){const i=name.replace(/[^a-z0-9]+/g,'_');await p.evaluate(async([c,name,e])=>{const r=turn(c).R.filter((_,i)=>i%e===e-1);await strip(['side','back','top'].map(view=>({R:r,view})),name)},[c,name,e]);await p.locator('#strip').screenshot({path:`${out}/${word}_${i}.png`})}
 if(errors.length)console.log('ERRORS',errors.slice(0,3))}finally{await b.close()}
