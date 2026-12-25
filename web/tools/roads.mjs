// roads.json: first point, then steps, in decimetres
export const steps=j=>j.d?j.d.map(r=>{let x=0,z=0;const p=[];for(let i=0;i<r.p.length;i+=2){x+=r.p[i];z+=r.p[i+1];p.push(x/10,z/10)}return{...r,p}}):j;
