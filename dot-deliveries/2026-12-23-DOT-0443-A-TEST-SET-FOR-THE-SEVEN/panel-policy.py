import pathlib,sys,json,hashlib,collections
Q=pathlib.Path(sys.argv[1]);src=Q/'delivery/campaign.py'
text=src.read_text().split('# Mutation enumerator exactly one AST expression at a time.')[0].replace("dump('UNSUPPORTED.json',skipped)","pass")
exec(compile(text,str(src),'exec'))
rows=[]
for d in docs:
 a=[]
 for policy in M.POL:
  for observer in ('ordinary','linked-exact'):
   rc,r,q=M.render(d['norm'],observer,policy);b=b''.join(map(canon,r));a.append({'policy':policy,'observer':observer,'exit':rc,'sha256':sha(b),'bytes':len(b)})
 rows.append(dict(group=d['group'],start=d['doc']['start'],document_sha256=sha(d['raw']),policy_sensitive=(a[0]['sha256'],a[0]['exit'])!=(a[2]['sha256'],a[2]['exit']) or (a[1]['sha256'],a[1]['exit'])!=(a[3]['sha256'],a[3]['exit']),records=a))
(out/'PANEL-POLICY.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n'for r in rows))
print('policy sensitive',sum(x['policy_sensitive'] for x in rows),dict(collections.Counter(x['group'] for x in rows if x['policy_sensitive'])))
