import fs from 'node:fs';
const Z=['canonical','natural-zero'], BT=['builtin','empty-tuple'], BN=['builtin','none'];
const bi=x=>BigInt(x), mx=(a,b)=>a>b?a:b, mn=(a,b)=>a<b?a:b, bits=x=>x.toString(2).length;
const canonical=x=> typeof x==='bigint'?x.toString(): Array.isArray(x)?'['+x.map(canonical).join(',')+']':x!==null&&typeof x==='object'?'{'+Object.keys(x).sort((a,b)=>Buffer.compare(Buffer.from(a),Buffer.from(b))).map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const parse=s=>{let n=0,m=new Map();return JSON.parse(s.replace(/"(?:[^"\\]|\\.)*"|[0-9]+/g,x=>{if(x[0]==='"')return x;let k='\u0000N'+n++;m.set(k,BigInt(x));return JSON.stringify(k)}),(k,v)=>m.has(v)?m.get(v):v)};
const same=(a,b)=>canonical(a)===canonical(b);
const nat=(v,ref)=>({kind:'natural',v,ref});
const tuple=(slots,ref)=>({kind:'tuple',slots,ref});
const cas=(choice,count,alt,payload,ref)=>({kind:'case',choice,count,alt,slots:[payload],ref});
const h=x=>x.kind==='natural'?bits(x.v):1;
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
const expr={mul:'bits(left*right)',divmod:'3+bits(quotient)+bits(remainder)',shl:'bits(left<<right)',shr:'bits(left>>right)',and:'bits(left&right)',or:'bits(left|right)',xor:'bits(left^right)'};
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
function run(doc,observer){
 const D=doc.program.entry,def=doc.program.definitions[D],profile='a4-pair',initial=[doc.grant.W,doc.grant.C];let bal=initial.slice(),prefix=0,last=[0n,0n],counter=0,lines=[],vis={},selected=null,stop=null;
 const pool={},used=new Set(),build=(label)=>{if(pool[label])return pool[label];let x=doc.pool[label],v;if(typeof x==='bigint')v=nat(x,x===0n?Z:label);else if(x[0]==='natural'){let z=BigInt('0b'+[...x[2]].reverse().join(''));v=nat(z,z===0n?Z:label)}else if(x[0]==='tuple')v=tuple(x[1].map(build),label);else if(x[0]==='case')v=cas(x[1],x[2],x[3],build(x[4]),label);else throw Error('unsupported pool');return pool[label]=v};
 const label=doc.admissions[doc.offered[0]],input=build(label);
 function use(v){used.add(v);if(v.slots)v.slots.forEach(use)} use(input);doc.builtin_pool.forEach(l=>use(build(l)));for(let de of Object.values(doc.program.definitions))for(let st of Object.values(de.sites))if(st[0]==='literal')use(build(st[1]));
 const empty=[...used].find(v=>v.kind==='tuple'&&!v.slots.length)||tuple([],BT),none=[...used].find(v=>v.kind==='case'&&v.choice==='option'&&v.alt===0n&&v.slots[0].kind==='tuple'&&!v.slots[0].slots.length)||cas('option',2n,0n,empty,BN);
 let ctx={...doc.context,admitted_input:input.ref,choices:{option:2,order:3,truth:2,...(Array.isArray(doc.declarations)?Object.fromEntries(doc.declarations):doc.declarations)},entry:D,grant:doc.grant,meaning_manifest:{head_coverage:{},possible_effects:[]},offered:doc.offered,selection:doc.selection};
 if(Object.keys(doc.pool).some(l=>{let v=build(l);return v.kind==='natural'&&v.v===0n}))ctx.canonical_zero=Z;
 const place=o=>({definition:D,occurrence:o,site:D+'.'+o}), paid=(o,visit,ordinal)=>({...place(o),activation:1,visit,commit_ordinal:ordinal});
 const env={batch:doc.batch,start:doc.start,observer};
 const fresh=()=>['formed',++counter];
 function event(o,op,source,pending,plan){
 let visit=(vis[o]||0)+1;vis[o]=visit;let base={...place(o),visit},before=bal.slice(),pb=prefix;
 let f=[],holds=[],rel=[],cons=[],request=null,deficits=null,terminal={},primitive=null,phaseName='HostStop',result,committed=false;
 let sched=doc.context.schedule,cut=typeof sched==='object'&&same(sched.selection,[D,o,bi(visit)])?sched.after:null;
 function interrupt(after,outstanding){terminal.stop={...base,after,cause:sched.cause,committed_pair:sub(initial,bal),committed_prefix:prefix,outstanding_at_stop:outstanding,phase:'HostStop',...(after==='before-quote'?{}:{scheduled_stage:after==='hold'?'after_full_hold':'after_commit'})};stop={cause:sched.cause}}
 function refuse(axis,p){phaseName=p;terminal.stop={...base,axis,limiting_scope:'serial-root',phase:p};stop={axis}}
 if(cut==='before-quote')interrupt(cut,[0n,0n]);else{
 const P=plan(before),{w,mode}=P;let c=P.c, sized=mode==='sized';
 const isprim=!!P.row;if(isprim)primitive={position_check:'unreached',result_source:'unreached',route:'unreached'};
 const knownReq=[w,sized?null:c];f.push(phase('Quote',{...P.quote,requested:knownReq}));
 if(mode==='pair'){f.push(phase('PairCheck',{construction_affordable:c<=before[1],work_affordable:w<=before[0]}));if(w>before[0]||c>before[1]){request=[w,c];deficits=[mx(0n,w-before[0]),mx(0n,c-before[1])];refuse(w>before[0]?'work':'construction','PairCheck')}}
 else if(P.cert||w>before[0]){
 let q={affordable:false};if(sized){let S=P.S,Dd=image(S,before[1]),[low,high]=ends(Dd),exact_deficit=single(Dd),exact_width=single(S),symbolic={...base,C:before[1],expression:'max(0,'+expr[op]+'-C)',operands:source.operands.map(x=>x.reference),price_row:P.row,profile};
 q.size_pass='unreached';q.width_evidence={classification:high===0n?'sufficient':low===0n?'undetermined':'short',deficit_image:Dd,exact_deficit,exact_width,minimum:low,possible_widths:S,symbolic_deficit:symbolic};request=P.cert?[null,null]:[w,exact_width];deficits=[P.cert?null:w-before[0],exact_deficit];if(P.cert)q.work_certificate={available:before[0],power:P.p.b-1,row:P.row,width:P.p.b,symbolic_deficit:{...base,W:before[0],expression:'a+b+R+T+gamma-W',operands:source.operands.map(x=>x.reference),price_row:P.row,profile}};
 }else{request=[w,c];deficits=[w-before[0],0n]}
 f.push(phase('WorkCheck',q));refuse('work','WorkCheck')
 }else f.push(phase('WorkCheck',{affordable:true}));
 if(!stop&&sized){holds.push([w,0n]);f.push(phase('WorkHold',{pair:[w,0n],unreserved:[before[0]-w,before[1]]}));let size=P.measure();c=size.construction;if(!P.far)f.push(phase('SizePass',size));if(c>before[1]){request=[w,c];deficits=[0n,c-before[1]];f.push(phase('ConstructionCheck',{affordable:false,deficit:c-before[1]}));rel.push([w,0n]);f.push(phase('Release',{pair:[w,0n]}));refuse('construction','ConstructionCheck')}}
 if(!stop){request=[w,c];deficits=[0n,0n];holds.push(request);f.push(phase('FullHold',{pair:request,unreserved:sub(before,request),...(sized?{replaces:[w,0n]}:{})}));
 if(cut==='hold'){f.push(phase('HostStop',{after:'hold',cause:sched.cause,outstanding:request}));rel.push(request);f.push(phase('Release',{pair:request}));interrupt(cut,request)}
 else{let [pub,v]=P.stage();result=v;f.push(phase('Stage',pub));prefix++;bal=sub(bal,request);last=request;committed=true;cons.push(request);let pay=paid(o,visit,prefix);terminal.commit=pay;f.push(phase('Commit',{debit:request,paid_event:pay,publication:pub}));phaseName='Commit';
 if(isprim)primitive={position_check:'unreached',route:P.row,result_source:{kind:P.row.endsWith('wrong-kind')?'admitted-none':op==='mul'?'constructed-product':op==='divmod'?'formed-tuple':op==='shl'||op==='shr'?'constructed-shift':'constructed-bits',reference:v.ref}};
 if(same(doc.selection,[D,o,bi(visit)]))selected={available:bal.slice(),selected_debit:last};if(cut==='commit')interrupt(cut,[0n,0n]);
 }}
 }
 let line={...env,...base,activation:o==='entry'?null:1,attempted_debit:committed?request:null,balances_before:before,committed_pair:sub(initial,bal),committed_prefix_after:prefix,committed_prefix_before:pb,debit_attempted:committed,deficits,event:op,event_debit:committed?request:[0n,0n],fragments:f,held_account:[],holds_consumed:cons,holds_reached:holds,holds_released:rel,initial,kind:'private-event',latest_debit:last,outstanding:[0n,0n],pending_arguments:[],phase:phaseName,request_prefix:[],requested:request,settled:bal.slice(),source,start_context:ctx,terminal,trail_prefix:[]};
 if(primitive)line.primitive=primitive;if(pending.length||cut==='before-quote')line.pending_primitives=pending;if(cut==='before-quote')line.pending_loops=[];
 lines.push(line);if(stop)return null;return {v:result,pay:terminal.commit}
 }
 const simple=(stage)=>()=>({mode:'work',w:1n,c:0n,quote:{},stage});
 const ent=event('entry','entry',{binder:D+'.'+def.parameters[0],handle:doc.offered[0],reference:input.ref},[],simple(()=>[{activation:1,bindings:[{binder:D+'.'+def.parameters[0],bound_by_commit:1,reference:input.ref}],definition:D},input]));
 function evalSite(o,pending){let st=def.sites[o];if(st[0]==='local'||st[0]==='literal'){let v=st[0]==='local'?input:build(st[1]);return event(o,st[0],st[0]==='local'?{binder:st[1],bound_by_commit:1,reference:v.ref}:{literal:st[1],reference:v.ref},pending,simple(()=>[{reference:v.ref},v]))}
 if(st[0]!=='prim')throw Error('unsupported site');let op=st[1],children=st[2],ops=[],values=[];
 for(let j=0;j<2;j++){let child=children[j],r=evalSite(child,[...pending,{...place(o),activation:1,child,completed:ops.slice(),event:op,position:j+1}]);if(!r)return null;values.push(r.v);ops.push({position:j+1,reference:r.v.ref,paid_event:r.pay,site:place(child)})}
 let [x,y]=values;
 return event(o,op,{operands:ops},pending,before=>{let P=price(op,x,y,before[0]),row=P.row;P.quote={e4_price:P.p,operand_headers:values.map((v,j)=>({access:'operand-header',contribution:h(v),kind:v.kind,phase:'Quote',position:j+1,reference:v.ref,...(v.kind==='natural'?{width:h(v)}:{})}))};if(P.far)P.quote.header_size={basis:'headers',construction:1,size_pass:'unreached'};
 let val,q,r,c,widths;
 function calc(){if(val!==undefined||q!==undefined)return;
 if(op==='divmod'){q=x.v/y.v;r=x.v%y.v;widths={quotient:bits(q),remainder:bits(r)};c=3+widths.quotient+widths.remainder}
 else{switch(op){case'mul':val=x.v*y.v;break;case'shl':if(x.v===0n)val=0n;else{if(y.v>1000000n)throw Error('host result limit');val=x.v<<y.v}break;case'shr':val=y.v>=bi(bits(x.v))?0n:x.v>>y.v;break;case'and':val=x.v&y.v;break;case'or':val=x.v|y.v;break;case'xor':val=x.v^y.v;break}c=bits(val)}}
 P.measure=()=>{calc();return{construction:bi(c),digit_ranges:ranges(op,x,y,c,row,'size',q),...(widths?{widths}:{})}};
 P.stage=()=>{if(row.endsWith('wrong-kind'))return[{construction:0,reference:none.ref},none];
 if(op==='divmod'){if(row==='divmod.zero'){let z=nat(0n,Z),t=tuple([z,x],fresh());return[{construction:3,header:{kind:'tuple',arity:2},reference:t.ref,slots:[Z,x.ref],slot_origins:[{reference:Z,source:'descriptor-canonical-zero'},{reference:x.ref,source:'obtained-dividend'}]},t]}
 calc();let qv=nat(q,fresh()),rv=nat(r,fresh()),t=tuple([qv,rv],fresh());return[{construction:c,digit_ranges:ranges(op,x,y,c,row,'stage',q),header:{kind:'tuple',arity:2},natural_stages:[{binary_digits:q.toString(2),natural:q,reference:qv.ref,role:'quotient',width:bits(q)},{binary_digits:r.toString(2),natural:r,reference:rv.ref,role:'remainder',width:bits(r)}],reference:t.ref,slots:[qv.ref,rv.ref],widths},t]}
 calc();let v=nat(val,fresh());return[{binary_digits:val.toString(2),digit_ranges:ranges(op,x,y,c,row,'stage'),natural:val,reference:v.ref,width:c},v]};return P
 })
 }
 let res=ent?evalSite(def.root,[]):null,access=[];
 function render(v){if(v.kind==='natural'){access.push({access:'natural-payload',observer,phase:'Projection',reference:v.ref});return v.v.toString()}access.push({access:'construction-header',observer,phase:'Projection',reference:v.ref});let a=v.slots.map((s,i)=>{access.push({access:'construction-slot',observer,phase:'Projection',reference:v.ref,obtained_reference:s.ref,position:i+1});return render(s)});return v.kind==='tuple'?'⟨'+a.join(',')+'⟩':v.choice+'.'+v.alt+'('+a[0]+')'}
 let projection={later_readable_state:{},public_actions:[]};if(stop)projection.stop=stop;else{let t=render(res.v);projection.result=res.v.kind==='natural'?res.v.v:t}if(observer==='linked-exact')Object.assign(projection,selected||{available:bal,selected_debit:[0n,0n]});lines.push({...env,kind:'public-projection',private_projection_accesses:access,projection});return lines
}
if(process.argv[2]){try{const d=parse(fs.readFileSync(process.argv[2],'utf8'));for(let l of run(d,process.argv[3]||'ordinary'))console.log(canonical(l))}catch(e){console.error('incomplete: '+e);process.exitCode=3}}
export{run,parse,canonical,price};
