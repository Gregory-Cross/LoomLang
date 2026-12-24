import readline from 'node:readline';
import {run,parse,canonical} from './blind.mjs';
for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 let r=JSON.parse(line),d=r.doc;
 function outcome(d){let ls=run(parse(JSON.stringify(d)),'ordinary');let z=ls.at(-1),p=ls.findLast(x=>x.kind==='private-event')?.committed_pair;return {projection:z.projection,paid:p}}
 try{let a=outcome(d);let b=null;if(r.group==='typo'){d.program.definitions.d.sites.r[1]='sub';b=outcome(d)}
 console.log(canonical({group:r.group,name:r.name,original:a,typo:b,public_equal:b?canonical(a.projection)===canonical(b.projection):null,paid_equal:b?canonical(a.paid)===canonical(b.paid):null}))
 }catch(e){console.log(JSON.stringify({group:r.group,name:r.name,error:String(e)}))}
}
