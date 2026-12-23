const L=require('./test-lib.cjs');(async()=>{const{b,c,p}=await L.open({ctx:{viewport:{width:1280,height:900}}});
const base=await p.evaluate(()=>[...new Set([...document.querySelectorAll('*')].map(e=>e.tagName))]);
const PAY=["<img src=x onerror=window[`pwn`]=1>","</script><script>window[`pwn`]=1</script>","javascript:window[`pwn`]=1","<svg/onload=window[`pwn`]=1>","</textarea><iframe src=x>","__proto__","constructor","toString","hasOwnProperty","$&$'","\u202Ezyx","a\u200Bb"];
const dot=s=>s.replace(/\./g,'');const ch=s=>s.replace(/[.(),⟨⟩]/g,'_');
let seen=0;
const audit=async(n)=>{const r=await p.evaluate(()=>({pwn:typeof window.pwn,tags:[...document.querySelectorAll('*')].map(e=>e.tagName),attrs:[...document.querySelectorAll('*')].flatMap(e=>[...e.attributes].filter(a=>/^on|src|href/.test(a.name)).map(a=>a.name+'='+a.value)),ls:localStorage.length,ss:sessionStorage.length,ck:document.cookie,polluted:Object.keys(Object.prototype).length,body:document.body.innerText}));
 const known=new Set([...base,'DL','DT','DD','UL','LI','TR','TD','BUTTON','SPAN','B','P','DIV']);const alien=r.tags.filter(t=>!known.has(t));
 L.ok(r.pwn==='undefined',n+' pwn');L.ok(!alien.length,n+' alien '+alien);L.ok(r.tags.filter(t=>t==='SCRIPT').length===3,n+' scripts');L.ok(r.attrs.length===4,n+' attrs '+r.attrs);L.ok(r.ls===0&&r.ss===0&&r.ck===''&&r.polluted===0,n+' storage');return r.body};
const mk=(P,mode)=>{const n=dot(P),k=ch(P)||'k';const D={main:{parameters:[n+'q'],root:n,sites:{[n]:['let',n+'c','z'],[n+'c']:['call',n,['r']],r:['local','main.'+n+'q'],z:mode==='fail'?['call',n,['v']]:['local','main.'+n],...(mode==='fail'?{v:['local','main.'+n+'q']}:{})}},
  [n]:{parameters:['b'],rules:[{patterns:mode==='fail'?[['con',k,0,[['var',n]]]]:[['var',n]],body:'w'}],sites:{w:['case',k,1,'y'],y:['local',`${n}.r0.${n}`]}}};
 return L.doc({pool:{[P]:7},input:P,decl:[[k,2]],batch:P,start:P,ctx:{admission:P,admission_map:P,build:P,program:P,descriptors:{canonical:P,hash:P,profile:'a3b-pair'}},defs:D,sel:mode==='sel'?[n,P,1]:[n,'w',1],schedule:mode==='int'?{selection:['main',n+'c',1],after:'commit',cause:P}:undefined}).replace('"P":','"P":')};
for(const P of PAY)for(const mode of['run','fail','int','sel','refuse','many','badprofile','badpool'])for(const how of['paste','file']){
 let t=mk(P,mode);if(mode==='refuse')t=t.replace(/"declarations":\[\[.*?\]\]/,'"declarations":[]').replace(/z/,'z');if(mode==='badprofile')t=L.doc({pool:{n:1},input:'n',profile:P,defs:{main:{parameters:['x'],root:'r',sites:{r:['local','main.x']}}}});if(mode==='badpool')t=t.replace(/"literal"|7\}/,'"'+P+'"}');
 if(mode==='many')t=t.replace(/\[\["[^[]*?",2\]\]/,m=>m.slice(0,-1)+','+m.slice(1));
 await p.evaluate(m=>{const e=document.getElementById('linked');e.checked=m},mode!=='int'?true:false);
 if(how==='paste')await L.setDoc(p,t);else await p.evaluate(async([t,n])=>{const dt=new DataTransfer();dt.items.add(new File([t],n+'.json'));const f=document.getElementById('file');document.getElementById('about').textContent='';f.files=dt.files;f.dispatchEvent(new Event('change'));while(!document.getElementById('about').textContent)await new Promise(r=>setTimeout(r,2))},[t,P]);
 let s=await L.state(p);if(!s.runHidden){for(let g=0;g<20&&!s.fwd;g++){await L.click(p,'forward');s=await L.state(p);await audit(P+mode)}}
 const body=await audit(P+mode+how);if(body.includes(P))seen++;if(how==='paste')console.log(JSON.stringify(P).slice(0,24).padEnd(26),mode.padEnd(10),(s.problem||s.out||'?').replace(/\n+/g,' / ').slice(0,130));}
await p.waitForTimeout(300);console.log('payload visible as plain text in',seen,'views');L.ok(seen>50,'payload reached the page');
const five=['index.html','style.css','loom.js','examples.js','app.js'].map(f=>L.url.replace('index.html',f));
L.ok(JSON.stringify(p.log.reqs)===JSON.stringify(five),'requests '+p.log.reqs.slice(5));L.ok(p.log.nav.length===1,'navigations '+p.log.nav);L.ok((await c.cookies()).length===0,'cookies');L.ok(p.log.errs.length===0,'errors '+p.log.errs.slice(0,3));
const idb=await p.evaluate(async()=>{try{return (await indexedDB.databases()).length}catch(e){return 'n/a '+e.message}});console.log('indexedDB',idb);L.ok(idb===0||String(idb).startsWith('n/a'),'idb');
console.log('external references in source:',await p.evaluate(()=>performance.getEntriesByType('resource').length));
L.done();await b.close()})()
