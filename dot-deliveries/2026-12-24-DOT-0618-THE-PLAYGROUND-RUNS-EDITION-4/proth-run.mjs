import fs from 'node:fs';import {createRequire} from 'node:module';import {run,serial} from './compare.mjs';import {performance} from 'node:perf_hooks';
const L=createRequire(import.meta.url)(process.argv[2]);const b=fs.readFileSync(process.argv[3]);const rows=[];
for(const o of ['ordinary','linked-exact']){
 const start=performance.now(),r=run(L,b,o),ms=performance.now()-start;
 rows.push({observer:o,kind:r.kind,result:r.outcome?.result,paid:r.paid,events:r.events?.length,ms,pass:r.outcome?.result===35740566642812256256n});
}
fs.writeFileSync(process.argv[4],rows.map(serial).join('\n')+'\n');console.log(rows.map(r=>r.pass));
