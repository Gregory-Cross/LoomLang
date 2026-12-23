// genuine records: does the page warn? usage: false.cjs PARSER DIR...
const fs=require('fs');const {scan}=require(require('path').resolve(process.argv[2]));let n=0,k=0,h={};
for(const d of process.argv.slice(3))for(const f of fs.readdirSync(d).filter(x=>x.endsWith('jsonl')&&fs.statSync(d+'/'+x).size<64e6)){n++;const w=scan(fs.readFileSync(d+'/'+f,'utf8')).warnings;if(w.length){k++;const c=f.split('-')[0]+': '+w[0].replace(/Line \d+/,'Line n');(h[c]=h[c]||[]).push(f)}}
console.log(n,'genuine records,',k,'with a warning');for(const c in h)console.log(' ',c,h[c].length,h[c][0])
