import fs from 'node:fs';import {run,parse,canonical} from './model/blind.mjs';
let [file,set,dest]=process.argv.slice(2),buffer=fs.readFileSync(file),names=fs.readFileSync(set,'utf8').split('\n').slice(1).filter(Boolean).map(l=>l.split('\t')[0]),raw=[],j=0;
for(let i=0;i<buffer.length;i++)if(buffer[i]===10){raw.push(buffer.subarray(j,i+1));j=i+1}
if(raw.length!==names.length)throw Error('names');
let f=fs.openSync(dest,'w');
for(let i=0;i<raw.length;i++)for(let observer of ['ordinary','linked-exact']){
 let records=[],exit=0,err='';
 try{let decoded;try{decoded=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw[i])}catch(e){throw Object.assign(Error('invalid UTF-8'),{document:true})}
 run(parse(decoded),observer,x=>{let t=canonical(x);if(Buffer.byteLength(t)>32000000)throw Error('record cap');records.push(t+'\n')});
 }catch(e){exit=e?.constructor?.name==='DocumentError'||e.document?2:3;err=String(e)}
 fs.writeSync(f,JSON.stringify([names[i],observer,records.join(''),exit,err])+'\n');
}
fs.closeSync(f)
