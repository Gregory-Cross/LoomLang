import native,json,pathlib,resource
native.CAP=64*2**20
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
p=native.base/'two-equations-START.json';b=p.read_bytes();d=json.loads(b)
a=json.loads(next(x for x in pathlib.Path('../actual.jsonl').read_text().splitlines() if json.loads(x)['name']==p.name))
g,ls,kept=native.rewrite(d['program']);s=native.run(d,b)
q=pathlib.Path('../actual-starts')/p.name;nb=q.read_bytes();d['program']=g
assert json.loads(nb)==d and native.hashlib.sha256(nb).hexdigest()==a['changed']['start_sha256']
r=native.run(d,nb);row={'name':p.name,'original':s,'changed':r,'applied':kept}
if s['status']==r['status']=='complete':
 row['predicted_delta']=sum(x['W']*s['calls'].get(x['def']+'@'+x['site'],0) for x in kept);row['delta']=[s['paid'][i]-r['paid'][i] for i in (0,1)];row['match']=s['result']==r['result'] and s['stop']==r['stop']==None and row['delta']==[row['predicted_delta'],0]
print(json.dumps(row,separators=(',',':'),ensure_ascii=False))
