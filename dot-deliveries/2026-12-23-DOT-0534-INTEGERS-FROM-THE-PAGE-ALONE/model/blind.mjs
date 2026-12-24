import {admission,DocumentError} from './admission.mjs';
import fs from 'node:fs';
import {integerOps,intPlan,abs} from './integer.mjs';
const Z=['canonical','natural-zero'], BT=['builtin','empty-tuple'], BN=['builtin','none'];
const bi=x=>BigInt(x), mx=(a,b)=>a>b?a:b, mn=(a,b)=>a<b?a:b, bits=x=>(typeof x==='bigint'&&x<0n?-x:x).toString(2).length;
const canonical=x=> typeof x==='bigint'?x.toString(): Array.isArray(x)?'['+x.map(canonical).join(',')+']':x!==null&&typeof x==='object'?'{'+Object.keys(x).sort((a,b)=>Buffer.compare(Buffer.from(a),Buffer.from(b))).map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
function parse(s){let i=0;const fail=m=>{throw new DocumentError(m+' at text position '+i)},ws=()=>{while(/[ \t\n\r]/.test(s[i]||''))i++};function str(){if(s[i++]!=='"')fail('string');let p=i;while(i<s.length&&s[i]!=='"'){if(s[i]==='\\'||s.charCodeAt(i)<32)fail('string byte');i++}if(i===s.length)fail('unterminated text');return s.slice(p,i++)}function value(depth){ws();let ch=s[i];if(ch==='"')return str();if(ch==='{'||ch==='['){if(depth>=64)fail('depth');i++;ws();let isObj=ch==='{',end=isObj?'}':']',out=isObj?Object.create(null):[],ordered=[];if(s[i]!==end)while(true){ws();if(isObj){let k=str();if(Object.hasOwn(out,k))fail('duplicate key');ordered.push(k);ws();if(s[i++]!==':')fail('colon');out[k]=value(depth+1)}else out.push(value(depth+1));ws();if(s[i]===end)break;if(s[i++]!==',')fail('comma');}i++;return isObj?new Proxy(out,{ownKeys:()=>ordered}):out}if(ch>='0'&&ch<='9'){let p=i++;while(s[i]>='0'&&s[i]<='9')i++;if(i-p>1&&s[p]==='0')fail('leading zero');return BigInt(s.slice(p,i))}if(s.slice(i,i+4)==='null'){i+=4;return null}fail('token')}if(Buffer.byteLength(s)>8000000)fail('document limit');let v=value(0);ws();if(i!==s.length)fail('trailing bytes');return v}

