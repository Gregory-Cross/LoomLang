"""Rebuild exact catalogue starts, and named bound variant generator settings."""
import sys,json,pathlib,hashlib,importlib.util
T=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
s=module('shelf_runner',T/'examples/run.py')
rows=json.loads((T/'examples/catalogue.json').read_text());docs=[]
for row in rows:
 p=T/'examples'/row['name']
 t,_=s.read(p/'program.json',row['program_sha256']);aa,_=s.read(p/'answers.json',row['answers_sha256'])
 for a in aa:
  x,_=s.read(p/a['input'],a['sha256']);profile=row.get('profile','a3b-pair')
  for ed in ([profile,'a4-pair'] if profile!='a4-pair' else [profile]):
   d,b,claim=s.make_start(t,row['kind'],x,ed);docs.append((row['name']+'-'+a['input']+'-'+ed,d,a['ending'],a['paid'] if ed==profile else None,ed==profile))
   if row['name']=='13-code-distance' and ed=='a4-pair':
    t4=json.loads((T/'variants588.json').read_text());d4,b4,_=s.make_start(t4,row['kind'],x,ed);docs.append(('0588-'+a['input'],d4,a['ending'],None,False))
sys.path.insert(0,str(T/'variants592'));import grid,p13measure
for n,m,mode,ar,w in grid.matrices():
 if n!=4:continue
 for arm in grid.ARMS:
  d=grid.doc(arm,n,m,mode,ar,w);docs.append(('0592-'+d['start'],d,{'result':'linear.0(⟨⟩)' if mode=='SAT' else 'linear.1(⟨⟩)'},None,False))
for case in p13measure.cases():
 if case[0] not in (4,8):continue
 for arm in p13measure.ARMS:
  d=p13measure.doc13(arm,*case);docs.append(('0592-'+d['start'],d,{'result':'code.0(⟨⟩)'},None,False))
info=[]
for i,(name,d,end,paid,primary) in enumerate(docs):
 b=s.raw(d);f=out/f'{i:03}.json';f.write_bytes(b)
 info.append({'i':i,'name':name,'sha':hashlib.sha256(b).hexdigest(),'edition':d['context']['descriptors']['profile'],'end':end,'paid':paid,'primary':primary})
(out/'index.json').write_text(json.dumps(info,ensure_ascii=False))
print(len(docs))
