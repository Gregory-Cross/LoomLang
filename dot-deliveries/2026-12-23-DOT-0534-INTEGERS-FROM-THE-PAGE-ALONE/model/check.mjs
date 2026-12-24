import fs from 'node:fs';
import readline from 'node:readline';
import {run,parse,canonical} from './blind.mjs';
const counts={},mismatch=[],errors=[],rows={},status={},digest=(await import('node:crypto')).createHash('sha256');
let n=0,failed=0;
for await (const l of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 digest.update(l+'\n');const r=JSON.parse(l);n++;
 const key=r.suite;counts[key]??={total:0,match:0,different:0,incomplete:0};counts[key].total++;
 try{
  const records=run(parse(r.doc),r.observer),last=records.at(-1);
  if(last?.kind!=='public-projection')throw Error('nonterminal');
  const paid=records.findLast(x=>x.kind==='private-event')?.committed_pair||[0n,0n];
  const answer=canonical(last.projection);
  if(answer!==r.expected||canonical(paid)!==JSON.stringify(r.paid)){
   counts[key].different++;if(mismatch.length<15)mismatch.push({suite:key,name:r.name,scenario:r.scenario,op:r.op,observer:r.observer,expected:r.expected,actual:answer,paid:canonical(paid),doc_sha256:(await import('node:crypto')).createHash('sha256').update(r.doc).digest('hex')})
  }else counts[key].match++;
  let ev=records.find(x=>x.occurrence==='r'&&x.kind==='private-event');if(ev){const q=ev.fragments.find(f=>f.phase==='Quote');if(q){let row=q.integer_price.route;rows[row]??={paid:0,refused:0,interrupted:0};let k=ev.terminal.stop?.cause?'interrupted':ev.terminal.stop?'refused':'paid';rows[row][k]++}}
 }catch(e){counts[key].incomplete++;if(errors.length<15)errors.push({suite:key,name:r.name,scenario:r.scenario,op:r.op,observer:r.observer,error:String(e).split('\n')[0]})}
}
console.log(JSON.stringify({n,counts,rows,stream_sha256:digest.digest('hex'),mismatch,errors},null,2));
