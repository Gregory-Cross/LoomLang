// Frozen model adapter. Raw model records are streamed to a hash only.
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {run,parseBytes,canonical} from '../delivery/model/blind.mjs';
import {ReaderError} from '../delivery/model/reader.mjs';
import {DocumentError} from '../delivery/model/admission.mjs';
const root=path.dirname(fileURLToPath(import.meta.url)), max=8*1024*1024;
const [first,last,source='fresh.jsonl']=process.argv.slice(2).map((x,i)=>i<2?Number(x):x);
const lines=fs.readFileSync(path.join(root,source)).toString('utf8').trimEnd().split('\n');
const out=fs.openSync(path.join(root,source.replace('.jsonl','')+'-model-'+String(first).padStart(5,'0')+'-'+String(last).padStart(5,'0')+'.jsonl'),'w');
const hCounts={};
let begin=Date.now(),count=0;
for(let i=first;i<last;i++){
 const raw=source==='handraw.jsonl'?Buffer.from(JSON.parse(lines[i]).hex,'hex'):Buffer.from(lines[i],'utf8');
 for(const observer of ['ordinary','linked-exact']){
  const hash=crypto.createHash('sha256');
  let bytes=0,lines=0,kind=null,exit=0,status='complete',refusal=null;
  try{
   run(parseBytes(raw),observer,o=>{
    const b=Buffer.from(canonical(o)+'\n','utf8');
    if(bytes+b.length>max)throw new Error('stdout-cap');
    hash.update(b);bytes+=b.length;lines++;kind=o.kind;
   });
   if(!['public-projection','projection','pre-entry'].includes(kind))status='exit0-without-complete';
  }catch(e){
   if(e instanceof ReaderError){exit=2;status='refused';refusal='reader:'}
   else if(e instanceof DocumentError){exit=2;status='refused';refusal='document:'}
   else{exit=3;status=e.message==='stdout-cap'?'stdout-cap':'incomplete'}
  }
  const record={i,observer,status,exit,bytes,lines,sha256:hash.digest('hex'),refusal,start_sha256:crypto.createHash('sha256').update(raw).digest('hex')};
  fs.writeSync(out,JSON.stringify(record)+'\n');count++;hCounts[status]=(hCounts[status]||0)+1;
 }
}
fs.closeSync(out);console.log(JSON.stringify({first,last,count,seconds:(Date.now()-begin)/1000,status:hCounts}));
