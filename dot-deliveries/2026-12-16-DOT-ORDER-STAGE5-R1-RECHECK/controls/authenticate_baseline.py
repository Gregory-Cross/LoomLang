"""Independent static audit of the R1 baseline archive; never import the checker."""
import argparse,ast,base64,hashlib,json,pathlib,re,zlib
def sha(b):return hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('tools',type=pathlib.Path);p.add_argument('prior_tools',type=pathlib.Path)
a=p.parse_args()
code=(a.tools/'stage5.py').read_bytes()
archive=(a.tools/'baseline5.txt').read_bytes()
bindings={n.id:ast.literal_eval(s.value) for s in ast.parse(code).body if isinstance(s,ast.Assign) for n in s.targets if isinstance(n,ast.Name) and n.id in ('BASELINE','ROWS')}
assert bindings['BASELINE']==sha(archive)
assert bindings['ROWS']==list(map(sha,archive.split(b'\n')))
d=json.loads(archive)
blobs={x:zlib.decompress(base64.b64decode(b,validate=True)) for x,b in d.items()}
pre=blobs.pop('edition'); template=blobs.pop('checker'); r=json.loads(pre)
assert pre==(a.prior_tools/'edition5.json').read_bytes()
collapsed=re.sub(rb"(?m)^BASELINE = '[a-f0-9]{64}'$",b"BASELINE = '@BASELINE@'",code)
collapsed=re.sub(rb'(?m)^ROWS = \[[^\n]*\]$',b'ROWS = None',collapsed)
assert collapsed==template
ed=json.loads((a.tools/'edition5.json').read_bytes())
assert r['tools']['stage5.py']==sha((a.prior_tools/'stage5.py').read_bytes())
r['tools']['stage5.py']=sha(code)
assert (json.dumps(r,indent=2,ensure_ascii=False)+'\n').encode()==(a.tools/'edition5.json').read_bytes()
assert r==ed
refs=set(ed['result'].values())
refs.update(h for name,h in ed['tools'].items() if name!='stage5.py')
for mode in ('check','rewrite'):
 refs.update(ed[mode]['sources'].values())
 refs.update(ed[mode]['tsv'].values())
 for pr in ('regular','probe'):
  refs.update(ed[mode]['staged'][pr].values())
assert set(blobs)==refs
assert all(sha(v)==k for k,v in blobs.items())
assert all(ed['check']['sources'][p]==h for p,h in ed['result'].items())
print(json.dumps({'baseline_sha256':sha(archive),'bytes':len(archive),'LF_records_including_final_empty':len(bindings['ROWS']),
    'content_addressed_blobs':len(blobs),'all_blobs_referenced_and_match_sha256':True,
    'original_sealed_edition_exact':True,'checker_template_matches':True,
    'only_edition_change':'tools.stage5.py','check_matches_result':True},indent=2))
