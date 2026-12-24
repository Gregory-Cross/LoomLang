import fs from 'node:fs';
import {run,parse,canonical} from '../inputs/dot-deliveries/2026-12-23-DOT-0521-EDITION-FOUR-A-SECOND-EVALUATOR/model-revised/blind.mjs';
for(const l of fs.readFileSync(0,'utf8').trimEnd().split('\n')) {
 const x=JSON.parse(l);
 for(const observer of ['ordinary','linked-exact']) {
  try {let a=[];run(parse(x.start),observer,r=>a.push(canonical(r)+'\n'));process.stdout.write(JSON.stringify({...x,observer,record:a.join(''),exit:0})+'\n')}
  catch(e){process.stdout.write(JSON.stringify({...x,observer,exit:e.constructor.name==='DocumentError'?2:3,error:String(e),record:''})+'\n')}
 }
}
