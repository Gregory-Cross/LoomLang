import fs from 'node:fs';import {createRequire} from 'node:module';import {createHash} from 'node:crypto';import {run,serial,parse} from './compare.mjs';import path from 'node:path';
const req=createRequire(import.meta.url);
const [loom,folder,startsPath,expectedPath,output]=process.argv.slice(2); const L=req(loom),H=b=>createHash('sha256').update(b).digest('hex');
const expected=new Map(fs.readFileSync(expectedPath,'utf8').trimEnd().split('\n').map(l=>{const r=parse(l);return[[r.name,r.observer].join('/'),r]}));
const trials=JSON.parse(fs.readFileSync(path.join(folder,'MUTATIONS.json')));
const raw=fs.readFileSync(startsPath), docs=new Map();let ofs=0;
for(let i=0;i<raw.length;i++)if(raw[i]===10){const b=raw.subarray(ofs,i+1);ofs=i+1;try{docs.set(JSON.parse(b.toString('utf8')).start,b)}catch{}}
const field=(r,k)=>k==='names'?r.events?.map(e=>({operandNames:e.operandNames,stage:e.stage,commit:e.commit})):r[k];
const result=[];
for(const t of trials){
 const f=path.join(folder,t.id+'.js');if(H(fs.readFileSync(f))!==t.sha256)throw Error('changed mutant');
 const b=docs.get(t.case),o='ordinary',r=expected.get(t.case+'/'+o),base=run(L,b,o),m=run(req(f),b,o),k=t.field;
 const a=serial(field(base,k)),w=serial(field(r,k)),x=serial(field(m,k));
 result.push({id:t.id,case:t.case,observer:o,start_sha:H(b),field:k,baseline_equal:a===w,mutant_kind:m.kind,detected:a===w&&x!==a&&m.kind!=='incomplete',baseline_digest:H(a??'MISSING'),mutant_digest:H(x??'MISSING'),baseline_paid:base.paid,mutant_paid:m.paid});
}
fs.writeFileSync(output,result.map(serial).join('\n')+'\n');console.log(result.map(r=>[r.id,r.detected]));
