from pathlib import Path
p=Path('blind.mjs');s=p.read_text()
def r(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b)
r("import fs from 'node:fs';","import fs from 'node:fs';\nimport {integerOps,intPlan,abs} from './integer.mjs';")
r("bits=x=>x.toString(2).length","bits=x=>(typeof x==='bigint'&&x<0n?-x:x).toString(2).length")
r("const nat=(v,ref)=>({kind:'natural',v,ref});","const nat=(v,ref)=>({kind:v<0n?'negative':'natural',v,ref});")
r("const h=x=>x.kind==='natural'?bits(x.v):1","const h=x=>['natural','negative'].includes(x.kind)?bits(x.v):1")
r("const expr={mul:","const expr={iadd:'bits(left+right)',isub:'bits(left-right)',imul:'bits(left*right)',idivmod:'3+bits(quotient)+bits(remainder)',mul:")
r("profile='a4-pair',initial","profile=doc.context.descriptors.profile,initial")
r("else if(x[0]==='tuple')v=tuple","else if(x[0]==='negative'){let z=x.length===2?x[1]:BigInt('0b'+[...x[2]].reverse().join(''));v=nat(-z,label)}else if(x[0]==='tuple')v=tuple")
r("||cas('option',2n,0n,empty,BN);","||cas('option',2n,0n,empty,BN);\n const undef=[...used].find(v=>v.kind==='case'&&v.choice==='undefined'&&v.alt===0n&&v.slots[0].kind==='tuple'&&!v.slots[0].slots.length)||cas('undefined',1n,0n,empty,['builtin','undefined']);")
r("choices:{option:2,order:3,truth:2,...","choices:{option:2,order:3,truth:2,...(profile==='trial-integers'?{undefined:1}:{}),...")
r("!(op==='compare'&&!wrong)","!(['compare','icompare'].includes(op)&&!wrong)")
r("divmod:'formed-tuple',shl:","divmod:'formed-tuple',iadd:'constructed-sum',isub:'constructed-difference',imul:'constructed-product',idivmod:P.row.endsWith('undefined')?'admitted-undefined':'formed-tuple',icompare:'order-case',ineg:'constructed-negation',iabs:'constructed-absolute-value',shl:")
r("const header=v=>v.kind==='natural'?{kind:'natural'}","const header=v=>['natural','negative'].includes(v.kind)?{kind:v.kind}")
# both old and new quote branches recognize negative operand width
assert s.count("v.kind==='natural'?{width:h(v)}:{}")==2
s=s.replace("v.kind==='natural'?{width:h(v)}:{}","['natural','negative'].includes(v.kind)?{width:h(v)}:{}")
r("return event(d,o,act,op,{operands:ops},pending,before=>{if","return event(d,o,act,op,{operands:ops},pending,before=>{if(integerOps.includes(op))return intPlan(op,values,operandHeaders,{fresh,nat,tuple,cas,empty,none,undef,Z});if")
r("if(v.kind==='natural'){access.push({...tag,access:'natural-payload'","if(['natural','negative'].includes(v.kind)){access.push({...tag,access:v.kind==='negative'?'negative-payload':'natural-payload'")
r("return v.kind==='natural'?v.v:t","return ['natural','negative'].includes(v.kind)?v.v:t")
r("projection.result=res.v.kind==='natural'?res.v.v:t","projection.result=['natural','negative'].includes(res.v.kind)?res.v.v:t")
p.write_text(s)
p=Path('admission.mjs');s=p.read_text()
r0=lambda a,b:None
assert s.count("c.descriptors.profile==='a4-pair'")==1
s=s.replace("c.descriptors.profile==='a4-pair'","['a4-pair','trial-integers'].includes(c.descriptors.profile)")
s=s.replace("let choices=new Map([['option',2n],['order',3n],['truth',2n]])","let choices=new Map([['option',2n],['order',3n],['truth',2n],...(c.descriptors.profile==='trial-integers'?[['undefined',1n]]:[])])")
s=s.replace("}else if(x[0]==='tuple'){need(ar(x,2)","}else if(x[0]==='negative'){need(c.descriptors.profile==='trial-integers','negative profile');let z;if(ar(x,2)&&num(x[1]))z=x[1];else{need(ar(x,3)&&num(x[1])&&txt(x[2])&&x[1]===BigInt(x[2].length)&&/^[01]+$/.test(x[2])&&x[2].endsWith('1'),'binary negative');z=BigInt('0b'+[...x[2]].reverse().join(''))}need(z>0n,'negative zero');key='n:'+(-z)}else if(x[0]==='tuple'){need(ar(x,2)")
s=s.replace("baseOps.includes(s[1])&&ar(s[2],2)","(baseOps.includes(s[1])||(c.descriptors.profile==='trial-integers'&&['iadd','isub','imul','idivmod','icompare','ineg','iabs'].includes(s[1])))&&ar(s[2],['ineg','iabs'].includes(s[1])?1:2)")
p.write_text(s)
