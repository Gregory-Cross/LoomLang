import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import readline from 'node:readline';
import path from 'node:path';
const {run,parseBytes,canonical}=await import(pathToFileURL(path.resolve(process.argv[2])));
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
for await (const l of rl){
 let size=0,lines=0,h=createHash('sha256'),exit=0,refusal=null,why=null,events=0,kinds={};
 try{
  const {raw,observer}=JSON.parse(l),d=parseBytes(Buffer.from(raw,'base64'));
  const emit=x=>{let s=canonical(x)+'\n',n=Buffer.byteLength(s);if(n>32000000||size+n>134217728)throw Error('record cap');h.update(s);size+=n;lines++;if(x.kind==='private-event'){events++;kinds[x.event]=(kinds[x.event]||0)+1}else kinds[x.kind==='private-structure'?x.transition:x.kind]=(kinds[x.kind==='private-structure'?x.transition:x.kind]||0)+1};
  const r=run(d,observer,emit);
  if(!lines)for(const x of r||[])emit(x);
 }catch(e){let name=e?.constructor?.name;exit=['DocumentError','ReaderError'].includes(name)?2:3;refusal=exit===2?(name==='ReaderError'?'reader:':'program:'):null;why=exit===3?name+': '+String(e.message).slice(0,120):null}
 console.log(JSON.stringify({exit,size,sha256:h.digest('hex'),lines,refusal,why,events,kinds}));
}
