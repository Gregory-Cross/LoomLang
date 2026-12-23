// usage: LANG=C.UTF-8 node ui-check.js VIEWER.html RECORD.jsonl HOSTILE_DIR SHOTS_DIR   layout, keyboard, drop, focus, stale file name
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const [viewer,rec,bad,shots]=process.argv.slice(2),url=pathToFileURL(path.resolve(viewer)).href;let fail=0;
const say=(ok,name,x='')=>{if(!ok)fail++;console.log((ok?'pass ':'FAIL ')+name+' '+(typeof x==='string'?x:JSON.stringify(x)))};
const foc=p=>p.evaluate(()=>document.activeElement.id||document.activeElement.textContent.slice(0,30)&&document.activeElement.tagName+':'+document.activeElement.textContent.slice(0,30));
const drop=async(p,file,x,y)=>{const c=await p.context().newCDPSession(p),data={items:[],files:[path.resolve(file)],dragOperationsMask:1};for(const type of['dragEnter','dragOver','drop'])await c.send('Input.dispatchDragEvent',{type,x,y,data}).catch(()=>{});await p.waitForTimeout(400)};
(async()=>{const br=await chromium.launch(),open=async o=>{const c=await br.newContext({viewport:{width:1280,height:900},...o}),p=await c.newPage();await p.goto(url);return p};
 let p=await open({});await p.screenshot({path:path.join(shots,'light.png'),fullPage:true});
 // drop
 let b=await p.locator('#drop').boundingBox();await drop(p,rec,b.x+20,b.y+10);say((await p.textContent('#label')).includes(path.basename(rec)),'drop inside the zone loads');
 p=await open({});let extra=[];p.context().on('page',q=>extra.push(q.url().slice(-40)));await drop(p,rec,640,700);await p.waitForTimeout(800);say(p.url()===url&&!extra.length&&(await p.textContent('#label')).includes(path.basename(rec)),'drop outside the zone loads here and opens nothing',extra);
 // file control and data on screen
 p=await open({});await p.setInputFiles('#file',rec);await p.waitForTimeout(200);await p.click('#choices button');const f=await p.inputValue('#file');say(f==='','file control does not name a file that is not shown',f+' / '+await p.textContent('#label'));
 // refused file
 p=await open({});const u=fs.readdirSync(bad).find(x=>x.startsWith('h28'));await p.setInputFiles('#file',path.join(bad,u));await p.waitForTimeout(300);say(!(await p.textContent('#outcome')).includes('committed')&&!(await p.textContent('#outcome')).includes('31'),'refused file leaves no older record',[await p.textContent('#label'),await p.textContent('#warnings')]);
 // keyboard
 p=await open({});const order=[];for(let i=0;i<14;i++){await p.keyboard.press('Tab');order.push(await foc(p))}console.log('tab order',JSON.stringify(order));
 await p.locator('#steps button').nth(2).focus();await p.keyboard.press('Enter');say((await foc(p)).startsWith('BUTTON:3.'),'focus stays on the chosen step',await foc(p));
 const pos=()=>p.textContent('#position');await p.evaluate(()=>document.activeElement.blur());let a=await pos();await p.keyboard.press('ArrowRight');say(await pos()!==a,'arrow with nothing focused moves',await pos());
 await p.focus('#prev');a=await pos();await p.keyboard.press('ArrowRight');console.log('note arrow on Previous button: '+a+' -> '+await pos());
 await p.focus('#slider');await p.keyboard.press('Home');await p.keyboard.press('ArrowRight');say(await pos()==='Record 2 of 5','arrow on slider moves one',await pos());
 const said=await p.evaluate(()=>{const s=document.getElementById('slider');return s.getAttribute('aria-valuetext')||s.value});say(/2/.test(said),'slider speaks the number shown',said);
 await p.focus('#next');for(let i=0;i<6;i++)await p.keyboard.press('Enter');console.log('note focus after Next reached the end: '+await foc(p));
 // structure balance, ordinary sample, integer keys, bidi
 p=await open({});await p.setInputFiles('#file',path.join(bad,fs.readdirSync(bad).find(x=>x.startsWith('h59'))));await p.waitForTimeout(300);
 const xs=await p.evaluate(()=>{const pre=[...document.querySelectorAll('#outcome pre')].find(e=>e.textContent.includes('\u05d0'));const t=pre.firstChild,s=t.data,at=i=>{const r=document.createRange();r.setStart(t,i);r.setEnd(t,i+1);return r.getBoundingClientRect().left};return [at(s.indexOf('\u05d0')),at(s.indexOf('\u05d1')),at(s.lastIndexOf('1'))]});say(xs[0]<xs[1]&&xs[1]<xs[2],'right-to-left names keep [definition, occurrence, visit] in order',xs);
 const nm='x\u202elnosj.detpecca';await p.setInputFiles('#file',{name:nm,mimeType:'text/plain',buffer:fs.readFileSync(rec)});await p.waitForTimeout(300);say(!/[\u202a-\u202e]/.test(await p.textContent('#label')),'file name shows its direction marks',JSON.stringify(await p.textContent('#label')));
 // policy: a picture from outside must be refused by the page itself; does it also refuse inline handlers?
 p=await open({});const pol=await p.evaluate(()=>new Promise(r=>{let v=[];document.addEventListener('securitypolicyviolation',e=>v.push(e.effectiveDirective));const i=new Image();i.src='http://evil.test/x.png';const d=document.createElement('div');document.body.append(d);d.innerHTML='<img src="data:,x" onerror="window.RAN=1">';setTimeout(()=>{d.remove();r([v,!!window.RAN])},500)}));say(pol[0].includes('img-src'),'policy refuses an outside picture',pol[0]);console.log('note inline handler of injected markup runs in spite of the policy: '+pol[1]);
 // layout
 for(const [n,o] of [['phone',{viewport:{width:360,height:740}}],['dark',{colorScheme:'dark'}],['light2',{}]]){p=await open(o);
  const names=n==='phone'?[rec,...['h30','h38'].map(k=>path.join(bad,fs.readdirSync(bad).find(x=>x.startsWith(k))))]:[];
  const wide=()=>p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);let w=await wide();say(w[0]<=w[1],n+' no sideways scroll',w);await p.keyboard.press('Tab');if(n!=='light2')await p.screenshot({path:path.join(shots,n+'.png'),fullPage:true});
  for(const f of names){await p.setInputFiles('#file',f);await p.waitForTimeout(700);w=await wide();say(w[0]<=w[1],n+' no sideways scroll '+path.basename(f),w)}
  const low=await p.evaluate(()=>{const lum=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},rgb=s=>s.match(/[\d.]+/g).map(Number),base=matchMedia('(prefers-color-scheme: dark)').matches?[18,18,18]:[255,255,255];
   let out=[];for(const e of document.querySelectorAll('p,button,h1,h2,h3,pre,summary,td,th,li,label,span')){if(!e.textContent.trim()||e.disabled)continue;let q=e,bg=base;while(q){const c=rgb(getComputedStyle(q).backgroundColor);if(c.length<4||c[3]===1){bg=c.slice(0,3);break}q=q.parentElement}const f=rgb(getComputedStyle(e).color).slice(0,3),l=[lum(f),lum(bg)].sort((x,y)=>y-x),r=(l[0]+.05)/(l[1]+.05);if(r<4.5)out.push([e.tagName,r.toFixed(2)])}return out});say(!low.length,n+' text contrast at least 4.5',low.slice(0,3))}
 await br.close();console.log(fail+' failures');process.exit(fail?1:0)})();
