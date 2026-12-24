/* E4-a byte reader and INPUT location contract, not an OCaml parser port. */
import {DocumentError} from './admission.mjs';
export class ReaderError extends DocumentError {}
const utf8=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
const pointer=p=>p.map(k=>'/'+String(k).replaceAll('~','~0').replaceAll('/','~1')).join('');
export function parseBytes(raw){
 const b=Buffer.from(raw);let i=0;
 const fail=(m,p=[],at=i)=>{throw new ReaderError(m+' at byte '+at+' pointer '+JSON.stringify(pointer(p)))};
 if(b.length>8000000)fail('document byte limit',[],8000000);
 const peek=()=>b[i],ws=()=>{while([32,9,10,13].includes(peek()))i++};
 const digit=x=>x>=48&&x<=57;
 function str(p){
  if(peek()!==34)fail('expected string',p);i++;let begin=i;
  while(i<b.length){
   let c=b[i];
   if(c===34){let s=utf8.decode(b.subarray(begin,i));i++;return s}
   if(c<32||c===92)fail('forbidden string byte',p);
   if(c<128){i++;continue}
   let n,lo=128,hi=191;
   if(c>=194&&c<=223)n=1;
   else if(c>=224&&c<=239){n=2;if(c===224)lo=160;if(c===237)hi=159}
   else if(c>=240&&c<=244){n=3;if(c===240)lo=144;if(c===244)hi=143}
   else fail('UTF-8 lead byte',p);
   i++;
   for(let j=0;j<n;j++){if(i===b.length)fail('truncated UTF-8',p);let d=peek();if(d<(j===0?lo:128)||d>(j===0?hi:191))fail('UTF-8 continuation',p);i++}
  }
  fail('unterminated string',p)
 }
 function value(p,depth){
  ws();let c=peek();
  if(c===34)return str(p);
  if(c===123||c===91){
   if(depth===64)fail('container depth',p);let isObj=c===123,end=isObj?125:93; i++;ws();let out=isObj?Object.create(null):[],order=[];
   if(peek()===end){i++;return isObj?new Proxy(out,{ownKeys:()=>order}):out}
   while(true){
    ws();let child;
    if(isObj){let k=str(p);child=[...p,k];if(Object.hasOwn(out,k))fail('duplicate key',child,i-1);order.push(k);ws();if(peek()!==58)fail('expected colon',child);i++;out[k]=value(child,depth+1)}
    else{child=[...p,out.length];out.push(value(child,depth+1))}
    ws();if(peek()===end){i++;break}
    if(peek()!==44)fail('expected delimiter',child);i++;
   }
   return isObj?new Proxy(out,{ownKeys:()=>order}):out;
  }
  if(digit(c)){
   let start=i++;if(c===48&&digit(peek()))fail('leading zero',p);
   while(digit(peek()))i++;
   return BigInt(b.toString('ascii',start,i))
  }
  if(c===110){for(const x of [110,117,108,108]){if(peek()!==x)fail('expected null',p);i++}return null}
  fail('invalid token',p)
 }
 let r=value([],0);ws();if(i!==b.length)fail('trailing bytes',[]);return r
}
