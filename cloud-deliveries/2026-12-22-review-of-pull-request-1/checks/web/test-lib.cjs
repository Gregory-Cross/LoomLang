// shared helper. usage: node test-X.cjs [pageDir]   (default playground)
const {chromium}=require('playwright');
const dir=process.argv[2]||'playground';
exports.dir=dir; exports.url=`file:///home/box/${dir}/index.html`;
let bad=0,good=0;
exports.ok=(c,m)=>{ if(c) good++; else {bad++; console.log('FAIL',m);} return c; };
exports.done=()=>{console.log(`${bad?'FAILED':'PASSED'}: ${good} ok, ${bad} failed`);};
exports.open=async(opts={})=>{
  const b=await chromium.launch({args:['--no-sandbox',...(opts.args||[])]});
  const c=await b.newContext(opts.ctx||{}); const p=await c.newPage();
  p.log={reqs:[],errs:[],nav:[]};
  c.on('request',r=>p.log.reqs.push(r.url())); p.on('pageerror',e=>p.log.errs.push(String(e.message).slice(0,200)));
  p.on('console',m=>p.log.errs.push('console '+m.type()+': '+m.text().slice(0,200)));
  p.on('framenavigated',f=>p.log.nav.push(f.url())); p.on('dialog',d=>{p.log.errs.push('dialog');d.dismiss()}); c.on('page',q=>{if(q!==p)p.log.errs.push('popup')});
  if(opts.init) await p.addInitScript(opts.init);
  await p.goto(exports.url); return {b,c,p};
};
exports.setDoc=(p,t)=>p.evaluate(t=>{document.getElementById('document').value=t;const a=performance.now();document.getElementById('load').click();document.body.offsetHeight;return Math.round(performance.now()-a)},t);
exports.click=(p,id)=>p.evaluate(id=>{const a=performance.now();document.getElementById(id).click();document.body.offsetHeight;return Math.round(performance.now()-a)},id);
exports.state=p=>p.evaluate(()=>{const g=i=>document.getElementById(i);const cur=g('log').querySelector('tr.current');return{pos:g('position').textContent,step:g('step').innerHTML,stepText:g('step').innerText,allow:g('allowances').innerHTML,row:cur?cur.innerHTML:'',rowText:cur?cur.innerText:'',rows:g('log').tBodies[0].rows.length,out:g('outcome').hidden?'':g('outcome').innerText,runHidden:g('run').hidden,problem:g('problem').hidden?'':g('problem').innerText,hl:[...document.querySelectorAll('#program .current')].map(e=>e.textContent).join('|'),fwd:g('forward').disabled,back:g('back').disabled,first:g('first').disabled,last:g('last').disabled,about:g('about').textContent,prog:g('program').textContent}});
// start document builder
exports.doc=(o)=>{const{pool,input,W=1000000,C=1000000,decl=[],defs,sel=['main','entry',1],profile='a3b-pair',schedule='no-external-interruption',ctx={},batch='B',start='S',builtin=[]}=o;
 const J=v=>JSON.stringify(v,(k,x)=>typeof x==='bigint'?'\u0001'+x+'\u0001':x).replace(/"\\u0001(\d+)\\u0001"/g,'$1');
 return J({batch,start,context:{admission:'A0',admission_map:'M0',build:'B0',descriptors:{canonical:'K0',hash:'H0',profile},export:'b',program:'P',schedule,scope:'serial-root',...ctx},pool,admissions:{input},offered:['input'],grant:{W,C},declarations:decl,program:{entry:'main',definitions:defs},selection:sel,builtin_pool:builtin});};
