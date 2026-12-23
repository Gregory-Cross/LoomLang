// follows RUN.md's browser steps from disk, then opens the page's files
const {chromium}=require('playwright'),fs=require('fs');const R=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:900}});const net=[];p.on('request',r=>{if(!r.url().startsWith('file:')&&!r.url().startsWith('data:'))net.push(r.url())});
await p.goto('file://'+R+'/playground/index.html');
const pick=async(n)=>{const v=await p.$$eval('#example option',(o,n)=>o.find(x=>x.textContent.startsWith(n)).value,n);await p.selectOption('#example',v)};
const fwd=async()=>{let i=0;while(await p.isEnabled('#forward')&&i<500){await p.click('#forward');i++}return i};
for(const n of ['2. Adding two numbers','3. ']){await pick(n);console.log(n,'steps',await fwd(),(await p.innerText('#outcome')).replace(/\s+/g,' '))}
const open=async(name,text)=>{await p.evaluate(()=>{document.getElementById('editor').open=true});await p.setInputFiles('#file',{name,mimeType:'application/json',buffer:Buffer.from(text)});await p.waitForTimeout(300);if(await p.isVisible('#problem')){console.log(name,'PROBLEM',(await p.innerText('#problem')).replace(/\s+/g,' '));return}await p.click('#last');await p.waitForTimeout(1500);console.log(name,(await p.innerText('#outcome')).replace(/\s+/g,' '))};
const rd=f=>fs.readFileSync(R+'/docs/start/'+f,'utf8');
await open('first',rd('first.json'));await open('times',rd('times.json'));await open('no-solution',rd('no-solution.json'));
const w=rd('no-solution.json').replace('["tuple", ["+1", "-2", "+1"]]','["tuple", ["+1", "-2", "+2"]]');if(w===rd('no-solution.json'))throw 1;await open('wrong',w);
const tw=rd('first.json').replace('"five": 5,','"five": 5,\n "twelve": 12,').replace('"input": "five"','"input": "twelve"');await open('twelve40',tw);await open('twelve44',tw.replace('"W": 40','"W": 44'));
await open('selection nowhere',rd('first.json').replace('"sum", 1]','"nix", 1]'));await open('typo',rd('first.json').replace('["left"','["lft"'));
console.log('network requests',net.length);await b.close()})().catch(e=>{console.error(e);process.exit(1)});
