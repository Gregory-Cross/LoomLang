import fs from 'node:fs';import {createHash} from 'node:crypto';import {run,parse,canonical} from './model/blind.mjs';
let [source,wantfile,setfile,dest,log]=process.argv.slice(2);
const wanted=new Map(fs.readFileSync(wantfile,'utf8').split('\n').filter(Boolean).map(l=>{const a=l.split('\t');return[a[0],JSON.parse(a.at(-1))]}));
const names=fs.readFileSync(setfile,'utf8').split('\n').slice(1).filter(Boolean).map(l=>l.split('\t')[0]);
const data=fs.readFileSync(source);let lines=[];let j=0;for(let i=0;i<data.length;i++)if(data[i]===10){lines.push(data.subarray(j,i+1));j=i+1}
if(lines.length!==names.length)throw Error('name/line shape');
const h=b=>createHash('sha256').update(b).digest('hex'),B=1000000000n;
let out=[],rows=[];
for(let i=0;i<lines.length;i++){
 let name=names[i],b=lines[i],want=wanted.get(name),z=b,status='unchanged',reason='',oldg=null,newg=null;
 try{
 if(want[0]!=='plenty'&&!(want[0]==='beside'&&want[2]===null&&want[3]===null)){
  let text=new TextDecoder('utf-8',{fatal:true}).decode(b),d=parse(text),old=[d.grant.W,d.grant.C];oldg=old;let next=old.slice();
  if(want[0]==='exactly')next=want.slice(1).map(BigInt);
  else{
   d.grant.W=B;d.grant.C=B;
   let events=[],last=null;run(d,'ordinary',q=>{if(q.kind==='private-event')events.push(q);last=q});
   if(want[0]==='paid'){
    if(!events.length||!last?.projection)throw Error('no completed generous offer');
    next=events.at(-1).committed_pair.map(BigInt);
   }else{
    let [def,occ,visit]=want[1],q=events.find(e=>e.definition===def&&e.occurrence===occ&&Number(e.visit)===visit);
    if(!q)throw Error('target not reached');
    for(let k=0;k<2;k++)if(want[k+2]!==null){
     let spent=B-BigInt(q.balances_before[k]),v=BigInt(want[k+2]);
     if(want[0]==='beside'){if(q.requested?.[k]===null||q.requested?.[k]===undefined)throw Error('target charge unavailable');v+=BigInt(q.requested[k])}
     next[k]=spent+v;
    }
   }
  }
  if(next.some(x=>x<0n))throw Error('negative grant');newg=next;
  if(next.some((v,k)=>v!==old[k])){
    let hit=0;let changed=text.replace(/"grant"\s*:\s*\{[^{}]*\}/,s=>s.replace(/"(W|C)"\s*:\s*([0-9]+)/g,(m,k,v)=>{hit++;return m.slice(0,m.length-v.length)+next[k==='W'?0:1]}));
    if(hit!==2)throw Error('grant tokens');z=Buffer.from(changed);status='retuned';
  }
 }
 }catch(e){status='UNVERIFIED';reason=String(e).slice(0,130)}
 out.push(z);rows.push({name,status,reason,old_sha:h(b),new_sha:h(z),old_grant:oldg?.map(String)??null,new_grant:newg?.map(String)??null,want});
}
fs.writeFileSync(dest,Buffer.concat(out));fs.writeFileSync(log,rows.map(x=>JSON.stringify(x)).join('\n')+'\n');
