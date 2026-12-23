import json,collections,pathlib
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
r=[json.loads(x) for x in (D/'RESULTS.jsonl').read_text().splitlines()]
p=json.loads((D/'PANEL.json').read_text());assert len({x['id'] for x in r})==len(r)
done={x['id']:x for x in r};assert set(done)<=set(x['id'] for x in p)
R=next((Q/'inputs/dot-deliveries').glob('*0449*'));rules={x['id']:x for x in json.loads((R/'BLIND-RULES.json').read_text())}
co=collections.defaultdict(collections.Counter);by=collections.defaultdict(collections.Counter);st=collections.Counter();classes=collections.Counter()
for x in p:
 y=done.get(x['id']);result=y['result'] if y else 'NOT_RUN'
 co[x['cohort']][result]+=1
 if x['cohort']=='blind':
  by[x['rule']][result]+=1
  a=rules[x['id']];stored=a['start_sha256']==a['good_document_sha256']
  if stored:st[result]+=1
  if y and y.get('mutant_run'):
   z=y['mutant_run']; classes[(result,z['exit'],z['status'],bool(z['stderr_head']))]+=1
lines=['rule\t'+ '\t'.join(sorted({k for c in by.values() for k in c}))+ '\tstored-start-exact']
cols=lines[0].split('\t')[1:-1]
for k,c in sorted(by.items()):lines.append(k+'\t'+'\t'.join(str(c[x]) for x in cols)+'\t'+str(sum(a['start_sha256']==a['good_document_sha256'] for a in rules.values() if a['rule']==k)))
(D/'RULE-TABLE.tsv').write_text('\n'.join(lines)+'\n')
(D/'COUNTS.json').write_text(json.dumps({'panel':len(p),'attempted':len(r),'cohorts':co,'stored_exact':st,'mutant_run_class':[{'result':k[0],'exit':k[1],'status':k[2],'stderr':k[3],'count':v} for k,v in classes.items()]},indent=2)+'\n')
print((D/'COUNTS.json').read_text())
