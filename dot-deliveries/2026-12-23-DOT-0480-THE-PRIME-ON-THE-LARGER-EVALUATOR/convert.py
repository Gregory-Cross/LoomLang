import pathlib,json,hashlib,copy
import make,panel
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
def convert(d):
 old=copy.deepcopy(d)
 d=copy.deepcopy(d);d['selection']=[d['program']['entry'],'entry',1]
 # E3/A4 input uses the reserved roots field, with no reserved root exposure needed.
 d['builtin_pool']=[]
 # Prior template materialized unused option/order case names; A4 has built-in choice declarations.
 for k in old['builtin_pool']:d['pool'].pop(k)
 # independently verify no changed program, declaration, admitted referent, grant.
 assert all(d[k]==old[k] for k in ('program','declarations','admissions','grant','offered'))
 assert all(d['pool'][k]==v for k,v in old['pool'].items() if k not in old['builtin_pool'])
 assert not any(s[0]=='literal' and s[1] in old['builtin_pool'] for f in d['program']['definitions'].values() for s in f['sites'].values())
 return d
if __name__=='__main__':
 (Q/'starts').mkdir(exist_ok=True)
 pos,neg=panel.generate()
 for name,n,rs in pos+neg:
  for before in (True,False):
   prior=make.build(n,rs,name,before);expected=panel.oracle(n,rs);r=panel.Run(prior);assert r.run()==expected
   doc=convert(prior);raw=make.encode(doc);assert panel.Run(doc).run()==expected
   suffix='before' if before else 'after';(Q/'starts'/f'{name}-{suffix}.json').write_bytes(raw)
   print(json.dumps({'name':name,'form':suffix,'input_sha256':hashlib.sha256(raw).hexdigest(),'original_sha256':hashlib.sha256(make.encode(prior)).hexdigest(),'expected':expected,'sites':r.count['sites'],'depth':r.peak}),flush=True)