const same=(a,b)=>canonical(a)===canonical(b);
const nat=(v,ref)=>({kind:v<0n?'negative':'natural',v,ref});
const tuple=(slots,ref)=>({kind:'tuple',slots,ref});
const cas=(choice,count,alt,payload,ref)=>({kind:'case',choice,count,alt,slots:[payload],ref});
const h=x=>['natural','negative'].includes(x.kind)?bits(x.v):1;
const phase=(phase,o={})=>({phase,...o});
const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const set=(...members)=>({kind:'set',members:[...new Set(members)].sort((x,y)=>x<y?-1:x>y?1:0)});
const interval=(lower,upper)=>({kind:'interval',lower,upper});
const point=(point,lower,upper)=>({kind:'point-interval',point,lower,upper});
const power=(power,plus,minus)=>({power,plus,minus});
const ispow=x=>typeof x==='object';
function imageEnd(x,C){if(!ispow(x))return mx(0n,x-C);let n=x.minus+C-x.plus;if(n>=0n&&bits(n)>x.power)return 0n;return {...x,minus:x.minus+C}}
function image(S,C){let f=x=>imageEnd(x,C);if(S.kind==='set')return set(...S.members.map(f));let l=f(S.lower),u=f(S.upper);if(S.kind==='interval')return interval(l,u);let p=f(S.point);return p===0n&&l===0n?interval(l,u):point(p,l,u)}
function ends(S){return S.kind==='set'?[S.members[0],S.members.at(-1)]:[S.kind==='point-interval'?S.point:S.lower,S.upper]}
function single(S){let [l,u]=ends(S);return same(l,u)?l:null}
const expr={iadd:'bits(left+right)',isub:'bits(left-right)',imul:'bits(left*right)',idivmod:'3+bits(quotient)+bits(remainder)',mul:'bits(left*right)',divmod:'3+bits(quotient)+bits(remainder)',shl:'bits(left<<right)',shr:'bits(left>>right)',and:'bits(left&right)',or:'bits(left|right)',xor:'bits(left^right)'};
function price(op,x,y,W){let a=h(x),b=h(y),A=bi(a),B=bi(b),m=mx(a,b),r=op+'.natural';
 if(x.kind!=='natural'||y.kind!=='natural'){r=op+'.wrong-kind';return{row:r,mode:'work',w:A+B+1n,c:0n,p:{R:0,T:0,alpha:a+b,contributions:[a,b],gamma:1,route:r}}}
 let p=bits(2n*(A+B+2n)),R,T,g,S,c=null,mode='sized',far=false,cert=false,l,u;
 if(op==='divmod'){r='divmod.'+(y.v===0n?'zero':a<b?'short':'funded')}
 if(op==='shl'&&b>=bits(W)+2){cert=true;S=a>=2?interval(power(b-1,A,0n),power(b,A,1n)):point(1n,power(b-1,1n,0n),power(b,1n,1n));return {mode,row:r,cert,S,w:null,c:null,p:{a,b,alpha:a+b,route:r}}}
 if(op==='shl'||op==='shr'){if(op==='shl'||b<=bits(A)){u=(1n<<B)-1n;l=b===1?0n:1n<<(B-1n)}}
 switch(r){
 case 'mul.natural':R=A+B;T=8n*bi(p);g=2n*(A*B+R);S=mn(a,b)===1?set(1n,bi(m)):set(R-1n,R);break;
 case 'divmod.zero':R=3n;T=0n;g=1n;c=3n;mode='pair';break;
 case 'divmod.short':R=A+4n;T=8n*bi(p);g=R;c=R;mode='pair';break;
 case 'divmod.funded':{let K=A-B+1n,F=B+1n;R=A+4n;T=F+8n*bi(p);g=2n*F+2n*K*(3n*F+1n)+2n*B+3n;S=b===1?interval(R,R):interval(mx(5n,A-B+4n),R);break}
 case 'shl.natural':R=A+u;p=bits(2n*(R+2n));T=4n*bi(p);g=B+1n+R;S=a>=2?interval(A+l,A+u):b===1?interval(1n,2n):point(1n,1n+l,1n+u);break;
 case 'shr.natural':far=b>bits(A);R=far?1n:mx(1n,A-l);p=bits(2n*(A+2n));T=4n*bi(p);g=far?1n:B+R;S=far?interval(1n,1n):interval(mx(1n,A-u),mx(1n,A-l));break;
 case 'and.natural':R=bi(mn(a,b));T=4n*bi(p);g=R+1n;S=a===b?set(A):interval(1n,R);break;
 case 'or.natural':R=bi(m);T=4n*bi(p);g=R+1n;S=set(R);break;
 case 'xor.natural':R=bi(m);T=4n*bi(p);g=R+1n;S=a!==b?set(R):interval(1n,mx(1n,A-1n));break;
 default:throw Error('unsupported op '+op)}
 let fields={a,b,alpha:a+b,R,T,gamma:g,p,route:r};
 if(op==='divmod'){fields.divisor_classification={classification:y.v===0n?'zero':'positive',method:b>=2?'validated-width':'zero-mark',reference:y.ref};if(y.v>0n){fields.K=mx(1,a-b+1);fields.L=mn(a,b)}}
 return {row:r,mode,w:A+B+R+T+g,c,S,p:fields,far,cert}
}
function ranges(op,x,y,c,row,pass,q){let a=h(x),b=h(y),s=[];let put=(position,first,last,sweep)=>s.push({position,first,last,sweep,reference:[x,y][position-1].ref});
 if(row.endsWith('wrong-kind')||row==='divmod.zero')return s;
 if(op==='divmod'){if(row==='divmod.short'){if(pass==='stage')put(1,a-1,0,'remainder-emission')}else{put(1,a-1,0,'dividend');put(2,b-1,0,'compare');if(q>0n)put(2,0,b-1,'subtract')}return s}
 if(op==='mul'){put(1,0,pass==='size'?a-1:mn(a,c)-1,'column');put(2,0,pass==='size'?b-1:mn(b,c)-1,'column')}
 if(op==='shl'){if(pass==='size'){put(2,b-1,0,'amount');if(a===1)put(1,0,0,'zero-test')}else if(x.v>0n)put(1,0,a-1,'copy')}
 if(op==='shr'){if(pass==='size'){if(b<=bits(bi(a)))put(2,b-1,0,'amount')}else if(y.v<bi(a))put(1,Number(y.v),a-1,'copy')}
 if(['and','or','xor'].includes(op)){let t=op==='and'?mn(a,b):mx(a,b);for(let j=1;j<=2;j++){let v=[a,b][j-1];if(pass==='size'){if(mn(t,v)>=c)put(j,mn(t,v)-1,c-1,'column')}else put(j,0,mn(c,v)-1,'column')}}
 return s
}
function run(doc,observer,emit=null){
 const report=admission(doc,observer,canonical);if(report){const l={batch:doc.batch,start:doc.start,observer,kind:'pre-entry',report};if(emit)emit(l);return emit?[]:[l]}
 const D=doc.program.entry,def=doc.program.definitions[D],profile=doc.context.descriptors.profile,initial=[doc.grant.W,doc.grant.C];let bal=initial.slice(),prefix=0,last=[0n,0n],counter=0,lines=[],vis={},selected=null,stop=null,stopRecord=null,activationCounter=1,failure=null;
 if(emit)lines={push:emit};
 const pool=Object.create(null),used=new Set(),build=(label)=>{if(pool[label])return pool[label];let x=doc.pool[label],v;if(typeof x==='bigint')v=nat(x,x===0n?Z:label);else if(x[0]==='natural'){let z=BigInt('0b'+[...x[2]].reverse().join(''));v=nat(z,z===0n?Z:label)}else if(x[0]==='negative'){let z=x.length===2?x[1]:BigInt('0b'+[...x[2]].reverse().join(''));v=nat(-z,label)}else if(x[0]==='tuple')v=tuple(x[1].map(build),label);else if(x[0]==='case')v=cas(x[1],x[2],x[3],build(x[4]),label);else throw Error('unsupported pool');return pool[label]=v};
 const label=doc.admissions[doc.offered[0]],input=build(label);
 function use(v){used.add(v);if(v.slots)v.slots.forEach(use)} use(input);doc.builtin_pool.forEach(l=>use(build(l)));for(let de of Object.values(doc.program.definitions))for(let st of Object.values(de.sites))if(st[0]==='literal')use(build(st[1]));
 const empty=[...used].find(v=>v.kind==='tuple'&&!v.slots.length)||tuple([],BT),none=[...used].find(v=>v.kind==='case'&&v.choice==='option'&&v.alt===0n&&v.slots[0].kind==='tuple'&&!v.slots[0].slots.length)||cas('option',2n,0n,empty,BN);
 const undef=[...used].find(v=>v.kind==='case'&&v.choice==='undefined'&&v.alt===0n&&v.slots[0].kind==='tuple'&&!v.slots[0].slots.length)||cas('undefined',1n,0n,empty,['builtin','undefined']);
 let coverage=Object.fromEntries(Object.entries(doc.program.definitions).filter(([d,v])=>v.rules).map(([d,v])=>[d,v.rules.some(r=>r.patterns.every(p=>p[0]==='var'))?'all-variable-head':'coverage-unestablished']));
 let ctx={...doc.context,admitted_input:input.ref,choices:{option:2,order:3,truth:2,...(profile==='trial-integers'?{undefined:1}:{}),...(Array.isArray(doc.declarations)?Object.fromEntries(doc.declarations):doc.declarations)},entry:D,grant:doc.grant,meaning_manifest:{head_coverage:coverage,possible_effects:Object.values(coverage).includes('coverage-unestablished')?['unmatched-call']:[]},offered:doc.offered,selection:doc.selection};
 if(Object.keys(doc.pool).some(l=>{let v=build(l);return v.kind==='natural'&&v.v===0n}))ctx.canonical_zero=Z;
 const place=(d,o)=>({definition:d,occurrence:o,site:d+'.'+o}), paid=(d,o,act,visit,ordinal)=>({...place(d,o),activation:act||1,visit,commit_ordinal:ordinal});
 const env={batch:doc.batch,start:doc.start,observer};
 const fresh=()=>['formed',++counter];
 function event(d,o,act,op,source,pending,plan){
 let key=JSON.stringify([d,o]),visit=(vis[key]||0)+1;vis[key]=visit;let base={...place(d,o),visit},before=bal.slice(),pb=prefix;
 let f=[],holds=[],rel=[],cons=[],request=null,deficits=null,terminal={},primitive=null,phaseName='HostStop',result,committed=false;
 let sched=doc.context.schedule,cut=typeof sched==='object'&&same(sched.selection,[d,o,bi(visit)])?sched.after:null;
 function interrupt(after,outstanding){terminal.stop={...base,after,cause:sched.cause,committed_pair:sub(initial,bal),committed_prefix:prefix,outstanding_at_stop:outstanding,phase:'HostStop',...(after==='before-quote'?{}:{scheduled_stage:after==='hold'?'after_full_hold':'after_commit'})};stop={cause:sched.cause}}
 function refuse(axis,p){phaseName=p;terminal.stop={...base,axis,limiting_scope:'serial-root',phase:p};stop={axis}}
 if(cut==='before-quote')interrupt(cut,[0n,0n]);else{
 const P=plan(before),{w,mode}=P;let c=P.c, sized=mode==='sized';
 const isprim=!!P.row;if(isprim)primitive={position_check:'unreached',result_source:'unreached',route:'unreached'};
 const knownReq=[w,sized?null:c];f.push(phase('Quote',{...P.quote,requested:knownReq}));
 if(mode==='pair'){f.push(phase('PairCheck',{construction_affordable:c<=before[1],work_affordable:w<=before[0]}));if(w>before[0]||c>before[1]){request=[w,c];deficits=[mx(0n,w-before[0]),mx(0n,c-before[1])];refuse(w>before[0]?'work':'construction','PairCheck')}}
 else if(P.cert||w>before[0]){
 let q={affordable:false};if(sized){let S=P.S,Dd=image(S,before[1]),[low,high]=ends(Dd),exact_deficit=single(Dd),exact_width=single(S),symbolic={...base,C:before[1],expression:'max(0,'+({add:'bits(left+right)',sub:'bits(max(left-right,0))',...expr})[op]+'-C)',operands:source.operands.map(x=>x.reference),price_row:P.symbolRow||P.row,profile};
 q.size_pass='unreached';q.width_evidence={classification:high===0n?'sufficient':low===0n?'undetermined':'short',deficit_image:Dd,exact_deficit,exact_width,minimum:low,possible_widths:S,symbolic_deficit:symbolic};request=P.cert?[null,null]:[w,exact_width];deficits=[P.cert?null:w-before[0],exact_deficit];if(P.cert)q.work_certificate={available:before[0],power:P.p.b-1,row:P.row,width:P.p.b,symbolic_deficit:{...base,W:before[0],expression:'a+b+R+T+gamma-W',operands:source.operands.map(x=>x.reference),price_row:P.symbolRow||P.row,profile}};
 }else{request=[w,c];deficits=[w-before[0],0n]}
 f.push(phase('WorkCheck',q));refuse('work','WorkCheck')
 }else f.push(phase('WorkCheck',{affordable:true}));
 if(!stop&&sized){holds.push([w,0n]);f.push(phase('WorkHold',{pair:[w,0n],unreserved:[before[0]-w,before[1]]}));let size=P.measure();c=size.construction;if(!P.far)f.push(phase('SizePass',size));if(c>before[1]){request=[w,c];deficits=[0n,c-before[1]];f.push(phase('ConstructionCheck',{affordable:false,deficit:c-before[1]}));rel.push([w,0n]);f.push(phase('Release',{pair:[w,0n]}));refuse('construction','ConstructionCheck')}}
 if(!stop){request=[w,c];deficits=[0n,0n];holds.push(request);f.push(phase('FullHold',{pair:request,unreserved:sub(before,request),...(sized?{replaces:[w,0n]}:{})}));
 if(cut==='hold'){if(primitive&&['add.natural','sub.natural'].includes(P.row))primitive.route='natural-'+op;f.push(phase('HostStop',{after:'hold',cause:sched.cause,outstanding:request}));rel.push(request);f.push(phase('Release',{pair:request}));interrupt(cut,request)}
 else{if(P.position)f.push(phase('PositionCheck',P.position));let [pub,v]=P.stage();result=v;f.push(phase('Stage',pub));prefix++;bal=sub(bal,request);last=request;committed=true;cons.push(request);let pay=paid(d,o,act,visit,prefix);terminal.commit=pay;f.push(phase('Commit',{debit:request,paid_event:pay,publication:pub}));phaseName='Commit';
 if(isprim){let old=['add','sub','compare'].includes(op),wrong=P.row.endsWith('wrong-kind');primitive={...(!(['compare','icompare'].includes(op)&&!wrong)?{position_check:'unreached'}:{}),route:old?(wrong?'wrong-kind':'natural-'+op):P.row,result_source:{kind:wrong?'admitted-none':({add:'constructed-sum',sub:'constructed-difference',compare:'order-case',mul:'constructed-product',divmod:'formed-tuple',iadd:'constructed-sum',isub:'constructed-difference',imul:'constructed-product',idivmod:P.row.endsWith('undefined')?'admitted-undefined':'formed-tuple',icompare:'order-case',ineg:'constructed-negation',iabs:'constructed-absolute-value',shl:'constructed-shift',shr:'constructed-shift'})[op]||'constructed-bits',reference:v.ref}};}
 if(same(doc.selection,[d,o,bi(visit)]))selected={available:bal.slice(),selected_debit:last};if(cut==='commit')interrupt(cut,[0n,0n]);
 }}
 }
 let line={...env,...base,activation:act,attempted_debit:committed?request:null,balances_before:before,committed_pair:sub(initial,bal),committed_prefix_after:prefix,committed_prefix_before:pb,debit_attempted:committed,deficits,event:op,event_debit:committed?request:[0n,0n],fragments:f,held_account:[],holds_consumed:cons,holds_reached:holds,holds_released:rel,initial,kind:'private-event',latest_debit:last,outstanding:[0n,0n],pending_arguments:pending.filter(x=>x.type==='arg').map(({type,...r})=>r),phase:phaseName,request_prefix:[],requested:request,settled:bal.slice(),source,start_context:ctx,terminal,trail_prefix:[]};
 if(primitive)line.primitive=primitive;let pr=pending.filter(x=>x.type==='prim').map(({type,...r})=>r),co=pending.filter(x=>x.type==='con').map(({type,...r})=>r);if(pr.length||cut==='before-quote')line.pending_primitives=pr;if(co.length)line.pending_construction=co;if(cut==='before-quote')line.pending_loops=[];
 lines.push(line);if(stop){stopRecord=terminal.stop;return null;}return {v:result,pay:terminal.commit}
 }
 const simple=(stage)=>()=>({mode:'work',w:1n,c:0n,quote:{},stage});
 const header=v=>['natural','negative'].includes(v.kind)?{kind:v.kind}:v.kind==='tuple'?{kind:'tuple',arity:v.slots.length}:{kind:'case',choice:v.choice,count:v.count,alternative:v.alt};
 const supplier=r=>r.origin||r.pay;
 const operand=(d,child,r,j,site=true,ready=false)=>({position:j+1,reference:r.v.ref,...(site?{site:place(d,child)}:{}),...(r.origin?{origin:r.origin,...(ready?{paid_event:r.pay}:{})}:{paid_event:r.pay})});
 const struct=(d,o,act,transition,extra)=>lines.push({...env,...place(d,o),activation:act,available:bal.slice(),committed_prefix:prefix,kind:'private-structure',start_context:ctx,transition,...extra});
 const entryBinder=D+'.'+def.parameters[0], entryBinding={binder:entryBinder,bound_by_commit:1,reference:input.ref};
 const ent=event(D,'entry',null,'entry',{binder:entryBinder,handle:doc.offered[0],reference:input.ref},[],simple(()=>[{activation:1,bindings:[entryBinding],definition:D},input]));
 function evaluate(d,o,act,bindings,pending){let r,creator=null;while(true){r=evalSite(d,o,act,bindings,pending,true);if(!r||!r.jump)return r&&creator?{v:r.v,pay:creator}:r;creator ||=r.creator;({d,o,act,bindings}=r.jump)}}
 function evalSite(d,o,act,bindings,pending,tail=false){
 let def=doc.program.definitions[d],st=def.sites[o],kind=st[0], at=place(d,o);
 if(kind==='local'||kind==='literal'){let b=bindings.get(st[1]),v=kind==='local'?b?.v:build(st[1]);if(!v)throw Error('unresolved binding '+st[1]);return event(d,o,act,kind,kind==='local'?b.source:{literal:st[1],reference:v.ref},pending,simple(()=>[{reference:v.ref},v]))}
 if(kind==='let'){let r=evalSite(d,st[1],act,bindings,pending);if(!r)return null;let source={binder:at.site,let_site:at,bound_at_prefix:prefix,reference:r.v.ref,...(r.origin?{initializer_origin:r.origin}:{initializer_paid_event:r.pay})};struct(d,o,act,'let-extension',source);let next=new Map(bindings);next.set(at.site,{v:r.v,source:{...source,activation:act}});return evalSite(d,st[2],act,next,pending,tail)}
 if(kind==='case_of'){let key=JSON.stringify([d,o]),visit=(vis[key]||0)+1;vis[key]=visit;let choice=[st[2],ctx.choices[st[2]]],common={visit,choice,subject_site:place(d,st[1]),subject_prefix_before:prefix};struct(d,o,act,'analysis-enter',common);let r=evalSite(d,st[1],act,bindings,pending);if(!r){if(stopRecord)struct(d,o,act,'analysis-subject-cut',{...common,stop:stopRecord});return null}let v=r.v,accesses=[{access:'subject-header',phase:'AnalysisSelection',reference:v.ref}],selection,next=new Map(bindings),body;
 if(v.kind!=='case'||v.choice!==st[2])selection={kind:'Q-CaseNone',reference:none.ref};else{let pos=st[3].findIndex(([j])=>same(j,v.alt));if(pos<0){body=st[4];selection={kind:'else',body:place(d,body)}}else{body=st[3][pos][1];let payload=v.slots[0],b={binder:at.site+'.b'+pos,reference:payload.ref,activation:act,analysis_site:at,analysis_visit:visit,branch_position:pos,bound_at_prefix:prefix,subject_reference:v.ref,subject_origin:supplier(r)};accesses.push({access:'payload-reference',phase:'AnalysisSelection',reference:v.ref,obtained_reference:payload.ref});selection={kind:'branch',position:pos,binding:b,body:place(d,body)};next.set(b.binder,{v:payload,source:b})}}
 struct(d,o,act,'analysis-select',{...common,accesses,selection,subject_header:header(v),subject_origin:supplier(r),subject_reference:v.ref});if(selection.kind==='Q-CaseNone')return {v:none,origin:{...at,activation:act,visit,origin:'Q-CaseNone'},pay:r.pay};return evalSite(d,body,act,next,pending,tail)}
 let op=kind==='prim'?st[1]:kind,children=kind==='prim'||kind==='call'?st[2]:kind==='tuple'?st[1]:kind==='case'?[st[3]]:kind==='length'?[st[1]]:kind==='get'?[st[1],st[2]]:null;
 if(!children)throw Error('unsupported site '+kind);
 let ops=[],values=[],results=[],contrib=[],type=kind==='call'?'arg':['tuple','case'].includes(kind)?'con':'prim';
 for(let j=0;j<children.length;j++){let child=children[j],frame={...at,activation:act,child,completed:ops.slice(),position:j+1,type,...(type==='arg'?{target:st[1]}:{event:op}),...(type==='con'?{contribution_reads:contrib.slice()}:{})};let r=evalSite(d,child,act,bindings,[...pending,frame]);if(!r)return null;results.push(r);values.push(r.v);ops.push(operand(d,child,r,j,type!=='arg'));if(type==='con')contrib.push({access:'argument-contribution',phase:'OperandObtained',position:j+1,reference:r.v.ref,contribution:h(r.v)})}
 if(kind==='call'){let target=st[1],callee=doc.program.definitions[target],formals=callee.parameters.map(p=>target+'.'+p),ready=results.map((r,j)=>operand(d,children[j],r,j,false,true)),newact=activationCounter+1,binds=formals.map((binder,j)=>({binder,bound_by_commit:prefix+1,reference:values[j].ref}));let r=event(d,o,act,'call',{target,child_sites:children,formals},pending,()=>({mode:'work',w:1n,c:0n,quote:{prepayment:ready},stage:()=>{activationCounter++;return [{activation:newact,definition:target,bindings:binds},values[0]]}}));let visit=vis[JSON.stringify([d,o])];if(!r){if(callee.rules&&stopRecord?.axis==='work')struct(d,o,act,'rule-selection',{visit,target,ready_arguments:ready,selection:'unreached',phase:'WorkCheck'});return null}let next=new Map(),body=callee.root;binds.forEach((b,j)=>next.set(b.binder,{source:b,v:values[j]}));
 if(callee.rules){let rejected=[],selected=null;next=new Map();for(let ix=0;ix<callee.rules.length;ix++){let rule=callee.rules[ix],accesses=[],substitution=[],temp=new Map(),bad=null;
 function match(p,v,j,depth){let ar=ready[j],base={phase:'RuleSelection',parameter_position:j+1,payload_depth:depth,reference:v.ref};if(p[0]==='var'){let b={binder:target+'.r'+ix+'.'+p[1],reference:v.ref,rule:ix,parameter_position:j+1,payload_depth:depth,activation:newact,bound_at_prefix:prefix,argument_reference:ar.reference,argument_paid_event:ar.paid_event,...(ar.origin?{argument_origin:ar.origin}:{})};substitution.push(b);temp.set(b.binder,{v,source:b});return null}accesses.push({...base,access:'pattern-header',header:header(v)});if(v.kind!=='case')return {payload_depth:depth,reason:'non-case'};let expected=[p[1],ctx.choices[p[1]],p[2]],observed=[v.choice,v.count,v.alt];if(!same(expected,observed))return {payload_depth:depth,reason:'different-tag',expected,observed};let child=v.slots[0];accesses.push({...base,access:'pattern-payload-reference',obtained_reference:child.ref});if(p[3].length)return match(p[3][0],child,j,depth+1);accesses.push({...base,reference:child.ref,payload_depth:depth+1,access:'empty-payload-header',header:header(child)});return child.kind==='tuple'&&!child.slots.length?null:{payload_depth:depth+1,reason:'non-empty-payload'}}
 for(let j=0;j<rule.patterns.length;j++){bad=match(rule.patterns[j],values[j],j,0);if(bad){rejected.push({rule:ix,failing_position:j+1,accesses,discarded_bindings:substitution,failure:bad});break}}if(!bad){body=rule.body;selected={rule:ix,body:place(target,body),accesses,substitution};next=temp;break}}
 let common={visit,target,phase:'RuleSelection',ready_arguments:ready,callee_activation:newact,call_commit_ordinal:prefix,rejected};if(!selected){struct(d,o,act,'rule-selection',{...common,selection:'unmatched',failure:{definition:target,argument_references:values.map(v=>v.ref),held:[]}});failure={definition:target,values};return null}struct(d,o,act,'rule-selection',{...common,selection:'matched',selected})}
 if(tail&&target===d)return {jump:{d:target,o:body,act:newact,bindings:next},creator:r.pay};let ans=evaluate(target,body,newact,next,pending);return ans?{v:ans.v,pay:r.pay}:null}
 if(type==='con'){let j=values.length,source={operands:ops,...(kind==='case'?{choice:st[1],count:ctx.choices[st[1]],alternative:st[2]}:{})};return event(d,o,act,op,source,pending,()=>({mode:'pair',w:bi(contrib.reduce((a,x)=>a+x.contribution,0)+j+1),c:bi(j+1),quote:{arity:j,contribution_reads:contrib},stage:()=>{let v=kind==='tuple'?tuple(values,fresh()):cas(st[1],ctx.choices[st[1]],st[2],values[0],fresh());return [{header:header(v),reference:v.ref,slots:values.map(x=>x.ref)},v]}}))}
 const operandHeaders=values.map((v,j)=>({access:'operand-header',contribution:h(v),kind:v.kind,phase:'Quote',position:j+1,reference:v.ref,...(['natural','negative'].includes(v.kind)?{width:h(v)}:{}),...(op==='length'&&v.kind==='tuple'?{arity:v.slots.length}:{})}));
 if(op==='length'||op==='get'){let [x,y]=values,valid=x.kind==='tuple'&&(op==='length'||y.kind==='natural'),j=valid?bi(x.slots.length):0n,inside=valid&&op==='get'&&y.v<j,route=valid?(op==='length'?'tuple':inside?'in-range':'out-of-range'):'wrong-kind',w=op==='length'?(valid?bi(1+bits(j)):bi(h(x)+1)):inside?bi(2+bits(y.v)):bi(h(x)+h(y)+1),c=op==='length'&&valid?bi(bits(j)):0n;
 return event(d,o,act,op,{operands:ops},pending,()=>({mode:c?'pair':'work',w,c,quote:{operand_headers:operandHeaders},...(op==='get'&&valid?{position:{arity:j,tuple:x.ref,index:y.ref,in_range:inside,accesses:j>0n&&bits(y.v)<=bits(j)?[{access:'index-value',phase:'PositionCheck',position:2,reference:y.ref,value:y.v}]:[]}}:{}),stage:()=>{let v=op==='length'&&valid?nat(j,fresh()):inside?x.slots[Number(y.v)]:none,rs={kind:op==='length'&&valid?'arity':inside?'field-slot':'admitted-none',reference:v.ref};return [{route,result_source:rs,reference:v.ref,accesses:inside?[{access:'field-slot',phase:'Stage',position:1,index:y.v,reference:x.ref,obtained_reference:v.ref}]:[],...(op==='length'&&valid?{arity:j,width:bits(j)}:{})},v]}}))}
 let [x,y]=values;
 return event(d,o,act,op,{operands:ops},pending,before=>{if(integerOps.includes(op))return intPlan(op,values,operandHeaders,{fresh,nat,tuple,cas,empty,none,undef,Z});if(['add','sub','compare'].includes(op)){let a=h(x),b=h(y),m=mx(a,b),p=bits(2n*bi(a+b+2)),wrong=x.kind!=='natural'||y.kind!=='natural',row=op+(wrong?'.wrong-kind':'.natural'),q={operand_headers:operandHeaders},R=op==='add'?m+1:op==='sub'?a:3,T=4*p,g=op==='compare'?(a===b?1+2*m:1):2*(m+1),w=bi(a+b+R+T+g);
 if(wrong){q[op==='compare'?'b8_price':'wrong_kind_'+op+'_price']={route:'wrong-kind',contributions:[a,b],alpha:a+b,R:0,T:0,gamma:1};return {row,mode:'work',w:bi(a+b+1),c:0n,quote:q,stage:()=>[{construction:0,reference:none.ref},none]}}
 if(op==='compare'){q.b8_price={route:'natural-compare',a,b,m,p,alpha:a+b,R,T,gamma:g};return{row,mode:'pair',w,c:2n,quote:q,stage:()=>{let v=cas('order',3,x.v<y.v?0:x.v===y.v?1:2,empty,fresh()),fd=x.v===y.v?null:bits(x.v^y.v)-1,digit_ranges=a!==b?[]:values.map((v,j)=>({position:j+1,first:a-1,last:fd??0,sweep:'compare',reference:v.ref}));return [{construction:2,header:header(v),reference:v.ref,slots:[empty.ref],payload_source:{kind:'admitted-empty-tuple',reference:empty.ref},order_witness:a===b?{method:'digits',first_difference:fd,digit_ranges}:{method:'width',widths:[a,b],digit_ranges}},v]}}}
 q['natural_'+op+'_price']={left_width:a,right_width:b,m,p,T,R,work:w};let S=op==='add'?a===b&&a>=2?set(bi(a+1)):set(bi(m),bi(m+1)):a<b?interval(1n,1n):a===b?interval(1n,bi(mx(1,a-1))):a===b+1?interval(1n,bi(a)):set(bi(a-1),bi(a));let val,c,ranges=values.map((v,j)=>({position:j+1,first:0,last:h(v)-1,sweep:'column',reference:v.ref}));function calc(){val=op==='add'?x.v+y.v:mx(0n,x.v-y.v);c=bits(val)}
 return {row,symbolRow:op,mode:'sized',w,c:null,S,quote:q,measure:()=>{calc();return {construction:bi(c),digit_ranges:ranges}},stage:()=>{let v=nat(val,fresh());return [{reference:v.ref,natural:val,width:c,binary_digits:val.toString(2),digit_ranges:ranges},v]}}}
 let P=price(op,x,y,before[0]),row=P.row;P.quote={e4_price:P.p,operand_headers:values.map((v,j)=>({access:'operand-header',contribution:h(v),kind:v.kind,phase:'Quote',position:j+1,reference:v.ref,...(['natural','negative'].includes(v.kind)?{width:h(v)}:{})}))};if(P.far)P.quote.header_size={basis:'headers',construction:1,size_pass:'unreached'};
 let val,q,r,c,widths;
 function calc(){if(val!==undefined||q!==undefined)return;
 if(op==='divmod'){q=x.v/y.v;r=x.v%y.v;widths={quotient:bits(q),remainder:bits(r)};c=3+widths.quotient+widths.remainder}
 else{switch(op){case'mul':val=x.v*y.v;break;case'shl':if(x.v===0n)val=0n;else{if(y.v>1000000n)throw Error('host result limit at '+d+'.'+o+' visit '+vis[JSON.stringify([d,o])]);val=x.v<<y.v}break;case'shr':val=y.v>=bi(bits(x.v))?0n:x.v>>y.v;break;case'and':val=x.v&y.v;break;case'or':val=x.v|y.v;break;case'xor':val=x.v^y.v;break}c=bits(val)}}
 P.measure=()=>{if(op==='shl'){c=x.v===0n?1n:bi(bits(x.v))+y.v}else calc();return{construction:bi(c),digit_ranges:ranges(op,x,y,c,row,'size',q),...(widths?{widths}:{})}};
 P.stage=()=>{if(row.endsWith('wrong-kind'))return[{construction:0,reference:none.ref},none];
 if(op==='divmod'){if(row==='divmod.zero'){let z=nat(0n,Z),t=tuple([z,x],fresh());return[{construction:3,header:{kind:'tuple',arity:2},reference:t.ref,slots:[Z,x.ref],slot_origins:[{reference:Z,source:'descriptor-canonical-zero'},{reference:x.ref,source:'obtained-dividend'}]},t]}
 calc();let qv=nat(q,fresh()),rv=nat(r,fresh()),t=tuple([qv,rv],fresh());return[{construction:c,digit_ranges:ranges(op,x,y,c,row,'stage',q),header:{kind:'tuple',arity:2},natural_stages:[{binary_digits:q.toString(2),natural:q,reference:qv.ref,role:'quotient',width:bits(q)},{binary_digits:r.toString(2),natural:r,reference:rv.ref,role:'remainder',width:bits(r)}],reference:t.ref,slots:[qv.ref,rv.ref],widths},t]}
 calc();let v=nat(val,fresh());return[{binary_digits:val.toString(2),digit_ranges:ranges(op,x,y,c,row,'stage'),natural:val,reference:v.ref,width:c},v]};return P
 })
 }
 let res=ent?evaluate(D,def.root,1,new Map([[entryBinder,{v:input,source:entryBinding}]]),[]):null,access=[];
 function render(v,fa){let tag=fa?{failure_argument:fa}:{};if(['natural','negative'].includes(v.kind)){access.push({...tag,access:v.kind==='negative'?'negative-payload':'natural-payload',observer,phase:'Projection',reference:v.ref});return v.v.toString()}access.push({...tag,access:'construction-header',observer,phase:'Projection',reference:v.ref});let a=v.slots.map((s,i)=>{access.push({...tag,access:'construction-slot',observer,phase:'Projection',reference:v.ref,obtained_reference:s.ref,position:i+1});return render(s,fa)});return v.kind==='tuple'?'⟨'+a.join(',')+'⟩':v.choice+'.'+v.alt+'('+a[0]+')'}
 let projection={later_readable_state:{},public_actions:[]};if(stop)projection.stop=stop;else if(failure){projection.failure={held:[],payload:{definition:failure.definition,arguments:failure.values.map((v,j)=>{let t=render(v,j+1);return ['natural','negative'].includes(v.kind)?v.v:t})}}}else{let t=render(res.v);projection.result=['natural','negative'].includes(res.v.kind)?res.v.v:t}if(observer==='linked-exact')Object.assign(projection,selected||{available:bal,selected_debit:[0n,0n]});lines.push({...env,kind:'public-projection',private_projection_accesses:access,projection});return lines
}
if(process.argv[2]&&process.argv[1]?.endsWith('/blind.mjs')){try{let decoded;try{decoded=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(fs.readFileSync(process.argv[2]))}catch(e){if(e instanceof TypeError)throw new DocumentError('invalid UTF-8');throw e}const d=parse(decoded);run(d,process.argv[3]||'ordinary',l=>{const out=canonical(l);if(Buffer.byteLength(out)>32000000)throw Error('record cap 32000000'+(l.site?' at '+l.site+' visit '+l.visit:''));console.log(out)})}catch(e){console.error(String(e));process.exitCode=e instanceof DocumentError?2:3}}
export{run,parse,canonical,price};
