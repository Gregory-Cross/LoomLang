from pathlib import Path
import re,json,hashlib,bisect,sys
p=Path(__file__).resolve().parent
root=p.parent
bindings=json.loads((root/'public-inputs.json').read_text())
for item in bindings['files']:
    data=(root/'inputs'/item['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==item['sha256']
heads='sort, carrier, theory, model, term, value, occurrence, binder, scope, reference, environment, literal, tuple, constructor, pattern, rule, guard, admission, claim, evidence, manifest, effect, observation, run, outcome, continuation, activation, visit, allowance, reservation, commit, descriptor, interned, evaluator, checker, representation, tracker, plan, compiler, backend'.split(', ')
assert len(heads)==len(set(heads))==40
lines=(root/'inputs/docs/design/DESIGN.md').read_text(encoding='utf-8').splitlines()
rows=[]
for h in heads:
    hits=[(n,m.start()+1,m.group()) for n,line in enumerate(lines,1) for m in re.finditer(r'(?<![A-Za-z0-9_])'+re.escape(h)+r'(?![A-Za-z0-9_])',line,re.I)]
    assert hits,h
    n=len(hits); indices=list(range(n)) if n<5 else [j*(n-1)//4 for j in range(5)]
    assert len(indices)==len(set(indices))
    slots=[]
    for i in indices:
        l,c,w=hits[i]; s={'occurrence':i+1,'line':l,'column':c,'surface':w,'line_text':lines[l-1]}
        slots.append(s)
    rows.append({'head':h,'literal_hits':n,'samples':slots})
(p/'SAMPLES.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(sys.version)
print('lines',len(lines),'heads',len(rows),'sampled',sum(len(r['samples']) for r in rows))
for row in rows:
    print(row['head'],row['literal_hits'],[(s['occurrence'],s['line'],s['column']) for s in row['samples']])
