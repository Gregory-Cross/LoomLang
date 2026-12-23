// usage: node drive.js VIEWER.html OUT.json FILE...   loads every file through the file input in Chromium, dumps what is shown
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const [viewer,out,...files]=process.argv.slice(2);
const read=()=>{const $=i=>document.getElementById(i),blocks=id=>{let o=[],h=null;for(const e of $(id).children){if(e.tagName==='H3')h=e.textContent;else if(e.tagName==='PRE'&&h!==null){o.push([h,e.textContent.slice(0,300000)]);h=null}}return o};
 const cut=s=>s.length>400?s.slice(0,400):s;
 return {position:$('position').textContent,label:$('label').textContent,file:$('file').value,warnings:[...$('warnings').children].map(e=>cut(e.textContent)),
 steps:[...$('steps').children].map(e=>cut(e.textContent)),outcome:blocks('outcome'),outcomeText:cut($('outcome').textContent),balance:blocks('balance'),table:[...document.querySelectorAll('#balance tr')].slice(1).map(r=>[...r.children].map(c=>c.textContent)),
 values:[...$('values').querySelectorAll('details')].map(d=>[d.children[0].textContent,d.children[1].textContent.slice(0,20000)]),selected:cut($('selected').querySelector('h3')?.textContent||''),
 raw:($('selected').lastElementChild?.lastElementChild?.textContent||'').slice(0,300000),program:cut($('program').textContent),
 els:document.querySelectorAll('img,iframe,object,embed,link,a,form,svg,script').length,marker:document.querySelector('main').textContent.includes('SENTINELX')||$('label').textContent.includes('sentinel'),
 controls:/[\u061c\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff]/.test([...document.querySelectorAll('header p,nav,main,#warnings')].map(e=>e.textContent).join()),pwn:!!window.PWN,url:location.href}};
(async()=>{const br=await chromium.launch(),res={};let next=0;
 const dir=fs.mkdtempSync(path.join(path.dirname(path.resolve(out)),'sen')),sen=path.join(dir,'sentinel.jsonl');
 fs.writeFileSync(sen,JSON.stringify({kind:'private-event',start:'SENTINELX',site:'SENTINELX',event:'SENTINELX',settled:[7,7],committed_pair:[8,8],fragments:[]})+'\n'+JSON.stringify({kind:'public-projection',start:'SENTINELX',projection:{result:'SENTINELX'}})+'\n');
 const work=async()=>{for(;;){const f=files[next++];if(!f)return;const ctx=await br.newContext({viewport:{width:1200,height:900}}),p=await ctx.newPage(),ev=[];
  p.on('dialog',d=>{ev.push('dialog '+d.message());d.dismiss()});p.on('pageerror',e=>ev.push('pageerror '+e.message));p.on('console',m=>{if(['error','warning'].includes(m.type()))ev.push('console '+m.text().slice(0,200))});
  p.on('request',r=>{if(r.url()!==pathToFileURL(path.resolve(viewer)).href)ev.push('request '+r.url().slice(0,200))});p.on('popup',()=>ev.push('popup'));
  await p.goto(pathToFileURL(path.resolve(viewer)).href);const r={events:ev};
  try{await p.setInputFiles('#file',sen);await p.waitForFunction(()=>document.getElementById('label').textContent.includes('sentinel'),null,{timeout:5000});
   // completion is seen by a change of the warnings list, which every path of openFile rewrites
   await p.evaluate(()=>{window.DONE=0;new MutationObserver(()=>window.DONE=1).observe(document.getElementById('warnings'),{childList:true})});
   await p.setInputFiles('#file',f);await p.waitForFunction(()=>window.DONE,null,{timeout:45000}).catch(()=>ev.push('no reaction'));
   r.first=await p.evaluate(read);await p.focus('#slider');await p.keyboard.press('End');await p.waitForTimeout(30);r.end=await p.evaluate(read);
   await p.keyboard.press('Home');await p.waitForTimeout(30);r.back=await p.evaluate(read)
  }catch(e){ev.push('harness '+e.message.slice(0,200))}
  if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,(next)+'.png')});res[path.basename(f)]=r;await ctx.close()}};
 await Promise.all([1,2,3,4].map(work));await br.close();fs.rmSync(dir,{recursive:true});fs.writeFileSync(out,JSON.stringify(res))})();
