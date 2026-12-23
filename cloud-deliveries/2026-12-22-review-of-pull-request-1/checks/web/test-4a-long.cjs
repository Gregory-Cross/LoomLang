const L=require('./test-lib.cjs');(async()=>{const{b,p}=await L.open();
const over=()=>p.evaluate(()=>{const d=document.documentElement;return d.scrollWidth-d.clientWidth});
const go=async(name,t,steps=2)=>{const r=[];r.push('bytes '+t.length,'load '+await L.setDoc(p,t));for(let i=0;i<steps;i++)r.push('fwd '+await L.click(p,'forward'));r.push('end '+await L.click(p,'last'));r.push('back '+await L.click(p,'back'));r.push('end '+await L.click(p,'last'));const s=await L.state(p);const ov=await over();console.log(`\n## ${name}:`,r.join(', '),'| ms; page overflow',ov);console.log('  ',s.pos,'|',(s.out||s.problem).slice(0,160).replace(/\n+/g,' / '),'| row',s.rowText.length,'chars, outcome',s.out.length,'prog',s.prog.length);L.ok(ov<=0,name+' overflow '+ov);await p.setViewportSize({width:320,height:700});const o2=await over();L.ok(o2<=0,name+' overflow@320 '+o2);await p.setViewportSize({width:1280,height:720});if(p.log.errs.length){console.log('  ERRORS',p.log.errs);p.log.errs.length=0;}return s;};
const add={main:{parameters:['x'],root:'s',sites:{s:['prim','add',['a','b']],a:['local','main.x'],b:['literal','one']}}};
await go('5000 digits',L.doc({pool:{n:BigInt('9'.repeat(5000)),one:1},input:'n',defs:add}));
await go('30000 digits result > LONG',L.doc({pool:{n:BigInt('9'.repeat(30000)),one:1},input:'n',defs:add,W:10000000}));
let t=L.doc({pool:{n:7,one:1},input:'n',defs:add,W:10n**4000n});await go('grant W of 4001 digits',t);await p.screenshot({path:'shot-grant.png',fullPage:true});
t=L.doc({pool:{n:7,one:1},input:'n',defs:add,W:10n**20n,C:10n**20n});await go('grant 21 digits',t);
const cn='abcdefghijklmnopqrstuvwxyz1234';
await go('30-char choice',L.doc({pool:{n:7},input:'n',decl:[[cn,2]],defs:{main:{parameters:['x'],root:'w',sites:{w:['case',cn,1,'r'],r:['local','main.x']}}}}));await p.screenshot({path:'shot-choice30.png',fullPage:true});
const dn='d'.repeat(5000);
await go('5000-char names',L.doc({pool:{n:7},input:'n',defs:{main:{parameters:['x'],root:'w',sites:{w:['call',dn,['r']],r:['local','main.x']}},[dn]:{parameters:['p'.repeat(5000)],root:'z',sites:{z:['local',dn+'.'+'p'.repeat(5000)]}}}}),3);
// shared tuples
const pool={t0:1};for(let i=1;i<=40;i++)pool['t'+i]=['tuple',['t'+(i-1),'t'+(i-1)]];
await go('2^40 paths as input',L.doc({pool,input:'t40',defs:{main:{parameters:['x'],root:'r',sites:{r:['local','main.x']}}}}));
const lets=(n,mk)=>{const s={};for(let i=1;i<=n;i++){s['l'+i]=['let','t'+i,i<n?'l'+(i+1):'r'];Object.assign(s,mk(i));}return s;};
const prev=i=>i===1?'main.x':'main.l'+(i-1);
await go('2^40 paths by lets',L.doc({pool:{one:1},input:'one',defs:{main:{parameters:['x'],root:'l1',sites:{...lets(40,i=>({['t'+i]:['tuple',['a'+i,'b'+i]],['a'+i]:['local',prev(i)],['b'+i]:['local',prev(i)]})),r:['local','main.l40']}}}}));
await go('4000 lets (12000+ sites)',L.doc({pool:{one:1},input:'one',defs:{main:{parameters:['x'],root:'l1',sites:{...lets(4000,i=>({['t'+i]:['tuple',['a'+i]],['a'+i]:['local',prev(i)]})),r:['local','main.l4000']}}}}));
let s=await L.state(p);console.log('   note shown:',/too long to draw/.test(s.prog),'highlight at end:',JSON.stringify(s.hl));
// nesting > 40
const ns={};for(let i=0;i<60;i++)ns['n'+i]=['tuple',[i<59?'n'+(i+1):'r']];ns.r=['local','main.x'];
s=await go('60 nested tuples',L.doc({pool:{one:1},input:'one',defs:{main:{parameters:['x'],root:'n0',sites:ns}}}));console.log('   prog tail',JSON.stringify(s.prog.slice(-60)));await L.click(p,'first');await L.click(p,'forward');await L.click(p,'forward');s=await L.state(p);console.log('   step 2 (deep site) highlighted:',JSON.stringify(s.hl));
// 60 operands
const ws={w:['tuple',Array.from({length:60},(_,i)=>'f'+i)]};for(let i=0;i<60;i++)ws['f'+i]=['local','main.x'];
s=await go('60 operands',L.doc({pool:{one:1},input:'one',defs:{main:{parameters:['x'],root:'w',sites:ws}}}));console.log('   ',s.prog.slice(-60).trim());
// emoji cut
s=await go('emoji choice cut',L.doc({pool:{one:1},input:'one',decl:[['a'+'😀'.repeat(60),1]],defs:{main:{parameters:['x'],root:'w',sites:{w:['case','a'+'😀'.repeat(60),0,'r'],r:['local','main.x']}}}}));console.log('   lone surrogate in log row:',/\p{Surrogate}/u.test(s.rowText));
L.done();await b.close()})()
