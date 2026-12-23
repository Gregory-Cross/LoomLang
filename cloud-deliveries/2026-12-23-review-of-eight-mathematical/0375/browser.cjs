// Usage: node browser.cjs CLONE STARTS_FOLDER   ending and price of every start by the playground's own evaluator, playground/loom.js
const L=require(require('path').resolve(process.argv[2],'playground/loom.js')),fs=require('fs'),D=process.argv[3];let n=0;
for(const f of fs.readdirSync(D).filter(x=>x.endsWith('.json')).sort()){const s=L.readStart(L.decode(fs.readFileSync(D+'/'+f))),a=L.admit(s,'ordinary');if(a.refused){console.log(f,'refused');continue}
const r=a.run;while(r.next());const o=r.outcome;n++;console.log(f.slice(0,-5),o.kind,o.value?L.show(o.value):o.axis||o.definition,`${s.grant.get('W')-r.work}/${s.grant.get('C')-r.construction}`)}console.log('starts',n)
