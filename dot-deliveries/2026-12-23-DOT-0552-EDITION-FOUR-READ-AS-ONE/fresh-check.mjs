import readline from 'node:readline';
import {createHash} from 'node:crypto';
import {run,parse,canonical} from './model/blind.mjs';
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
for await(const l of rl){
 let {start,observer}=JSON.parse(l),h=createHash('sha256'),exit=0,event=null,last=null;
 try{
  let d=parse(start);run(d,observer,x=>{h.update(canonical(x)+'\n');if(['shl','mul','divmod'].includes(x.event))event=x;last=x});
 }catch(e){exit=e?.constructor?.name==='DocumentError'?2:3}
 console.log(canonical({exit,sha:h.digest('hex'),requested:event?.requested??null,debit:event?.event_debit??null,projection:last?.projection??null,phase:event?.phase??null}));
}
