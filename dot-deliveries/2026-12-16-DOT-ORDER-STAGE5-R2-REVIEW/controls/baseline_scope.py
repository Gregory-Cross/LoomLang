"""Independent static audit: no import or execution of the checker."""
import argparse,ast,base64,hashlib,json,pathlib,re,subprocess,zlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('repo',type=pathlib.Path);p.add_argument('prior_tools',type=pathlib.Path);a=p.parse_args()
root=a.repo.resolve(); tools=root/'reference/ocaml/tools/written-order'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(d,n):return (d/n).read_bytes()
def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
def unpack(where):
 code=read(where,'stage5.py');archive=read(where,'baseline5.txt')
 fields={n.id:ast.literal_eval(s.value) for s in ast.parse(code).body if isinstance(s,ast.Assign) for n in s.targets if isinstance(n,ast.Name) and n.id in ('BASELINE','ROWS')}
 assert fields['BASELINE']==sha(archive) and fields['ROWS']==list(map(sha,archive.split(b'\n')))
 d={k:zlib.decompress(base64.b64decode(v,validate=True)) for k,v in json.loads(archive).items()}
 template=d.pop('checker')
 assert re.sub(rb'(?m)^ROWS = \[[^\n]*\]$',b'ROWS = None',re.sub(rb"(?m)^BASELINE = '[a-f0-9]{64}'$",b"BASELINE = '@BASELINE@'",code))==template
 e=json.loads(d.pop('edition'));e['tools']['stage5.py']=sha(code)
 assert (json.dumps(e,indent=2,ensure_ascii=False)+'\n').encode()==read(where,'edition5.json')
 assert all(sha(v)==k for k,v in d.items())
 return e,d,archive
e,b,table=unpack(tools);old,b0,_=unpack(a.prior_tools)
assert e['historical_check']==old['check'] and e['rewrite']==old['rewrite']
assert e['result']==old['result'] and e['pins']==old['pins']
assert all(b[k]==v for k,v in b0.items())
refs=set(e['result'].values());refs|={v for k,v in e['tools'].items() if k!='stage5.py'}
for mode in ('historical_check','rewrite','check'):
 x=e[mode];refs.update(x['sources'].values());refs.update(x['tsv'].values())
 for pr in ('regular','probe'):refs.update(x['staged'][pr].values())
assert refs==set(b) and len(b)==66
subject=git('rev-parse','HEAD').decode().strip(); assert subject.startswith('9f422ca')
assert all(sha(git('show',f'{subject}:reference/ocaml/{path}'))==h for path,h in e['check']['sources'].items())
assert all(sha(git('show',f'a985a7a:reference/ocaml/{path}'))==h for path,h in e['historical_check']['sources'].items())
assert all(e['result'][p]==e['historical_check']['sources'][p] and e['result'][p]!=e['check']['sources'][p] for p in e['result'])
changes={}
for c in git('rev-list','--reverse',f'a985a7a..{subject}').decode().splitlines():
 changes[c]=git('diff-tree','--no-commit-id','--name-only','-r',c).decode().splitlines()
assert all(all(p.startswith('compiler/') for p in ps) for c,ps in changes.items() if not c.startswith(('9f422ca','71cfeb2')))
print(json.dumps({'current_commit':subject,'raw_source_pins':len(e['check']['sources']),'verified_blobs':len(b),
 'new_blobs':len(set(b)-set(b0)),'archive_bytes':len(table),'archive_sha256':sha(table),
 'historical_and_rewrite_data_unchanged':True,'same_replay_pins':True,
 'current_result_paths_all_different_from_historical':True,'changes_by_commit':changes},indent=2))
