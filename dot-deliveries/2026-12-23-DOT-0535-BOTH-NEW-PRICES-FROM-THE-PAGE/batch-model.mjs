import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import readline from 'node:readline';
import path from 'node:path';
const {run,parse,canonical}=await import(pathToFileURL(path.resolve(process.argv[2])));
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
for await (const l of rl){
 let size=0,h=createHash('sha256'),exit=0;
 try{
  const {start,observer}=JSON.parse(l),d=parse(start);
  let seen=false;
  const emit=x=>{let s=canonical(x)+'\n',n=Buffer.byteLength(s);if(n>32000000)throw Error('record cap');h.update(s);size+=n;seen=true};
  const r=run(d,observer,emit);
  if(!seen)for(const x of r||[])emit(x);
 }catch(e){exit=e?.constructor?.name==='DocumentError'?2:3}
 console.log(JSON.stringify({exit,size,sha256:h.digest('hex')}));
}
