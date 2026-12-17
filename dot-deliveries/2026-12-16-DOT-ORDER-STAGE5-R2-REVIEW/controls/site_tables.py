"""Check public raw source bindings and retained site identities at the two pins."""
import json,pathlib,subprocess,sys,hashlib
root=str(pathlib.Path(sys.argv[1]).resolve())
def git(ref,path):return subprocess.check_output(['git','-C',root,'show',f'{ref}:reference/ocaml/src/{path}'])
def sha(x):return hashlib.sha256(x).hexdigest()
refs=['a985a7a','9f422ca'];result={}
for name in ('admission','program'):
 tables=[json.loads(git(r,name+'-sites.json')) for r in refs]
 for ref,t in zip(refs,tables,strict=True):assert t['source_sha256']==sha(git(ref,name+'.ml'))
 a,b=tables
 assert a['retired_ids']==b['retired_ids']
 def drop(row,keys):return {k:v for k,v in row.items() if k not in keys}
 assert [drop(x,('start','end')) for x in a['sites']]==[drop(x,('start','end')) for x in b['sites']]
 result[name]={'active_sites':len(a['sites']),'retired_sites':len(a['retired_ids']),
   'repositioned_sites':sum((x['start'],x['end'])!=(y['start'],y['end']) for x,y in zip(a['sites'],b['sites'],strict=True))}
old,new=[json.loads(git(r,'guard-sites.json'))['modules'] for r in refs]
assert old.keys()==new.keys() and old['driver.ml']==new['driver.ml']
for name in ('admission','program'):
 a=old[name+'.ml']['sites']; b=new[name+'.ml']['sites']
 assert [drop(x,('range',)) for x in a]==[drop(x,('range',)) for x in b]
 result[name].update(guard_sites=len(a),repositioned_guards=sum(x['range']!=y['range'] for x,y in zip(a,b,strict=True)))
print(json.dumps(result,indent=2))
