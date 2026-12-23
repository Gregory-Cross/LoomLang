const L=require('./test-lib.cjs');const mode=process.argv[3]||'count';(async()=>{const{b,p}=await L.open({args:['--js-flags=--expose-gc','--enable-precise-memory-info']});p.setDefaultTimeout(58000);
const mem=()=>p.evaluate(()=>{gc();return Math.round(performance.memory.usedJSHeapSize/1e6)+' MB'});const st=()=>p.evaluate(()=>[document.getElementById('position').textContent,document.getElementById('log-note').textContent,document.getElementById('outcome').innerText.slice(0,150)]);
// down(x): x>0 -> main(x-1), non-tail frames
await L.setDoc(p,L.doc({pool:{n:200000,zero:0,one:1},input:'n',W:10n**12n,C:10n**12n,defs:{main:{parameters:['x'],root:'look',sites:{look:['case_of','t','order',[[2,'again']],'d'],t:['prim','compare',['a','b']],a:['local','main.x'],b:['literal','zero'],again:['call','main',['less']],less:['prim','sub',['c','e']],c:['local','main.x'],e:['literal','one'],d:['local','main.x']}}},sel:['main','again',3]}));
const N=+process.argv[4]||3;for(let i=0;i<N;i++){console.log('to the end #'+(i+1),await L.click(p,'last'),'ms',await st(),await mem());}
console.log('back',await L.click(p,'back'),'back',await L.click(p,'back'),'fwd',await L.click(p,'forward'),'ms',await st());
console.log('linked on (rerun)',await L.click(p,'linked'),'ms',await st(),await mem());console.log('linked off',await L.click(p,'linked'),'ms');
console.log('start',await L.click(p,'first'),'fwd',await L.click(p,'forward'),'ms',await st());
if(N>=15){console.log('to end from 1',await L.click(p,'last'),'ms',await st())}
console.log(p.log.errs);await b.close()})()
