import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const require=createRequire(import.meta.url);
const [input,out]=process.argv.slice(2);const docs=[];const skip=[];
const read=n=>fs.readFileSync(path.join(input,n));
const parse=b=>JSON.parse(b.toString(),(_,v,{source})=>typeof v==='number'?BigInt(source):v);
const write=x=>Buffer.from(JSON.stringify(x,(_,v)=>typeof v==='bigint'?JSON.rawJSON(v.toString()):v));
const profile=x=>x?.context?.descriptors?.profile;
const add=(name,bytes)=>docs.push({name,bytes:Buffer.from(bytes).toString('base64')});
const old=require(path.join(input,'playground/examples.js'));for(const e of old)add('example/'+e.id,e.document);
const s=await import(pathToFileURL(path.join(input,'playground/test/edge-cases.mjs')));
for(const e of [...s.edgeCases,...s.ruleCases,...s.nameCases]){
 if(e.bytes.length>1000000||/65,535|131,071|16 shared tuples/.test(e.name)){skip.push(e.name);continue;}
 add('edge/'+e.name,e.bytes);
}
for(const d of parse(read('reference/ocaml/a3b-program-starts.json')))if(['a3a-pair','a3b-pair'].includes(profile(d)))add('a3b/'+d.start,write(d));
const asE3=start=>{
 const {admission_mode,rule_mode,...rest}=start;const pool={...rest.pool};
 const label=(wanted,entry)=>{const found=Object.keys(pool).find(n=>write(pool[n]).equals(write(entry)));if(found)return found;pool[wanted]=entry;return wanted};
 const empty=label('E3empty',['tuple',[]]),none=label('E3none',['case','option',2n,0n,empty]);
 const context={...rest.context,descriptors:{...rest.context.descriptors,profile:'a3b-pair'}};
 return {...rest,context,pool,builtin_pool:[empty,none]};
};
for(const suite of ['b4','b6','b14'])for(const d of parse(read('reference/ocaml/'+suite+'-program-starts.json')))add('translated/'+suite+'/'+d.start,write(asE3(d)));
for(const n of ['first','interrupted','no-solution','sum-4','times','unmatched','loops/equal-10','loops/equal-2000','loops/sum-2000']){
 const b=read('docs/start/'+n+'.json');if(['a3a-pair','a3b-pair'].includes(profile(parse(b))))add('docs/'+n,b);
}
fs.writeFileSync(out,JSON.stringify(docs)+'\n');console.log('docs',docs.length,'skipped stress',JSON.stringify(skip));
