// Independent timing arm only. The reader itself does not import this evaluator.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
const {run,parse,canonical}=await import(pathToFileURL(path.resolve(process.argv[2])));
const base='work/compiler/m2/editions/E4/tests';
const src=fs.readFileSync(base+'/starts.jsonl').toString('utf8').split('\n').slice(0,-1);
const table=fs.readFileSync(base+'/expected.tsv','utf8').trimEnd().split('\n').slice(1).map(x=>x.split('\t'));
const names=fs.readFileSync(base+'/SET.tsv','utf8').trimEnd().split('\n').slice(1).map(x=>x.split('\t')[0]);
const want=new Map(table.map(x=>[x[0]+'\t'+x[1],x]));
let cnt=0;let bytes=0;let bad=0;let t=performance.now();
for(const [i,s] of src.entries())for(const o of ['ordinary','linked-exact']){
 let h=crypto.createHash('sha256'),len=0,exit=0;
 try{const d=parse(s);run(d,o,l=>{let b=canonical(l)+'\n';h.update(b);len+=Buffer.byteLength(b)});}
 catch(e){exit=e?.constructor?.name==='DocumentError'?2:3;}
 const w=want.get(names[i]+'\t'+o);if(exit===Number(w[2])&&len===Number(w[3])&&h.digest('hex')===w[4])cnt++;else bad++;
 bytes+=len;
}
console.log(JSON.stringify({matched:cnt,different:bad,bytes,seconds:(performance.now()-t)/1000}));
