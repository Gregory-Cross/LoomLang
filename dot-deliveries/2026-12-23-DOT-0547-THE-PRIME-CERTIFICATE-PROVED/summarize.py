"""Produce public summaries with original frozen IDs; no private event contents."""
import pathlib,json,collections,hashlib,sys
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
def rows(name):return [json.loads(l) for l in (root/name).read_text().splitlines()]
m=rows('model.jsonl')
assert len(m)==10000 and len({(r['n'],r['k']) for r in m})==10000
assert all(r['yes']==r['expected_yes'] and (not r['yes'] or r['oracle']) for r in m)
with (out/'MODEL.tsv').open('w') as f:
 f.write('n\tk\tprime\tmodel_yes\tvalidator_yes\n')
 for r in m:f.write(f"{r['n']}\t{r['k']}\t{int(r['oracle'])}\t{int(r['yes'])}\t{int(r['expected_yes'])}\n")
a=rows('panel.jsonl')+rows('panel-interleaved.jsonl')
assert len(a)==len({r['i'] for r in a})
assert all(r['i']==(r['n']-2)*100+r['k'] for r in a)
pc=collections.Counter((r['status'],r.get('ending','')) for r in a)
returned=[r for r in a if r['status']=='returned']; yes=[r for r in returned if r['ending']=='prime.0(⟨⟩)']
mismatch=[r['i'] for r in returned if (r['ending']=='prime.0(⟨⟩)')!=r['expected_yes']]
bad=[r['i'] for r in yes if not r['oracle']]
a=sorted(a,key=lambda r:r['i'])
for i in range(0,len(a),1000):
 with (out/f'NATIVE-{i//1000:02}.jsonl').open('w') as f:
  for r in a[i:i+1000]:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
pending=sorted(set(range(10000))-{r['i'] for r in a})
(out/'UNRUN-IDS.txt').write_text('\n'.join(map(str,pending))+'\n')
for name,dst in [('faults.jsonl','NATIVE-FAULT-ORIGINAL.jsonl'),('fault-r1.jsonl','NATIVE-FAULT-R1.jsonl'),('model-faults.jsonl','MODEL-FAULTS.jsonl')]:
 (out/dst).write_bytes((root/name).read_bytes())
summary=dict(model=dict(total=len(m),counts={str(k):v for k,v in collections.Counter((r['oracle'],r['yes']) for r in m).items()}),native=dict(attempted=len(a),returned=len(returned),yes=len(yes),expected_mismatches=mismatch,composite_yes=bad,counts={str(k):v for k,v in pc.items()},unrun=len(pending),n_covered=sorted({r['n'] for r in a}),k1_n_covered=sorted({r['n'] for r in a if r['k']==1}),returned_bytes=sum(r.get('bytes',0) for r in returned),max_bytes=max((r.get('bytes',0) for r in a),default=0)),fault_native_original_rows=len(rows('faults.jsonl')),fault_native_r1_rows=len(rows('fault-r1.jsonl')))
(out/'COUNTS.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(summary,ensure_ascii=False))
