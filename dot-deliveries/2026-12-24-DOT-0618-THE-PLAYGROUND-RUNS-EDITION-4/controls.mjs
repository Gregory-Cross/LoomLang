import fs from 'node:fs';import {createRequire} from 'node:module';import {run,serial} from './compare.mjs';import {performance} from 'node:perf_hooks';
const req=createRequire(import.meta.url),L=req(process.argv[2]);
const args=process.argv.slice(3),out=args[0];
const cases=[
 ['add',2n,3n,'a3a-pair',5n,[32n,3n]],
 ['mul',6n,7n,'a4-pair',42n,[82n,6n]],
 ['divmod',13n,3n,'a4-pair','⟨4,1⟩',[88n,7n]],
 ['divmod',7n,0n,'a4-pair','⟨0,7⟩',[11n,3n]],
 ['divmod',2n,9n,'a4-pair','⟨0,2⟩',[61n,6n]],
 ['shl',5n,3n,'a4-pair',40n,[42n,6n]],
 ['shl',0n,1000n,'a4-pair',0n,[28n,1n]],
 ['shr',5n,100n,'a4-pair',0n,[31n,1n]],
 ['and',13n,6n,'a4-pair',4n,[37n,3n]],
 ['xor',12n,5n,'a4-pair',9n,[39n,4n]]
];
export function doc(op,x,y,profile='a4-pair',grant={W:10000000n,C:10000n},schedule='no-external-interruption'){
 const pool=x===y?{x}:{x,y};
 return {batch:'dot618',start:op,context:{admission:'A',admission_map:'M',build:'B',descriptors:{canonical:'K0',hash:'H0',profile},export:'b',program:'P',schedule,scope:'serial-root'},pool,admissions:{h:'x'},offered:['h'],builtin_pool:[],grant,declarations:[],program:{entry:'d',definitions:{d:{parameters:['p'],root:'op',sites:{op:['prim',op,['a','b']],a:['local','d.p'],b:['literal',x===y?'x':'y']}}}},selection:['d','op',1n]};
}
const put=(x)=>Buffer.from(serial(x));
const same=(x,y)=>serial(x)===serial(y);
let rows=[];
for (const [op,x,y,profile,result,paid] of cases){
 for(const observer of ['ordinary','linked-exact']){
  const a=run(L,put(doc(op,x,y,profile)),observer);rows.push({op,x,y,profile,observer,kind:a.kind,expected:result,actual:a.outcome?.result,expected_paid:paid,paid:a.paid,pass:a.kind==='run'&&same(a.outcome.result,result)&&same(a.paid,paid)&&(observer==='ordinary'||same(a.outcome.selected_debit,[paid[0]-3n,paid[1]]))});
 }
}
// Timing the exact 20-digit prime operand, not primality proof.
const prime=18446744073709551557n;const tests=[['mul',prime,prime],['divmod',prime,97n],['xor',prime,65535n]];
for(const [op,x,y] of tests){
 const d=put(doc(op,x,y));const start=performance.now();let a;
 for(let i=0;i<20;i++)a=run(L,d,'linked-exact');
 const ms=(performance.now()-start)/20;
 rows.push({op,prime:true,x,y,kind:a.kind,result:a.outcome?.result,paid:a.paid,average_ms:ms});
}
// host result cap vs genuine C refusal, with no huge result ever allocated.
for(const [tag,C,schedule] of [['logical-C',1n,'no-external-interruption'],['browser-cap',2000000n,'no-external-interruption'],['hold-first',2000000n,{selection:['d','op',1n],after:'hold',cause:'test'}]]){
 const d=put(doc('shl',1n,1000001n,'a4-pair',{W:10000000n,C},schedule));const a=run(L,d,'ordinary');
 rows.push({tag,kind:a.kind,ending:a.outcome?.stop,paid:a.paid,reason:a.reason});
}
fs.writeFileSync(out,rows.map(serial).join('\n')+'\n');
console.log('forecast passes',rows.slice(0,20).filter(r=>r.pass).length,'of 20');
