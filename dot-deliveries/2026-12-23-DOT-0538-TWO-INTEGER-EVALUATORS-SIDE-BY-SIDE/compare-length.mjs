import {run,parse,canonical} from './model/blind.mjs';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import readline from 'node:readline';
const file=process.argv[2], counts={}, kinds={}, first={}, dig={author:createHash('sha256'),candidate:createHash('sha256')}; let n=0;
function read(s){return JSON.parse(s,(k,v,c)=>typeof v==='number'&& /^-?\d+$/.test(c.source)?BigInt(c.source):v)}
function dif(a,b,p){if(canonical(a)===canonical(b))return[];if(a===undefined||b===undefined||a===null||b===null||typeof a!=='object'||typeof b!=='object')return[p];let all=new Set([...Object.keys(a),...Object.keys(b)]);return [...all].flatMap(k=>dif(a[k],b[k],p+'/'+(/^\d+$/.test(k)?'#':k)))}
for await(const l of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 let r=JSON.parse(l);if(!r.doc)continue;let doc=read(r.doc);let key=doc.batch+'/'+doc.start;let z=counts[r.suite]??={total:0,exact:0,different:0,incomplete:0,projectionExact:0,authorCanonicalBytes:0,candidateCanonicalBytes:0,authorRows:0,candidateRows:0};z.total++;n++;
 let a,b;try{const c=spawnSync(file,[key,r.observer,'program-stdin',String(Buffer.byteLength(r.doc))],{input:r.doc,encoding:'utf8',timeout:10000,maxBuffer:32*1024*1024}); if(c.status!==0)throw Error('native '+c.status+' '+String(c.stderr).slice(0,120));a=c.stdout.trimEnd().split('\n').map(read);b=run(parse(r.doc),r.observer);if(a.at(-1)?.kind!=='public-projection'||b.at(-1)?.kind!=='public-projection')throw Error('nonterminal');let x=canonical(a),y=canonical(b);z.authorCanonicalBytes+=Buffer.byteLength(x+'\n');z.candidateCanonicalBytes+=Buffer.byteLength(y+'\n');z.authorRows+=a.length;z.candidateRows+=b.length;dig.author.update(x+'\n');dig.candidate.update(y+'\n'); if(x===y)z.exact++;else{z.different++;let paths=new Set(dif(a,b,''));for(let p of paths){kinds[p]=(kinds[p]||0)+1;let size=Buffer.byteLength(r.doc);if(!first[p]||first[p].size>size)first[p]={size,name:r.name,scenario:r.scenario,op:r.op,observer:r.observer,doc_sha256:createHash('sha256').update(r.doc).digest('hex')};}}if(canonical(a.at(-1).projection)===canonical(b.at(-1).projection))z.projectionExact++;
 }catch(e){z.incomplete++;let p='incomplete '+String(e).split('\n')[0]; kinds[p]=(kinds[p]||0)+1;}
 if(n%1000===0)console.error(JSON.stringify({n,counts}));
}
console.log(JSON.stringify({n,counts,kinds,first,digests:Object.fromEntries(Object.entries(dig).map(([k,v])=>[k,v.digest('hex')]))},null,2));
