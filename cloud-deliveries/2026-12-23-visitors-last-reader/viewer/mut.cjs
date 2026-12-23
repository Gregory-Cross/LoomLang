// change every whole number of a record by one (up, and down where it stays natural), one at a time; and every number inside texts of the projection
const fs=require('fs');const {scan}=require(require('path').resolve(process.argv[2]));
for(const f of process.argv.slice(3)){const L=fs.readFileSync(f,'utf8').trimEnd().split('\n');const seen={},miss={};let n=0,s=0;
 if(scan(L.join('\n')+'\n').warnings.length){console.log(f,'FALSE WARNING on the genuine record',scan(L.join('\n')+'\n').warnings);continue}
 L.forEach((l,i)=>{const o=JSON.parse(l);const walk=(o0,path)=>{for(const k of Object.keys(o0)){const v=o0[k],p=[...path,Array.isArray(o0)?'#':k];
  if(typeof v==='number'){for(const w of v?[v+1,v-1]:[v+1]){o0[k]=w;const M=L.slice();M[i]=JSON.stringify(o);const hit=scan(M.join('\n')+'\n').warnings.length;n++;s+=!!hit;const key=(o.kind+(o.event_debit&&!o.event_debit[0]?'(unpaid)':'')+' '+p.join('.'));const t=hit?seen:miss;t[key]=(t[key]||0)+1}o0[k]=v}else if(v&&typeof v==='object')walk(v,p)}};walk(o,[])});
 console.log('==',f,L.length,'lines;',n,'changes,',s,'noticed');if(process.env.V){console.log(' noticed',Object.entries(seen).map(x=>x.join(' x')).join('; '));console.log(' NOT',Object.entries(miss).map(x=>x.join(' x')).join('; '))}}
