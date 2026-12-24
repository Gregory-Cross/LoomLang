import fs from 'node:fs';
import crypto from 'node:crypto';
import {run,parse,canonical} from './model/blind.mjs';
const file='work/compiler/m2/editions/E4/tests/starts.jsonl';
const src=fs.readFileSync(file).toString('utf8').split('\n').slice(0,-1);
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const obs=['ordinary','linked-exact'];
for(const [index,start] of src.entries())for(const observer of obs){
 let doc; let size=0,exit=0,h=crypto.createHash('sha256'),last=null,semantic=null,endsha=null;
 try{
  doc=parse(start);
  run(doc,observer,l=>{const s=canonical(l)+'\n';if(Buffer.byteLength(s)>32000000)throw Error('record cap');size+=Buffer.byteLength(s);h.update(s);last=l;endsha=sha(s)});
 }catch(e){exit=e?.constructor?.name==='DocumentError'?2:3;}
 // Outcome comparison excludes observer account fields, but preserves result/refusal semantic fields.
 if(last?.projection){const p=last.projection; semantic={};for(const k of ['result','stop','failure','public_actions','later_readable_state'])if(k in p)semantic[k]=p[k];}
 else if(last?.report){semantic={report:last.report};}
 const outcome=semantic===null?'none':sha(canonical(semantic));
 console.log(JSON.stringify({index,observer,exit,bytes:size,sha256:h.digest('hex'),ending_sha256:endsha,semantic_sha256:outcome,start_sha256:sha(start+'\n')}));
}
