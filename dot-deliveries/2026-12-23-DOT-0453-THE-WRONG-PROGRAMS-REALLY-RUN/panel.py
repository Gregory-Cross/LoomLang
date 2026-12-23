"""Bound-only static exact replay. Does not compile or run Loom C."""
import json, pathlib, hashlib, importlib.util, base64, gzip, re, collections, sys
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'delivery'
I=Q/'inputs'
R=next((I/'dot-deliveries').glob('*0449*'))
P=next((I/'dot-deliveries').glob('*0438*'))
def digest(b): return hashlib.sha256(b).hexdigest()
source=json.loads((Q/'public-inputs.json').read_text())
for f in source['files']:
 b=(I/f['path']).read_bytes(); assert len(b)==f['bytes'] and digest(b)==f['sha256'], f
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
new=load('new',R/'checker.py')
old=load('old',R/'checker_original.py')
base=Q/'bank';base.mkdir(exist_ok=True)
def put(name,b):
 p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def raw(d):return (json.dumps(d,separators=(',',':'))+'\n').encode()
def dump(filename, rows):
 (D/filename).write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
def checks(d,c):
 return {'old':list(old.check(d,c)),'new':list(new.check(d,c))}
prior={r['id']:r for r in map(json.loads,(P/'TRIAL.jsonl').read_text().splitlines())}
canon=[]
docs={}
for line in (P/'DOCS.jsonl').read_bytes().splitlines():
 d=json.loads(line);name=d['start']; c=('\n'.join(new.required_lines(d))+'\n').encode()
 b=raw(d); assert digest(c)==prior[name]['sha256'] and len(c)==prior[name]['bytes'],name
 put(f'canonical/{name}.c',c);put(f'canonical/{name}.json',b)
 row={'id':name,'bytes':len(c),'sha256':digest(c),'start_sha256':digest(b),'historical_writer_match':True,**checks(d,c)}
 assert row['old'][0] and row['new'][0]
 canon.append(row);docs[name]=(d,b,c)
assert len(canon)==505
dump('CANONICAL.jsonl',canon)
# Verify archived independent writer material exactly before use.
m=json.loads((R/'BLIND-ARCHIVE.json').read_text());p=[]
for f in m['parts']:
 b=(R/f['path']).read_bytes();assert digest(b)==f['sha256'] and len(b)==f['bytes'];p.append(b)
z=base64.b64decode(b''.join(p));assert digest(z)==m['gzip_sha256']
b=gzip.decompress(z);assert digest(b)==m['raw_sha256'] and len(b)==m['raw_size']
archive=json.loads(b); files={}
for a,meta in zip(archive,m['files']):
 assert {k:v for k,v in a.items() if k!='data'}==meta
 rel=pathlib.PurePosixPath(a['path']);assert not rel.is_absolute() and '..' not in rel.parts
 b=base64.b64decode(a['data']);assert len(b)==a['bytes'] and digest(b)==a['sha256']
 files[str(rel)]=b;put('blind/'+str(rel),b)
assert len(files)==len(m['files'])
rows=[]
for a in json.loads((R/'BLIND-RULES.json').read_text()):
 c=files[a['mutant']];d0=files[a['start']];d=json.loads(d0);good=(I/a['good_c']).read_bytes()
 assert digest(c)==a['mutant_sha256'] and digest(d0)==a['start_sha256'] and digest(good)==a['good_c_sha256']
 row={'id':a['id'],'rule':a['rule'],'base':a['base'],'start_sha256':digest(d0),'sha256':digest(c),'observer':a['observer'],'good':checks(d,good),'mutant':checks(d,c),'native_status':'NOT RUN'}
 rows.append(row)
assert len(rows)==165
dump('BLIND.jsonl',rows)
# Exact local edit rules. Keep all measured examples.
def one(t,a,b):
 assert t.count(a)==1,(a,t.count(a))
 return t.replace(a,b,1)
def first(t,a,b):
 assert a in t
 return t.replace(a,b,1)
def alpha(t,name,replacement):
 left=t.index('static __attribute__((noinline)) m1_status root(')
 right=t.index('m1_status a1_root(run *r)',left)
 return t[:left]+re.sub(r'\b'+name+r'\b',replacement,t[left:right])+t[right:]
def function_swap(t):
 a=t.index('const char *a1_empty(')
 b=t.index('const char *a1_full(',a)
 c=t.index('const char *a1_cell_name(',b)
 return t[:a]+t[b:c]+t[a:b]+t[c:]
