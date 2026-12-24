// Adapter to exact bound 0589 page interpreter; full record SHA, only compact projection emitted.
import fs from 'node:fs';
import crypto from 'node:crypto';
import {run,parseBytes,canonical} from './model/blind.mjs';
import {DocumentError} from './model/admission.mjs';
const file=process.argv[2], max=8*1024*1024;
function project(rs){
 if(!rs.length)return {end:['refused']};
 const last=rs.at(-1);
 if(last.kind==='pre-entry')return {end:['preentry',last.report.cause]};
 if(last.kind!=='public-projection')return {end:['incomplete']};
 const p=last.projection, evs=rs.filter(r=>r.kind==='private-event');
 let end;
 if(Object.hasOwn(p,'result'))end=['return',p.result];
 else if(p.failure)end=['failure',p.failure.payload.definition,p.failure.payload.arguments];
 else {
   let r=evs.at(-1), t=r?.terminal?.stop;
   if(p.stop?.axis)end=['cut',p.stop.axis,[t.definition,t.occurrence,t.visit]];
   else if(t?.after)end=['interrupt',p.stop.cause,[t.definition,t.occurrence,t.visit],t.after,t.outstanding_at_stop];
   else end=['incomplete'];
 }
 let paid=[0n,0n],ledger=[];
 for(const e of evs){
   if(e.committed_prefix_after>e.committed_prefix_before){
     ledger.push([[e.definition,e.occurrence,e.visit],e.event_debit]);
     paid=[paid[0]+e.event_debit[0],paid[1]+e.event_debit[1]];
   }
 }
 let final=evs.at(-1)?.committed_pair??[0n,0n];
 let balance=evs.length?[evs[0].initial[0]-paid[0],evs[0].initial[1]-paid[1]]:null;
 return {end,paid,ledger,linked:p.available?[p.selected_debit,p.available]:null,balance,account:final[0]===paid[0]&&final[1]===paid[1]};
}
for(const line of fs.readFileSync(file,'utf8').split('\n')){
 if(!line)continue;
 const raw=Buffer.from(line), out={};
 for(const obs of ['ordinary','linked-exact']){
  const h=crypto.createHash('sha256');let n=0,rs=[],status='complete';
  try{run(parseBytes(raw),obs,o=>{
   const b=Buffer.from(canonical(o)+'\n');if(n+b.length>max)throw new RangeError('cap');n+=b.length;h.update(b);rs.push(o);
  })}catch(e){status=e instanceof DocumentError?'refused':e.message==='cap'?'cap':'incomplete'}
  let projection;
  try{projection=status==='complete'?project(rs):{end:[status]}}catch(e){projection={end:['adapter-error']};}
  out[obs]={projection,sha256:h.digest('hex'),bytes:n,lines:rs.length,status};
 }
 out.start_sha256=crypto.createHash('sha256').update(raw).digest('hex');
 console.log(canonical(out));
}
