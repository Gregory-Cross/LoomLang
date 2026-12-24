import fs from 'node:fs';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
const require=createRequire(import.meta.url);
const [loomPath, mode, startsPath, refsPath, outPath]=process.argv.slice(2);
const Loom=require(loomPath);
const sha=x=>createHash('sha256').update(x).digest('hex');
export const parse=text=>JSON.parse(text,(_,v,{source})=>typeof v==='number'?BigInt(source):v);
export const serial=x=>typeof x==='bigint'?x.toString():Array.isArray(x)?'['+x.map(v=>serial(v)??'null').join(',')+']':x&&typeof x==='object'?'{'+Object.keys(x).sort().filter(k=>serial(x[k])!==undefined).map(k=>JSON.stringify(k)+':'+serial(x[k])).join(',')+'}':JSON.stringify(x);
const eq=(x,y)=>serial(x)===serial(y);
const brief=(L,v)=>v?.kind==='natural'?v.value:L.show(v,1000000);
export function run(L, bytes, observer) {
 let start,ad;
 try{start=L.readStart(L.decode(bytes));ad=L.admit(start,observer);}
 catch(e){if(e instanceof L.DocumentError)return {kind:'refusal',faults:e.grounds?.count??0n,message:e.message};return{kind:'incomplete',reason:e.name};}
 if(ad.refused){const {category,cause,locus,extras}=ad.refused;return{kind:'report',report:{category,cause,detail:cause,phase:'pre-entry',subject:{kind:'program',program:start.context.get('program')},locus,...extras}};}
 const r=ad.run;
 try {while(r.events.length<100000 && r.next());}
 catch(e){return {kind:'incomplete',reason:e.name};}
 if(!r.outcome||r.outcome.kind==='incomplete')return{kind:'incomplete',reason:r.outcome?.cause??'event bound'};
 const e=r.outcome;
 const outcome=e.kind==='result'?{result:brief(L,e.value)}:e.kind==='failure'?{failure:{held:[],payload:{definition:e.definition,arguments:e.arguments.map(v=>brief(L,v))}}}:{stop:e.axis?{axis:e.axis}:{cause:e.cause}};
 if(observer==='linked-exact')Object.assign(outcome,{selected_debit:r.sample.debit,available:r.sample.available});
 const named=({value,formation})=>value&&{value:r.name(value),formed:formation?(value.kind==='tuple'?value.fields:value.kind==='case'?[value.payload]:[]).map(v=>r.name(v)):null};
 const free=({kind,site,arm,outside,target,rule,binder})=>kind==='let'?'let '+binder.written:kind==='rule'?'rule '+rule+' of '+target.name:site.name+' takes '+(arm?'branch '+site.arms.indexOf(arm):outside?'nothing':'otherwise');
 return {kind:'run',paid:[start.grant.get('W')-r.work,start.grant.get('C')-r.construction],outcome,events:r.events.map(e=>({site:e.site.name,visit:e.visit,activation:e.activation,requested:e.price,paid:e.debit,left:e.after,operandNames:e.price&&e.operands.map(v=>r.name(v)),stage:named(e),commit:named(e),free:e.then.map(free)}))};
}
function compare(ours,ref) {
 const c={class:ours.kind===ref.kind,answer:false,paid:false,events:false,names:false,free:false,report:false};
 if(ours.kind!==ref.kind)return c;
 if(ours.kind==='refusal'){c.report=true;return c;}
 if(ours.kind==='report'){c.report=eq(ours.report,ref.report);return c;}
 if(ours.kind!=='run')return c;
 c.answer=eq(ours.outcome,ref.outcome);c.paid=eq(ours.paid,ref.paid);
 const common=(e,keys)=>Object.fromEntries(keys.map(k=>[k,e[k]]));
 const maps=(xs,keys)=>xs.map(e=>common(e,keys));
 c.events=eq(maps(ours.events,['site','visit','activation','requested','paid','left']),maps(ref.events,['site','visit','activation','requested','paid','left']));
 c.names=eq(maps(ours.events,['operandNames','stage','commit']),maps(ref.events,['operandNames','stage','commit']));
 c.free=eq(maps(ours.events,['free']),maps(ref.events,['free']));
 return c;
}
if(mode==='e4'){
 const ref=new Map(fs.readFileSync(refsPath,'utf8').trimEnd().split('\n').map(l=>{const v=parse(l);return[[v.name,v.observer].join('/'),v]}));
 const raw=fs.readFileSync(startsPath), docs=[];let ofs=0;for(let i=0;i<raw.length;i++)if(raw[i]===10){docs.push(raw.subarray(ofs,i+1));ofs=i+1;}
 const paths=new Map(fs.readFileSync(new URL('SET.tsv','file://'+startsPath),'utf8').trimEnd().split('\n').slice(1).map(l=>{const x=l.split('\t');return[x[7],x[0]]}));
 const fd=fs.openSync(outPath,'w');
 for(const b of docs){const name=paths.get(sha(b));if(!name)throw Error('start hash missing');const d={start:name};
  for(const o of ['ordinary','linked-exact']){
   const a=run(Loom,b,o),r=ref.get(d.start+'/'+o);if(!r)throw Error('no expected '+d.start);
   const flags=compare(a,r);const row={name:d.start,observer:o,start_sha:sha(b),ref_kind:r.kind,kind:a.kind,ref_record_sha:r.ref_sha,view_sha:sha(serial(a)),flags,ref_paid:r.paid,paid:a.paid,reason:a.kind==='incomplete'?a.reason:undefined};
   fs.writeSync(fd,serial(row)+'\n');
  }
 }
 fs.closeSync(fd);
} else if(mode==='e3'){
 const old=require(refsPath);const docs=JSON.parse(fs.readFileSync(startsPath,'utf8'));const fd=fs.openSync(outPath,'w');
 for(const d of docs){const b=Buffer.from(d.bytes,'base64');for(const o of ['ordinary','linked-exact']){
  const a=run(old,b,o),r=run(Loom,b,o);
  fs.writeSync(fd,serial({name:d.name,observer:o,start_sha:sha(b),old_kind:a.kind,kind:r.kind,old_sha:sha(serial(a)),new_sha:sha(serial(r)),equal:eq(a,r),complete:a.kind!=='incomplete'&&r.kind!=='incomplete'})+'\n');
 }}
 fs.closeSync(fd);
}
