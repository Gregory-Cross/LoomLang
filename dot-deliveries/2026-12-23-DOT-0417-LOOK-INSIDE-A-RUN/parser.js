"use strict";
// Lossless JSON values: numeric lexemes are never coerced to Number.
class Num { constructor(s){this.s=s} }
function parseLine(s){
 let i=0;
 const ws=()=>{while(i<s.length&&" \t\r\n".includes(s[i]))i++};
 function str(){let a=i++;while(i<s.length){let c=s[i++];if(c==='"'){let x=JSON.parse(s.slice(a,i));for(let j=0;j<x.length;j++){let u=x.charCodeAt(j);if(u>=0xd800&&u<=0xdbff){let v=x.charCodeAt(++j);if(!(v>=0xdc00&&v<=0xdfff))throw Error("unpaired surrogate")}else if(u>=0xdc00&&u<=0xdfff)throw Error("unpaired surrogate")}return x}if(c==="\\")i++}throw Error("unfinished string")}
 function val(d){if(d>256)throw Error("JSON nesting beyond 256");ws();let c=s[i];if(c==='"')return str();
 if(c==='{'||c==='['){i++;let o=c==='{'?Object.create(null):[],end=c==='{'?'}':']';ws();if(s[i]===end){i++;return o}while(true){ws();if(c==='{'){if(s[i]!=='"')throw Error("expected member");let k=str();if(Object.hasOwn(o,k))throw Error("duplicate member "+k.slice(0,80));ws();if(s[i++]!==':')throw Error("expected colon");o[k]=val(d+1)}else o.push(val(d+1));ws();let sep=s[i++];if(sep===end)return o;if(sep!==',')throw Error("expected comma or close")}}
 for(let [word,v] of [["true",true],["false",false],["null",null]])if(s.startsWith(word,i)){i+=word.length;return v}
 let m=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;m.lastIndex=i;let a=m.exec(s);if(!a)throw Error("invalid value");i=m.lastIndex;return new Num(a[0])}
 let o=val(0);ws();if(i!==s.length)throw Error("extra text");return o
}
// Deterministic typed representation for model comparisons, not a Loom wire codec.
function typed(v){if(v instanceof Num)return ["n",v.s];if(v===null)return ["null"];if(Array.isArray(v))return ["a",v.map(typed)];if(typeof v==="object")return ["o",Object.keys(v).sort().map(k=>[k,typed(v[k])])];return [typeof v,v]}
function show(v){if(v===undefined)return "not recorded";if(v instanceof Num)return v.s;if(v===null)return "null";if(Array.isArray(v))return "["+v.map(show).join(", ")+"]";if(typeof v==="object")return "{"+Object.keys(v).map(k=>JSON.stringify(k)+": "+show(v[k])).join(", ")+"}";return typeof v==="string"?JSON.stringify(v):String(v)}
function scan(text){
 let offsets=[],warnings=[],projection=-1,last=-1,previous=null,first=null,line=0,start=0;
 if(text.length>64*1024*1024)return {offsets,warnings:["Text exceeds 64 MiB character cap"],projection,last};
 while(start<text.length){if(offsets.length>=100000){warnings.push("Line count cap reached");break}let end=text.indexOf("\n",start);if(end<0)end=text.length;line++;
 try{let r=parseLine(text.slice(start,end));if(!r||Array.isArray(r)||r instanceof Num||typeof r!=="object")throw Error("record must be object");
 if(first===null)first=show(r.start);else if(show(r.start)!==first&&warnings.length<20)warnings.push("Line "+line+": different start name (possibly more than one run)");
 if(projection!==-1&&warnings.length<20)warnings.push("Line "+line+": record follows public projection");
 if(r.kind==="public-projection"){projection=offsets.length;if(!r.projection&&warnings.length<20)warnings.push("Missing projection object")}
 else if(r.kind==="private-event"){last=offsets.length;if(previous&&r.balances_before&&show(previous)!==show(r.balances_before)&&warnings.length<20)warnings.push("Line "+line+": balances_before differs from preceding settled");previous=r.settled||null}
 else if(r.kind==="private-structure"){if(typeof r.transition!=="string"&&warnings.length<20)warnings.push("Line "+line+": missing structure transition")}
 else if(warnings.length<20)warnings.push("Line "+line+": unrecognised kind");
 offsets.push([start,end]);
 }catch(e){warnings.push("Line "+line+": "+e.message+"; stopped reading here");break}
 start=end+1;
 }
 if(text.length&&!text.endsWith("\n"))warnings.push("Final LF absent; record framing may be incomplete.");
 if(projection<0)warnings.push("No public projection in readable prefix. Outcome unavailable.");
 return {offsets,warnings,projection,last}
}
if(typeof module!=="undefined")module.exports={parseLine,typed,show,scan};
