import {pathToFileURL} from 'node:url';
import path from 'node:path';
import readline from 'node:readline';
import {createHash} from 'node:crypto';
const {run,parse,canonical}=await import(pathToFileURL(path.resolve(process.argv[2])));
for await (const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 let h=createHash('sha256'),size=0,count=0,last=null,paid=null,div=[0n,0n],ndiv=0,exit=0,error=null;
 try{
  let {start,observer}=JSON.parse(line);
  run(parse(start),observer,x=>{
   const s=canonical(x)+'\n',n=Buffer.byteLength(s);
   if(n>32000000)throw Error('record cap');
   h.update(s);size+=n;count++;last=x;
   if(x.kind==='private-event'){paid=x.committed_pair;if(x.event==='divmod'&&x.debit_attempted){ndiv++;div[0]+=BigInt(x.event_debit[0]);div[1]+=BigInt(x.event_debit[1]);}}
  });
 }catch(e){exit=e?.constructor?.name==='DocumentError'?2:3;error=String(e).slice(0,150)}
 const r={exit,size,lines:count,sha256:h.digest('hex'),last:last?.kind,result:last?.projection?.result,stop:last?.projection?.stop,paid,ndiv,div,error};
 console.log(JSON.stringify(r,(_,v)=>typeof v==='bigint'?v.toString():v));
}
