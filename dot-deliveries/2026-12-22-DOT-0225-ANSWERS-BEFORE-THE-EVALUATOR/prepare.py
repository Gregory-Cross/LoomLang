"""Bind sufficient works measured by A to frozen deterministic grant plan."""
import json, hashlib
from pathlib import Path
def lines(x):return [json.loads(s) for s in Path(x).read_text().splitlines()]
def emit(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n'
docs=lines('BASE-SUFFICIENT-TEMPLATES.jsonl');records=lines('A-TEMPLATE-RECORDS.jsonl')
assert len(docs)==len(records)==80
allrows=[]; index=[]
for doc,r in zip(docs,records):
    assert r['terminal']['kind'] in ('return','failure')
    work,construction=r['debit'];base=doc['start']
    for suffix,W,C in [('F',work,construction),('W',work-1,construction),('C',work,construction-1)]:
        if C<0:
            index.append({'base':base,'variant':suffix,'status':'impossible','reason':'all reached quotes have zero construction'});continue
        t=dict(doc);t['start']=base+suffix;t['grant']={'W':W,'C':C}
        encoded=emit(t).encode();allrows.append(encoded)
        index.append({'base':base,'variant':suffix,'status':'document','line':len(allrows),'bytes':len(encoded),'sha256':hashlib.sha256(encoded).hexdigest(),'grant':[W,C]})
Path('STARTS.jsonl').write_bytes(b''.join(allrows))
Path('INDEX.jsonl').write_text(''.join(emit(x) for x in index))
