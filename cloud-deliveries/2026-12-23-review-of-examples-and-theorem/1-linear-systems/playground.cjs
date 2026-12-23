// The author's 30 starts in the repository's browser playground (loom.js), no build. usage: node playground.cjs LOOM_JS DELIVERY
const fs=require("fs"),L=require(process.argv[2]),D=process.argv[3];
const X=JSON.parse(fs.readFileSync(D+"/EXPECTED.json")).filter(x=>x.observer==="ordinary"); let ok=0;
for(const x of X){const s=L.readStart(L.decode(fs.readFileSync(`${D}/starts/${x.start}.json`))),{run}=L.admit(s,"ordinary");while(run.next());
 const o=run.outcome,r=o.kind==="result"?L.show(o.value):"stop:"+o.axis,p=[s.grant.get("W")-run.work,s.grant.get("C")-run.construction].map(Number);
 const e=x.projection.result??"stop:"+x.projection.stop.axis,good=r===e&&p+""===x.paid+""&&run.events.filter(v=>v.debit[0]>0n).length===x.commits;ok+=good;if(!good)console.log(x.start,r,p,run.events.length,"DIFF",e,x.paid,x.commits);}
console.log(ok,"of",X.length,"starts: same result, prices and paid events in the playground");
