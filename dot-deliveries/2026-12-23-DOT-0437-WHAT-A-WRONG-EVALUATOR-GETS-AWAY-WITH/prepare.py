"""Bind the exact old set plus hash-bound final.patch; construct a pre-run mutation bank."""
import pathlib,hashlib,json,shutil,subprocess,re,ast,copy,base64,random,collections
P=pathlib.Path(__file__).resolve().parent;Q=P.parent;I=Q/'inputs';S=Q/'set'
def sha(b):return hashlib.sha256(b).hexdigest()
def write(f,o):f.write_text(json.dumps(o,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
m=json.loads((Q/'public-inputs.json').read_text());assert len(m['files'])==518
for r in m['files']:
 b=(I/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
write(P/'INPUT_BINDINGS.json',m)
src=next((I/'dot-deliveries').glob('*0406*')); peer=next((I/'cloud-deliveries').glob('*whole-test-set*'))
shutil.copyfile(src/'corrected.py',P/'base_model.py')
shutil.copyfile(src/'compare.py',P/'draw_source.py')
shutil.copytree(peer/'set',S,dirs_exist_ok=True)
old=list(map(json.loads,(S/'expected.jsonl').open())); assert len(old)==320
for r in old:assert sha((S/'documents'/(r['name']+'.json')).read_bytes())==r['document']
patch=next((I/'cloud-deliveries').glob('*final-reader*'))/'final.patch'
# Apply only exact document and expected/record sections; no git repository or config touched.
patches=re.split(b'(?=^diff --git )',patch.read_bytes(),flags=re.M)
wanted=[]
for s in patches:
 if not s:continue
 a=s.split(b'\n',1)[0];p=a.split()[2].removeprefix(b'a/')
 if p.startswith(b'set/documents/'): assert p.count(b'/')==2 and p.endswith(b'.json')
 elif p not in (b'set/expected.jsonl',b'set/records.jsonl.gz'):continue
 wanted.append(s)
assert len([x for x in wanted if x.splitlines()[1].startswith(b'new file mode')])==110
# git apply doesn't need a repository; run in created scratch, cmd no --index.
r=subprocess.run(['git','apply','--check','-'],cwd=Q,input=b''.join(wanted),capture_output=True);assert r.returncode==0,r.stderr
r=subprocess.run(['git','apply','-'],cwd=Q,input=b''.join(wanted),capture_output=True);assert r.returncode==0,r.stderr
patched=list(map(json.loads,(S/'expected.jsonl').open()))
for r in patched:assert sha((S/'documents'/(r['name']+'.json')).read_bytes())==r['document'],r['name']
oldnames={r['name'] for r in old};fresh=[r for r in patched if r['name'] not in oldnames];assert len(fresh)==110,(len(patched),len(fresh))
# Preserve 320 original bytes, plus the 110 added docs from patched set; changed old doc not substituted.
docs=[]
for group,root,rows in [('trial',peer/'set',old),('patch',S,fresh)]:
 for x in rows:
  b=(root/'documents'/(x['name']+'.json')).read_bytes()
  docs.append(dict(group=group,id=x['name'],raw=base64.b64encode(b).decode(),sha256=sha(b),answers=x['answers']))
# Small systematic separating fixtures. One new top-level pool entry never duplicates natural content.
base={'batch':'Q437','start':'','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'h':'x'},'pool':{'x':1},'builtin_pool':[],'offered':['h'],'declarations':[],'grant':{'W':10000,'C':10000},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}},'selection':['d','r',1]}
def fixture(n,d):
 d=copy.deepcopy(d);d['start']=n;b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()+b'\n'; docs.append(dict(group='candidate',id=n,raw=base64.b64encode(b).decode(),sha256=sha(b)))
for a,b in [(0,0),(0,1),(1,0),(1,1),(1,2),(2,1),(2,3),(3,2),(2,4),(3,4),(7,8),(8,7),(1,9),(16,2),(3,3),(4,4),(2**16-1,2**16),(2**32-1,2**32),(2**53-1,2**53+1),(2**64-1,2**64),(2**128,1)]:
 for op in ('add','sub','compare'):
  d=copy.deepcopy(base);d['pool']={'x':a};label='x' if a==b else 'y';d['pool'][label]=b
  d['program']['definitions']['d']['sites']={'a':['local','d.p'],'b':['literal',label],'r':['prim',op,['a','b']]}
  aa=max(1,a.bit_length());bb=max(1,b.bit_length());mm=max(aa,bb);pp=(2*(aa+bb+2)).bit_length();w=aa+bb+(mm+1 if op=='add' else aa)+4*pp+2*(mm+1) if op!='compare' else aa+bb+3+4*pp+(1 if aa!=bb else 1+2*mm)
  c=max(1,(a+b if op=='add' else max(0,a-b)).bit_length()) if op!='compare' else 2
  for k,(W,C) in enumerate([(w+3,c),(w+2,c),(w+3,max(0,c-1))]):
   d['grant']={'W':W,'C':C};fixture(f'{op}-{a}-{b}-grant{k}',d)
for n in range(1,6):
 for i in range(n+1):
  d=copy.deepcopy(base);d['pool']={'x':['tuple',[f'n{k}' for k in range(n)]],**{f'n{k}':k for k in range(n)},'ix':i} if i>=n else {'x':['tuple',[f'n{k}' for k in range(n)]],**{f'n{k}':k for k in range(n)}}
  label='ix' if i>=n else f'n{i}'
  d['program']['definitions']['d']['sites']={'a':['local','d.p'],'b':['literal',label],'r':['get','a','b']};fixture(f'get-{n}-{i}',d)
# Fixed draws reproduce the exact bound 0406 generator without executing its main or imports of blind.
tree=ast.parse((P/'draw_source.py').read_text());f=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='draws');ns={'random':random};exec(compile(ast.Module(body=[f],type_ignores=[]),'draw-source','exec'),ns)
for i,d in enumerate(ns['draws']()):
 if i>=250: break
 fixture('draw-'+str(i),d)
# Label ordering, observer selection, malformed doc, after marks.
for k in ('before-quote','hold','commit'):
 for where in ('entry','r'):
  d=copy.deepcopy(base);d['context']['schedule']={'selection':['d',where,1],'after':k,'cause':'boundary'};fixture(k+'-'+where,d)
for k,v in [('batch',7),('extra',1),('selection',['d','missing',0]),('selection',['d','r',0]),('grant',{'W':1}),('declarations',[['option',2]]),('pool',{'x':1,'X':1})]:
 d=copy.deepcopy(base);d[k]=v;fixture('malformed-'+k+'-'+str(len(docs)),d)
with (P/'FIXTURES.jsonl').open('w') as f:
 for x in docs:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
print('verified',len(m['files']),'fixtures',collections.Counter(x['group']for x in docs),'patch total',len(patched))
