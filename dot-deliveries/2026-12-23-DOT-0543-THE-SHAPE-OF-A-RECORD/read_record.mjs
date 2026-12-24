// Reader example after shape validation, not an independent validator.
import fs from 'node:fs';
import readline from 'node:readline';
const schema=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const lines=readline.createInterface({
  input:fs.createReadStream(process.argv[3]),crlfDelay:Infinity
});
function variants(s) {
  if(s[0]==='ref')return variants(schema.defs[s[1]]);
  if(s[0]==='or')return s.slice(1).flatMap(variants);
  if(s[0]==='object')return [s[1]];
  return [];
}
for await (const line of lines) {
  // Node supports exact source text in the reviver context; do not round huge naturals.
  const v=JSON.parse(line,(k,x,c)=>
    typeof x==='number'&&c?.source&&/^[0-9]+$/.test(c.source)
      ? BigInt(c.source):x);
  const choices=variants(schema.defs[v.kind]||[]);
  const names=new Set(choices.flatMap(t=>t.map(r=>r[0])));
  console.log(v.kind,Object.keys(v).filter(k=>names.has(k)).join(','));
}
