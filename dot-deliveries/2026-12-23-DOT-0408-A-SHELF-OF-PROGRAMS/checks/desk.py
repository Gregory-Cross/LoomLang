"""Pure source and already-bound record checks; never execute a native child."""
import resource
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
import pathlib,json,hashlib,base64,gzip,tarfile,io,sys,importlib.util,copy
P=pathlib.Path(__file__).resolve().parents[1]
I=P/'inputs/dot-deliveries';E=next(I.glob('*0375*'));G=next(I.glob('*0371*'));C=next(I.glob('*0393*'));D=P/'delivery/examples'
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
s=module('shelf',D/'run.py')
old=module('old_gallery',G/'gallery.py')
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(pool,k):
 x=pool[k]
 if type(x)is int:return x
 if x[0]=='tuple':return tuple(decode(pool,a) for a in x[1])
 if x[0]=='case':return ('case',x[1],x[3],decode(pool,x[4]))
 raise ValueError(x)
def root(doc):return decode(doc['pool'],doc['admissions']['input'])
def external(x):
 if type(x)is int:return x
 if type(x)is dict:
  a=x['case']
  if type(a)is list:return ('case',a[0],a[1],external(a[2]))
  return ('case',a,x['number'],external(x['payload']))
 return tuple(map(external,x))
def keep(k,x):
 assert k in x['pool']
 v=x['pool'][k]
 if type(v)is list:
  for a in v[1] if v[0]=='tuple' else [v[4]]:keep(a,x)
def verifydoc(doc):
 assert len({decode(doc['pool'],k) for k in doc['pool']})==len(doc['pool'])
 keep(doc['admissions']['input'],doc)
 for f in doc['program']['definitions'].values():
  for v in f['sites'].values():
   if v[0]=='literal':keep(v[1],doc)
 for k in doc['builtin_pool']:keep(k,doc)
def loads(x):return [json.loads(a) for a in x.splitlines()]
orows={x['start']:x for x in loads((E/'RUNS.jsonl').read_bytes())}
grows={x['key']:x for f in ('PANEL-RUN.log','SUPPLEMENT.log') for x in loads((G/f).read_bytes())}
caprows={x['start']:x for x in loads((E/'CAPTURES.jsonl').read_bytes()) if 'start' in x}
print('CAPTURE KEYS',list(caprows)[:2])
origin=read(P/'delivery/SELECTION-PROVENANCE.json')
catalogue,_=s.read(D/'catalogue.json',s.CAT_SHA)
exn=gn=0; first_record=first_old=None; predictions=[]
for r,src in zip(catalogue,origin):
 folder=D/r['name'];t,_=s.read(folder/'program.json',r['program_sha256']);answers,_=s.read(folder/'answers.json',r['answers_sha256'])
 for i,a in enumerate(answers):
  x,_=s.read(folder/a['input'],a['sha256']);doc,b,claim=s.make_start(t,r['kind'],x)
  verifydoc(doc);assert root(doc)==s.adapt(r['kind'],x['data'])[0]
  if r['kind']=='value':
   k=src['origin']['files'][i].split('/')[-1][:-5]; o=read(E/'starts'/f'{k}.json')
   assert root(o)==root(doc) and o['program']==doc['program'] and o['grant']==doc['grant'] and o['declarations']==doc['declarations']
   oldrow=orows[k]
   enc=b''.join(base64.b64decode(f.read_bytes()) for f in sorted((E/'captures').glob(k+'-stdout-*.gz.b64')))
   out=gzip.decompress(enc);assert sha(out)==oldrow['sha256'] and len(out)==oldrow['bytes']
   end,paid,prefix=s.observe(out,o);assert end==a['ending'] and paid==a['paid']
   if first_record is None:first_record,first_old=out,o
   exn+=1
  elif src['origin']['new-genuine-multi-prime'] and i==1:
   plan=next(v for v in loads((C/'0360/R1-NATIVE-PLAN.jsonl').read_bytes()) if v['key']=='two-prime-genuine')
   assert root(doc)==external(plan['input'])
   assert plan['expected']['W']==a['paid'][0] and plan['expected']['C']==a['paid'][1] and plan['expected']['result']==a['ending']['result']
   gn+=1
  else:
   k=src['origin']['files'][i].split('/')[-1][:-5]; o,expected=old.make_start(r['kind'],read(G/'examples'/f'{k}.json'),1_000_000,1_000_000)
   assert root(o)==root(doc) and o['program']==doc['program'] and o['declarations']==doc['declarations'] and o['grant']==doc['grant']
   assert expected==claim and grows[k]['price']==a['paid']
   gn+=1
  print('DESK_INPUT',r['name'],a['input'],sha(b),len(b),a['ending'],a['paid'])
