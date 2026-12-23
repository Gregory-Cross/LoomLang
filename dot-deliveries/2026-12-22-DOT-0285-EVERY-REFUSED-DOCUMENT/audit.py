"""Independent packet bookkeeping and exact quote-presence checks, no runtime."""
import glob,re,json,hashlib,collections
from pathlib import Path
p=Path('.').resolve();q=p.parent
src=json.loads((p/'INPUT_BINDINGS.json').read_bytes());assert src==json.loads((q/'public-inputs.json').read_bytes())
for f in src['files']:assert hashlib.sha256((q/'inputs'/f['path']).read_bytes()).hexdigest()==f['sha256']
inp='\n'.join((q/'inputs'/f['path']).read_text() for f in src['files'] if f['path'].endswith('.md'))
d=json.loads((q/'inputs/compiler/m2/editions/E3/descriptor.json').read_bytes());inp+='\n'+'\n'.join(d['contract'].values())
quotes=re.findall('“([^”]+)”',(p/'SOURCES.md').read_text());assert all(x in inp for x in quotes)
assert len(d['profiles']['a3a-pair']['rows'])==22 and len(d['profiles']['a3b-pair']['rows'])==25
rows=[]
for h in ('EXPECTATIONS.sha256','SUPPLEMENT.sha256'):
 for line in (p/h).read_text().splitlines():
  sha,f=line.split();b=(p/f).read_bytes();assert hashlib.sha256(b).hexdigest()==sha
  rows.extend(json.loads(x) for x in b.splitlines())
answers=[json.loads(x) for f in ('ANSWERS.jsonl','SUPPLEMENT-ANSWERS.jsonl') for x in (p/f).read_text().splitlines()]
r={x['name']:x for x in rows};a={x['name']:x for x in answers}
assert len(r)==len(a)==len(rows)==len(answers)==178 and set(r)==set(a)
assert all(r[k]['expected']==a[k]['observed'] and a[k]['healthy']==['admitted',[]] for k in r)
c=collections.Counter(x['observed'][0] for x in answers)
doubles=collections.Counter((r[k]['expected'][0],len(r[k]['expected'][1])) for k in r if k.startswith('double-'))
assert doubles['multiple',2]==20 and doubles['multiple',3]==3 and doubles['document-error',1]==3
print('Inputs:',len(src['files']),'quote spans exact:',len(quotes),'E3 profile rows 22/25; pairs:',len(r),'outcomes:',dict(c),'double-case dispositions:',dict(doubles))
