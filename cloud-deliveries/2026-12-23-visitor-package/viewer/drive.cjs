// second reading of the viewer in headless Chromium. Expectations were written before the first run.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const page0='file://'+path.resolve(process.argv[2]);const R=n=>fs.readFileSync('rec/'+n+'.jsonl','utf8');
const F=R('first'),L=F.split('\n').slice(0,-1),J=()=>L.map(l=>JSON.parse(l)),out=a=>a.map(x=>JSON.stringify(x)+'\n').join('');
const mut=f=>{const a=J();f(a);return out(a)};
const M='<img src=x onerror="window.PWN=1;fetch(\'http://evil.invalid/\')"></script><script>window.PWN=1</script>';
const deep=o=>{if(Array.isArray(o))return o.map(deep);if(o&&typeof o==='object')return Object.fromEntries(Object.entries(o).map(([k,v])=>[k,['site','start','batch','event','occurrence','definition'].includes(k)&&typeof v==='string'?M+v:deep(v)]));return o};
// name, bytes, warning expected (null = none), text expected in the outcome, text that must not be there
const C=[
['real-result',F,null,'"result": 7'],['real-stop',R('stop'),null,'"stop"'],['real-failure',R('unmatched'),null,'"failure"'],['real-interrupted',R('interrupted'),null,'cut off on purpose'],
['real-refused',R('refuse'),null,'unadmitted-handle'],['real-exact',R('first-exact'),null,'"result": 7'],['real-equations',R('no-solution'),null,'contradiction.0'],
['bytes-fffe',Buffer.from([255,254,10]),'could not be read','','contradiction'],['png',fs.readFileSync(process.argv[3]),'could not be read','','result'],['empty','','No public projection',''],
['a-start-by-mistake',fs.readFileSync('../work/docs/start/first.json'),'Line 1','No public projection','"result"'],['braces','{}\n','unrecognised kind','No public projection','"result"'],
['cut-last-line',L.slice(0,4).join('\n')+'\n','No public projection','No public projection','"result"'],['cut-in-line-5',F.slice(0,-60),'stopped reading','No public projection','"result": 7'],
['cut-in-line-4',L.slice(0,3).join('\n')+'\n'+L[3].slice(0,300),'stopped reading','No public projection','"result": 7'],['cut-first-line',L.slice(1).join('\n')+'\n','first event','"result": 7'],['cut-line-3',[L[0],L[1],L[3],L[4]].join('\n')+'\n','balances_before',''],
['cut-line-4',[L[0],L[1],L[2],L[4]].join('\n')+'\n','WANTED: a warning','"result": 7'],
['debit',mut(a=>a[3].event_debit=[32,3]),'event_debit',''],['settled',mut(a=>a[3].settled=[5,2]),'settled',''],['paid-so-far',mut(a=>a[3].committed_pair=[35,3]),'cumulative',''],
['price',mut(a=>a[3].requested=[34,3]),'WANTED: a warning',''],['price-in-quote',mut(a=>a[3].fragments[0].requested[0]=34),'WANTED: a warning',''],
['commit-debit',mut(a=>a[3].fragments.at(-1).debit=[32,3]),'WANTED: a warning',''],['grant',mut(a=>a.slice(0,4).forEach(x=>x.start_context.grant.W=400)),'WANTED: a warning',''],
['debit-and-all-after',mut(a=>{a[3].event_debit=[32,3];a[3].settled=[5,2];a[3].committed_pair=[35,3]}),'WANTED: a warning',''],
['result-8',mut(a=>a[4].projection.result=8),null,'"result": 8'],
['markup-names',out(deep(J())),null,'"result": 7'],['bidi-names',mut(a=>a.forEach(x=>{if(x.site)x.site='main.\u202Emus'})),null,'"result": 7'],
['bidi-in-warning','{"\u202Eabc":1,"\u202Eabc":2}\n','duplicate member',''],
];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1400}});let ev=[];
p.on('dialog',d=>{ev.push('dialog');d.dismiss()});p.on('pageerror',e=>ev.push('error '+e.message));p.on('request',r=>{if(!r.url().startsWith('file:'))ev.push('request '+r.url())});
await p.goto(page0);let bad=0,miss=0;
for(const [n,bytes,w,has,not] of C){ev=[];const name=n==='markup-names'?M.replaceAll('/','_').slice(0,120)+'.jsonl':n+'.jsonl';
 await p.setInputFiles('#file',{name,mimeType:'text/plain',buffer:Buffer.from(bytes)});await p.waitForFunction(n=>document.querySelector('#label').textContent.includes(n.slice(0,12)),name,{timeout:20000});
 const n2=await p.locator('#steps button').count();if(n2)await p.evaluate(()=>{const s=document.querySelector('#slider');s.value=s.max;s.dispatchEvent(new Event('input'))});
 const t=await p.evaluate(()=>({label:document.querySelector('#label').textContent,w:[...document.querySelectorAll('#warnings li')].map(x=>x.textContent),out:document.querySelector('#outcome').innerText,all:document.body.textContent,imgs:document.querySelectorAll('img').length,pwn:window.PWN,steps:document.querySelectorAll('#steps button').length}));
 const quiet=t.w.length===1&&t.w[0].startsWith('No framing');const res=(t.out.match(/"(result|stop|failure)": ("[^"]*"|\d+|\{[^}]*\}*)/)||['-'])[0].slice(0,70);
 const okW=w===null?quiet:w.startsWith('WANTED')?!quiet:t.w.some(x=>x.includes(w));const ok=okW&&t.out.includes(has)&&(!not||!t.out.includes(not))&&!ev.length&&!t.imgs&&!t.pwn;
 if(!ok)bad++;console.log(ok?'ok  ':'NOT ',n.padEnd(20),'| outcome:',res,'| says:',quiet?'(nothing noticed)':t.w.join(' / ').slice(0,150),ev.join(';'));
 if(['bytes-fffe','price','real-failure','bidi-in-warning'].includes(n))await p.screenshot({path:n+'.png'})}
console.log(C.length,'cases,',bad,'not as wanted');
const t0=Date.now();try{await p.setInputFiles('#file',process.argv[4]);await p.waitForFunction(()=>document.querySelector('#label').textContent.includes('12-irr'),null,{timeout:40000});console.log('56 MB record loaded in',Date.now()-t0,'ms');await p.evaluate(()=>{const s=document.querySelector('#slider');s.value=s.max;s.dispatchEvent(new Event('input'))});console.log('jump to the end',Date.now()-t0,'ms',(await p.locator('#outcome').innerText()).slice(0,120).replace(/\n/g,' '),'|',await p.locator('#warnings').innerText())}catch(e){console.log('56 MB:',e.message.split('\n')[0])}
await b.close()})();
