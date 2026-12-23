const L=require('./test-lib.cjs');(async()=>{const{b,p}=await L.open({args:['--js-flags=--expose-gc','--enable-precise-memory-info']});p.setDefaultTimeout(50000);
const pos=()=>p.evaluate(()=>document.getElementById('position').textContent);const mem=()=>p.evaluate(()=>{gc();return Math.round(performance.memory.usedJSHeapSize/1e6)+' MB'});
const down=n=>L.doc({pool:{n,zero:0,one:1},input:'n',W:10n**12n,C:10n**12n,defs:{main:{parameters:['x'],root:'look',sites:{look:['case_of','t','order',[[2,'again']],'d'],t:['prim','compare',['a','b']],a:['local','main.x'],b:['literal','zero'],again:['call','main',['less']],less:['prim','sub',['c','e']],c:['local','main.x'],e:['literal','one'],d:['local','main.x']}}}});
await L.setDoc(p,down(30000));for(let i=0;i<3;i++)await L.click(p,'last');console.log('run complete:',await pos());await L.click(p,'first');await L.click(p,'last');console.log('Start, then "To the end":',await pos(),'outcome hidden',await p.evaluate(()=>document.getElementById('outcome').hidden));
// walk-limited shared pool
const pool={t0:1};for(let i=1;i<=40;i++)pool['t'+i]=['tuple',['t'+(i-1),'t'+(i-1)]];await L.setDoc(p,L.doc({pool,input:'t40',defs:{main:{parameters:['x'],root:'r',sites:{r:['local','main.x']}}}}));let s=await L.state(p);console.log('2^40 input:',s.runHidden,s.problem);
await L.setDoc(p,L.doc({pool:Object.fromEntries(Object.entries(pool).slice(0,16)),input:'t15',defs:{main:{parameters:['x'],root:'r',sites:{r:['local','main.x']}}}}));await L.click(p,'last');s=await L.state(p);console.log('2^15 input:',s.pos,s.out.length);
// smaller sizes of the two freezes
for(const n of[20000,40000]){const ps=Array.from({length:n},(_,i)=>'p'+i),as=ps.map(x=>'a'+x),q={c:['call','f',as]};for(const a of as)q[a]=['literal','n'];console.log(n,'parameters load ms',await L.setDoc(p,L.doc({pool:{n:1},input:'n',defs:{main:{parameters:['x'],root:'c',sites:q},f:{parameters:ps,root:'r',sites:{r:['local','f.p0']}}}})),(await L.state(p)).runHidden)}
// doubling: memory
await L.setDoc(p,L.doc({pool:{n:1},input:'n',W:10n**15n,C:10n**15n,defs:{main:{parameters:['x'],root:'c',sites:{c:['call','main',['s']],s:['prim','add',['a','b']],a:['local','main.x'],b:['local','main.x']}}}}));p.on('crash',()=>console.log('PAGE CRASHED'));
try{for(let i=0;i<6;i++)console.log('doubling, end #'+(i+1),await L.click(p,'last'),'ms',await pos(),await mem())}catch(e){console.log('doubling error',String(e).slice(0,150),p.log.errs)}
console.log(p.log.errs);process.exit()})()
