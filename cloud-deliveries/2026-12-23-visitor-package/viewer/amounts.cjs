// change every whole number of a record by one, one at a time: which changes does the page notice?
const {scan,parseLine}=require('../src/viewer/parser.js');const fs=require('fs');
for(const f of process.argv.slice(2)){const lines=fs.readFileSync(f,'utf8').trimEnd().split('\n').map(JSON.parse);
 const seen={},miss={};let n=0;
 const walk=(o,path,root)=>{for(const k of Object.keys(o)){const v=o[k];const p=[...path,Array.isArray(o)?'#':k];if(typeof v==='number'){o[k]=v+1;const w=scan(lines.map(x=>JSON.stringify(x)+'\n').join('')).warnings;o[k]=v;n++;const key=p.join('.');(w.length?seen:miss)[key]=((w.length?seen:miss)[key]||0)+1}else if(v&&typeof v==='object')walk(v,p)}};
 lines.forEach(l=>walk(l,[]));console.log('==',f,n,'numbers');console.log('noticed',seen);console.log('NOT noticed',miss)}