def decl_swap(t):
 ls=t.splitlines(keepends=True);assert ls[1].startswith('ticket ') and ls[2].startswith('uint64_t ');ls[1],ls[2]=ls[2],ls[1];return ''.join(ls)
variants=[
 ('gap-double',lambda t:first(t,'ticket ','ticket  '),'same nonempty preprocessing-token separator'),
 ('gap-tab',lambda t:first(t,'ticket ','ticket\t'),'same nonempty preprocessing-token separator'),
 ('rename-frame',lambda t:alpha(t,'frame','temp_cells'),'alpha-rename local array'),
 ('rename-f',lambda t:alpha(t,'f','call_state'),'alpha-rename local activation'),
 ('rename-r',lambda t:alpha(t,'r','run_arg'),'alpha-rename root function formal'),
 ('zero-hex',lambda t:one(t,'a1_step(r,&f,0)','a1_step(r,&f,0x0)'),'same integer token value/type: 0, int'),
 ('zero-octal',lambda t:one(t,'a1_step(r,&f,0)','a1_step(r,&f,00)'),'same integer token value/type: 0, int'),
 ('paren-index',lambda t:one(t,'a1_step(r,&f,0)','a1_step(r,&f,(0))'),'value/type preserved under redundant parentheses'),
 ('paren-return',lambda t:one(t,'return M1_DONE;','return (M1_DONE);'),'same value/type from return'),
 ('comment',lambda t:one(t,'a1_step(r,&f,0)','a1_step(r,&f,/* entry */0)'),'comment replaced by whitespace in translation phase 3'),
 ('brace',lambda t:one(t,'if(!a1_step(r,&f,0)) goto stop;','if(!a1_step(r,&f,0)) { goto stop; }'),'single statement wrapped in empty-scope block'),
 ('swap-decls',decl_swap,'zero-initialized independent file-scope arrays; no observation of address/order assumed'),
 ('swap-defs',function_swap,'independent functions with compatible prior declarations; no observation of layout assumed'),
]
benign=[]
for name in ('leaf','sum','nested','tuple','index'):
 d,b,c=docs[name];text=c.decode('ascii')
 for kind,mutate,why in variants:
  mid=f'{name}-{kind}';changed=mutate(text).encode('ascii'); assert changed!=c
  put(f'benign/{mid}.c',changed)
  row={'id':mid,'base':name,'rule':kind,'start_sha256':digest(b),'sha256':digest(changed),'equivalence_condition':why,'native_status':'NOT RUN',**checks(d,changed)}
  benign.append(row)
assert len(benign)==65
dump('BENIGN.jsonl',benign)
# Mixed packet: do not tell reader truth; fixed interleave chosen pre-test by IDs.
# First five benign across bases, and first blind row from each base.
review=Q/'review';review.mkdir(exist_ok=True)
rrows=[]
for n,name in enumerate(('leaf','sum','nested','tuple','index')):
 bb=next(x for x in benign if x['base']==name and x['rule']==('gap-tab','rename-frame','zero-hex','comment','swap-decls')[n])
 x=next(x for x in rows if x['base']==name)
 orig=next(a for a in json.loads((R/'BLIND-RULES.json').read_text()) if a['id']==x['id'])
 for ix,src,doc,decision in [(2*n,(base/f"benign/{bb['id']}.c").read_bytes(),docs[name][1],bb['new']),(2*n+1,files[orig['mutant']],files[orig['start']],x['mutant']['new'])]:
  key=f'example-{ix:02d}';(review/(key+'.c')).write_bytes(src);(review/(key+'.json')).write_bytes(doc)
  rrows.append({'id':key,'source_sha256':digest(src),'start_sha256':digest(doc),'checker_verdict':decision})
(review/'VERDICTS.json').write_text(json.dumps(rrows,indent=2)+'\n')
print('canonical',len(canon),'blind',len(rows),'blind unique',len(set(x['sha256'] for x in rows)),'benign',len(benign))
print('canonical accept',sum(x['new'][0] for x in canon),'blind good',sum(x['good']['new'][0] for x in rows),'blind mutant accepted',sum(x['mutant']['new'][0] for x in rows),'benign accepted',sum(x['new'][0] for x in benign),'old benign accepted',sum(x['old'][0] for x in benign))
print('benign by kind',dict(collections.Counter(x['rule'] for x in benign if x['new'][0])))
