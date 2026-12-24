"""Forty source-level one-fault variants of the independent page evaluator."""
import pathlib,json,hashlib,sys
p=pathlib.Path(sys.argv[1]);src=p/'delivery/model';out=p/'work/own-variants';out.mkdir(exist_ok=True)
B='blind.mjs';A='admission.mjs'
# Each replacement has exactly one intended source locus; no record rewriting.
m=[
('reader-leading-zero',B,"if(i-p>1&&s[p]==='0')fail('leading zero');","if(false)fail('leading zero');"),
('reader-negative-zero',B,"if(ch>='0'&&ch<='9'){","if(ch==='-'&&s[i+1]==='0'){i+=2;return 0n}if(ch>='0'&&ch<='9'){"),
('reader-boolean',B,"if(s.slice(i,i+4)==='null')","if(s.slice(i,i+4)==='true'){i+=4;return 1n}if(s.slice(i,i+4)==='null')"),
('reader-backslash',B,"if(s[i]==='\\\\'||s.charCodeAt(i)<32)","if(s.charCodeAt(i)<32)"),
('reader-duplicate-key',B,"if(Object.hasOwn(out,k))fail('duplicate key');ordered.push(k);","if(!Object.hasOwn(out,k))ordered.push(k);"),
('reader-depth65',B,"if(depth>=64)fail('depth');","if(depth>=65)fail('depth');"),
('reader-extra-members',A,"required.every(k=>own(o,k))&&Object.keys(o).every(k=>required.includes(k)||optional.includes(k))","required.every(k=>own(o,k))"),
('reader-bom-whitespace',B,"/[ \\t\\n\\r]/.test(s[i]||'')","/[ \\t\\n\\r\\uFEFF]/.test(s[i]||'')"),
('reader-choice-angle',A,"[...'.(),⟨⟩'].some(c=>x.includes(c))","[...'.(),'].some(c=>x.includes(c))"),
('reader-empty-name',A,"txt(x)&&x.length>0&&!x.includes('.')","txt(x)&&!x.includes('.')"),
('reader-duplicate-scope',A,"scope.filter(b=>b===s[1]).length===1","scope.filter(b=>b===s[1]).length>=1"),
('reader-nullary-call',A,"&&s[2].length>0&&arr(defs[s[1]].parameters)","&&arr(defs[s[1]].parameters)"),
('reader-unknown-definition',A,"need(name(D)&&obj(defs)&&own(defs,D),'entry')","need(name(D)&&obj(defs),'entry')"),
('admission-duplicate-choice',A,"g('admission','duplicate-choice-declaration','declaration',{declaration_position:i},{choice:k});amb.add(k)","amb.add(k)"),
('admission-choice-range',A,"else if(j>=choices.get(k))","else if(j>choices.get(k))"),
('admission-duplicate-branch',A,"if(nums.has(b[0]))g('admission','duplicate-branch-number','occurrence',loc,ex);","if(false)g('admission','duplicate-branch-number','occurrence',loc,ex);"),
('admission-B14-screen',A,"need(def.sites[k][0]!=='case_of','B14 screen')","need(true,'B14 screen')"),
('admission-selection-structural',A,"if(st==='structural')g('admission','structural-selection','selection',locus)","if(false)g('admission','structural-selection','selection',locus)"),
('admission-rule-arity',A,"if(rule.patterns.length!==def.parameters.length)g(","if(false)g("),
('admission-extra-ground-missing-W',A,"if(!own(doc.grant,'W')||!own(doc.grant,'C'))g(","if(!own(doc.grant,'W')&&!own(doc.grant,'C'))g("),
('priority-pair-construction',B,"refuse(w>before[0]?'work':'construction','PairCheck')","refuse(c>before[1]?'construction':'work','PairCheck')"),
('shl-zero-price-plus1',B,"T=4n*bi(p);g=1n;c=1n;mode='pair';break;","T=4n*bi(p);g=2n;c=1n;mode='pair';break;"),
('shl-positive-old-gamma',B,"T=4n*bi(p);g=B+R;S=interval(A+l,A+u)","T=4n*bi(p);g=B+1n+R;S=interval(A+l,A+u)"),
('mul-workspace-drop-R',B,"T=R+8n*bi(p);g=A*B+2n*R","T=8n*bi(p);g=A*B+2n*R"),
('division-fund-gamma-plus1',B,"g=F+K*(F+1n)+B+R;","g=F+K*(F+1n)+B+R+1n;"),
('compare-read-all',B,"last:fd??0,sweep:'compare'","last:0,sweep:'compare'"),
('length-cost-plus1',B,"valid?bi(1+bits(j)):bi(h(x)+1)","valid?bi(2+bits(j)):bi(h(x)+1)"),
('local-cost-plus1',B,"return event(d,o,act,kind,kind==='local'?b.source:{literal:st[1],reference:v.ref},pending,simple(()=>[{reference:v.ref},v]))","return event(d,o,act,kind,kind==='local'?b.source:{literal:st[1],reference:v.ref},pending,()=>({...simple(()=>[{reference:v.ref},v])(),w:kind==='local'?2n:1n}))"),
('ignore-before-quote',B,"if(cut==='before-quote')interrupt(cut,[0n,0n]);else{","if(false)interrupt(cut,[0n,0n]);else{"),
('ignore-hold-schedule',B,"if(cut==='hold'){if(primitive","if(false){if(primitive"),
('ignore-commit-schedule',B,"if(cut==='commit')interrupt(cut,[0n,0n]);","if(false)interrupt(cut,[0n,0n]);"),
('omit-let-extension',B,"struct(d,o,act,'let-extension',source);","void source;"),
('omit-analysis-cut',B,"if(stopRecord)struct(d,o,act,'analysis-subject-cut',{...common,stop:stopRecord});","if(false)struct(d,o,act,'analysis-subject-cut',{...common,stop:stopRecord});"),
('omit-ruled-work-selection',B,"if(callee.rules&&stopRecord?.axis==='work')struct","if(false)struct"),
('reverse-rule-order',B,"for(let ix=0;ix<callee.rules.length;ix++)","for(let ix=callee.rules.length-1;ix>=0;ix--)"),
('formed-name-reuse',B,"const fresh=()=>['formed',++counter];","const fresh=()=>['formed',1];"),
('divzero-formed-zero',B,"let z=nat(0n,Z),t=tuple([z,x],fresh());","let z=nat(0n,fresh()),t=tuple([z,x],fresh());"),
('sample-first-visit',B,"if(same(doc.selection,[d,o,bi(visit)]))selected=","if(same(doc.selection,[d,o,1n]))selected="),
('wrong-kind-tariff-plus1',B,"w:A+B+1n,c:0n,p:{R:0","w:A+B+2n,c:0n,p:{R:0"),
('missing-linked-available',B,"if(observer==='linked-exact')Object.assign(projection,selected||{available:bal,selected_debit:[0n,0n]});","if(observer==='linked-exact')Object.assign(projection,{selected_debit:(selected||{selected_debit:[0n,0n]}).selected_debit});"),
]
assert len(m)==40
rows=[]
for i,(name,file,old,new) in enumerate(m):
 path=out/f'{i+1:02}-{name}';path.mkdir(exist_ok=True)
 for fn in (B,A):
  s=(src/fn).read_text()
  if fn==file:
   if s.count(old)!=1:raise ValueError((name,s.count(old)))
   s=s.replace(old,new,1)
  (path/fn).write_text(s)
 rows.append(dict(index=i+1,name=name,file=file,old=old,new=new,source_sha=hashlib.sha256((src/file).read_bytes()).hexdigest(),mutant_sha=hashlib.sha256((path/file).read_bytes()).hexdigest()))
print(json.dumps(rows,indent=2))
