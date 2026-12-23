# Reconstruct frozen panel with same code, no new candidate generation rule or blind inputs.
import pathlib,sys,json
q=pathlib.Path(sys.argv[1]);out=q/'delivery';src=out/'campaign.py'
text=src.read_text().split('# Mutation enumerator exactly one AST expression at a time.')[0].replace("dump('UNSUPPORTED.json',skipped)","pass")
exec(compile(text,str(src),'exec'))
d=json.loads((out/'MUTATION-MATRIX.json').read_text());best=json.loads((out/'COVER-EXACT.json').read_text())['alternative_rows'];assert len(best)==14
dest=out/'minimum-set';(dest/'documents').mkdir(parents=True,exist_ok=True);(dest/'records').mkdir(exist_ok=True)
manifest=[]
for i in best:
 doc=docs[i];assert d['order'][i]['start']==doc['doc']['start'] and d['order'][i]['group']==doc['group']
 name=f'doc-{i:04}.json';(dest/'documents'/name).write_bytes(doc['raw']);row=dict(document=name,group=doc['group'],start=doc['doc']['start'],sha256=sha(doc['raw']),records=[])
 for pol in M.POL:
  for obs in ('ordinary','linked-exact'):
   rc,l,q=M.render(doc['norm'],obs,pol);raw=b''.join(map(canon,l));f=f'doc-{i:04}-{M.POL.index(pol)}-{obs}.jsonl';(dest/'records'/f).write_bytes(raw)
   row['records'].append(dict(policy=pol,observer=obs,exit=rc,file=f,bytes=len(raw),sha256=sha(raw)))
 row['policy_sensitive']=row['records'][0]['sha256']!=row['records'][2]['sha256']
 bits=int(d['order'][i]['bits'],16);row['kills']=[k for j,k in enumerate(d['bank'])if bits>>j&1]
 manifest.append(row)
(dest/'expected.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
print('minimum set',len(manifest),'policy-dependent',sum(r['policy_sensitive']for r in manifest),'distinct kills',len(set(k for r in manifest for k in r['kills'])))
