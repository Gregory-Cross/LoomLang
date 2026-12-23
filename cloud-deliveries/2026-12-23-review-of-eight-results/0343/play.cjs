const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();const req=[],err=[];
p.on('request',r=>req.push(r.url()));p.on('pageerror',e=>err.push(String(e)));
await p.goto('file://'+process.argv[2]);
console.log('buttons',await p.$$eval('button',x=>x.map(e=>e.textContent.trim()).slice(0,40)));
console.log('non-file requests',req.filter(u=>!u.startsWith('file:')).length,'page errors',err.length);
const before=await p.innerText('body');await p.keyboard.press('ArrowRight');const after=await p.innerText('body');
console.log('arrow changes the page',before!==after);
const e=p.getByRole('button',{name:/end/i}).first();await e.click();await p.waitForTimeout(300);
console.log((await p.innerText('body')).slice(0,2500));await b.close()})()
