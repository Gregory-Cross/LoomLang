import pathlib,json,hashlib,importlib.util,sys
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';old=next((q/'inputs/dot-deliveries').glob('*0510*'))/'second-set';p=q/'inputs/compiler/m2/editions/E3/tests/run.py'
s=importlib.util.spec_from_file_location('suite',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);data=m.load()
exe=str(q/'build/evaluator');h=lambda x:hashlib.sha256(x).hexdigest()
result=[]
for row in map(json.loads,(old/'expected.jsonl').read_text().splitlines()):
 raw=(old/'documents'/f'{row["name"]}.json').read_bytes();assert h(raw)==row['document_sha256'];r={'name':row['name'],'document_sha256':row['document_sha256'],'reason':row['reason'],'answers':{}}
 for o,w in row['answers'].items():
  code,out,msg=m.ask_evaluator(exe,raw[:-1],o);got=None;total=None;commits=None
  if code==0:
   for l in out.splitlines():
    z=json.loads(l)
    if z.get('kind')=='private-event':total=z.get('committed_pair');commits=z.get('committed_prefix_after')
    if z.get('kind')=='public-projection':got={k:v for k,v in z['projection'].items() if k in ('result','stop','selected_debit','available')}
  r['answers'][o]={'exit':code,'bytes':len(out),'sha256':h(out),'stderr_bytes':len(msg.encode()),'projection':got,'total':total,'commits':commits,'matches_page':got==w and code==0 and not msg and total==row['total']}
 result.append(r)
(d/'HEALTHY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('new',sum(a['matches_page'] for r in result for a in r['answers'].values()),flush=True)
f={}
for row in data['expected']:
 n=row['name'];raw=data['documents'][n][:-1]
 for o,w in row['answers'].items():
  z=m.ask_evaluator(exe,raw,o);f[n+':'+o]='NOT RUN' if z[0]=='none' else 'different' if m.judge(w,data['records'].get((n,o)),z,m.due_words(w),[]) else 'same'
(d/'FROZEN-BASELINE.json').write_text(json.dumps(f)+'\n');print('frozen',len(f),sum(v=='same' for v in f.values()),flush=True)
