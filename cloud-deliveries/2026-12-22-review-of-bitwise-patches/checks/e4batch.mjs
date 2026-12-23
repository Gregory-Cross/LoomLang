// node e4batch.mjs E4 LINES PART PARTS : the second evaluator's answers in the form of batch.c (index, exit, record, -), for a direct cmp.
import fs from 'node:fs'; import {pathToFileURL} from 'node:url'; const [,,e4,file,p,n]=process.argv; const {evaluate}=await import(pathToFileURL(e4));
fs.readFileSync(file,'utf8').split('\n').forEach((l,i)=>{ if(!l||i%n!=p)return; const [o,k,d]=l.split('\t'); let r; try{r=evaluate(d,o);}catch(e){r={code:9,out:''};} fs.writeSync(1,`${i}\t${r.code}\t${r.code?'':r.out.replaceAll('\n','\x1e')}\n`);});
