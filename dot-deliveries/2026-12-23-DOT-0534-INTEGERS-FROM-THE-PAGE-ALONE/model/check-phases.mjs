import readline from 'node:readline';
import {run,parse,canonical} from './blind.mjs';
import {intPrice,width} from './integer.mjs';
const counts={checked:0,missing:0,wrong:0},examples=[];
const sized=new Set(['iadd.sum','iadd.difference','isub.sum','isub.difference','imul.integer','idivmod.short-negative','idivmod.funded','idivmod.funded-negative']);
const paired=new Set(['idivmod.short','icompare.header','icompare.digits','ineg.integer','iabs.integer']);
for await(const l of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 const r=JSON.parse(l);if(r.suite!=='grid')continue;
 const records=run(parse(r.doc),r.observer),ev=records.find(e=>e.kind==='private-event'&&e.occurrence==='r');
 let s=r.scenario;
 if(['entry-cut','operand-cut','entry-before-quote','entry-hold','entry-commit','a-before-quote','a-hold','a-commit','b-before-quote','b-hold','b-commit'].includes(s)){if(ev)counts.wrong++;else counts.checked++;continue}
 if(!ev){counts.missing++;continue}
 let mode=sized.has(r.row)?'sized':paired.has(r.row)?'pair':'work';let base=['Quote',mode==='pair'?'PairCheck':'WorkCheck'];let ph;
 if(s==='r-before-quote')ph=[];
 else if(s==='work-low')ph=base;
 else if(s==='construction-low')ph=mode==='pair'?base:[...base,'WorkHold','SizePass','ConstructionCheck','Release'];
 else {ph=[...base,...(mode==='sized'?['WorkHold','SizePass']:[]),'FullHold',...(s==='r-hold'?['HostStop','Release']:['Stage','Commit'])]}
 let got=ev.fragments.map(f=>f.phase);
 let ok=canonical(got)===canonical(ph);
 if(s==='work-low'&&mode==='sized'){
  // The independent Python oracle’s full result construction cost must belong to header S.
  // Derive actual mathematical width from untruncated operands, only outside the checker.
  let doc=parse(r.doc),values=Object.values(doc.pool).map(x=>typeof x==='bigint'?x:x.length===2?-x[1]:-BigInt('0b'+[...x[2]].reverse().join('')));
  let [a,b]=values;if(b===undefined)b=a;
  let c;switch(r.op){case'iadd':c=width(a+b);break;case'isub':c=width(a-b);break;case'imul':c=width(a*b);break;case'idivmod':let D=b<0n?-b:b,rem=((a%D)+D)%D,q=(a-rem)/b;c=3+width(q)+width(rem);break}
  let S=ev.fragments[1].width_evidence.possible_widths,C=BigInt(c);
  ok&&=S.kind==='set'?S.members.some(x=>BigInt(x)===C):BigInt(S.lower)<=C&&C<=BigInt(S.upper)
 }
 // count formations declared by Stage; it is not raw event payload export.
 if(ph.includes('Stage')){
  let z=ev.fragments.find(f=>f.phase==='Stage');
  if(r.op==='idivmod'&&!r.row.endsWith('undefined'))ok&&=z.integer_stages.length===2&&z.reference[1]===z.integer_stages[1].reference[1]+1&&z.integer_stages[1].reference[1]===z.integer_stages[0].reference[1]+1;
  if(r.row.endsWith('undefined'))ok&&=z.reference[0]==='builtin';
 }
 if(ok)counts.checked++;else{counts.wrong++;if(examples.length<5)examples.push({op:r.op,scenario:s,name:r.name})}
}
console.log(JSON.stringify({counts,examples}))
