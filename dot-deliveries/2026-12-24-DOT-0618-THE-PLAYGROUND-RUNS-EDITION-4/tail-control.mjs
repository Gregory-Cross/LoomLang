import fs from 'node:fs';import {createRequire} from 'node:module';import {serial} from './compare.mjs';
const require=createRequire(import.meta.url),b=fs.readFileSync(process.argv[3]);
function measure(L){
 const start=L.readStart(L.decode(b)),r=L.admit(start,'ordinary').run;
 while(r.events.length<100000&&r.next());
 let maxCalls=0,maxFrames=0;for(const e of r.events){let calls=0,n=0;for(let f=e.waiting;f;f=f.up){n++;if(f.kind==='call')calls++;}maxCalls=Math.max(calls,maxCalls);maxFrames=Math.max(n,maxFrames);}
 return {result:L.show(r.outcome.value),paid:[start.grant.get('W')-r.work,start.grant.get('C')-r.construction],events:r.events.length,maxCalls,maxFrames};
}
console.log(serial({lastPlace:measure(require(process.argv[2])),ordinaryFrameControl:measure(require(process.argv[4]))}));
