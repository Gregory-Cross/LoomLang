import fs from 'node:fs';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const [mod,file,select]=process.argv.slice(2);
const selected=new Set(JSON.parse(fs.readFileSync(select,"utf8")));
const {run,parse,canonical}=await import(pathToFileURL(path.resolve(mod)));
const src=fs.readFileSync(file).toString('utf8').split('\n').slice(0,-1);
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
for(const [index,start] of src.entries())if(selected.has(index))for(const observer of ['ordinary','linked-exact']){
 let doc,size=0,exit=0,h=crypto.createHash('sha256'),last=null,semantic=null,endsha=null,lines=0;
 try{
  doc=parse(start);
  const emit=l=>{const s=canonical(l)+'\n';if(Buffer.byteLength(s)>32000000)throw Error('record cap');size+=Buffer.byteLength(s);h.update(s);last=l;endsha=sha(s);lines++}
  const r=run(doc,observer,emit);
  if(!lines)for(const x of r||[])emit(x)
 }catch(e){exit=e?.constructor?.name==='DocumentError'?2:3;}
 if(last?.projection){const p=last.projection; semantic={};for(const k of ['result','stop','failure','public_actions','later_readable_state'])if(k in p)semantic[k]=p[k];}
 else if(last?.report){semantic={report:last.report};}
 const outcome=semantic===null?'none':sha(canonical(semantic));
 // Terminal classification public, not raw internal records.
 let ending=last?.projection?Object.keys(semantic||{}).sort().join(','):(last?.report?'pre-entry':last?.kind||'none');
 let outcome_status=semantic?.stop?("stop:"+(semantic.stop.axis||semantic.stop.cause||"other")):semantic?.result?"return":semantic?.failure?"failure":semantic?.report?"pre-entry":"none";
 console.log(JSON.stringify({index,observer,outcome_status,exit,bytes:size,sha256:h.digest('hex'),lines,ending,ending_sha256:endsha,semantic_sha256:outcome,start_sha256:sha(start+'\n')}));
}
