// open shelf starts in the playground page, run to the end, compare result and price with answers.json
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch();let bad=0;const W='work/examples/';const names=fs.readdirSync(W).filter(x=>/^\d\d-/.test(x)).sort();
await Promise.all([0,1,2].map(async k=>{const p=await b.newPage();await p.goto('file://'+path.resolve('work/playground/index.html'));
for(const [j,n] of names.entries()){if(j%3!==k)continue;for(const a of JSON.parse(fs.readFileSync(W+n+'/answers.json'))){
 const f='allstarts/'+n+'-'+a.input.replace('.json','.start.json');await p.setInputFiles('#file',f);await p.waitForTimeout(300);
 for(let i=0;i<60;i++){if(await p.locator('#last').isDisabled())break;await p.click('#last');await p.waitForTimeout(100)}
 const t=await p.locator('main').innerText().catch(()=>p.locator('body').innerText());const want=a.ending.result!==undefined?String(a.ending.result):a.ending.stop?'not enough work':'inus';
 const ok=t.includes(want)&&t.includes(String(a.paid[0]));if(!ok)bad++;console.log(ok?'ok ':'NOT',n,a.input,want,a.paid.join('/'),ok?'':t.slice(0,400).replace(/\n/g,' '))}}}));
console.log('not as wanted:',bad);await b.close()})()
