const fs=require('fs'),zlib=require('zlib');
const table=Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n>>>0;});
function crc(b){let n=0xffffffff;for(const x of b)n=table[(n^x)&255]^(n>>>8);return(n^0xffffffff)>>>0;}
function chunk(t,b){const type=Buffer.from(t),len=Buffer.alloc(4),sum=Buffer.alloc(4);len.writeUInt32BE(b.length);sum.writeUInt32BE(crc(Buffer.concat([type,b])));return Buffer.concat([len,type,b,sum]);}
function write(file,w,h,pixels){if(fs.existsSync(file))throw Error('Refusing overwrite '+file);const header=Buffer.alloc(13);header.writeUInt32BE(w);header.writeUInt32BE(h,4);header[8]=8;header[9]=6;const rows=Buffer.alloc(h*(w*4+1));for(let y=0;y<h;y++)pixels.copy(rows,y*(w*4+1)+1,y*w*4,(y+1)*w*4);fs.writeFileSync(file,Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',header),chunk('IDAT',zlib.deflateSync(rows,{level:9})),chunk('IEND',Buffer.alloc(0))]));}
function read(file){const b=fs.readFileSync(file);if(!b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])))throw Error('PNG signature');let p=8,parts=[],w,h,type;
 while(p<b.length){const n=b.readUInt32BE(p),t=b.subarray(p+4,p+8).toString(),data=b.subarray(p+8,p+8+n);if(crc(b.subarray(p+4,p+8+n))!==b.readUInt32BE(p+8+n))throw Error('PNG CRC');if(t==='IHDR'){w=data.readUInt32BE();h=data.readUInt32BE(4);if(data[8]!==8||data[12]!==0)throw Error('Unsupported PNG');type=data[9];}if(t==='IDAT')parts.push(data);p+=n+12;}
 const c=type===6?4:type===2?3:0;if(!c)throw Error('Unsupported color type '+type);const raw=zlib.inflateSync(Buffer.concat(parts)),rgba=Buffer.alloc(w*h*4),stride=w*c;let prev=Buffer.alloc(stride),pos=0;
 const paeth=(a,b,c)=>{const p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c;};
 for(let y=0;y<h;y++){const f=raw[pos++],row=Buffer.alloc(stride);for(let x=0;x<stride;x++){const a=x>=c?row[x-c]:0,d=prev[x],e=x>=c?prev[x-c]:0;row[x]=(raw[pos++]+(f===0?0:f===1?a:f===2?d:f===3?Math.floor((a+d)/2):f===4?paeth(a,d,e):(()=>{throw Error('Filter')})()))&255;}for(let x=0;x<w;x++){for(let k=0;k<3;k++)rgba[(y*w+x)*4+k]=row[x*c+k];rgba[(y*w+x)*4+3]=c===4?row[x*c+3]:255;}prev=row;}return{w,h,rgba};
}
module.exports={write,read};
