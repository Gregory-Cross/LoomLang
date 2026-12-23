// the built page in headless Chromium: node drive.cjs VIEWER.html RECORDS_DIR [shots]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');const [,,page0,dir,shots]=process.argv;
const L=f=>fs.readFileSync(path.join(dir,f+'.jsonl'),'utf8').trimEnd().split('\n').map(l=>JSON.parse(l));const out=a=>a.map(x=>JSON.stringify(x)+'\n').join('');const mut=(f,g)=>{const a=L(f);g(a);return out(a)};
const M='<img src=x onerror="window.PWN=1"></script><script>window.PWN=1</script>';
const C=[ // name, bytes, warning wanted (null: none), text wanted in the ending
['result',mut('first',a=>{}),null,'"result": 7'],['stop',mut('stop',a=>{}),null,'"stop"'],['failure',mut('unmatched',a=>{}),null,'"failure"'],['cut-off',mut('inter',a=>{}),null,'cut off on purpose'],['longer',mut('times-x',a=>{}),null,'"result": 42'],
['price',mut('first',a=>a[3].requested=[34,3]),'requested price',''],['price-in-quote',mut('first',a=>a[3].fragments[0].requested[0]=34),'price in Quote',''],['commit',mut('first',a=>a[3].fragments.at(-1).debit=[32,3]),'Commit',''],['grant-one-line',mut('first',a=>a[1].start_context.grant.W=41),'start_context',''],
['price-of-a-stop',mut('stop',a=>a[3].requested=[34,null]),'deficits',''],['available',mut('unmatched',a=>a[3].available[0]++),'available',''],['sample',mut('times-x',a=>a.at(-1).projection.available[0]++),'selected_debit',''],['settled-gone',mut('first',a=>{delete a[2].settled}),'missing',''],['payments',mut('first',a=>a[2].committed_prefix_after=4),'committed_prefix',''],
['result-8',mut('first',a=>a[4].projection.result=8),null,'"result": 8'],['last-step-gone',mut('first',a=>a.splice(3,1)),null,'"result": 7'],['price-everywhere',mut('first',a=>{const x=a[3];x.requested=x.event_debit=x.attempted_debit=[32,3];x.fragments[0].requested[0]=32;x.fragments.at(-1).debit=[32,3];x.settled=[5,2];x.committed_pair=[35,3]}),null,'"result": 7'],
['markup',mut('first',a=>a.forEach(x=>{if(x.site)x.site=M})),null,'"result": 7'],['not-utf8',Buffer.from([255,254,10]),'could not be read',''],['cut',mut('first',a=>a.pop()),'No public projection','No public projection']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1500},deviceScaleFactor:1});let ev=[];p.on('pageerror',e=>ev.push('error '+e.message));p.on('request',r=>{if(!r.url().startsWith('file:'))ev.push('request '+r.url())});
await p.goto('file://'+path.resolve(page0));let bad=0;
for(const [n,bytes,w,has] of C){ev=[];await p.setInputFiles('#file',{name:n+'.jsonl',mimeType:'text/plain',buffer:Buffer.from(bytes)});await p.waitForFunction(n=>document.querySelector('#label').textContent.includes(n),n);
 const k=await p.locator('#steps button').count();if(k)await p.evaluate(()=>{const s=document.querySelector('#slider');s.value=s.max;s.dispatchEvent(new Event('input'))});
 const t=await p.evaluate(()=>({w:[...document.querySelectorAll('#warnings li')].map(x=>x.textContent),out:document.querySelector('#outcome').innerText,lim:document.querySelector('#limits').checkVisibility(),pwn:window.PWN,img:document.images.length}));
 const quiet=t.w.length===1&&t.w[0].startsWith('No warning');const ok=(w===null?quiet:t.w.some(x=>x.includes(w)))&&t.out.includes(has)&&t.lim&&!t.pwn&&!t.img&&!ev.length;if(!ok)bad++;
 console.log(ok?'ok ':'NOT',n.padEnd(18),quiet?'(silent)':t.w.join(' / ').slice(0,170),ev.join(';'));if(shots&&n==='price')await p.screenshot({path:path.join(shots,'price.png')})}
for(const x of await p.locator('#choices button').all()){await x.click();const w=await p.locator('#warnings').innerText();const ok=w.startsWith('No warning');if(!ok)bad++;console.log(ok?'ok ':'NOT','example',await p.locator('#label').innerText())}
await p.setViewportSize({width:360,height:740});const sw=await p.evaluate(()=>document.documentElement.scrollWidth);console.log(sw<=360?'ok ':'NOT','no sideways scroll at 360:',sw);
console.log(C.length,'files,',bad,'not as wanted');await b.close();process.exit(bad?1:0)})();
