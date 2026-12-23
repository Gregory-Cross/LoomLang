from pathlib import Path
import json
from collections import Counter
from generate import cases
from model import Machine
from translate import translate
P=Path(__file__).parent
def enc(x):return json.loads(json.dumps(x))
def write(name,rows): (P/name).write_text(''.join(json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n' for x in rows))
docs=cases();assert len(docs)==30
write('DOCUMENTS.jsonl',docs)
old=[];new=[];stats=[];faults={f:[] for f in ('ignore-seed','fresh-child-key','advance-hit','advance-nonformation')};rows=Counter();ending=Counter()
for d in docs:
    o,om=Machine(d,'old').run();n,nm=Machine(d,'new').run();o=enc(o);n=enc(n)
    t=translate(d,n);assert o==t,(d['start'],o,t)
    assert (o['available'],o['selected'],o['committed'])==(n['available'],n['selected'],n['committed'])
    assert om['peak_backings']==nm['peak_backings']
    for f in faults:
        try:bad=translate(d,n,f);different=(bad!=o)
        except (ValueError,AssertionError,KeyError):different=True
        if different:faults[f].append(d['start'])
    old.append(o);new.append(n);rows.update(q['row'] for q in o['rows'] if q['kind']=='event');ending.update([next(iter(o['end']))])
    stats.append({'start':d['start'],'old_next':o['next_ordinal'],'new_next':n['next_ordinal'],'old':om,'new':nm,'paid':o['committed'],'available':o['available'],'end':o['end']})
    print(d['start'],o['committed'],o['available'],o['next_ordinal'],n['next_ordinal'])
assert all(faults.values())
write('OLD.jsonl',old);write('NEW.jsonl',new);write('STATS.jsonl',stats)
res={'docs':len(docs),'normalized_rows':sum(len(x['rows']) for x in old),'paid':sum(x['committed'] for x in old),'formation_commits':sum(n['next_ordinal']-1 for n in new),'old_misses':sum(o['next_ordinal']-1 for o in old),'paid_row_reaches':rows,'endings':ending,'faults':faults}
(P/'RESULTS.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