print('EXERCISE_OLD_RECORDS',exn,'GALLERY_ROOTS',gn)
# Open archive member bytes only, after archive index is bound.
idx=read(G/'SAMPLE-ARCHIVE.json')
compressed=b''.join(base64.b64decode(f.read_bytes()) for f in sorted(G.glob('SAMPLE-RECORDS-*')))
assert sha(compressed)==idx['compressed_sha256']
tarraw=gzip.decompress(compressed);assert sha(tarraw)==idx['tar_sha256']
with tarfile.open(fileobj=io.BytesIO(tarraw)) as tar:
 members={}
 for m in idx['members']:
  blob=tar.extractfile(m['path']).read()
  assert sha(blob)==m['sha256'] and len(blob)==m['bytes']
  members[m['path']]=blob
 n=0
 for k,blob in members.items():
  if not k.endswith('.jsonl'):continue
  start=k[:-6]+'.start.json'
  if k=='reader-A/RECORD.jsonl':start='reader-A/START.json'
  if start not in members: continue
  end,paid,prefix=s.observe(blob,json.loads(members[start]))
  n+=1;print('ARCHIVED_GALLERY',k,end,paid,prefix)
 print('ARCHIVE_RECORDS_PARSED',n)
# Non-name validation on a copied old add record, no native changes.
original=loads(first_record);v=s.observe(first_record,first_old)
def replace(x):
 if type(x)is dict:return {k:replace(a) for k,a in x.items()}
 if type(x)is list:
  if len(x)==2 and x[0]=='formed' and type(x[1]) is int:return ['other-name',{'opaque':'x'+str(x[1])}]
  return [replace(y) for y in x]
 return x
def stream(xs):return b''.join(s.raw(x)+b'\n' for x in xs)
assert s.observe(stream([replace(x) for x in original]),first_old)==v
controls={}
def refuse(k,x):
 try:s.observe(stream(x),first_old)
 except (ValueError,KeyError,TypeError,IndexError):controls[k]='refused'
 else:raise AssertionError('missed '+k)
refuse('missing-final',original[:-1])
refuse('double-final',original+[original[-1]])
m=copy.deepcopy(original);m[0]['batch']='wrong';refuse('wrong-batch',m)
m=copy.deepcopy(original);m[0]['event_debit']=[2,0];refuse('wrong-debit',m)
m=copy.deepcopy(original);m[0]['settled']=[0,0];refuse('bad-settled',m)
print('RENAMED_REFERENCE_MATCH',v,'COPIED_GUARDS',controls)
# Page edits, all pure construction, no evaluation of a new program.
edits={
'01-add-and-budget': (['data'],4,'conditional: mathematical 6, fixed grant work-stop expected'),
'02-larger-number': (['data'],6,'return 6'),
'03-recursive-sum': (['data'],2,'return 3'),
'04-tuple-sum': (['data',1],4,'return 8'),
'05-first-rule': (['data','payload'],8,'return 8'),
'06-double-witness': (['data',0],5,'truth.0'),
'07-total-witness': (['data',0,1],4,'truth.0'),
'08-prime-proof-tree': (['data','question','n'],8,'truth.0'),
'09-shortest-walk': (['data','question','distance'],3,'actual witness still distance2; UNKNOWN claim3'),
'10-pell-least-solution': (['data','question','x'],4,'truth.0'),
'11-planar-triangle': (['data','evidence','faces',0,2],5,'truth.0'),
'12-irreducible-polynomial': (['data','question','coefficients',0],4,'truth.0'),
'13-code-distance': (['data','question','G',0,0],0,'truth.0')}
for r in catalogue:
 t=read(D/r['name']/'program.json')
 x=read(D/r['name']/('input-2.json' if r['name']=='02-larger-number' else 'input-1.json'))
 if r['name']=='03-recursive-sum' or r['name']=='04-tuple-sum':x=read(D/r['name']/'input-2.json')
 olddoc,_,oldclaim=s.make_start(t,r['kind'],x)
 path,value,pred=edits[r['name']];c=x
 for k in path[:-1]:c=c[k]
 c[path[-1]]=value
 newdoc,b,newclaim=s.make_start(t,r['kind'],x)
 verifydoc(newdoc);assert (root(olddoc),oldclaim)!=(root(newdoc),newclaim)
 if r['kind']=='shortest':
  assert root(olddoc)==root(newdoc) and oldclaim!=newclaim
 else:assert root(olddoc)!=root(newdoc)
 print('DESK_EDIT',r['name'],path,value,pred,'encoded',sha(b),'NOT RUN')
print('ALL_DESK_CHECKS_DONE')
