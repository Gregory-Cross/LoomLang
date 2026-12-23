const L=require('./test-lib.cjs');(async()=>{const{b,p}=await L.open();
const act=()=>p.evaluate(()=>{const e=document.activeElement;return e.tagName+(e.id?'#'+e.id:'')+(e.getAttribute('aria-label')?'['+e.getAttribute('aria-label')+']':'')+(e.type?':'+e.type:'')});
const pos=()=>p.evaluate(()=>document.getElementById('position').textContent);
const sel=()=>p.evaluate(()=>document.getElementById('example').selectedIndex);
// tab order
await p.evaluate(()=>{document.getElementById('editor').open=true});await p.keyboard.press('Tab');const order=[];for(let i=0;i<16;i++){order.push(await act());await p.keyboard.press('Tab')}console.log('TAB at step0:',order.join(' > '));
for(const x of['#example','SUMMARY','#document','#load','#file','#linked','#forward','#last','#program'])L.ok(order.some(o=>o.includes(x)),'tab reaches '+x);
await p.click('#example');await p.keyboard.press('Escape');
// global arrows
await p.evaluate(()=>document.activeElement.blur());await p.keyboard.press('ArrowRight');await p.keyboard.press('ArrowRight');L.ok((await pos()).startsWith('Step 2'),'arrows step from body: '+await pos());await p.keyboard.press('ArrowLeft');L.ok((await pos()).startsWith('Step 1'),'left');
// per target
const tgt=['#example','#linked','#file','#load','summary','#program','#back','#document'];
for(const t of tgt){await p.selectOption('#example',{index:9});for(let i=0;i<5;i++)await L.click(p,'forward');await p.focus(t);const a=[await pos(),await sel()];await p.keyboard.press('ArrowRight');const c=[await pos(),await sel(),await act()];await p.keyboard.press('ArrowLeft');const d=[await pos(),await sel()];console.log('ARROW in',t,a,'Right->',c,'Left->',d);}
// select at the edges
await p.selectOption('#example',{index:9});await p.focus('#example');await p.keyboard.press('ArrowLeft');console.log('select, step 0, Left -> index',await sel(),await pos());
await p.selectOption('#example',{index:9});await p.click('#last');await p.focus('#example');await p.keyboard.press('ArrowRight');console.log('select, at end, Right -> index',await sel(),await pos());
await p.selectOption('#example',{index:9});await p.focus('#example');await p.keyboard.press('ArrowDown');console.log('select, Down -> index',await sel(),await pos());
// typing text in textarea
await p.focus('#document');const q=await pos();await p.keyboard.press('ArrowRight');L.ok(await pos()===q,'textarea arrows not hijacked');
// shift+arrow text selection, selection present
await p.selectOption('#example',{index:9});await p.evaluate(()=>{document.activeElement.blur();const r=document.createRange();const t=document.getElementById('about').firstChild;r.setStart(t,0);r.setEnd(t,4);const s=getSelection();s.removeAllRanges();s.addRange(r)});
await p.keyboard.press('Shift+ArrowRight');console.log('Shift+Right with text selected: selection',JSON.stringify(await p.evaluate(()=>getSelection().toString())),'pos',await pos());
// focus after end
await p.selectOption('#example',{index:0});await p.focus('#forward');await p.keyboard.press('Enter');await p.keyboard.press('Enter');console.log('Forward by Enter to the end:',await pos(),'focus',await act());
await p.waitForTimeout(100);console.log('  later focus',await act());await p.keyboard.press('ArrowLeft');console.log('  ArrowLeft ->',await pos(),await act());
await p.click('#last');await p.focus('#back');await p.keyboard.press('Enter');await p.keyboard.press('Enter');await p.waitForTimeout(100);console.log('Back by Enter to 0:',await pos(),await act());await p.keyboard.press('ArrowRight');console.log('  ArrowRight ->',await pos());await p.keyboard.press('Tab');console.log('  then Tab ->',await act());
await p.selectOption('#example',{index:0});await p.focus('#last');await p.keyboard.press('Enter');await p.waitForTimeout(100);console.log('To the end by Enter:',await act());await p.keyboard.press('ArrowLeft');console.log('  ArrowLeft ->',await pos());await p.keyboard.press('Tab');console.log('  Tab ->',await act());
// log button
await p.selectOption('#example',{index:9});await p.click('#last');const f='#log button[aria-label="Go to step 5"]';await p.focus(f);await p.keyboard.press('Enter');await p.waitForTimeout(50);console.log('log button 5 by Enter:',await pos(),'focus',await act());await p.keyboard.press('Tab');console.log('  Tab ->',await act());
await p.focus('#log button[aria-label="Go to step 9"]');await p.keyboard.press('ArrowRight');console.log('arrow on focused log button:',await pos(),await act());
// horizontal scroll of table on narrow screen
await p.setViewportSize({width:320,height:640});await p.selectOption('#example',{index:11});await p.click('#last');await L.click(p,'back');await p.focus('#log button[aria-label="Go to step 5"]');const sc=()=>p.evaluate(()=>{const s=document.querySelector('.scroll');return [s.scrollLeft,s.scrollWidth,s.clientWidth]});console.log('table scroll',await sc());const po=await pos();await p.keyboard.press('ArrowRight');await p.waitForTimeout(300);console.log(' after Right',await sc(),po,'->',await pos());
await p.click('#first');const y=()=>p.evaluate(()=>[scrollX,scrollY]);
// Space/Enter on summary etc ok; key with ctrl/alt
const a1=await pos();await p.keyboard.press('Control+ArrowRight');await p.keyboard.press('Alt+ArrowUp');L.ok(await pos()===a1,'ctrl ignored');
// reload state
await p.setViewportSize({width:1280,height:720});await p.selectOption('#example',{index:4});await p.check('#linked');await p.click('#last');console.log('linked out:',(await L.state(p)).out);await p.reload();await p.waitForTimeout(300);let s=await L.state(p);console.log('RELOAD: select',await sel(),'linked',await p.isChecked('#linked'),'about',s.about.slice(0,40),'pos',s.pos);await p.click('#last');console.log('  outcome:',(await L.state(p)).out);
await p.selectOption('#example',{index:4});await p.check('#linked');await p.goto('about:blank');await p.goBack();await p.waitForTimeout(300);s=await L.state(p);console.log('HISTORY BACK: select',await sel(),'linked',await p.isChecked('#linked'),'about',s.about.slice(0,40));await p.click('#last');console.log('  outcome:',(await L.state(p)).out,'textarea eg:',(await p.inputValue('#document')).match(/"start": "[^"]*"/)[0]);
L.ok(p.log.errs.length===0,p.log.errs);L.done();await b.close()})()
