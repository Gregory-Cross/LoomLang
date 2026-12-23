const L=require('./test-lib.cjs');(async()=>{const{b,p}=await L.open();console.log('browser',b.version());const n=await p.evaluate(()=>LoomExamples.length);L.ok(n===17,'17 examples');
const core=s=>JSON.stringify([s.step,s.allow,s.row,s.hl]);
for(let i=0;i<n;i++){await p.selectOption('#example',{index:i});let s=await L.state(p);
 const text=await p.evaluate(i=>LoomExamples[i].text,i);console.log(`\n== ${i+1} ${text}`);L.ok(s.about===text,'about');
 if(s.runHidden){console.log('  REFUSED:',s.problem.replace(/\n+/g,' / '));L.ok(i===12,'only 13 refused');continue;}
 const f=[s];while(!s.fwd){await p.click('#forward');s=await L.state(p);f.push(s);L.ok(s.pos.startsWith(`Step ${f.length-1}`),'position '+s.pos);L.ok(s.rowText.startsWith(String(f.length-1)),'log row number '+s.rowText);L.ok(s.hl!==''||false,'highlight at '+(f.length-1)+' ex '+(i+1));if(f.length>200)break;}
 const N=f.length-1; for(let k=1;k<=N;k++)console.log('  ',f[k].rowText.replace(/\s*\t\s*/g,' | '),k===N?'':'' );
 console.log('  OUT:',s.out.replace(/\n+/g,' / '),'| prog:',s.prog.replace(/\s+/g,' '));console.log('  LAST STEP:',s.stepText.replace(/\n+/g,' / '));
 L.ok(s.last&&s.fwd&&!s.back&&s.out,'end state');
 for(let k=N-1;k>=0;k--){await p.click('#back');const t=await L.state(p);L.ok(core(t)===core(f[k]),`ex ${i+1} step ${k} back differs`);L.ok(t.out==='','outcome hidden while back');}
 let t=await L.state(p);L.ok(t.back&&t.first&&!t.fwd,'start buttons');
 await p.click('#last');t=await L.state(p);L.ok(core(t)===core(f[N])&&t.out===f[N].out,'to the end ex '+(i+1));
 await p.click('#first');t=await L.state(p);L.ok(core(t)===core(f[0]),'start ex '+(i+1));
 for(let k=1;k<=N;k++){await p.evaluate(k=>document.querySelector(`#log button[aria-label="Go to step ${k}"]`).click(),k);t=await L.state(p);L.ok(core(t)===core(f[k]),'log button '+k)}
 // each printed row: before-after arithmetic
 let w=null;for(let k=1;k<=N;k++){const c=f[k].rowText.split('\t');const m=f[k].stepText;const a=/Work\n?\s*(\d+) = (.*)/.exec(m);if(a){const sum=[...a[2].matchAll(/(\d+) \(/g)].reduce((x,y)=>x+ +y[1],0);L.ok(sum===+a[1],'parts sum '+m)}}
}
L.ok(p.log.errs.length===0,'errors '+p.log.errs);console.log(p.log.reqs);L.done();await b.close()})()
